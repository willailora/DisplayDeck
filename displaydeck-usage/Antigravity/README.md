# DisplayDeck — Antigravity usage add-on (optional, use at your own risk)

An optional add-on that keeps the Antigravity card of [DisplayDeck](https://github.com/willailora/DisplayDeck) up to date
**even while Antigravity CLI is closed** (including what you used in the Antigravity IDE or app).
Every few minutes you choose (5 or more), it runs Antigravity CLI on your PC once in headless mode, without a window.

DisplayDeck の Antigravity のカードを、**Antigravity CLI を開いていないときも**新しい値にする、任意の部品です
（Antigravity の IDE・アプリで使った分も入ります）。決めた分（5 分以上）ごとに、この PC の Antigravity CLI を窓を出さずに 1 回動かします。

> DisplayDeck itself never runs `agy`. Without this add-on, DisplayDeck still shows Antigravity usage while you use the CLI,
> through the CLI's official status line ("Other settings → Usage, language and more → Install status line").
>
> DisplayDeck 本体は `agy` を動かしません。この部品が無くても、Antigravity CLI を使っている間は、CLI の公式のステータスライン
> （「その他の設定 → 使用枠・言語・その他 → ステータスラインを入れる」）から使用枠が届きます。

## Please read first / はじめにお読みください

- This add-on runs `agy -p /usage --output-format json` (headless mode of the unmodified Antigravity CLI).
  Since Antigravity CLI 1.1.11, `/usage` is answered by the CLI itself: no model and no tokens are used.
  agy gets the limits with its own sign-in; this add-on never reads your sign-in data (OAuth tokens and so on).
  Older agy sends `/usage` to the model as an ordinary prompt; if the add-on sees that answer, it turns its task off after that one run.
- **Check the Antigravity terms yourself before you use it.** This add-on is not made by Google. It may stop working
  when Antigravity CLI changes. **Use it at your own risk: the author takes no responsibility for anything that happens
  from using it.**

- この部品は `agy -p /usage --output-format json`（改変していない Antigravity CLI のヘッドレスモード）を動かします。
  Antigravity CLI 1.1.11 以降では `/usage` に CLI 自身が答えるので、モデルもトークンも使いません。
  agy は自分のログインで使用枠を取ります。この部品はログイン情報（OAuth トークンなど）を読みません。
  それより前の agy は `/usage` をふつうの依頼としてモデルに送ります。その答えが返ってきたら、部品はその 1 回でタスクを止めます。
- **使う前に、Antigravity の利用規約をご自身で確かめてください。** この部品は Google のものではありません。
  Antigravity CLI の仕様が変わると動かなくなることがあります。**使って起きたことについて、作者は一切の責任を負いません（自己責任でお使いください）。**

## What it does / していること

1. `install.cmd` registers a task in Windows Task Scheduler: **DisplayDeck Antigravity usage**
   (runs only while you are signed in to Windows, with normal rights).
2. Every N minutes (and 1 minute after you sign in), the task runs `poll.ps1` with no window
   (`conhost.exe --headless`). It does nothing while DisplayDeck is not running.
3. `poll.ps1` runs `agy -p /usage --output-format json` once. Only for this run, agy's own auto-update is turned off
   (`AGY_CLI_DISABLE_AUTO_UPDATE=true`; your agy in a terminal keeps updating itself as usual).
4. From the output, only the limits (id, remaining fraction, reset time) are written to
   `%USERPROFILE%\.displaydeck\antigravity-cli-usage.json`. DisplayDeck reads this file within a few seconds.
   The result of the last run is in `%USERPROFILE%\.displaydeck\antigravity\last-run.txt`.

1. `install.cmd` が Windows のタスクスケジューラに **DisplayDeck Antigravity usage** を登録します（Windows にサインインしている間だけ、通常の権限で動きます）。
2. N 分ごと（とサインインの 1 分後）に、窓を出さずに `poll.ps1` を動かします（`conhost.exe --headless`）。DisplayDeck が動いていないときは何もしません。
3. `poll.ps1` が `agy -p /usage --output-format json` を 1 回動かします。このときだけ agy の自動更新を止めます
   （`AGY_CLI_DISABLE_AUTO_UPDATE=true`。ターミナルで使う agy はいつもどおり更新されます）。
4. 出力のうち使用枠（枠の名前・残りの割合・リセットの時刻）だけを `%USERPROFILE%\.displaydeck\antigravity-cli-usage.json` に書きます。
   DisplayDeck は数秒のうちにこのファイルを読みます。最後の結果は `%USERPROFILE%\.displaydeck\antigravity\last-run.txt` にあります。

## Requirements / 必要なもの

- Windows 10 (1809 or later) or Windows 11
- DisplayDeck 1.8.0 or later, with the Antigravity card placed
- Antigravity CLI (`agy`) 1.1.11 or later, installed and signed in (update with `agy update`)
  / Antigravity CLI（`agy`）1.1.11 以降を入れてログインしておくこと（更新は `agy update`）

## Install / 入れ方

1. Download this repository: **Code → Download ZIP** on
   [github.com/willailora/DisplayDeck](https://github.com/willailora/DisplayDeck), and extract it.
   リポジトリを ZIP でダウンロード（**Code → Download ZIP**）して展開します。
2. Open `displaydeck-usage\Antigravity` and double-click **`install.cmd`**.
   If Windows shows a security warning for a downloaded file, choose **Run**.
   `displaydeck-usage\Antigravity` の **`install.cmd`** をダブルクリックします。ダウンロードしたファイルの警告が出たら「実行」を選びます。
3. Read the notice, enter how often to check (in minutes, a whole number of **5 or more**, up to 44640 = 31 days,
   the longest Task Scheduler repeats; just Enter for 30), and answer `y` to agree. It runs once right away and shows the result.
   説明を読み、何分ごとに確かめるか（**5 以上**の整数。タスクスケジューラが繰り返せる 44640 分＝31 日まで。Enter だけなら 30）を入れ、
   同意するなら `y` を入れます。すぐに 1 回動かして結果を出します。

`poll.ps1` is copied to `%USERPROFILE%\.displaydeck\antigravity\`, so you can delete the downloaded folder afterwards.
From PowerShell you can also run: `powershell -ExecutionPolicy Bypass -File install.ps1 -Minutes 15 -AcceptRisk`

`poll.ps1` は `%USERPROFILE%\.displaydeck\antigravity\` に写すので、ダウンロードしたフォルダーはあとで消してかまいません。

**Change the interval / 間隔を変える:** run `install.cmd` again. / `install.cmd` をもう一度動かします。

**Choose the interval sensibly / 間隔の目安:** each run starts Antigravity CLI once and asks Google for your limits.
A longer interval (for example 15–30 minutes) is gentler on your PC and on the service.
1 回ごとに Antigravity CLI を起動して Google に使用枠を問い合わせます。間隔を長め（15〜30 分など）にすると、PC にもサービスにもやさしくなります。

## Uninstall / 外し方

Double-click **`uninstall.cmd`**. It removes the task, `%USERPROFILE%\.displaydeck\antigravity\` and
`%USERPROFILE%\.displaydeck\antigravity-cli-usage.json`. The DisplayDeck card keeps the last values it received.

**`uninstall.cmd`** をダブルクリックします。タスクと `%USERPROFILE%\.displaydeck\antigravity\`・`%USERPROFILE%\.displaydeck\antigravity-cli-usage.json` を消します。
DisplayDeck のカードには、最後に届いた値が残ります。

If you remove DisplayDeck, also run `uninstall.cmd` (while DisplayDeck is gone the task only checks that it is not running and stops).
DisplayDeck を消すときは、`uninstall.cmd` も動かしてください（DisplayDeck が無い間、タスクは動いていないことを確かめて止まるだけです）。

## Files / 中身

| File | What it is |
|---|---|
| `install.cmd` / `install.ps1` | Shows the notice, asks the interval, copies `poll.ps1` and registers the task |
| `poll.ps1` | Runs `agy -p /usage` once and writes the limits for DisplayDeck |
| `uninstall.cmd` / `uninstall.ps1` | Removes the task and the files above |

## License

MIT (see [../LICENSE](../LICENSE)). DisplayDeck itself is distributed separately and is not open source.
