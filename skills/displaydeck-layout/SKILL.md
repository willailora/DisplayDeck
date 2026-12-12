---
name: displaydeck-layout
description: Design and reorganize DisplayDeck button sets for the apps the user uses (for example "make a DisplayDeck set for Blender", "I mostly use Figma, Slack and VS Code - make sets for them", "tidy up my DisplayDeck Excel set" or "make my DisplayDeck darker and bigger"). Reads the current DisplayDeck layout, writes new sets or edits existing ones, the look, the parts and the grid, checks the proposal, renders preview images, and sends it to the DisplayDeck touch screen, where the user approves it. Use when the user asks for DisplayDeck buttons, sets, pages, shortcuts, layout or look.
---

# DisplayDeck layout

DisplayDeck (Windows) turns a touch monitor into a panel of buttons and PC information. A **button set** is a group of
pages of buttons (tiles), usually for one app; DisplayDeck can switch to a set automatically when that app is in front.
**Parts** (clock, PC meters, volume, music, dial...) sit in the same grid on every page; tiles fill the other cells.
This skill designs new sets and reorganizes existing sets, the look, the parts and the grid with the user.
DisplayDeck itself has no AI: you design, and DisplayDeck checks, draws and applies your proposal through its `--ai`
commands. The user approves every proposal on the DisplayDeck touch screen.

## Find DisplayDeck

```powershell
(Get-Process DisplayDeck -ErrorAction SilentlyContinue | Select-Object -First 1).Path
```

Use that `DisplayDeck.exe` for every command below. DisplayDeck must be running (if not, ask the user to start it).
The commands do not touch any file of DisplayDeck: they ask the running DisplayDeck and print JSON. If
`DisplayDeck.exe --ai info` prints nothing useful or says the command is unknown, the user's DisplayDeck is too old.

Run them from PowerShell and wait for them to finish (DisplayDeck.exe is a window app; with `Start-Process -Wait
-RedirectStandardOutput <file>` you can read the output reliably).

**Sandbox:** the commands talk to the DisplayDeck window on the user's desktop. A sandbox (for example Codex's) cannot
reach it: the command then answers "running, but its window cannot be reached" (exit code 5). Run the DisplayDeck
commands outside the sandbox - request escalated permission so the user can approve them. Writing the proposal files
in the working folder needs no escalation.

