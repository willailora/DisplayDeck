---
name: displaydeck-mod
description: Make DisplayDeck MODs - small programs behind a DisplayDeck touch-screen button (for example "make a DisplayDeck button that shows my GitHub notifications count", "a DisplayDeck tile that flips a coin", "a button that shows how much disk space is left"). Writes the MOD (mod.json and a PowerShell script), runs it once the way DisplayDeck does, fixes it, and sends it to DisplayDeck, where the user checks it on the touch screen and installs it. Use when the user asks for a DisplayDeck MOD, add-on, or a button that shows or computes something that the built-in buttons cannot.
---

# DisplayDeck MOD

DisplayDeck (Windows) turns a touch monitor into a panel of buttons. A **MOD** is a small program behind a button
(tile): DisplayDeck runs it when the button is pressed (or every N seconds) and shows the JSON it prints on the
button - a number, a short text, a color, a progress bar, an icon, or words for the pet to say. This skill writes
MODs with the user. DisplayDeck itself has no AI: you write the MOD, `--ai mod-check --run` runs it once the way DisplayDeck
does, and `--ai mod-install` shows it on the DisplayDeck touch screen, where the user installs it.

The full specification is in `references/mod-spec.md` (read the sections you need; the summary below covers most MODs).

## Find DisplayDeck

```powershell
(Get-Process DisplayDeck -ErrorAction SilentlyContinue | Select-Object -First 1).Path
```

Use that `DisplayDeck.exe` for the commands below. Run them from PowerShell and wait for them to finish
(`Start-Process -Wait -RedirectStandardOutput <file>`; DisplayDeck.exe is a window app). They print JSON in UTF-8.

| Command | What it does |
|---|---|
| `DisplayDeck.exe --ai mod-check <folder>` | Check mod.json and the folder (limits, links). Needs no running DisplayDeck |
| `DisplayDeck.exe --ai mod-check <folder> --run [--trigger tap\|hold\|interval] [--setting key=value]... [--input key=value]...` | Also run the MOD once with the same environment variables as DisplayDeck and read its output the way DisplayDeck does (`run.result`, or `run.error`) |
| `DisplayDeck.exe --ai mod-install <folder>` | Show the MOD on the touch screen (name, what it runs, hosts, actions, where it goes, the start of the script) and wait (up to 15 minutes) until the user presses **入れて使う / Install and use** or **やめる / Cancel**. Prints `"state": "installed"`, `"cancelled"` or `"rejected"` |

**Sandbox:** `mod-install` talks to the DisplayDeck window on the user's desktop. A sandbox (for example Codex's)
cannot reach it (exit code 5): run it outside the sandbox - request escalated permission so the user can approve it.
`mod-check --run` runs your script, so it may need the same if the script uses the network.

## Steps

1. Ask what the button should show or do, how often it should update (only when pressed, or every N seconds while
   visible), and which language the text should use. Check that a built-in button cannot already do it (keys, apps,
   URLs, HTTP requests and command output are built in - the displaydeck-layout skill makes those).
