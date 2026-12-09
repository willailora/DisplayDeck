---
name: displaydeck-pet-extra
description: Create DisplayDeck "extended motions" (extra.png and extra.json) for an existing Codex-style pet - up to 25 extra animation rows such as sleep, talk, petted, cheer, umbrella, think, read, write, search and command - matched in size, feet and center to the pet's current spritesheet. Use when the user wants more motions for a DisplayDeck pet, a pet made with hatch-pet, or a Codex pet folder (pet.json plus spritesheet).
---

# DisplayDeck pet extended motions

DisplayDeck (a touch-monitor panel for Windows, 2.0.1 or later) shows a pet that reacts to notices, AI agents, music,
weather and touch. A pet folder holds `pet.json` and an 8 x 9 (or v2 8 x 11) spritesheet of 192 x 208 cells, the same
format as Codex pets. This skill adds two files to that folder:

```text
<pet folder>/
  pet.json           unchanged
  spritesheet.png    unchanged
  extra.json         new: the list of extended motions, in row order
  extra.png          new: one row of up to 8 cells (192 x 208) per motion, 1536 wide, transparent
```

Apps that do not know `extra.json` keep working as before. DisplayDeck skips unknown ids and any motion that is missing,
so a pet may have only some of the motions.

## Requirements

- Codex with `$imagegen` (image generation) and the `hatch-pet` skill installed. This skill reuses hatch-pet's prompt
  craft and its scripts (layout guides, strip extraction, chroma clean-up, previews). Do not modify hatch-pet's files.
- Python 3 with Pillow (the same as hatch-pet).
- The pet folder. Never change its `pet.json` or spritesheet.

## The motions

`motions.json` in this skill is the table: id, frames, frameMs, the pose prompt core, and whether the motion loops.
Rows are written in this order unless the user picks a subset. `loop` guides the drawing only - do not write it into
extra.json (each app decides): a looping motion's last frame flows back into the first; a one-shot motion ends close
to the idle pose.

| group | ids |
|---|---|
| life | sleep, sleepy, greet, petted, praise, cheer, comfort, stretch, talk, hush, drag, look, listen |
| around | dance, umbrella, snow, onair |
| notices | ring, alarm, worried |
| AI work | think, read, write, search, command |

## Workflow

1. **Prepare.** Pick a work folder outside the pet folder, then run:
   `python <skill>/scripts/prepare_extra.py --pet <pet folder> --work <work folder> [--motions sleep,talk,...]`
   It measures the first idle cell (top, feet, height, center), saves `reference/idle.png`, `reference/idle-strip.png`
   and `reference/canonical-base.png`, writes one layout guide per motion in `guides/`, and writes `manifest.json`
   (the extra.json to deliver) and `poses.json`. If the pet was made with hatch-pet and its run folder still exists,
   prefer that run's `references/canonical-base.png` as the identity reference.
2. **Pilot three rows** (sleep, talk, petted) through steps 3-5 first and settle the prompt wording, the extraction and
   the alignment before generating the rest. Show the user the pilot previews if they want to see them.
3. **Generate one row per `$imagegen` call** (one worker per row, at most three at a time). Attach every time: the
   canonical base, the idle strip and that row's guide. Ask for one horizontal strip with exactly `frames` poses, evenly
   spaced left to right, on one flat chroma-key color the pet does not use (as hatch-pet does). Build each prompt from
   the row's pose core plus the rules below. Save the accepted strip as `decoded/<id>.png`.
4. **Cut and align:** `python <skill>/scripts/build_extra.py --work <work folder> <id> [<id> ...]`
   It extracts the frames with hatch-pet's `stable-slots` method, scales the whole row by one factor (the idle height,
   or the head width for poses that are not standing: sleep, petted, drag, umbrella), puts the feet on the idle feet
   line and the center on the idle center, cleans the key color, checks every cell, and writes previews to `qa/`.
   If a row's size cannot be measured (for example an umbrella hides the head), put a scale in
   `scale-overrides.json` (`{"umbrella": 0.366}`) after looking at the previews.
5. **Review** each row (below). Regenerate only the rows that fail; keep the others.
6. **Assemble:** `python <skill>/scripts/build_extra.py --work <work folder> --assemble` writes `delivery/extra.png`,
   `delivery/extra.json` and `qa/geometry.md`. Add `--clean-matte` if key-colored dots remain.
7. **Install** with `--install` (copies the two delivery files into the pet folder), or give the files to the user.
   In DisplayDeck the pet folder lives in `pets\` next to `config\`; the settings window (Pet tab) can also import
   extended motions and shows which motions a pet has.
8. **Report** the rows made, the rows regenerated and how often, the geometry summary, anything still doubtful,
   and the work folder.

## Rules for every row

- Keep the pet's identity exactly: face, hair, eye color, outfit, shoes, signature props, palette, line weight and
  shading, as in the canonical base and the current spritesheet. A prop the pet always carries stays in the same hand,
  or is tucked on the belt or arm for two-handed poses - consistently within a row.
- Full body in every frame; never crop feet, hands or props. The same scale as the idle frames: a standing pose is the
  idle height. Sitting, crouching or lifted poses keep that scale and are simply shorter.
- If arms, an umbrella or a prop would leave the cell, change the pose (lower the arms, hold the umbrella low).
  Never shrink a row to make it fit - `build_extra.py` stops when a pose does not fit.
- No background, floor, shadow, frame, numbers, letters, speech bubbles or symbols (Z, notes, !, hearts, rain, snow):
  the app draws those.
- Props (umbrella, scarf, glass, headset, clock, book, notepad, pen, magnifier, handheld device) are held or worn,
  never floating, and still recognizable when the pet is drawn 140 px tall.
- Outlines stay visible on both dark and light backgrounds.
- Keep motions small and calm: the pet sits near the user's work. Even dance, cheer and ring do not jump high.

## Review checklist

- `qa/geometry.md`: standing rows match the idle top, feet and center (within about 3 px); no row is a different scale.
- `qa/dark/*.gif` and `qa/light/*.gif`: the `-from-idle` previews show no jump in size or position when the row starts
  and ends; looping rows loop smoothly; the 140 px previews are still readable.
- The pet still looks like itself; no text, symbols or floating objects; props are attached; no key-colored fringe.
- If the same failure happens twice, simplify the pose rather than rewording the prompt again.

## Do not

- Change `pet.json`, the spritesheet, or hatch-pet's files.
- Ask `$imagegen` for the whole 8 x N sheet, or for several rows in one image.
- Put generated drafts or scripts anywhere but the work folder.
- Write `loop` into extra.json.

## Format reference (extra.json)

```json
{
  "version": 1,
  "spritesheetPath": "extra.png",
  "states": [
    { "id": "sleep", "frames": 6, "frameMs": [400, 400, 400, 400, 400, 600] },
    { "id": "talk", "frames": 6, "frameMs": 150 }
  ]
}
```

- `states` are the rows of extra.png from the top. `frames` is 1-8 (from the left). `frameMs` is one number or one
  per frame, 40-5000. Unused cells must be fully transparent. `spritesheetPath` names a PNG or WebP in the same folder.
- extra.png: 1536 wide, `states` x 208 tall, transparent, under 16 MB.