| Command | What it does |
|---|---|
| `DisplayDeck.exe --ai info` | Grid, parts, look, existing sets and pages, available Presets, step types, key names, look values, bundled backgrounds, rules, limits |
| `DisplayDeck.exe --ai icons <word>` | Search Material Design icon names, for example `--ai icons camera` |
| `DisplayDeck.exe --ai export <file.json> [set name...]` | Write the current sets (all, or the named ones), look, parts and grid to a file you can edit and send back |
| `DisplayDeck.exe --ai check <proposal.json>` | Check a proposal. Exit code 0 and `"ok": true` when it can be applied. Also lists what changes |
| `DisplayDeck.exe --ai preview <proposal.json> <folder>` | Draw the pages of the proposal as PNG files in the folder (as they will look on the user's screen) |
| `DisplayDeck.exe --ai apply <proposal.json>` | Show the proposal on the touch screen and wait (up to 15 minutes) until the user presses Add or Cancel |
| `DisplayDeck.exe --ai status <id>` | Look up an earlier result using the `requestId` printed by `--ai apply` |
| `DisplayDeck.exe --ai undo` | Undo the last applied proposal (only if the user has not changed those sets, the look, the parts or the grid since) |

## Steps

1. Ask what the user wants: new sets for apps they use, a tidier existing set, or a different look or grid. For new
   sets, ask which apps they use most and what they do in each; if they only name apps, propose the common tasks and
   ask what to add or drop. Ask which language the labels should use if it is not clear (`language` in `--ai info`).
2. Run `--ai info`. If a set for the app already exists, say so and ask whether to tidy it up or make another one.
3. Write the proposal file in the current working folder (UTF-8 JSON):
   - New sets: write them from scratch (format below).
   - Changes to existing sets, the look, the parts or the grid: run `--ai export <file> "<set name>"` (only the sets
     you need; a full export can be large), edit the file and keep only what you change (see "Changing what exists").
4. Run `--ai check`. Fix every `error` and read every `warning` until `"ok": true`. Read `replaced`, `look`, `grid`,
   `parts` and `other_pages`: they say what will change, including tiles on other pages that move or would no longer
   be shown.
5. Run `--ai preview` and look at the images. Fix labels that are cut off, crowded pages and unclear icons.
6. Show the user the preview images and what changes: removed buttons, `contents` (what the buttons run: apps, URLs,
   commands, keys) and pages of other sets that change.
7. Run `--ai apply`. DisplayDeck shows the proposal full screen on the touch monitor. Tell the user to press
   **入れる / Add** there to apply it, or **やめる / Cancel**. The reply from DisplayDeck includes `requestId` and a `state` of
   `applied`, `cancelled`, `rejected` (with the issues) or `conflict`. While waiting for an answer on the touch
   screen, `apply` also prints the request ID to standard error.
8. If the state is `conflict`, another settings save overlapped this one and only part of the proposal remains.
   Run `--ai export` again to see what is in the layout now. Use that export for any follow-up proposal. Do not run
   `--ai undo` after a conflict, since it could undo an earlier proposal. After `applied`, use `--ai undo` if the user
   wants to revert it and the settings just applied are unchanged.

## Good sets

- Keyboard shortcuts come from your knowledge and can be wrong. Check them against the app's official shortcut list
  (the vendor's documentation) when you are not sure, and prefer Presets for common actions (save, undo, copy...).
- 12 to 24 buttons per page. The most used at the top left. One page per task ("Edit", "View", "Render").
- Short labels (about 12 characters, 6 for Japanese) in the user's language.
- Put the app's process name in `Apps` so DisplayDeck switches to the set when the app is in front. Find it while the
  app is running: `Get-Process | Where-Object MainWindowTitle | Select-Object ProcessName, MainWindowTitle`.
- Write in `Note` that the set was made with AI and for which app version, so the user knows where it came from.
- When tidying up: keep the user's buttons unless they agree to remove them, and keep their labels and icons unless
  asked. `Presses` (only when the user turned on counting in DisplayDeck: Other → Ask an AI) shows how often each tile
  was pressed: put often used tiles at the top left, and only suggest removing tiles that are never pressed.

## Proposal format (new sets)

One set:

```json
{
  "Name": "Blender",
  "Note": "Made with AI for Blender 4.x: modeling in the 3D viewport.",
  "Pages": [
    {
      "Name": "Modeling",
      "Apps": [{ "App": "blender" }],
      "Tiles": [
        { "Label": "Save", "Preset": "edit/save" },
        { "Label": "Undo", "Preset": "edit/undo" },
        { "Label": "Edit mode", "Icon": "mdi:vector-square-edit", "Steps": [{ "Type": "key", "Value": "Tab" }] },
        { "Label": "Duplicate", "Icon": "mdi:content-duplicate", "Steps": [{ "Type": "hotkey", "Value": "Shift+D" }] },
        { "Label": "Render", "Icon": "mdi:camera", "Steps": [{ "Type": "key", "Value": "F12" }],
          "Hold": { "Label": "Render animation", "Steps": [{ "Type": "hotkey", "Value": "Ctrl+F12" }] } }
      ]
    }
  ]
}
```

Several sets: `{"Format": 2, "Sets": [ {set}, {set} ]}`.

### Set and page
- `Name` (required), `Note` (optional), `Pages` (1 to 50).
- Page: `Name`, `Tiles`, `Apps` (optional): `[{"App": "<process name without .exe>", "Title": "<part of the window title, optional>"}]`.

### Tile
A tile does one thing when tapped. Use one of:
- `Preset`: an id from `presets` in `--ai info` (it brings its own image; leave `Icon` out).
- `Steps`: a list of `{"Type": ..., "Value": ...}` run in order. A macro can contain up to 100 ordinary actions and up to 1,000 steps in total, including recorded key transitions. Recorded transitions have their own limit of 500, plus up to 256 synthesized key releases at the end. Delays across the sequence can total up to 60 seconds. Common types:
  - `hotkey`: modifiers `Ctrl`, `Shift`, `Alt`, `Win` plus one key, joined with `+` (`"Ctrl+Shift+P"`).
  - `key`: one key without modifiers (`"F5"`, `"Enter"`, `"G"`).
  - `text`: text to type (1 to 1024 characters).
  - `media`: `previous`, `next`, `playpause`, `stop`. `volume`: `up`, `down`, `mute`. `scroll`: `up`, `down`, `left`, `right`.
  - `delay`: `{"Type": "delay", "DelayMs": 300}` with no `Value` - the only step that may have `DelayMs`.
  - `launch`: full path of a local `.exe`.
  - Key names: `A`-`Z`, `0`-`9`, `F1`-`F24` and `keyNames` in `--ai info` (`Enter`, `Tab`, `Space`, `Esc`, `Delete`,
    `Home`, `End`, `PageUp`, `PageDown`, `Up`, `Down`, `Left`, `Right`, `Minus`, `Equals`, `Comma`, `Period`,
    `Slash`, `Backslash`, `Semicolon`, `Quote`, `LeftBracket`, `RightBracket`, `Grave`...).
- `App` (+ `Args`): open an app, file, folder or URL.
- `Folder`: `{"Name": ..., "Tiles": [...]}` - a page of tiles that opens in place.
- `Command`: `page:next`, `page:prev`, `page:<number>`, `set:<name>`, `set:pick`, `settings`.

Optional on every tile:
- `Label`, `Icon` (`"mdi:<name>"` from `--ai icons`, or leave it out).
- `Hold`: another tile run by a long press. `Flick`: `{"Up": tile, "Down": tile, "Left": tile, "Right": tile}`.
- `Width`, `Height` (cells, default 1). `Col`, `Row` (0-based). Leave positions out to fill free cells in reading
  order; `--ai check` reports tiles that do not fit.

Only these keys are allowed: a misspelled key (for example `Lable`) is an error, not ignored.

## Changing what exists

Start from `--ai export`. The file has `Help`, `LayoutBase`, `Look`, `Grid`, `Parts` and `Sets`. Send back only what
you change: delete `Look`, `Grid`, `Parts` or whole sets you leave as they are (sending them unchanged is harmless).

- **Sets**: keep `Replace` and `Base` as exported. `Replace` names the set to replace; change `Name` to rename it.
  The pages you send replace the set's pages.
  - Keep `Ref` on every tile you keep. A tile with `Ref` starts from the user's tile: the keys you send replace those
    keys, keys you leave out stay, and `null` clears a key. Objects (`Http`, `Live`, `Hold`, `Flick`, `Mod`...) are
    merged one level the same way. So `{"Ref": "t7", "Col": 0, "Row": 2}` just moves tile t7.
    A tile without `Ref` is new. A tile you leave out is removed. Each `Ref` once. A folder tile sent without `Folder`
    keeps its folder with the tiles in it (do not use their `Ref` elsewhere).
  - `Col` and `Row` set to `-1` place the tile in the next free cell.
  - `"<hidden N>"` are values the user chose not to share (text to type, URLs, arguments, MOD settings). Keep them as
    they are; they may move with their tile. DisplayDeck puts the real values back. `--ai check` then shows such URLs
    and commands as `<hidden>` too. Checklist items and cue lines of parts, and the window title text of auto page
    rules (`Apps[].Title`), can be hidden the same way; keep a part's hidden values in that part and field.
  - A long press or a flick cannot get a new folder. A proposal can touch at most 40 pages (the confirmation screen
    shows up to 40); split bigger changes. `--ai preview` reports pages it left out as `omittedPages`.
  - Changing the order of pages changes where `page:<number>` buttons and time switches go; `--ai check` warns.
  - `Presses` is read only (how often the tile was pressed).
- **Look**: only the keys in `lookValues` of `--ai info` (accent and base colors, background, icon and label size,
  label place, tile gap, tap effect...). `Background` is an image path, one of `backgrounds` in `--ai info`, or `null`.
- **Grid**: `Columns` (1-13), `Rows` (1-12), `RowColumns` (a row's own number of columns, 0 = Columns; tiles and parts
  that span rows need the same number of columns in those rows), `RowHeights` (one per row, 100 = normal). Keep
  `LayoutBase` when you change the grid or the parts.
- **Parts**: the whole list. Keep `Ref` on parts you keep and change `Col`, `Row`, `Width`, `Height`. A part without
  `Ref` is new (`Kind` from `partKinds`, `Col`, `Row`, `Width`, `Height`). A part you leave out is removed. Parts
  must fit the grid and must not overlap; only `dial` may appear more than once.
- Changing the grid or the parts moves tiles on every page of every set. Check `other_pages` and tell the user which
  pages change and which buttons would no longer be shown.
- If the user changed DisplayDeck since the export, `--ai check` reports `Base` or `LayoutBase`: export again and redo
  the changes.
