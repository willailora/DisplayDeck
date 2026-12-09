"""Cut, align, check and assemble DisplayDeck extended motions from accepted strips.

Input (in the work folder made by prepare_extra.py):
  decoded/<id>.png   one accepted generated strip per motion, on a flat chroma-key background
  scale-overrides.json (optional)  {"<id>": <scale>} for rows whose size cannot be measured (for example an umbrella over the head)

Output:
  frames/<id>/NN.png   aligned 192x208 cells (same scale within a row, feet and center matched to the idle cell)
  qa/dark|light/*.gif  previews at 208 px and 140 px, alone and between idle frames
  qa/geometry.md       top, feet, height and center of every row
  delivery/extra.png and delivery/extra.json (with --assemble)

Usage:
  python build_extra.py --work <work folder> [ids ...] [--assemble] [--clean-matte] [--install]
"""

import argparse
import json
import os
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path
from statistics import median

from PIL import Image, ImageChops

sys.dont_write_bytecode = True
CELL = (192, 208)
SAFE = 2
MAX_BYTES = 16_000_000
# Poses whose height is not the standing height: scale them by the head width instead
HEAD_SCALED = {"sleep", "petted", "drag", "umbrella"}


def hatch_pet_scripts() -> Path:
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    scripts = home / "skills" / "hatch-pet" / "scripts"
    if not (scripts / "extract_strip_frames.py").is_file():
        sys.exit(f"The hatch-pet skill was not found at {scripts}. Install hatch-pet in Codex first.")
    return scripts


sys.path.insert(0, str(hatch_pet_scripts()))
import extract_strip_frames as extractor  # noqa: E402
from despill_chroma_edges import decontaminate_image  # noqa: E402
from render_animation_previews import ROW_DURATIONS, save_preview  # noqa: E402


class Run:
    def __init__(self, work: Path):
        self.work = work
        self.manifest = json.loads((work / "manifest.json").read_text(encoding="utf-8"))
        self.states = {state["id"]: state for state in self.manifest["states"]}
        self.reference = json.loads((work / "reference.json").read_text(encoding="utf-8"))
        self.idle = load_frame(work / "reference" / "idle.png")
        self.feet = self.reference["bottom"]
        self.center = self.reference["centerX"]
        self.height = self.reference["height"]
        path = work / "scale-overrides.json"
        self.overrides = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def load_frame(path: Path) -> Image.Image:
    with Image.open(path) as opened:
        return opened.convert("RGBA")


def bounds(frame: Image.Image):
    return frame.getchannel("A").point(lambda value: 255 if value > 30 else 0).getbbox()


def head_width(frame: Image.Image) -> int:
    left, top, right, bottom = bounds(frame)
    alpha = frame.getchannel("A").point(lambda value: 255 if value > 96 else 0)
    widths = []
    for y in range(top + round((bottom - top) * 0.12), top + round((bottom - top) * 0.29)):
        span = alpha.crop((left, y, right, y + 1)).getbbox()
        if span:
            widths.append(span[2] - span[0])
    return max(widths) if widths else right - left


def strip_key(source: Path) -> tuple[int, int, int]:
    """The flat background color, read from the four corners (they must agree)."""
    with Image.open(source) as opened:
        strip = opened.convert("RGB")
    corners = [strip.getpixel(p) for p in ((2, 2), (strip.width - 3, 2), (2, strip.height - 3), (strip.width - 3, strip.height - 3))]
    key = tuple(round(median(c[i] for c in corners)) for i in range(3))
    if max(max(abs(c[i] - key[i]) for i in range(3)) for c in corners) > 24:
        raise ValueError(f"{source.stem}: the background is not one flat color {corners}")
    return key


@contextmanager
def keep_source_resolution():
    # Keep the extractor's grouping and common viewport; place the row at its final scale in one resampling step.
    original = extractor.fit_viewport_to_cell
    extractor.fit_viewport_to_cell = lambda viewport: viewport
    try:
        yield
    finally:
        extractor.fit_viewport_to_cell = original


def source_frames(run: Run, state: dict, key) -> list[Image.Image]:
    name = state["id"]
    extractor.ROW_FRAME_COUNTS[name] = state["frames"]
    with keep_source_resolution():
        result = extractor.extract_state(run.work / "decoded" / f"{name}.png", name, run.work / "cut", key, 105, "stable-slots")
    frames = []
    for path in result["frames"]:
        frame = load_frame(Path(path))
        if bounds(frame) is None:
            raise ValueError(f"{name}: blank frame {path}")
        frames.append(frame.crop(frame.getchannel("A").getbbox()))
    return frames


