---
name: displaydeck-pet-motion
description: Make new motions for a DisplayDeck pet as a motion pack (pack.json and one picture) - for example "add a clapping motion to my DisplayDeck pet", "make my pet's umbrella motion a different picture", "turn these frames into a DisplayDeck motion". Draws the frames with Codex image generation (or arranges frames the user brings), matches them to the pet's size and feet, checks them with DisplayDeck, looks at the contact sheet, and sends the pack to DisplayDeck, where the user tries it on next to the current motion and installs it. Use when the user asks for new or different DisplayDeck pet motions, gestures or animations.
---

# DisplayDeck pet motions

DisplayDeck (Windows, 2.2 or later) shows a pet on a touch monitor. Its pictures are 192 x 208 cells, 8 per row,
the same as Codex pets. A **motion pack** adds motions to a pet without touching the pet's own files:

```text
<pack folder>/
  pack.json      the pack and its motions, one row per motion
  motions.png    1536 wide, (motions x 208) tall, transparent (PNG or WebP, under 16 MB)
```

DisplayDeck itself has no AI. You make the pack in a work folder, `--ai motion-check` checks it and writes a contact
sheet you look at, and `--ai motion-install` shows a **try-on card** on the touch screen: the current motion and your
candidate play side by side at the same size. Nothing is installed until the user presses **入れて使う / Install and
use** there. Only pack.json and the picture are installed - no programs.

## Who draws the pictures

- **Codex with `$imagegen`:** draw the frames (below), then assemble them with `scripts/build_pack.py`.
- **Agents that cannot make pictures (Claude Code and others):** do not draw. Ask the user for the frames (separate
  PNGs, one strip, or an animated GIF/WebP; transparent, or on one flat background color), assemble them with
  `scripts/build_pack.py` (it lines them up and scales them), then check and install. Say so plainly if the user expects
  you to draw.

## Find DisplayDeck

```powershell
(Get-Process DisplayDeck -ErrorAction SilentlyContinue | Select-Object -First 1).Path
```

Run the commands from PowerShell and wait for them (`Start-Process -Wait -RedirectStandardOutput <file>`;
DisplayDeck.exe is a window app). They print JSON in UTF-8.

| Command | What it does |
|---|---|
| `DisplayDeck.exe --ai info` | (While DisplayDeck runs.) `petMotions` lists the combined motion IDs of all visible pets. The list is empty while a confirmation card is open |
| `DisplayDeck.exe --ai motion-check <folder> [--pet <pet id>]` | Check pack.json, the ids, frame counts, the picture file and size; compare the frames with the pet's idle pose; write `contactSheet` (a PNG). Needs no running DisplayDeck |
| `DisplayDeck.exe --ai motion-install <folder> [--pet <pet id>]` | Show the try-on card on the touch screen and wait (up to 15 minutes) until the user presses **入れて使う / Install and use**, **入れて、今の動きと差し替える / Install and replace the current motions** or **やめる / Cancel**. Prints `"state": "installed"`, `"cancelled"`, `"timeout"` or `"rejected"` |

`--pet` is the pet's id (`lumina` for the bundled Lumina; a user's pet uses the id in its pet.json). Without it,
DisplayDeck uses the first pet in its settings. Use the same `--pet` for both commands.

**Sandbox:** `motion-install` talks to the DisplayDeck window on the user's desktop. A sandbox (for example Codex's)
cannot reach it (exit code 5): run it outside the sandbox - request escalated permission so the user can approve it.

## Steps

1. Ask which pet, which motion and what it should look like ("clap twice", "a red umbrella"), and whether it is a new
   motion or a new picture for an existing one. With DisplayDeck running, use `--ai info` to see IDs across all visible pets. Check the chosen pet’s motions in settings if you need to know which IDs it has.
2. Choose ids (lowercase letters, digits, `_`, `-`; 1-32 characters):
   - the **pack id** (`"id"` in pack.json; it becomes the folder name inside DisplayDeck). Installing a pack with the
     same id replaces that pack;
   - a **motion id** per row. A new name (`clap`, `bow-deep`) adds a motion. One of the 26 built-in ids replaces that
     motion's picture once the user chooses this pack (the card's "replace" button does it): `sleep, sleepy, greet,
     petted, praise, cheer, comfort, stretch, talk, hush, drag, look, listen, medicine, dance, umbrella, snow, onair,
     ring, alarm, worried, think, read, write, search, command`.
