"""Assemble a DisplayDeck motion pack (pack.json and motions.png) from frame pictures.

The plan file (JSON) lists the pack and its motions:

{
  "id": "clap",                      pack id: lowercase letters, digits, _ and -, 1-32 characters
  "name": "Clapping", "author": "...", "license": "CC0-1.0", "url": "https://...",   all optional
  "motions": [
    {
      "id": "clap",                  motion id (same rule). One of the 26 built-in ids replaces that motion when chosen
      "name": "Clap",                optional display name
      "frameMs": 120,                one number or one per frame (40-5000)
      "loop": false,                 optional; leave it out to let DisplayDeck decide (your own motions play once)
      "source": "frames/clap/*.png"  a glob of frame files (sorted by name), a list of files,
                                     an animated GIF/WebP, or {"strip": "clap-strip.png", "frames": 6}
                                     (a horizontal strip split into equal parts)
      "key": "auto",                 optional: remove a flat background color ("auto" reads it from the corners,
                                     or "#RRGGBB"). Leave it out for pictures with a transparent background
      "scale": 0.42                  optional: fixed scale instead of matching the pet's idle height
    }
  ]
}

Every motion row is scaled by one factor (the tallest frame becomes the pet's idle height, or "scale"),
its feet are put on the pet's idle feet line and its center on the idle center, so the pet does not jump when
the motion starts. Frames that would leave the 192 x 208 cell stop the build: change the pose or give "scale".

Usage:
  python build_pack.py --pet <pet folder> --plan <plan.json> --out <pack folder>
Then check it with:  DisplayDeck.exe --ai motion-check <pack folder> --pet <pet id>
"""

import argparse
import glob
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageSequence

sys.dont_write_bytecode = True
CELL = (192, 208)
ID = re.compile(r"^[a-z0-9_-]{1,32}$")


def fail(message: str) -> None:
    sys.exit(message)


def idle_geometry(pet: Path) -> tuple[int, int, float]:
    """Height, feet (bottom edge) and center x of the pet's idle row (the union of its frames)."""
    info = json.loads((pet / "pet.json").read_text(encoding="utf-8-sig"))
    sheet_path = (pet / (info.get("spritesheetPath") or "spritesheet.png")).resolve()
    if sheet_path.parent != pet.resolve() or not sheet_path.is_file():
        fail("The spritesheet named in pet.json was not found in the pet folder.")
    with Image.open(sheet_path) as opened:
        sheet = opened.convert("RGBA")
    if sheet.width != CELL[0] * 8 or sheet.height % CELL[1]:
        fail(f"Unexpected spritesheet size {sheet.size}.")
    boxes = []
    for col in range(6):
        cell = sheet.crop((col * CELL[0], 0, (col + 1) * CELL[0], CELL[1]))
        box = cell.getchannel("A").getbbox()
        if box:
            boxes.append(box)
    if not boxes:
        fail("The pet's idle row is empty.")
    top = min(b[1] for b in boxes)
    bottom = max(b[3] for b in boxes)
    left = min(b[0] for b in boxes)
    right = max(b[2] for b in boxes)
    return bottom - top, bottom, (left + right) / 2


def remove_key(frame: Image.Image, key) -> Image.Image:
    if not key:
        return frame
    px = frame.load()
    w, h = frame.size
    if key == "auto":
        corners = [px[0, 0], px[w - 1, 0], px[0, h - 1], px[w - 1, h - 1]]
        rgb = max(set(c[:3] for c in corners), key=lambda c: sum(1 for k in corners if k[:3] == c))
    else:
        text = key.lstrip("#")
        rgb = tuple(int(text[i:i + 2], 16) for i in (0, 2, 4))
    # the key's strong channels (for example green in #00FF00): pull them back on the fringe (despill)
    strong = [i for i in range(3) if rgb[i] > 180 and all(rgb[j] < 100 for j in range(3) if j != i)]
    out = frame.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            d = abs(r - rgb[0]) + abs(g - rgb[1]) + abs(b - rgb[2])
            if d < 80:
                opx[x, y] = (0, 0, 0, 0)
                continue
            c = [r, g, b]
            for i in strong:
                c[i] = min(c[i], max(c[j] for j in range(3) if j != i))
            # soften the fringe next to the key color
            alpha = int(a * (d - 80) / 80) if d < 160 else a
            opx[x, y] = (c[0], c[1], c[2], alpha)
    return out


