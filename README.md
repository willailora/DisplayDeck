# DisplayDeck

Free Windows app that turns a touch monitor into a panel of buttons and PC stats.
Taps never move your mouse cursor or steal focus from the window you are working in.

タッチモニターを、ボタンと PC 情報のパネルにする Windows の無料アプリです。

The app itself is distributed on the download pages below (it is not open source).
アプリはダウンロードページから配布しています（ソースは公開していません）。

- itch.io: https://willlive.itch.io/displaydeck
- BOOTH: https://ailorawill.booth.pm/items/9117668
- Ko-fi: https://ko-fi.com/s/f547e14904

## What is in this repository / このリポジトリにあるもの

- `version.json` — read by DisplayDeck once at startup to tell you about a new version (can be turned off in "About DisplayDeck").
  更新の知らせに使うファイル（「このアプリについて」でオフにできます）。
- `displaydeck-usage/` — a small Claude Code mod (MIT) that hands your Claude usage (5-hour / weekly) to DisplayDeck,
  also while you use the Claude desktop app. See [displaydeck-usage/README.md](displaydeck-usage/README.md).
  Claude の使用量を DisplayDeck に渡す、Claude Code 用の小さな mod（MIT ライセンス）。
- `displaydeck-usage/Antigravity/` — an optional add-on (MIT, use at your own risk) that keeps DisplayDeck's Antigravity card
  up to date while Antigravity CLI is closed: every few minutes you choose (5 or more), it runs your own `agy` once in
  headless mode. See [displaydeck-usage/Antigravity/README.md](displaydeck-usage/Antigravity/README.md).
  Antigravity CLI を開いていないときも、DisplayDeck の Antigravity のカードを新しい値にする任意の部品（MIT ライセンス・自己責任）。
  決めた分（5 分以上）ごとに、この PC の `agy` をヘッドレスモードで 1 回動かします。
- `voices/lumina/` — Lumina's reference voice, for reading notices aloud in her own voice with a voice engine that copies a voice
  (optional; DisplayDeck reads with Windows voices without it). See [voices/lumina/README.md](voices/lumina/README.md).
  同梱のペット「ルミナ」の参照音声。声をまねるエンジンで、ルミナの声で知らせを読みます（任意。無くても Windows の声で読めます）。
- `skills/displaydeck-pet-extra/` — a Codex skill (MIT) that draws extended motions (sleep, talk, petted, umbrella, AI work and more)
  for your own pet, matched to its current spritesheet (DisplayDeck 2.0.1 or later). See [skills/displaydeck-pet-extra/README.md](skills/displaydeck-pet-extra/README.md).
  自分のペットに「拡張の動き」（眠る・喋る・撫でられる・傘・AI の作業など）を描き足す Codex のスキル（MIT ライセンス。DisplayDeck 2.0.1 以降）。
- `skills/ideogram46-pet-motion/` — a skill for Claude Code and Codex (MIT, use at your own risk) that makes pet motions (transparent GIF and a
  DisplayDeck motion pack) with Ideogram 4.6 in your own ComfyUI. A strong model (Sonnet 5.5 at xhigh or better) is recommended; the author takes
  no responsibility and every cost is yours. See [skills/ideogram46-pet-motion/README.md](skills/ideogram46-pet-motion/README.md).
  手元の ComfyUI の Ideogram 4.6 で、ペットの動き（透過 GIF と DisplayDeck の動きパック）を作るスキル（MIT ライセンス・自己責任）。
  Sonnet 5.5 の xhigh 程度以上のモデルを推奨します。作者は責任を負わず、費用はすべて自己負担です。
- `skills/ideogram46-pet-chibi/` — the sibling skill (MIT, use at your own risk) that turns an ordinary character picture or a description into
  the pet's full-body standing picture, the starting point for the motions. See [skills/ideogram46-pet-chibi/README.md](skills/ideogram46-pet-chibi/README.md).
  普通のキャラクター絵や文章から、ペットの全身の立ち絵（動きを作る出発点）を作る、隣のスキル（MIT ライセンス・自己責任）。
- `lang/` — the screen-text template (`en.json`) and how to add your own language. See [lang/README.md](lang/README.md).
  画面の文字のひな形と、言語の増やし方（MIT ライセンス）。
- `MOD-SPEC.md` — how to make a DisplayDeck MOD (an add-on tile or weather source): mod.json, environment variables, output, icons. A working sample is the [Dice MOD](https://github.com/willailora/DiceDisplayDeckMOD).
  DisplayDeck の MOD（タイル・天気の取り先を足す追加の機能）の作り方の仕様書。見本は [ダイス MOD](https://github.com/willailora/DiceDisplayDeckMOD)。

Install the mod in a terminal Claude Code session / mod の入れ方（ターミナル版の Claude Code で）:

```
/plugin install displaydeck-usage --marketplace willailora/DisplayDeck
```

It works in sessions opened after you install it; close and reopen sessions that were already open.
入れたあとに開いたセッションで動きます。開いていたセッションは一度閉じて開き直してください。
