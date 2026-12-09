---
name: displaydeck-layout
description: Design DisplayDeck button sets for the apps the user uses (for example "make a DisplayDeck set for Blender" or "I mostly use Figma, Slack and VS Code - make sets for them"). Reads the current DisplayDeck layout, writes a set, checks it, renders preview images, and sends it to the DisplayDeck touch screen, where the user approves it. Use when the user asks for DisplayDeck buttons, sets, pages or shortcuts for an app.
---

# DisplayDeck layout

DisplayDeck (Windows) turns a touch monitor into a panel of buttons and PC information. A **button set** is a group of
pages of buttons (tiles), usually for one app; DisplayDeck can switch to a set automatically when that app is in front.
This skill designs new sets with the user. DisplayDeck itself has no AI: you design, and DisplayDeck checks, draws and
applies your proposal through its `--ai` commands. The user approves every proposal on the DisplayDeck touch screen.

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
| `DisplayDeck.exe --ai info` | Grid, parts, existing sets and pages, available Presets, step types, key names, rules, limits |
| `DisplayDeck.exe --ai icons <word>` | Search Material Design icon names, for example `--ai icons camera` |
| `DisplayDeck.exe --ai check <proposal.json>` | Check a proposal. Exit code 0 and `"ok": true` when it can be applied |
| `DisplayDeck.exe --ai preview <proposal.json> <folder>` | Draw every page of the proposal as PNG files in the folder (as it will look on the user's screen) |
| `DisplayDeck.exe --ai apply <proposal.json>` | Show the proposal on the touch screen and wait (up to 15 minutes) until the user presses Add or Cancel |
| `DisplayDeck.exe --ai status <id>` | The result of an earlier request |
| `DisplayDeck.exe --ai undo` | Remove the sets added by the last applied proposal (only if the user has not changed them since) |

## Steps

1. Ask which apps the user uses most and what they do in each. If they only name apps, propose the common tasks and ask
   what to add or drop. Ask which language the button labels should use if it is not clear (`language` in `--ai info`
   is the language DisplayDeck shows).
2. Run `--ai info`. If a set for the app already exists, say so and ask whether to make another one.
3. Write one proposal file per request in the current working folder (UTF-8 JSON, format below). One file may hold
   several sets (`{"Format": 2, "Sets": [...]}`).
4. Run `--ai check`. Fix every `error` and read every `warning` until `"ok": true`.
5. Run `--ai preview` and look at the images. Fix labels that are cut off, crowded pages and unclear icons.
6. Show the user the preview images and `contents` from the check (what the buttons run: apps, URLs, commands, keys).
7. Run `--ai apply`. DisplayDeck shows the proposal full screen on the touch monitor. Tell the user to press
   **入れる / Add** there to add it, or **やめる / Cancel**. The command prints `"state": "applied"`, `"cancelled"` or
   `"rejected"` (with the issues).
8. If the user does not want it after all, run `--ai undo`.

This version adds new sets only. It cannot change existing sets, the look, the parts or the grid yet: tell the user to
do that in the DisplayDeck settings if they ask.

## Good sets

- Keyboard shortcuts come from your knowledge and can be wrong. Check them against the app's official shortcut list
  (the vendor's documentation) when you are not sure, and prefer Presets for common actions (save, undo, copy...).
- 12 to 24 buttons per page. The most used at the top left. One page per task ("Edit", "View", "Render").
- Short labels (about 12 characters, 6 for Japanese) in the user's language.
- Put the app's process name in `Apps` so DisplayDeck switches to the set when the app is in front. Find it while the
  app is running: `Get-Process | Where-Object MainWindowTitle | Select-Object ProcessName, MainWindowTitle`.
- Write in `Note` that the set was made with AI and for which app version, so the user knows where it came from.

## Proposal format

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
- `Steps`: a list of `{"Type": ..., "Value": ...}` run in order (at most 20). Common types:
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