def load_frames(base: Path, source) -> list[Image.Image]:
    if isinstance(source, dict):
        with Image.open(base / source["strip"]) as opened:
            strip = opened.convert("RGBA")
        n = int(source["frames"])
        width = strip.width / n
        return [strip.crop((round(i * width), 0, round((i + 1) * width), strip.height)) for i in range(n)]
    files = source if isinstance(source, list) else None
    if files is None:
        path = base / source
        if path.suffix.lower() in (".gif", ".webp") and path.is_file():
            with Image.open(path) as opened:
                return [f.convert("RGBA") for f in ImageSequence.Iterator(opened)]
        files = sorted(glob.glob(str(path)))
    frames = []
    for f in files:
        with Image.open(base / f) as opened:
            frames.append(opened.convert("RGBA"))
    return frames


def build_row(frames: list[Image.Image], geometry, scale_override, name: str) -> list[Image.Image]:
    idle_h, feet, center = geometry
    crops = []
    for i, f in enumerate(frames):
        box = f.getchannel("A").getbbox()
        if not box:
            fail(f"{name}: frame {i + 1} is empty.")
        crops.append(f.crop(box))
    tallest = max(c.height for c in crops)
    scale = float(scale_override) if scale_override else idle_h / tallest
    cells = []
    for i, c in enumerate(crops):
        w, h = max(1, round(c.width * scale)), max(1, round(c.height * scale))
        c = c.resize((w, h), Image.LANCZOS)
        x, y = round(center - w / 2), feet - h
        if x < 0 or y < 0 or x + w > CELL[0] or feet > CELL[1]:
            fail(f"{name}: frame {i + 1} leaves the 192 x 208 cell at scale {scale:.3f}. Change the pose or give a smaller \"scale\".")
        cell = Image.new("RGBA", CELL, (0, 0, 0, 0))
        cell.alpha_composite(c, (x, y))
        cells.append(cell)
    print(f"{name}: {len(cells)} frames, scale {scale:.3f}")
    return cells


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pet", required=True, type=Path, help="the pet folder (pet.json and its spritesheet)")
    parser.add_argument("--plan", required=True, type=Path, help="the plan file (JSON)")
    parser.add_argument("--out", required=True, type=Path, help="the pack folder to write (pack.json and motions.png)")
    args = parser.parse_args()
    plan = json.loads(args.plan.read_text(encoding="utf-8-sig"))
    if not ID.match(plan.get("id", "")):
        fail("The pack id must be 1-32 lowercase letters, digits, _ or -.")
    motions = plan.get("motions") or []
    if not 1 <= len(motions) <= 64:
        fail("A pack has 1-64 motions.")
    geometry = idle_geometry(args.pet)
    base = args.plan.parent
    sheet = Image.new("RGBA", (CELL[0] * 8, CELL[1] * len(motions)), (0, 0, 0, 0))
    states = []
    for row, m in enumerate(motions):
        mid = m.get("id", "")
        if not ID.match(mid):
            fail(f"Motion id {mid!r} must be 1-32 lowercase letters, digits, _ or -.")
        frames = [remove_key(f, m.get("key")) for f in load_frames(base, m["source"])]
        if not 1 <= len(frames) <= 8:
            fail(f"{mid}: a motion has 1-8 frames (found {len(frames)}).")
        for col, cell in enumerate(build_row(frames, geometry, m.get("scale"), mid)):
            sheet.alpha_composite(cell, (col * CELL[0], row * CELL[1]))
        state = {"id": mid, "frames": len(frames), "frameMs": m.get("frameMs", 150)}
        if "loop" in m:
            state["loop"] = bool(m["loop"])
        if m.get("name"):
            state["name"] = m["name"]
        states.append(state)
    args.out.mkdir(parents=True, exist_ok=True)
    sheet.save(args.out / "motions.png", optimize=True)
    pack = {"version": 1, "id": plan["id"]}
    for k in ("name", "author", "license", "url"):
        if plan.get(k):
            pack[k] = plan[k]
    pack["spritesheetPath"] = "motions.png"
    pack["states"] = states
    (args.out / "pack.json").write_text(json.dumps(pack, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {args.out / 'pack.json'} and motions.png ({sheet.width} x {sheet.height}).")


if __name__ == "__main__":
    main()