def choose_scale(run: Run, name: str, frames: list[Image.Image]) -> float:
    if name in run.overrides:
        return float(run.overrides[name])
    if name in HEAD_SCALED:
        return head_width(run.idle) / median(head_width(frame) for frame in frames)
    return run.height / median(bounds(frame)[3] - bounds(frame)[1] for frame in frames)


def clear_key_dots(frame: Image.Image, key) -> Image.Image:
    pixels = list(frame.get_flattened_data() if hasattr(frame, "get_flattened_data") else frame.getdata())
    for index, (red, green, blue, alpha) in enumerate(pixels):
        if alpha and abs(red - key[0]) + abs(green - key[1]) + abs(blue - key[2]) < 90:
            pixels[index] = (0, 0, 0, 0)
    cleaned = Image.new("RGBA", frame.size)
    cleaned.putdata(pixels)
    return cleaned


def place(run: Run, frame: Image.Image, scale: float, key) -> Image.Image:
    sprite = frame.resize((max(1, round(frame.width * scale)), max(1, round(frame.height * scale))), Image.Resampling.LANCZOS)
    left, top, right, bottom = bounds(sprite)
    # the visible center goes to the idle cell's center x, the visible bottom to its feet line
    x = round((2 * run.center + 1 - left - right) / 2)
    y = run.feet - bottom
    if x < 0 or x + sprite.width > CELL[0] or y < 0 or y + sprite.height > CELL[1]:
        raise ValueError(f"the pose does not fit the cell at scale {scale:.4f} (bounds {(left, top, right, bottom)}); change the pose, do not shrink it")
    cell = Image.new("RGBA", CELL)
    cell.alpha_composite(sprite, (x, y))
    clean, _ = decontaminate_image(cell, chroma_key=key)
    return clear_key_dots(clean, key)


def check_cell(run: Run, frame: Image.Image, name: str):
    box = bounds(frame)
    if box is None:
        raise ValueError(f"{name}: empty cell")
    left, top, right, bottom = box
    if left < SAFE or right > CELL[0] - SAFE or top < SAFE or bottom != run.feet:
        raise ValueError(f"{name}: outside the safe area or off the feet line {box}")
    if abs((left + right - 1) / 2 - run.center) > 1:
        raise ValueError(f"{name}: off center {box}")
    mask = frame.getchannel("A").point([255] + [0] * 255)
    if any(ImageChops.multiply(mask, channel).getbbox() for channel in frame.split()[:3]):
        raise ValueError(f"{name}: color left under transparent pixels")
    return box


def preview(run: Run, frames: list[Image.Image], timing, name: str, with_idle: bool) -> None:
    durations = timing if isinstance(timing, list) else [timing] * len(frames)
    for background, color in (("dark", "#1e1e1e"), ("light", "#f0f0f0")):
        for height in (208, 140):
            sequence = ([run.idle] if with_idle else []) + frames + ([run.idle] if with_idle else [])
            shots = []
            for frame in sequence:
                if height != frame.height:
                    frame = frame.resize((round(frame.width * height / frame.height), height), Image.Resampling.LANCZOS)
                composed = Image.new("RGBA", frame.size, color)
                composed.alpha_composite(frame)
                shots.append(composed.convert("RGB"))
            times = ([700] + durations + [700]) if with_idle else durations
            save_preview(shots, times, run.work / "qa" / background / f"{name}{'-from-idle' if with_idle else ''}-{height}.gif")


def build_state(run: Run, name: str) -> None:
    state = run.states[name]
    key = strip_key(run.work / "decoded" / f"{name}.png")
    frames = source_frames(run, state, key)
    scale = choose_scale(run, name, frames)
    cells = [place(run, frame, scale, key) for frame in frames]
    boxes = [check_cell(run, cell, name) for cell in cells]
    folder = run.work / "frames" / name
    folder.mkdir(parents=True, exist_ok=True)
    for index, cell in enumerate(cells):
        cell.save(folder / f"{index:02d}.png")
    preview(run, cells, state["frameMs"], name, False)
    preview(run, cells, state["frameMs"], name, True)
    print(f"{name}: scale {scale:.4f}, top {[b[1] for b in boxes]}, head width {[head_width(c) for c in cells]}", flush=True)


