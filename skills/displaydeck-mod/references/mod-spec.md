# DisplayDeck MOD specification (English part of docs/MOD-SPEC.md)

### 1. What a MOD is

A MOD is a small program distributed separately from DisplayDeck. The user puts it in the mods folder, and only MODs the user approves with "Verify and use this MOD" in the settings ever run.

There are two kinds.

| Kind (`kind`) | Where it is used | When it runs |
|---|---|---|
| `tile` | A tile. In the settings, set a tile's type to "MOD (add-on)" and choose it. The result is shown on the tile (when set as the long-press action, it is shown in the notice at the bottom of the screen) | When the tile is pressed (from 1.8, also at a fixed interval if `intervalSeconds` is set; section 5) |
| `weather` | A weather source. Choose it under "Other settings…" → "Clock, Calendar, OBS" → "Weather" → "Source". It appears in the weather line of the clock card, the weather tile and the weather part | At a fixed interval |

While a weather MOD is the source, the Japan Meteorological Agency's warnings and advisories are not shown.

### 2. Folder layout and location

```
mods\
  my-mod\          <- any folder name (a MOD is identified by the id in mod.json)
    mod.json       <- directly inside this folder
    my-mod.ps1     <- the file named in "command" (directly inside)
    icon.png       <- optional (directly inside)
```

| Location | Where |
|---|---|
| The user's mods | Usually `%APPDATA%\DisplayDeck\mods\`. With portable settings (portable.txt): `<DisplayDeck folder>\mods\`. "Open the MOD folder" in the settings opens it (and creates it if missing) |
| The program's mods | `<DisplayDeck folder>\mods\`. The Dice MOD included in the release zip is here |

- If both contain a MOD with the same id, the one in the user's mods is used.
- If one location has two MODs with the same id, only one of them is read. Do not reuse an id, even across kinds (tile and weather).
- The list is sorted by name. If the settings were open while you added a MOD, press "Refresh list".

**Conditions for appearing in the list** (if any one fails, the MOD is silently left out)

- `mods\<folder>\mod.json` exists. Deeper levels are not read (check that unzipping did not create a nested folder).
- mod.json is 64 KB or smaller and parses as a JSON object.
- `kind`, `id` and `command` follow the rules in section 3, and the command file exists.
- The MOD folder, mod.json and the command file are not links (symbolic links, junctions).

Even when listed, approving it also requires (section 8): at most 200 files and 20 MB in total, subfolders at most 8 levels deep, and no links anywhere.

**MOD collections (distributing several MODs together)** (since 1.8)

With "Browse MOD collection…" in the tile settings, the user opens a MOD collection, copies the chosen MODs into the user's mods and approves them together. A MOD collection is a folder of MOD folders, or a ZIP of one.

```
my-collection\     <- or my-collection.zip
  dice\
    mod.json
    dice.ps1
  counter\
    mod.json
    counter.ps1
```

- Each folder directly inside the collection is read as one MOD. If the ZIP's contents are wrapped in a single folder that contains folders with mod.json, those inner folders are read.
- The ZIP can be up to 64 MB, and up to 256 MB in total when expanded. Files at the top level of the ZIP (such as a readme for the collection) are not copied. If the ZIP contains a name that cannot be used (characters not allowed in Windows file names, ending in "." or a space, or a name Windows reserves for devices: CON, PRN, AUX, NUL, COM0–9 or LPT0–9, also with an extension such as "CON.txt"), the whole ZIP cannot be opened.
- Every folder directly inside appears in the list. Folders that do not meet the "Conditions for appearing in the list" above are grayed out with the reason (they cannot be imported). Copying also checks the limits in section 8 (200 files, 20 MB, 8 levels, no links).
- Each MOD is copied into a folder in the user's mods with the same name as in the collection (if another MOD already uses that name, `-2` or similar is added). If a MOD with the same id is in the user's mods, DisplayDeck asks before replacing that folder.
- Only MODs imported in that window can be approved together. The approval screen shows the section 8 details of all chosen MODs together. The default button is "No".

### 3. mod.json