3. Make a work folder **in the current working folder**, for example `.\displaydeck-motions\<pack id>\`. Do not write
   into DisplayDeck's folders or `%APPDATA%` (DisplayDeck copies the pack itself when the user installs it).
4. Get the frames (Codex: draw them; otherwise: the user's pictures) and write a plan file, then assemble:
   `python <skill>/scripts/build_pack.py --pet <pet folder> --plan <plan.json> --out <pack folder>`
   The pet folder is where its pet.json is: `<DisplayDeck folder>\assets\pets\<id>` for bundled pets, the user's
   `pets\<id>` for others (DisplayDeck's settings window, Pet tab, shows it). The script needs Python 3 with Pillow.
5. Run `--ai motion-check <pack folder> --pet <pet id>`. Fix every `errors` entry. Read the `warnings` (empty frames,
   background not transparent, pixels in unused cells, frames touching the edge, feet or height far from the idle pose).
6. **Open `contactSheet` and look at every frame yourself.** The first row is the pet's idle pose for reference; the red
   line is its feet. Check: it still looks like the same pet, the feet sit on the line, nothing is cut off, no text or
   floating marks, the motion reads in order. Fix and check again until it looks right.
7. Tell the user what the pack contains, then run `--ai motion-install <pack folder> --pet <pet id>`. Tell them to look
   at the try-on card on the touch screen (Previous / Next motion switches between motions) and press **入れて使う /
   Install and use**, or **入れて、今の動きと差し替える / Install and replace the current motions** for built-in ids,
   or **やめる / Cancel**.
8. After `installed`, offer a button for it with the displaydeck-layout skill: a tile with `"PetReaction": "motion:<id>"`,
   or a gesture-only button whose command is `pet:motion:<id>`. Gesture rules in DisplayDeck's settings can use it too.

To change an installed pack, edit your copy, check it and install it again (same pack id = replace).

## The plan file (scripts/build_pack.py)

```json
{
  "id": "clap",
  "name": "Clapping",
  "author": "made with Codex for <user>",
  "license": "CC0-1.0",
  "motions": [
    { "id": "clap", "name": "Clap", "frameMs": [120, 120, 120, 120, 120, 260], "source": "frames/clap/*.png" },
    { "id": "umbrella", "frameMs": 200, "loop": true, "source": { "strip": "umbrella-strip.png", "frames": 6 }, "key": "auto" }
  ]
}
```

- `source`: a glob of frame files (sorted by name), a list of files, an animated GIF/WebP, or a horizontal strip split
  into `frames` equal parts. 1-8 frames per motion.
- `key`: `"auto"` (or `"#RRGGBB"`) removes a flat background color; leave it out for transparent pictures.
- Each row is scaled by one factor so its tallest frame is the pet's idle height, its feet go on the idle feet line and
  its center on the idle center. For poses that are not standing tall (sitting, a big umbrella above the head), give
  `"scale"` (look at the printed scale of a standing row). The script stops when a frame would leave the cell: change
  the pose rather than shrinking it.
- `loop`: leave it out unless it matters. Your own motions play once by default; built-in ids keep DisplayDeck's choice.

## Drawing with Codex `$imagegen`

- Use one `$imagegen` call per motion: one horizontal strip with exactly the frame count, poses evenly spaced left to
  right, on one flat chroma-key color the pet does not use (for example pure green `#00FF00` or magenta). Then
  `"source": {"strip": ..., "frames": N}, "key": "auto"`.
- Attach the pet's idle cell (crop the first 192 x 208 cell of its spritesheet, scaled up 4x) every time as the
  identity reference, and the current motion's frames when replacing a built-in motion.
- If the displaydeck-pet-extra or hatch-pet skills are installed, you may use their guides and strip tools; the rules
  are the same.
- Rules for every strip: keep the pet's identity exactly (face, hair, eye color, outfit, shoes, signature props,
  palette, line weight, shading). Full body in every frame, nothing cropped, the same scale as the idle pose. No
  background, floor, shadow, frame, numbers, letters, speech bubbles or symbols (Z, notes, !, hearts, rain, snow) - the
  app draws those. Props are held or worn, never floating, and readable when the pet is 140 px tall. Outlines visible on
  dark and light backgrounds. Keep motions small and calm; nothing above the head that would leave the cell.
- A looping motion's last frame flows into its first; a one-shot motion ends close to the idle pose.

## Format reference (pack.json)

```json
{
  "version": 1,
  "id": "clap",
  "name": "Clapping",
  "author": "...",
  "license": "CC0-1.0",
  "url": "https://...",
  "spritesheetPath": "motions.png",
  "states": [
    { "id": "clap", "frames": 6, "frameMs": [120, 120, 120, 120, 120, 260], "name": "Clap" }
  ]
}
```

- `states` are the rows of the picture from the top (1-64). `frames` is 1-8 (from the left); unused cells stay fully
  transparent. `frameMs` is one number or one per frame (40-5000; default 150). `loop` and `name` are optional.
- `name`, `author`, `license`, `url`: optional text, up to 200 characters. The try-on card shows `name`, `author` and `license`. View `url` under **Motion packs** in settings.
- `spritesheetPath`: a PNG or WebP in the same folder. The picture is 1536 x (rows x 208), under 16 MB; no links.
- Other files in the folder are not installed.

## Do not

- Change the pet's pet.json, spritesheet or extra files.
- Write into DisplayDeck's folders yourself, or install without the user's press on the touch screen.
- Draw text, symbols or effects into the frames.