2. Pick an `id` (lowercase letters, digits, `-`, `_`; up to 40 characters; not used by another MOD) and make a folder
   for it **in the current working folder**, for example `.\displaydeck-mods\<id>\`. Do not write it into
   DisplayDeck's own mods folder or into `%APPDATA%` (DisplayDeck copies it there itself when the user installs it).
3. Write `mod.json` and the script (format below).
4. Run `--ai mod-check <folder>` to check the format. Before using `--run`, show the script to the user and tell them
   what the MOD does, which hosts it connects to, and what files it writes and where. This test runs before touch-screen
   approval, and the script can make network requests and write files. Its test data folder is
   `%TEMP%\displaydeck-mod-test\<id>`.
5. Run `--ai mod-check <folder> --run` and read `run.result` (what the button will show). Try the other triggers you
   use (`--trigger interval`, `--trigger hold`) and setting values (`--setting key=value`). Fix every `issues` and
   `warnings` entry and any `run.error`. The response gives the test data path as `dataFolder`.
6. Run `--ai mod-install <folder>`. Tell the user to check the MOD on the touch screen and press **入れて使う /
   Install and use** (or **やめる / Cancel**). DisplayDeck stages a copy before showing the card. Approval installs
   exactly what was shown and replaces an installed MOD with the same `id`.
7. Offer to put a button for it on a page: with the displaydeck-layout skill, a tile
   `{"Label": "<short label>", "Mod": {"Id": "<id>"}}` (settings: `"Mod": {"Id": "<id>", "Settings": {"<key>": "<value>"}}`).
   The user can also add it in DisplayDeck's settings (a tile of type "MOD").

To change an installed MOD later, edit your copy in the working folder, check it again and run `mod-install` again
(DisplayDeck asks the user again, because any change to the files needs a new approval).

## mod.json (tile MODs)

```json
{
  "id": "disk-free",
  "kind": "tile",
  "name": "Disk free",
  "name_ja": "空き容量",
  "version": "1.0.0",
  "command": "disk-free.ps1",
  "icon": "mdi:harddisk",
  "tags": ["utility", "pc"],
  "hosts": [],
  "intervalSeconds": 300,
  "settings": [
    { "key": "drive", "label": "Drive", "label_ja": "ドライブ", "default": "C", "choices": ["C", "D", "E"] }
  ]
}
```

- Required: `id`, `kind` (`tile`; `weather` is a weather source, see the spec), `command` (a `.ps1` or `.exe` directly
  in the folder - write `.ps1`).
- `name` / `name_ja` (Japanese screen), `version`, `icon` (`mdi:<name>` - search names with
  `DisplayDeck.exe --ai icons <word>` while DisplayDeck runs - or a 384x384 PNG in the folder).
- `tags`: a purpose (`hobby`, `learning`, `utility`, `creative`) then fields (`time`, `record`, `text`, `calc`, `pc`,
  `color`, `image`, `video`, `audio`, `gamedev`, `game`, `fortune`, `words`, `health`).
- `hosts`: every host it connects to, honestly (shown to the user; DisplayDeck does not enforce it). `[]` for none.
- `intervalSeconds` (30-3600): also run on its own while the button is visible. Leave it out for press-only MODs.
- `settings` (up to 3): per-button values, passed as `DISPLAYDECK_SETTING_<KEY>`; `choices` makes a list.
  Never ask for passwords or API keys here (they are stored unencrypted).
- `hold: true`: a long press runs it with `DISPLAYDECK_TRIGGER=hold`. `input`: a small keypad on the touch screen
  before it runs (spec section 3). `actions`: `["openUrl", "page", "sound"]` lets the output ask DisplayDeck to open
  a URL, change pages or play a sound (spec section 7).
- At most 200 files and 20 MB in the folder, no links, no `.git`.

## The script

- Runs with **Windows PowerShell 5.1** (`powershell.exe -NoProfile -ExecutionPolicy Bypass -File`), no window, no
  arguments, no standard input, 15 seconds at most (it is stopped after that). Not PowerShell 7: no `??`, no `?.`,
  no ternary, no `-Parallel`, no `ConvertFrom-Json -AsHashtable`.
- Save it as UTF-8 **with BOM** if it contains any non-ASCII text (Windows PowerShell 5.1 misreads it otherwise).
- The working folder is not the MOD folder: use `$PSScriptRoot` for files next to the script.
- Never write into the MOD folder (that breaks the approval and the MOD stops running). Write caches and counters in
  `$env:DISPLAYDECK_MOD_DATA` (created before each run; the same MOD may run twice at once, so write safely).
- Print exactly one JSON object as UTF-8, and nothing else. Even on failure, print `{"error": "..."}` and exit 0.
- Network: give requests your own short timeout (about 10 s), send `$env:DISPLAYDECK_USER_AGENT`, cache results
  in `DISPLAYDECK_MOD_DATA`, follow the service's terms and rate limits, and never use private APIs or other apps'
  login data (tokens, cookies).
- Use `$env:DISPLAYDECK_LANG` (`ja`, `en`, ...) for the language of the text.
- Environment: `DISPLAYDECK_SETTING_<KEY>`, `DISPLAYDECK_TRIGGER` (`tap`, `hold`, `interval`, `test`),
  `DISPLAYDECK_INPUT_<KEY>`, `DISPLAYDECK_LANG`, `DISPLAYDECK_USER_AGENT`, `DISPLAYDECK_MOD_DATA`
  (and `DISPLAYDECK_CURSOR_*` with `"cursor": true`). When `DISPLAYDECK_TRIGGER` is `interval`, only show the current
  value - do not count up or change anything.

Template:

```powershell
# <What it does>. Network: <none | hosts>.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress -Depth 5
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
$ja = "$env:DISPLAYDECK_LANG" -like 'ja*'
trap { Out-Json @{ error = $(if ($ja) { '失敗しました' } else { 'Failed' }) }; exit 0 }

$drive = "$env:DISPLAYDECK_SETTING_DRIVE".Trim()
$d = Get-PSDrive -Name $drive
$freeGb = [math]::Round($d.Free / 1GB)
$pct = 100 * $d.Used / ($d.Used + $d.Free)
Out-Json @{
    text = "$freeGb GB"
    sub = $(if ($ja) { "$drive ドライブの空き" } else { "free on $drive" })
    progress = [math]::Round($pct, 1)
    state = $(if ($freeGb -lt 20) { 'alert' } elseif ($freeGb -lt 50) { 'warn' } else { 'ok' })
}
```

## Output (tile)

| Field | Meaning |
|---|---|
| `text` | The result, large (up to 24 characters; the shorter, the larger). `\n` breaks the line. Write numbers as strings: `"57"` |
| `sub` | A small note below (up to 80 characters) |
| `error` | A short failure message; when present, everything else is ignored |
| `icon` | `mdi:<name>` or an image in the MOD folder, shown next to the result |
| `state` | `ok`, `warn` (yellow border), `alert` (red border; the pet tells the user when it changes to warn/alert) |
| `progress` | 0-100, a thin bar at the bottom |
| `color` / `colors` | `#RRGGBB` background, or 2-5 colors as vertical bands |
| `detail` | Longer text (up to 400 characters) shown in a small window after a press |
| `say` | Words for the user's pet to say after a press (about 40 characters reads well) |
| `tileImage` | An image for a tile two or more cells large: a file in the MOD folder, or `data/<name>.png` in `DISPLAYDECK_MOD_DATA` |
| `actions` | `[{"type": "openUrl", "url": "https://..."}]`, `{"type": "page", "page": 2}`, `{"type": "set", "set": "Work", "page": 1}`, `{"type": "sound", "file": "ding.wav"}` - only if declared in `actions` in mod.json, only after a press |

Include `text` or `sub` in every successful output.

## Good MODs

- One clear job per MOD. Short text that fits a small button: `"12°"`, `"3 new"`, `"表"`.
- Fast: finish well within 15 seconds; cache network results and reuse them on `interval` runs.
- Honest `hosts`, no hidden sending of the user's data, no secrets in settings.
- English in `name` and texts, plus `name_ja` / Japanese texts when the user writes Japanese.