- Encoding: UTF-8 (with or without BOM).
- Write field names exactly as in the table, including case. Fields not in the table are ignored.
- A text field given a number (or any non-string), or an empty string, counts as not written.

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `id` | text | yes | — | 1–40 characters. Starts with a lowercase letter or digit; after that only lowercase letters, digits, `_` and `-` |
| `kind` | text | yes | — | `tile` or `weather` (lowercase) |
| `name` | text | | id | Name shown in the list and on the tile. Cut at 40 characters |
| `name_ja` | text | | `name` | Name used when the screen is in Japanese |
| `version` | text | | empty | Version shown next to the name. Cut at 20 characters |
| `tags` | array of text | | none | Categories (see "`tags` (categories)" below). The windows for choosing MODs can filter by them. Any number may be given (since 1.8) |
| `command` | text | yes | — | Name of the file to run. Only a file directly inside the MOD folder (no `\`, `/` or `:`; not `.` or `..`). Extension `.ps1` or `.exe` (`.bat` and `.cmd` are not allowed) |
| `icon` | text | | DisplayDeck's MOD icon | Tile icon. A `.png`, `.jpg` or `.webp` (`.webp` since 1.8) directly inside the folder, up to 2 MB, or `mdi:<name>` (since Rust 2.0, section 4). Otherwise the default icon |
| `iconTint` | boolean | | `false` | When `true`, the MOD's own `.png` icons are recolored to the theme (section 4, since 1.8) |
| `hosts` | array of text | | none | Hosts it talks to. Shown on the approval screen and in the settings. Each is cut at 100 characters; up to 10 (more are shown as "…"). Display only: DisplayDeck does not check or block network access |
| `actions` | array of text | | none | Tiles only (since 2.0). Declares actions the MOD can request from DisplayDeck. Example: `"actions": ["openUrl", "page", "sound"]`. `openUrl` opens the browser, `page` navigates pages and sets, and `sound` plays audio. Unknown names are ignored and duplicates are combined (sections 7 and 8) |
| `settings` | array | | none | Setting fields (table below) |
| `intervalMinutes` | integer | | `30` | Weather only. Interval in minutes, kept within 15–360. Written as `30.0` or `"30"`, it is ignored and 30 is used |
| `intervalSeconds` | integer | | none | Tile only. When set, the MOD also runs on its own every this many seconds while the tile is visible (section 5). Kept within 30–3600 (0 and negative numbers also become 30, so leave it out if the MOD should not run on its own). Written as `30.0` or `"30"`, it is ignored and the MOD does not run on its own (since 1.8) |
| `hold` | boolean | | `false` | Tile only. When `true`, a long press on the tile runs this MOD with `DISPLAYDECK_TRIGGER` set to `hold` (section 5; since 1.8) |
| `cursor` | boolean | | `false` | Tile only. When `true`, each run receives information about the mouse cursor in environment variables (section 6; since 1.8) |
| `input` | object or array | | none | Tile only. The input window (see "`input` (input window)" below and section 5; since 1.8) |
| `credit` | text | | none | Weather only. Attribution. Cut at 200 characters. Shown in the settings and in "About DisplayDeck…". Also shown next to the weather when `creditShort` is missing |
| `credit_ja` | text | | `credit` | Attribution used when the screen is in Japanese |
| `creditUrl` | text | | none | Weather only. Attribution page. Used only if it starts with `https://` (otherwise ignored). Opened when the weather line or the weather tile is tapped |
| `creditShort` | text | | `credit` | Weather only. Short attribution shown next to the weather. Cut at 40 characters |

**Each entry of `settings`**

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `key` | text | yes | — | 1–30 letters, digits or `_`. Becomes the environment variable name (section 6). Keys that differ only in case: only the first is used |
| `label` | text | | key | Field name. Cut at 60 characters |
| `label_ja` | text | | `label` | Field name used when the screen is in Japanese |
| `default` | text | | none | Value passed when the field is empty. Cut at 200 characters |
| `choices` | array of text | | none | Makes the field a list to choose from (since 1.8). 1 to 50 items, each up to 100 characters. If it does not fit these rules (too many, too long, or an item that is not text), it is the same as no `choices` (a free text field). Make `default` one of the choices |

- With `choices`, the field in the settings becomes a drop-down list, and the chosen value is passed as it is (case included). If the saved value is not one of the choices, `default` is used, or the first choice if there is no `default`. Older versions of DisplayDeck skip `choices` and keep a free text field.
- Up to 3 fields are used (from the 4th on they are ignored; entries with an invalid key are skipped and not counted).
- Users can type up to 200 characters. In tile settings, an empty field shows `default` as faint placeholder text.

**`tags` (categories)** (since 1.8)

Lets the windows for choosing MODs (the MOD field in the tile settings, "MOD…" on the left, and "Choose from a MOD collection…") filter by category. This helps when a MOD collection has more than 100 MODs.

- Write the category names as an array of text. Example: `"tags": ["hobby", "fortune"]`. A MOD may have any number of tags.
- The names in the table below (standard categories) are shown by DisplayDeck in the screen language. Give at least one "Purpose" tag first, then any "Field" tags that fit.
- Other names are allowed too (1 to 30 lowercase letters, digits or `-`). They are shown as written, after the standard ones. Names that do not fit (capital letters, spaces, Japanese and so on) are skipped. Duplicates are merged.
- MODs without `tags` go under "Uncategorized". Older versions of DisplayDeck skip `tags`.

| Name | Japanese | English | Group | Meaning |
|---|---|---|---|---|
| `hobby` | ホビー | Hobby | Purpose | For fun and hobbies |
| `learning` | 学習 | Learning | Purpose | For learning and looking things up |
| `utility` | 実用 | Utility | Purpose | Practical everyday tools |
| `creative` | 制作 | Creative work | Purpose | For people who make video, audio, art, games and so on |
| `time` | 時計・日付 | Time & date | Field |  |
| `record` | 記録 | Logs & tracking | Field |  |
| `text` | 文字・クリップボード | Text & clipboard | Field |  |
| `calc` | 計算 | Calculators | Field |  |
| `pc` | PC・ネット | PC & network | Field |  |
| `color` | 色・デザイン | Color & design | Field |  |
| `image` | 画像・印刷 | Images & print | Field |  |
| `video` | 動画 | Video | Field |  |
| `audio` | 音・音楽 | Audio & music | Field |  |
| `gamedev` | ゲーム制作 | Game development | Field |  |
| `game` | ゲーム・遊び | Games | Field |  |
| `fortune` | 占い・くじ | Fortune & draws | Field |  |
| `words` | ことば・知識 | Words & trivia | Field |  |
| `health` | 健康・暮らし | Health & home | Field |  |

**`input` (input window)** (since 1.8)

Lets the user enter values, such as numbers, on the touch screen before the MOD runs. The values are passed as `DISPLAYDECK_INPUT_<KEY>` (section 6).

`input` is either one object (one window) or an array of up to two objects (a window for a press and a window for a long press). In an array, write one with `when` set to `tap` and one with `hold` (a second one with the same `when` is ignored). The array form is available from 1.8.

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `when` | text | | `tap` | `tap`: show the input window on every press. `hold`: show it on a long press; a normal press runs with the values entered last time |
| `fields` | array | required | — | The fields to enter. 1 to 3 (from the 4th on, ignored). See the table below |

| Item of `fields` | Type | Required | Default | Rules |
|---|---|---|---|---|
| `key` | text | required | — | Same rules as a settings key (1–30 letters, digits or `_`). Becomes the environment variable name |
| `label` | text | | key | Field name. Cut at 40 characters |
| `label_ja` | text | | `label` | Field name used when the screen is in Japanese |
| `keys` | text | | `0123456789.` | The keys shown in the input window. 1–40 letters, digits or symbols (no spaces or control characters; duplicates are merged) |
| `choices` | array of text | | none | If present, choice buttons are shown instead of keys. 1–12 items, each up to 20 characters |
| `default` | text | | empty | The value used when nothing has been entered yet |
| `maxLength` | integer | | `20` | How many characters can be entered. 1–40 |

- Fields that do not fit the rules (a key that breaks the rules, or neither `keys` nor `choices` usable) are skipped. If no field is usable, it is the same as no `input`.
- Only the characters in the field's `keys` (or one of its `choices`) can be entered, up to `maxLength`. A `default` that does not fit this is treated as empty.
- The fields of both windows are passed in `DISPLAYDECK_INPUT_<KEY>` on every run (fields of a window that was not opened get the remembered value or `default`). If both windows use the same key, they share one value (if their `default` differs, the press window's is used).

**Japanese fields (`_ja`)**: `name_ja`, `label_ja` and `credit_ja` are used only when DisplayDeck's screen language is Japanese (otherwise, or if missing, the field without `_ja`). There are no fields for other languages (such as `name_de`). `creditShort` has no `_ja`.

**Text handling**: text shown on screen (name, version, credit, creditShort, hosts, label) has control characters (line breaks, etc.) turned into spaces and is trimmed before being cut. `default` only has control characters turned into spaces.

### 4. Icon (the button image)

#### Current rules

- Only tile MODs use it (a weather MOD's `icon` is not used).
- To use an image file, set `icon` to the name of a regular `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB. Use the `.jpg` extension for JPEG images. The `.webp` format requires version 1.8 or later and the Windows WebP component. If the icon is missing or invalid, DisplayDeck shows its default MOD icon.
- Starting with the Rust edition 2.0, `mdi:<name>` selects a built-in MDI symbol, for example `mdi:weather-cloudy`. It uses the same rounded plate and white symbol as selected tile icons and follows the theme and per-tile icon colors even when `iconTint` is omitted. An unknown symbol shows the default icon. Older versions look up `mdi:…` as an image filename, fail to find it, and show the default icon.
- It is drawn as a square (a non-square image is stretched to a square). A 384×384 PNG with a transparent background, like the bundled icons, is recommended.
- The size depends on the tile size and the "Icon size" setting. The name is usually below the icon (the settings can also overlay it or hide it).
- After the first press, the result is shown where the icon was (section 7). From 1.8, the output's `icon` can show a different icon next to the result (section 7).
- Users can replace the icon per tile. MOD tiles cannot use "Fill the tile" under "Icon display".
- To make a MOD's own image file follow the theme ("Icon color" in "Background and theme…" and the per-tile "Icon color"), use a `.png` and set `"iconTint": true` in mod.json (since 1.8, see "Making an icon that follows the theme color" below). Other image files and PNGs without this setting keep their original colors.
  - The default icon shown for a MOD without `icon` is one of DisplayDeck's bundled icons, so that one is always recolored.

#### Making an icon that follows the theme color

Writing `"iconTint": true` in mod.json makes DisplayDeck recolor the MOD's PNG icons the same way as its bundled icons. This is available since DisplayDeck 1.8. Earlier versions skip this field. Recoloring applies to PNG icons from MODs that the user has approved ("Verify and use this MOD"). The rules below describe how DisplayDeck recolors these images. The bundled Dice MOD uses `iconTint` since its version 1.1.0, as a sample.

**How recoloring works**

1. It picks up the "plate color" (hue, saturation, brightness) from bands just inside the icon's edges (table below).
2. Only pixels close to the plate's hue and saturated enough are repainted in the theme hue. White, gray and black areas, and areas with a hue different from the plate, are left as they are.
3. The repainted plate's brightness and saturation are brought into a fixed range (average luminance 48–92 out of 0–255, average saturation 0.62; when the user picks a color for the tile, saturation 0.12–0.95 and luminance 40–120). Brightness differences between pixels (gradients, shading) are kept as ratios.
4. With "Single color (gray)", plate pixels become gray.
5. Recoloring is done after the image is resized to a 64–384 px square (making it larger than 384 px does not add detail).

**Bands where the plate color is picked up** (as a fraction of the image width and height)

| Band | Vertical range | Horizontal range |
|---|---|---|
| Top | 6–11% | 20–80% |
| Bottom | 92–95% | 20–80% |
| Left | 20–80% | 6–11% |
| Right | 20–80% | 89–94% |

- Only opaque pixels (alpha 200 or more) are counted. Near-white pixels (brightness above 0.9 and saturation below 0.12) are not counted.
- If fewer than 20 pixels are counted, the icon is not recolored.

**How to make one**

- A 384×384 PNG with a transparent background.
- Put a colored plate with rounded corners over almost the whole image. The bundled icons use a 356×356 plate placed 14 px from each edge, with a 64 px corner radius and a 3 px outline (a lighter color of the same hue).
- Make the plate one color, or a gradient of two shades of the same family (the bundled icons use a 45° diagonal gradient). A gray plate is fine too.
- Keep the four bands in the table plate-colored only. Do not draw symbols, text or other colors there (that is where the plate color is picked up).
- Make the symbol white (the bundled icons use RGB 240, 246, 255). White, gray and black are not recolored.
- Colors with a meaning (such as a red "close") stay if their hue differs from the plate. Colors roughly 30° or more away from the plate hue are not repainted (hues are compared in 10° steps). To be sure they stay, keep them 40° or more away. Colors with low saturation (0.04 or less) are not repainted either.
- With a gray plate, areas about as saturated as the plate and not much brighter than it are repainted. White symbols stay.
- If you add a strip for a key name or similar, place it above the bottom band (92–95%) (the bundled icons use 300–346 px).

### 5. How MODs are run

| | `.ps1` | `.exe` |
|---|---|---|
| How it starts | `%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<full path of the .ps1>"` (Windows PowerShell 5.1, not PowerShell 7 / pwsh) | The file is started directly |
| Arguments | none | none |

- It is started with no window (not through a shell). A program that opens its own window will show it.
- The working folder is not set (it stays whatever folder DisplayDeck was started in, not necessarily the MOD folder). Open your own files relative to the script's location (`$PSScriptRoot`) or the exe's location.
- Nothing is passed on standard input. Standard error is read and discarded (shown neither on screen nor in the log).
- The execution policy is Bypass, so a .ps1 does not need to be signed.
- If a .ps1 contains non-ASCII text (such as Japanese), save it as UTF-8 with BOM (Windows PowerShell 5.1 misreads UTF-8 without BOM).
- Time limit: 15 seconds for tiles, 20 seconds for weather. After that, the MOD is stopped together with any child processes it started.
- When the MOD's process ends, any child processes still running are stopped too (you cannot leave something running in the background).

**When it runs**

- Tile: when pressed (or long-pressed, when set as the long-press action), and with "Try it now" in the settings. From 1.8, a MOD whose mod.json has `intervalSeconds` also runs on its own (below).
  - Pressing the same tile while it is running is ignored (also while it is running on its own).
  - With two tiles of the same MOD, or with "Try it now", it can run at the same time.
- When a tile runs on its own (`intervalSeconds`; since 1.8):
  - It runs only while the tile is visible on the touch screen (tiles on the current page and shared buttons). It does not run while the screen is dimmed, while DisplayDeck is hidden, while the PC is locked, while a screen such as details or the mixer covers it, or while another page is shown. A MOD set as a long-press action does not run on its own.
  - When the tile becomes visible, it runs right away if it has not run yet or if `intervalSeconds` have passed since the previous run finished. After that, it runs every `intervalSeconds` counted from the end of the previous run (runs started by pressing count too).
  - Each tile keeps its own count (two tiles of the same MOD each run). Changing the settings clears the results and starts counting again.
  - While it runs on its own, the previous result stays as it is and "Running..." is not shown. If it fails, the failure text is shown, the same as when pressed.
  - A MOD that has not been approved yet does not run and shows nothing (it is checked again every 10 seconds).
  - When it runs on its own, `DISPLAYDECK_TRIGGER` is `interval` (section 6). If you add `intervalSeconds` to a MOD whose count or record changes when pressed (a counter, for example), make the `interval` runs change nothing and only show the current value. Treat an empty `DISPLAYDECK_TRIGGER` (older versions) the same as a press. Runs on its own do not show the input window; they use the values entered last time.
- When the tile is long-pressed (`hold`; since 1.8):
  - A tile of a MOD whose mod.json has `"hold": true` runs it with `DISPLAYDECK_TRIGGER` set to `hold` on a long press. The long-press time and ring are the same as other tiles. The tile shows the long-press mark (three dots) at the top right.
  - If a long-press action is set for that tile in the settings, that action wins (the MOD's long press does not run).
- The input window (`input`; since 1.8):
  - With `when` set to `tap` on a press, or `hold` on a long press, an input window covering the grid appears on the touch screen. It shows the MOD name, each field's name and current value (press one to select it), the keys (`keys`) or choice buttons (`choices`) of the selected field, delete-one and clear, and "OK" and "Cancel". After 30 seconds without a touch, or when the page is switched, it is the same as "Cancel".
  - "OK" runs the MOD with the entered values in `DISPLAYDECK_INPUT_<KEY>` (`DISPLAYDECK_TRIGGER` is `tap` when `when` is `tap`, and `hold` when it is `hold`). "Cancel" does not run it.
  - The entered values are remembered per tile and saved with the settings, and are filled in the next time the window opens. Runs without the window (a press when `when` is `hold`, runs on its own, "Try it now") also receive the remembered values (or `default`).
  - If a long-press action is set in the settings for a tile whose `when` is `hold`, the window cannot be opened (the remembered values or `default` are used). With both `"hold": true` and `when: "hold"`, a long press opens the window, and "OK" runs it as `hold`.
  - When `input` is an array with a press window and a long-press window, a press opens the `tap` window and a long press opens the `hold` window (a long press works even without `"hold": true`).
- Weather: only while "Show the weather under the clock", a weather tile or the weather part is in use and this MOD is chosen as the source.
  - It runs right away when DisplayDeck starts and when the source or the weather MOD's settings change. After a success, it runs every `intervalMinutes`.
  - After a failure it tries again 5 minutes later. If the MOD is not found or not approved yet, it checks again every 30 seconds.
  - Weather MOD runs happen one at a time. It can run at the same time as "Test read" in "Other settings".
- Every run re-reads mod.json and re-checks the approval (section 8).

### 6. Environment variables

| Name | Content | Example |
|---|---|---|
| `DISPLAYDECK_SETTING_<KEY>` | A setting field's value. `<KEY>` is the settings key in upper case. If the user's value is empty, `default`; if there is none, an empty string. Always created for every declared field. Control characters become spaces; up to 200 characters. Leading and trailing spaces are kept | For key `place`: `DISPLAYDECK_SETTING_PLACE` |
| `DISPLAYDECK_TRIGGER` | What made the MOD run (since 1.8). `tap` (the tile was pressed), `hold` (a MOD set as a long-press action, or a MOD with `"hold": true`, was long-pressed), `interval` (it ran on its own because of `intervalSeconds`; for weather MODs, at the fixed interval, at startup and after a settings change), `test` ("Try it now" or "Test read" in the settings). Not set (empty) in older versions | `interval` |
| `DISPLAYDECK_INPUT_<KEY>` | A value entered in the input window (since 1.8; sections 3 and 5). `<KEY>` is the `fields` key in upper case. Always created for every field in `input` (empty if there is no value). Not set in older versions | For key `pages`: `DISPLAYDECK_INPUT_PAGES` |
| `DISPLAYDECK_CURSOR_X`, `DISPLAYDECK_CURSOR_Y` | Only with `"cursor": true` (since 1.8). The mouse cursor position just before the run (coordinates across all screens, in physical pixels; can be negative) | `2560`, `-1200` |
| `DISPLAYDECK_CURSOR_SCREEN` | Only with `"cursor": true`. Size of the screen under the cursor, `WIDTHxHEIGHT` (physical pixels) | `3840x2160` |
| `DISPLAYDECK_CURSOR_HZ` | Only with `"cursor": true`. That screen's refresh rate (an integer in Hz; empty if unknown) | `144` |
| `DISPLAYDECK_CURSOR_COLOR` | Only with `"cursor": true`. The color of the one pixel under the cursor, `#RRGGBB` (empty if unknown) | `#3A86FF` |
| `DISPLAYDECK_CURSOR_WINDOW` | Only with `"cursor": true`. Size of the outermost window under the cursor, `WIDTHxHEIGHT` (physical pixels). Empty for DisplayDeck's own windows, the desktop, or when unknown. The window title is not passed | `1280x720` |
| `DISPLAYDECK_LANG` | Language code of DisplayDeck's screen: `ja`, `en`, a bundled language (`zh-CN`, `zh-TW`, `ko`, `es`, `fr`, `de`, `it`, `pt-BR`, `ru`), or the code of a language file the user added | `ja`, `pt-BR` |
| `DISPLAYDECK_USER_AGENT` | User-Agent to use for network requests | `DisplayDeck/1.6.0 (+https://github.com/willailora/DisplayDeck)` |
| `DISPLAYDECK_MOD_DATA` | A folder the MOD may write to: `<settings folder>\data\mods\<id>` (usually `%APPDATA%\DisplayDeck\data\mods\<id>`; with portable settings `<DisplayDeck folder>\data\mods\<id>`). Created before each run | `…\DisplayDeck\data\mods\counter` |

- DisplayDeck does not move the mouse cursor when touched, so "point with the mouse, then press the tile on the touch screen" measures the screen, color or window at that point. The cursor information is read once, just before each run (including runs on their own).
- Besides these, the ordinary environment variables DisplayDeck inherited (such as `PATH`) are passed on as they are.
- For tile MODs, settings are per tile (two tiles can have different values). Weather MOD values are stored in a single table (by key) shared by all weather MODs, so weather MODs that use the same key share the value.
- Leading and trailing spaces are not removed, so trim them in the MOD if needed. For the language, looking at the part before `-` (`pt` for `pt-BR`) is easiest.

### 7. Output

- Write one JSON object to standard output.
- Use UTF-8 (a BOM is fine). If the output is not valid UTF-8, it is read in Windows' OEM code page (Shift_JIS on Japanese Windows).
- Only the first 4,000 characters are read (reading stops at about 16 KB). If it is longer, the JSON is cut off and cannot be read.
- After trimming, everything from the first `{` to the last `}` is parsed as JSON. Do not write anything other than the JSON.
- Write field names exactly as in the tables, including capitalization.

**Tile**

| Field | Type | Optional | Meaning |
|---|---|---|---|
| `text` | text | at least one of `text` and `sub` (see exceptions below) | The result, shown large on the tile. Cut at 24 characters. The shorter, the larger (three steps: up to 4 characters, up to 8, longer). A `\n` starts a new line there (a long result also wraps without one) |
| `sub` | text | 〃 | A note shown small below. Cut at 80 characters. Not shown if it equals the tile's name |
| `error` | text or null | yes | A short message when something went wrong. If it is a non-empty string, it is shown and the other fields are ignored. Cut at 120 characters |
| `icon` | text | yes | An icon shown next to the result (since 1.8). Use the name of a regular `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, or `mdi:<name>` (since Rust 2.0). An invalid or missing icon is omitted and the result still succeeds. MDI symbols and PNGs with `"iconTint": true` in mod.json are recolored to the theme (section 4) |
| `tileImage` | text | yes | An image for a tile spanning multiple cells (since 2.0). Use a filename directly inside the MOD folder, or a name like `data/graph.png` for a file directly inside `DISPLAYDECK_MOD_DATA`. See “Tile images” below |
| `actions` | array of objects | yes | Actions to request from DisplayDeck in a run triggered by a press or long press (since 2.0). See “Integration actions” below |
| `state` | text | yes | The result's state (since 1.8). One of `ok` (normal border), `warn` (yellow border, the same color as a failure) and `alert` (red border), in lowercase. Any other value, or none, is the same as `ok` |
| `progress` | number | yes | Progress (since 1.8). A number from 0 to 100 (decimals allowed). Values outside are moved to the nearest end. Text such as `"50"` is not read. Shown as a thin bar inside the bottom edge of the tile, in the color of `state` (`ok` or none = accent color, `warn` = yellow, `alert` = red) |
| `color` | text | yes | The tile's background color while the result is shown (since 1.8). `#RRGGBB`. The text becomes white or black, whichever is easier to read. Not used if it does not fit the format |
| `colors` | array of text | yes | 2 to 5 `#RRGGBB` values (since 1.8). The tile's background is split into vertical bands of equal width (for a palette preview, for example). Takes priority over `color`. Values that do not fit are skipped; not used if fewer than 2 remain |
| `detail` | text | yes | Long text that does not fit on the tile (an explanation, a meaning, and so on; since 1.8). Up to 400 characters (the rest is cut). Lines can be split with `\n`. On runs from a press or long press, it is shown in a small window on the main screen (below) |
| `detailImage` | text | yes | A picture shown in the detail window (since 1.8). The name of a `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, not a link. Not shown if it cannot be read (not treated as a failure). Opens the window by itself even without `detail` |
| `say` | text | yes | Words for the pet to say (a fortune, a one-liner, a "done" message, the meaning of a card, and so on; since 1.8). No length limit (the speech bubble grows to fit). Lines can be split with `\n`. On runs from a press or long press, the pet says it in a speech bubble (below) |
| `sayImage` | text | yes | A picture shown to the left of the text in the speech bubble (since 1.8; a tarot card, for example). The name of a `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, not a link. Not shown if it cannot be read (not treated as a failure). Used only when there is `say` |
| `motion` | text | yes | The ID of a pet motion (since 2.2), from the 26 built-in motions or a custom motion. Example `"motion":"praise"` |
| `reaction` | text | yes | The ID of a reaction the user configured in `Pet.Reactions` (since 2.2). Example `"reaction":"yay"`. When both fields are present, `reaction` takes priority |

- Write `text` and `sub` as strings (the number `57` is not read; write `"57"`).
- Layout: the name small at the top, `text` in the middle, `sub` at the bottom. While running, the previous result is shown faded ("Running..." if there is no result yet). On low tiles only `text` is shown. When used as the long-press action, `text` and `sub` are shown side by side in the notice at the bottom of the screen.
- DisplayDeck only keeps the result in memory and does not save it. After DisplayDeck restarts or the settings change, the tile goes back to showing the icon and name (`icon` and `state` are cleared too).
- From 1.8, when `state` changes from none or `ok` to `warn` or `alert`, or from `warn` to `alert`, and the user has placed a pet with "MOD notifications" turned on, the pet shows "<tile name>: <`text`>" in a speech bubble and keeps it in its notification history (the MOD's `name` if the tile has no name, and `sub` if there is no `text`; nothing is shown while the same `state` continues or when it goes back to `ok`).
- If there is an `icon`, it is drawn as a square to the left of the result text (also on low tiles). Its size is the smaller of one third of the result area's width and its height, multiplied by the "Icon size" setting.
- To use an image file for `icon`, put it in the MOD folder in advance and return its name. If the MOD writes an image into its own folder when it runs, the MOD needs approval again and stops running (section 8). Images in `DISPLAYDECK_MOD_DATA` cannot be used.
- Starting with the Rust edition 2.0, a result such as `{"text":"Cloudy","icon":"mdi:weather-cloudy"}` displays a built-in symbol. An unknown symbol leaves the result text on its own. Older versions look up `mdi:…` as an image filename, fail to find it, and display the result text on its own.
- When `error` is written, or when neither `text` nor `sub` is present, `icon`, `state`, `progress`, `color` and `colors` are not used either. These are also cleared after DisplayDeck restarts or the settings change. The `state` border and the `progress` bar are drawn over the `color`/`colors` background.
- The `detail` window (since 1.8): when the output of a run from a press or long press has `detail`, a small window sized to the text opens near the mouse pointer on the main screen (a real window, separate from the touch screen; if the pointer is on the touch screen, it opens on the primary screen). It hides nothing on the touch screen and does not take the focus from the window you are working in. It shows the `detailImage` picture (if any; to the left of the text, small, keeping its aspect ratio), the tile name, the result `text` (omitted if `detail` already starts with it) and the `detail` text. Clicking the window, touching the touch screen, or 1 minute passing closes it. A new `detail` replaces its contents. It is not shown for runs on their own, "Try it now", or with `error`. The window disappears when closed, so also put important results in the tile's `text` and `sub`.
- `say` (since 1.8): when the output of a run from a press or long press has `say`, and the user has placed a pet with "MOD notifications" turned on, the pet says the `say` text as is in a speech bubble and keeps it in its notification history (the tile name is not added; the bubble grows to fit the text and the `sayImage` picture, up to the whole touch screen, and only if it still does not fit is the text made smaller and cut with "…"; it stays for the user's "Speech bubble duration", and touching the bubble closes it without pressing the button under it; it is hidden when "Hide notification text" is on or while streaming if the user chose to hide notifications then). When the pet cannot say it (no pet placed, or "MOD notifications" or "Show speech bubbles" off), the `say` text is shown in the `detail` window instead (added as the line before `detail` if there is one; `sayImage` becomes the window's picture if there is no `detailImage`). If you also return `detail`, the `detail` window opens as well as the pet speaking. For short results the pet should say instead of a small window (such as today's fortune), return only `say`. For a one-liner, around 40 characters is easy to read. You can also write an explanation such as the meaning of a card, but the bigger the bubble, the more buttons on the touch screen it covers, so consider putting long explanations in the `detail` window instead. Nothing is said for runs on their own, "Try it now", or with `error`.
- When notifications overlap: the pet's notifications wait in line and are shown one at a time in the order they came, each for the user's "Speech bubble duration" (if 10 come at once, all 10 are shown in turn; touching the bubble moves to the next one; every notification stays in the history). When the bubble time is set to "no limit", the last one stays until touched, and if others are waiting, the current one is shown for a set time (chosen by the user; 10 seconds by default) before moving on. Because `say` is the result of a press, it does not wait in line: it interrupts the notification being shown and is said at once (the same goes for DisplayDeck's own notifications about the result of a press). The interrupted notification is not lost; it goes back to the front of the line and is shown again after the `say`. A new `say` replaces an earlier `say` at once (for example when dice are rolled in a row). A result from a press is never said later after a delay. The user can change this so that `say` goes to the `detail` window instead of interrupting (only within the set time after another notification started showing, or always).
- Sample: from Dice MOD 1.2.0, rolling 1D6 returns the image of the face that came up (`dice-1.png` to `dice-6.png`) as `icon`.

**Pet gestures (since 2.2)**

- IDs are 1–32 characters long and use lowercase ASCII letters, digits, `_` and `-`. A gesture-only result can omit `text` and `sub`.
- The built-in motion IDs are `sleep`, `sleepy`, `greet`, `petted`, `praise`, `cheer`, `comfort`, `stretch`, `talk`, `hush`, `drag`, `look`, `listen`, `medicine`, `dance`, `umbrella`, `snow`, `onair`, `ring`, `alarm`, `worried`, `think`, `read`, `write`, `search`, `command`. You can also use custom motion IDs installed for the pet.
- Set up a reaction in `Pet.Reactions`, for example `{"Id":"yay","Name":"Celebrate","Motion":"praise","Say":"Well done!","Effect":"confetti","Seconds":3}`. Use its `Id` in the MOD's `reaction` output. `Name`, `Motion`, `Say`, `Sound`, `Effect` and `Seconds` are optional. Set `Speak` to `false` to disable speech for that reaction. Effects are `confetti`, `hearts`, `stars` and `ring`. Looping motions can run for 1–60 seconds (3 by default).
- The pet that reads MOD notices (**Notification readers** in the **Pet** tab; the first pet unless changed, or when the assigned pet is not shown) performs the gesture once after each tap or hold, or when the JSON result changes from the previous scheduled refresh. Changes to formatting or object key order alone count as the same result.
- In the **Pet** tab, **Play pet gestures from MOD results** controls this behavior (`Pet.ModMotion`, on by default). DisplayDeck skips the gesture while the screen is locked to the current page, when the pet is hidden, when the ID is unusable, or when the requested motion has no artwork. The tile displays the result as usual. An unusable `reaction` ID also prevents a fallback to `motion`.
- **Try it now** and `--ai mod-check --run` leave the pet as is. `mod-check --run` includes `motion` and `reaction` in `run.result` and reports IDs that fail the format check in `warnings`.

**Tile images (since 2.0)**

- Use a `.png`, `.jpg` or `.webp` file up to 4 MB. Links, `..` and path separators inside filenames are disallowed. The only permitted prefix is `data/`. Unreadable or invalid images are skipped and the rest of the result is handled as usual.
- On a tile at least two cells wide or tall, the image fills as much of the tile as its aspect ratio allows. The theme color fills any margins, and a small strip at the bottom displays `text` if supplied. A one-cell tile displays its usual icon and text.
- The file's modification time and size are checked on every output. If either changes, the image is reloaded even if the name stays the same. For a graph drawn on each run, write it to `DISPLAYDECK_MOD_DATA` and return a value like `data/graph.png`.
- In 2.0, you can omit both `text` and `sub` when returning `say`, `tileImage` or `actions`. Include `text` to display a result on a 1×1 tile. To avoid an output error in earlier versions, include `text` or `sub` when returning `tileImage` or `actions`.

**Integration actions (since 2.0)**

| Example output | Declaration in mod.json | Action |
|---|---|---|
| `{"type":"openUrl","url":"https://example.org/"}` | `openUrl` | Opens the default browser. HTTP and HTTPS URLs only. At most one per output |
| `{"type":"page","page":2}` | `page` | Goes to a page in the current set, numbered from 1. Use `"next"` or `"prev"` to step between pages and wrap at the ends |
| `{"type":"set","set":"Work","page":1}` | `page` | Switches to the named set and the specified page, numbered from 1 |
| `{"type":"sound","file":"ding.wav"}` | `sound` | Plays a `.wav` file up to 2 MB directly inside the MOD folder, using the tap sound playback and volume. Links and subfolders are disallowed |

- DisplayDeck considers the array in order and handles up to three actions with matching declarations and valid syntax. Missing sets or pages and unreadable sounds are skipped. Undeclared actions are logged. No actions are performed for scheduled (`interval`) or test (`test`) runs, or from output containing an `error`.

**Weather**

| Field | Type | Optional | Meaning |
|---|---|---|---|
| `area` | text | yes | Area name. Cut at 40 characters |
| `weather` | text | * | Weather description (e.g. "Cloudy"). Cut at 40 characters |
| `icon` | text | yes | Weather icon: one of `sun`, `partly` (partly cloudy), `cloud`, `rain`, `snow`, `thunder`, `fog` (lowercase). Any other value or empty means no icon |
| `max` | number | * | High temperature (°C). Rounded to an integer |
| `min` | number | * | Low temperature (°C). Rounded to an integer |
| `pop` | number | yes | Chance of precipitation (%). Rounded to an integer. "—" if missing |
| `now` | number | yes | Current temperature (°C). Rounded to one decimal. Not shown outside -70 to 70 |
| `tomorrow` | boolean | yes | If `true`, shown as tomorrow's forecast (only for the boolean `true`) |
| `error` | text or null | yes | Same as for tiles |

\* At least one of `weather`, `max` and `min` is needed.

- Layout: one line on the clock card such as "Tomorrow Area Weather Now 15.3° (18°/9°) rain 10%", with the attribution (`creditShort`) next to it. The weather tile and weather part show the icon, temperatures, chance of precipitation and attribution.
- A result is shown for up to 12 hours. After that it is no longer shown.

**When something goes wrong** (text shown on screen)

| What happened | Tile | Weather |
|---|---|---|
| JSON cannot be read, a needed field is missing, or nothing was written and the exit code is 0 | "Cannot read the MOD's output" | "Cannot read the weather MOD's output" |
| `error` contains text | That text | That text |
| Nothing was written and the exit code is not 0 | "Exit code N" | Same |
| Time limit exceeded | "Stopped: it did not finish within 15 seconds" | "…within 20 seconds" |
| It cannot be started | "Cannot run: …" | Same |
| MOD not found | "MOD not found (it is not in the mods folder)" | "The weather MOD was not found" |
| Not approved yet | "This MOD has not been approved yet (approve it in the settings to use it)" | "This weather MOD has not been approved yet (approve it in the settings to use it)" |

- If something was written, the exit code is not looked at. Even when something goes wrong, it is best to write JSON with `error` and exit with 0 (the sample MODs do this).
- A tile shows the failure text and changes its frame color. Failures are also written to DisplayDeck's log (`<settings folder>\logs\displaydeck-yyyyMMdd.log`) as "MOD の失敗: <id> <text>".
- For weather, if there is an earlier successful result (within 12 hours), it stays on screen after a failure. If there is none, the failure text is shown in the weather line.

### 8. Safety and approval

- A MOD runs on this PC as an ordinary program with the same rights as the user. DisplayDeck does not sandbox MODs (whatever the user can do with files, the network and other programs, a MOD can do too). In normal use, DisplayDeck runs MODs approved with **Verify and use this MOD** or **Install and use**.
- **The approval screen shows**: name and version, the folder (full path), the file that will run (full path), the hosts (`hosts`, or "-" if none), and "A MOD runs as a program on this PC. Only use MODs from sources you trust." The default button is "No".
- **Integration actions (since 2.0)**: The approval screen also lists actions declared in mod.json under `actions`. DisplayDeck only performs declared actions returned by an approved tile MOD after a press or long press. Changes to mod.json, including new action declarations, require approval again.
- **MODs made by your AI (since 2.2)**: When your AI agent runs `DisplayDeck.exe --ai mod-install <folder>`, the touch screen shows an approval card (name, kind, the file it runs, hosts, the actions it may request, where it goes and the start of the file it runs). DisplayDeck stages a copy in `mods\.ai-mod-stage-…` before showing the card. **Install and use** puts that copy in place and records its approval mark.
- To **test a MOD made by your AI**, use `--ai mod-check <folder>` to check the format. With `--run`, it runs the MOD once, even before touch-screen approval. The script can make network requests and write files during the test. `DISPLAYDECK_MOD_DATA` points to `%TEMP%\displaydeck-mod-test\<id>`.
- **The approval mark**: a SHA-256 hash over every file in the MOD folder (README, images and subfolders included), in name order, covering each relative path, size and content. One line, `<id> <hash>`, is added to `<settings folder>\data\mod-approved.txt`.
- The hash is taken before the approval screen is shown, and that hash is what gets approved (if the contents change while the screen is open, only what was shown is approved).
- **When approval is needed again**: changing, adding, removing or renaming any file in the folder, or changing the id. The MOD will not run until it is approved again (going back to contents that were approved before makes it run again). Changing values in the setting fields does not need re-approval.
  - So a MOD should not write into its own folder (put logs and caches in `DISPLAYDECK_MOD_DATA`).
- **MODs that cannot be used**: more than 200 files, more than 20 MB in total, subfolders deeper than 8 levels, any links, or unreadable files. The message "This MOD cannot be used (…)" appears and it cannot be approved. Leaving `.git` or similar in a folder you are working on makes it easy to go over 200 files.
- The approval mark belongs to this PC only. Wherever you distribute a MOD, each user approves it themselves.
- **What DisplayDeck passes to a MOD** is only the environment variables in section 6 and the ordinary environment variables DisplayDeck inherited. It does not pass the contents of DisplayDeck's settings file, other tiles' settings, or secrets such as the calendar URL or the OBS password (but since a MOD runs with the user's rights, it can read any file the user can).
- Values in the setting fields are stored unencrypted in the settings file (`config\layout.json`) and are included in settings exports.

### 9. Requests to MOD makers

These are requests, not rules.

- Do not send the user's information (file contents, locations, the PC's name, etc.) in ways the user cannot see.
- List every host you connect to in `hosts`, honestly (DisplayDeck does not check `hosts`, so users rely on what you write).
- When using another service (a weather API, etc.), follow its terms, rate limits and attribution rules. Put the attribution in `credit`, `creditShort` and `creditUrl`. Do not use private APIs or other apps' login data (tokens, cookies, etc.).
- Use `DISPLAYDECK_USER_AGENT` for network requests.
- Output one UTF-8 JSON object. Even on failure, write JSON with `error`.
- Finish well within the time limit (15 seconds for tiles, 20 for weather). Give network requests your own short timeout (the sample MODs use 10 seconds).
- Do not repeat the same request over and over (keep results in `DISPLAYDECK_MOD_DATA`, for example). Set a weather MOD's `intervalMinutes` and a tile MOD's `intervalSeconds` to fit the service's limits.
- The same MOD can run more than once at the same time, so write files in `DISPLAYDECK_MOD_DATA` in a way that does not corrupt them.
- Put large data such as lists in a file inside the MOD folder (it may be a compressed zip; Windows PowerShell 5.1 can read it with System.IO.Compression) instead of writing it into the script, and read only what you need on each run. This keeps the script small and fast. Keep within the limits for the whole MOD folder (section 8).
- Use `"cursor": true` only in MODs that use the cursor information (each run reads one pixel of the screen). Do not save or send the cursor information.
- Do not ask for secrets such as passwords or API keys in the setting fields (they are stored and exported unencrypted).
- Show `error` and other text in the user's language by looking at `DISPLAYDECK_LANG` (English if that is not possible).

### 10. Minimal examples

Neither uses the network. Put the folder in mods, then "Refresh list" → choose it → "Verify and use this MOD" → "Try it now" ("Test read" for weather). The .ps1 files use only ASCII, so they work without a BOM.

**Tile: counts up on each press** (`mods\counter\`)

`mod.json`

```json
{
  "id": "counter",
  "kind": "tile",
  "name": "Counter",
  "name_ja": "カウンター",
  "version": "1.0.0",
  "command": "counter.ps1",
  "hosts": [],
  "settings": [
    { "key": "step", "label": "Step", "label_ja": "増やす数", "default": "1" }
  ]
}
```

`counter.ps1`

```powershell
# Counts up each time the tile is pressed. No network.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

$step = 0
if (-not [int]::TryParse($env:DISPLAYDECK_SETTING_STEP.Trim(), [ref]$step)) {
    Out-Json @{ error = 'Step must be a whole number' }
    exit 0
}
$file = Join-Path $env:DISPLAYDECK_MOD_DATA 'count.txt'
$n = 0
if (Test-Path -LiteralPath $file) { $n = [int](Get-Content -LiteralPath $file -Raw) }
$n += $step
Set-Content -LiteralPath $file -Value $n -Encoding ASCII
Out-Json @{ text = [string]$n; sub = 'step ' + $step }
```

**Weather: returns a fixed forecast** (`mods\sample-weather\`)

`mod.json`

```json
{
  "id": "sample-weather",
  "kind": "weather",
  "name": "Sample weather",
  "name_ja": "見本の天気",
  "version": "1.0.0",
  "command": "weather.ps1",
  "intervalMinutes": 60,
  "credit": "Sample data (not real weather)",
  "credit_ja": "見本のデータ（本当の天気ではありません）",
  "creditShort": "Sample",
  "hosts": [],
  "settings": [
    { "key": "area", "label": "Area name", "label_ja": "地域の名前", "default": "Sample City" }
  ]
}
```

`weather.ps1`

```powershell
# Returns a fixed forecast. A real MOD would read a weather service here.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

Out-Json @{
    area = $env:DISPLAYDECK_SETTING_AREA.Trim()
    weather = 'Sunny'
    icon = 'sun'
    max = 18; min = 9; pop = 10; now = 15.3
    tomorrow = $false
    error = $null
}
```

**Sample repositories**

- Dice MOD (tile): https://github.com/willailora/DiceDisplayDeckMOD — an example of reading settings, per-language text, icons and UTF-8 output. It is also included in DisplayDeck's release zip.
- Open-Meteo MOD (weather): https://github.com/willailora/Open-MeteoDisplayDeckMOD — an example of how to make a weather MOD that fetches data over the network (`hosts`, attribution, caching in `DISPLAYDECK_MOD_DATA`, network timeouts). It is not a DisplayDeck feature.

### 11. Versions this specification applies to

- MODs were added in DisplayDeck 1.0.0 (November 2026). Bundling the Dice MOD in the release zip, and also reading the program's mods folder, started in 1.0.0.
- This specification was checked against the 1.8.0 code (including the waiting line and interruption in "When notifications overlap" in section 7). From 1.0.0 to 1.6.0, the rules for mod.json, environment variables and output did not change. What 1.8 added is in the 1.8.0 line below.
- 1.2.0: the default button on the approval screen became "No".
- 1.5.0: icon recoloring was added, but MOD icons are not included (section 4).
- There is no 1.7; what was being built as 1.7 comes together in 1.8 (December 1, 2026). Items that earlier said "since 1.7" are all since 1.8.
- 1.8.0 (released December 2, 2026): `iconTint` (section 4), `intervalSeconds` (sections 3 and 5) and the categories `tags` (section 3) are added to mod.json, `choices` to setting fields (section 3), `hold`, `cursor` and `input` (sections 3 and 5), the environment variables `DISPLAYDECK_TRIGGER`, `DISPLAYDECK_INPUT_<KEY>` and `DISPLAYDECK_CURSOR_*` (section 6), and `icon`, `state`, `progress`, `color`, `colors`, `detail`, `say` and `sayImage` to the tile output (section 7). `input` can also describe two windows (press and long press). A window for importing MODs from a MOD collection is added too (section 2). Older versions of DisplayDeck skip these (the icon keeps its own colors, the tile runs only when pressed, settings are free text fields, `DISPLAYDECK_TRIGGER` is empty, and the result is text only; there is no long press, input window or cursor information).
- 2.0 (Rust edition): Adds `tileImage` and `actions` to tile output and the `actions` declaration to mod.json (sections 3, 7 and 8). Earlier versions skip these fields. Include `text` or `sub` to avoid an output error in earlier versions.
- There is no 2.1; 2.2 follows 2.0.1.
- 2.2: Adds the pet gesture fields `motion` and `reaction` to tile output (section 7), and the `--ai mod-check` and `--ai mod-install` commands for checking and installing a MOD from an AI agent (section 8). Earlier versions skip these fields. Even for a MOD that returns only a gesture, include `text` or `sub` to avoid an output error in earlier versions.
