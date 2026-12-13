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
- `skills/displaydeck-layout/` — a skill for Codex and Claude Code (MIT): tell your AI agent which apps you use and it designs button sets,
  tidies up existing ones, or changes the look. Nothing changes until you press **Add** on the touch screen (DisplayDeck 2.2 or later).
  See [skills/displaydeck-layout/README.md](skills/displaydeck-layout/README.md).
  使うアプリを AI（Codex・Claude Code）に伝えると、ボタンセットを作る・今のセットを整理する・見た目を変えるスキル（MIT ライセンス。DisplayDeck 2.2 以降）。タッチ画面で「入れる」を押すまで何も変わりません。
- `skills/displaydeck-mod/` — a skill for Codex and Claude Code (MIT) that writes a MOD (the small program behind a button), tests it and
  sends it to the touch screen, where you check it and press **Install and use** (DisplayDeck 2.2 or later).
  See [skills/displaydeck-mod/README.md](skills/displaydeck-mod/README.md).
  ボタンの裏で動く MOD を AI に作ってもらうスキル（MIT ライセンス。DisplayDeck 2.2 以降）。タッチ画面で確かめて「入れて使う」を押したときだけ入ります。
- `skills/displaydeck-pet-motion/` — a skill for Codex and Claude Code (MIT) that makes a motion pack for your pet. You compare the current
  motion and the new one on the touch screen before installing (DisplayDeck 2.2 or later).
  See [skills/displaydeck-pet-motion/README.md](skills/displaydeck-pet-motion/README.md). To draw the pictures with Ideogram 4.6 in your own ComfyUI, see `ideogram46-pet-motion` below.
  ペットの新しい動き（動きパック）を AI に作ってもらうスキル（MIT ライセンス。DisplayDeck 2.2 以降）。タッチ画面で今の動きと見比べてから入れます。絵を手元の ComfyUI の Ideogram 4.6 で描くなら、下の `ideogram46-pet-motion` を使います。
- `skills/ideogram46-pet-motion/` — a skill for Claude Code and Codex (MIT, use at your own risk) that makes pet motions (transparent GIF and a
  DisplayDeck motion pack) with Ideogram 4.6 in your own ComfyUI. A strong model (Sonnet 5.5 at xhigh or better) is recommended; the author takes
  no responsibility and every cost is yours. See [skills/ideogram46-pet-motion/README.md](skills/ideogram46-pet-motion/README.md).
  手元の ComfyUI の Ideogram 4.6 で、ペットの動き（透過 GIF と DisplayDeck の動きパック）を作るスキル（MIT ライセンス・自己責任）。
  Sonnet 5.5 の xhigh 程度以上のモデルを推奨します。作者は責任を負わず、費用はすべて自己負担です。
- `skills/ideogram46-pet-chibi/` — the sibling skill (MIT, use at your own risk) that turns an ordinary character picture or a description into
  the pet's full-body standing picture, the starting point for the motions. See [skills/ideogram46-pet-chibi/README.md](skills/ideogram46-pet-chibi/README.md).
  普通のキャラクター絵や文章から、ペットの全身の立ち絵（動きを作る出発点）を作る、隣のスキル（MIT ライセンス・自己責任）。
- `skills/qwen21-pet-motion/` — a skill for Claude Code and Codex (MIT, use at your own risk) that makes pet motions (DisplayDeck motion packs
  and, optionally, the pet's base sprite sheet) with Qwen-Image 2.1 reference editing in your own ComfyUI.
  See [skills/qwen21-pet-motion/README.md](skills/qwen21-pet-motion/README.md).
  手元の ComfyUI の Qwen-Image 2.1 で、ペットの動き（DisplayDeck の動きパック。必要ならペット本体の絵も）を作るスキル（MIT ライセンス・自己責任）。
- `skills/qwen21-pet-chibi/` — the sibling skill that redraws a character picture as the pet's full-body standing picture at the head ratio
  you choose, with Qwen-Image 2.1. See [skills/qwen21-pet-chibi/README.md](skills/qwen21-pet-chibi/README.md).
  キャラクターの絵を、好きな頭身のペットの立ち絵に描き替える隣のスキル（Qwen-Image 2.1）。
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
