"""Prepare a DisplayDeck extended-motion run for one pet.

Writes into the work folder:
  reference/idle.png           the first idle cell of the pet (the size, feet and center every motion must match)
  reference/idle-strip.png     the idle row (6 frames), a reference image for every generation
  reference/canonical-base.png the first idle cell scaled up 4x, the identity reference for every generation
  reference.json               the measured geometry of the idle cell
  guides/<id>.png              one layout guide per motion (hatch-pet's create_layout_guide)
  manifest.json                the extra.json to deliver (states in row order, no "loop")
  poses.json                   the pose prompt core of each motion

Usage:
  python prepare_extra.py --pet <pet folder> --work <work folder> [--motions sleep,talk,...]
"""

import argparse
import json
import os
import sys
from pathlib import Path

from PIL import Image

sys.dont_write_bytecode = True
SKILL = Path(__file__).resolve().parents[1]
CELL = (192, 208)


def hatch_pet_scripts() -> Path:
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    scripts = home / "skills" / "hatch-pet" / "scripts"
    if not (scripts / "prepare_pet_run.py").is_file():
        sys.exit(f"The hatch-pet skill was not found at {scripts}. Install hatch-pet in Codex first.")
    return scripts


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


def load_sheet(pet: Path) -> tuple[Image.Image, Path]:
    info = json.loads((pet / "pet.json").read_text(encoding="utf-8-sig"))
    name = info.get("spritesheetPath") or "spritesheet.png"
    sheet_path = (pet / name).resolve()
    if sheet_path.parent != pet.resolve() or not sheet_path.is_file():
        sys.exit(f"The spritesheet named in pet.json was not found in the pet folder: {name}")
    with Image.open(sheet_path) as opened:
        sheet = opened.convert("RGBA")
    if sheet.width != CELL[0] * 8 or sheet.height % CELL[1] or sheet.height // CELL[1] < 9:
        sys.exit(f"Unexpected spritesheet size {sheet.size}; expected 1536 wide and 9 or 11 rows of 208.")
    return sheet, sheet_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--pet", required=True, type=Path, help="the pet folder (pet.json and its spritesheet)")
    parser.add_argument("--work", required=True, type=Path, help="the work folder for this run")
    parser.add_argument("--motions", default="", help="comma-separated motion ids (default: all, in the table order)")
    args = parser.parse_args()

    sys.path.insert(0, str(hatch_pet_scripts()))
    from prepare_pet_run import create_layout_guide

    pet = args.pet.resolve()
    work = args.work.resolve()
    if work == pet or pet in work.parents:
        sys.exit("Use a work folder outside the pet folder.")
    table = json.loads((SKILL / "motions.json").read_text(encoding="utf-8"))["motions"]
    wanted = [m.strip() for m in args.motions.split(",") if m.strip()]
    unknown = [m for m in wanted if m not in {row["id"] for row in table}]
    if unknown:
        sys.exit(f"Unknown motion ids: {', '.join(unknown)}")
    rows = [row for row in table if not wanted or row["id"] in wanted]

    sheet, sheet_path = load_sheet(pet)
    idle = sheet.crop((0, 0, *CELL))
    box = bounds(idle)
    if box is None:
        sys.exit("The first idle cell is empty.")
    for folder in ("reference", "guides", "decoded", "frames", "qa", "delivery"):
        (work / folder).mkdir(parents=True, exist_ok=True)
    idle.save(work / "reference" / "idle.png")
    sheet.crop((0, 0, CELL[0] * 6, CELL[1])).save(work / "reference" / "idle-strip.png")
    idle.crop(box).resize(((box[2] - box[0]) * 4, (box[3] - box[1]) * 4), Image.Resampling.LANCZOS).save(
        work / "reference" / "canonical-base.png"
    )
    left, top, right, bottom = box
    reference = {
        "pet": str(pet),
        "spritesheet": str(sheet_path),
        "top": top,
        "bottom": bottom,
        "height": bottom - top,
        "centerX": (left + right - 1) / 2,
        "headWidth": head_width(idle),
    }
    (work / "reference.json").write_text(json.dumps(reference, indent=2) + "\n", encoding="utf-8")

    states, poses = [], {}
    for row in rows:
        create_layout_guide(work / "guides" / f"{row['id']}.png", row["id"], row["frames"])
        states.append({"id": row["id"], "frames": row["frames"], "frameMs": row["frameMs"]})
        poses[row["id"]] = {"pose": row["pose"], "loop": row["loop"]}
    manifest = {"version": 1, "spritesheetPath": "extra.png", "states": states}
    (work / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (work / "poses.json").write_text(json.dumps(poses, indent=2) + "\n", encoding="utf-8")
    print(f"{len(states)} motions prepared in {work}")
    print(f"idle cell: top {top}, feet {bottom}, height {bottom - top}, center x {reference['centerX']:g}")


if __name__ == "__main__":
    main()