def clean_matte(run: Run) -> None:
    for name, state in run.states.items():
        key = strip_key(run.work / "decoded" / f"{name}.png")
        for index in range(state["frames"]):
            path = run.work / "frames" / name / f"{index:02d}.png"
            frame = load_frame(path)
            cleaned = clear_key_dots(frame, key)
            if cleaned.tobytes() != frame.tobytes():
                cleaned.save(path)


def assemble(run: Run) -> Path:
    width, height = CELL[0] * 8, CELL[1] * len(run.states)
    atlas = Image.new("RGBA", (width, height))
    lines = [
        "# Extended motions: geometry",
        "",
        f"idle cell: top {run.reference['top']}, feet {run.feet}, height {run.height}, center x {run.center:g}, head width {run.reference['headWidth']}",
        "",
        "| row | motion | frames | top | feet | height | center x | head width |",
        "|---:|---|---:|---:|---:|---:|---:|---:|",
    ]

    def span(values):
        low, high = min(values), max(values)
        return f"{low:g}" if low == high else f"{low:g}-{high:g}"

    for row, (name, state) in enumerate(run.states.items()):
        cells = [load_frame(run.work / "frames" / name / f"{column:02d}.png") for column in range(state["frames"])]
        boxes = [check_cell(run, cell, name) for cell in cells]
        for column, cell in enumerate(cells):
            atlas.paste(cell, (column * CELL[0], row * CELL[1]))
        lines.append(
            f"| {row} | {name} | {len(cells)} | {span([b[1] for b in boxes])} | {span([b[3] for b in boxes])} | "
            f"{span([b[3] - b[1] for b in boxes])} | {span([(b[0] + b[2] - 1) / 2 for b in boxes])} | {span([head_width(c) for c in cells])} |"
        )
    out = run.work / "delivery"
    out.mkdir(exist_ok=True)
    path = out / "extra.png"
    atlas.save(path, compress_level=9)
    (out / "extra.json").write_text(json.dumps(run.manifest, indent=2) + "\n", encoding="utf-8")
    if path.stat().st_size >= MAX_BYTES:
        raise ValueError(f"extra.png is {path.stat().st_size:,} bytes; DisplayDeck reads up to 16 MB")
    with Image.open(path) as exported:
        if exported.size != (width, height) or exported.convert("RGBA").tobytes() != atlas.tobytes():
            raise ValueError("extra.png did not round-trip")
    for row, state in enumerate(run.states.values()):
        unused = atlas.crop((state["frames"] * CELL[0], row * CELL[1], width, (row + 1) * CELL[1]))
        if any(unused.tobytes()):
            raise ValueError(f"{state['id']}: the unused cells are not empty")
    (run.work / "qa" / "geometry.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(run.states)} motions, {sum(s['frames'] for s in run.states.values())} frames, {width}x{height}, {path.stat().st_size:,} bytes")
    return path


def install(run: Run) -> None:
    pet = Path(run.reference["pet"])
    for name in ("extra.png", "extra.json"):
        shutil.copyfile(run.work / "delivery" / name, pet / name)
    print(f"installed extra.png and extra.json into {pet} (pet.json and the spritesheet are unchanged)")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--work", required=True, type=Path)
    parser.add_argument("motions", nargs="*", help="motion ids to cut and align from decoded/<id>.png")
    parser.add_argument("--assemble", action="store_true", help="write delivery/extra.png and extra.json from frames/")
    parser.add_argument("--clean-matte", action="store_true", help="clear leftover key-colored pixels in frames/")
    parser.add_argument("--install", action="store_true", help="copy the delivery files into the pet folder")
    args = parser.parse_args()
    run = Run(args.work.resolve())
    preview(run, [load_frame(Path(run.reference["spritesheet"])).crop((c * CELL[0], 0, (c + 1) * CELL[0], CELL[1])) for c in range(6)],
            ROW_DURATIONS["idle"], "idle", False)
    for name in args.motions:
        if name not in run.states:
            sys.exit(f"{name} is not in manifest.json")
        build_state(run, name)
    if args.clean_matte:
        clean_matte(run)
    if args.assemble:
        assemble(run)
    if args.install:
        install(run)


if __name__ == "__main__":
    main()
