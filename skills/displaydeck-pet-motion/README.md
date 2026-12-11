# DisplayDeck Pet Motion (skill for Codex and Claude Code)

Ask your AI agent for a new motion for your DisplayDeck pet - "add a clapping motion", "make the umbrella motion a
different picture" - and it makes a motion pack, checks it with DisplayDeck and sends it to the touch screen. There you
see the current motion and the new one play side by side, and nothing is installed until you press **Install and use**.
DisplayDeck itself has no AI and needs no API key: the agent you already use does the work.

DisplayDeck のペットの新しい動き（「拍手の動きを足して」「傘の動きを別の絵にして」）を AI（Codex・Claude Code）に頼むと、
動きパックを作って DisplayDeck で確かめ、タッチ画面に送ってくれるスキルです。タッチ画面で今の動きと新しい動きが並んで動き、
**入れて使う** を押すまでは何も入りません。DisplayDeck 自体は AI を持たず、API キーも要りません。

- Codex draws the pictures with its image generation. Claude Code and other agents that cannot make pictures arrange
  and resize pictures you give them, then check and install them.
- Codex は画像生成で絵を描きます。絵を作れない Claude Code などは、あなたが用意した絵を並べて大きさをそろえ、確かめて取り込みます。

## Requirements / 必要なもの

- DisplayDeck 2.2 or later (`--ai motion-check` and `--ai motion-install`), running for the install step.
  DisplayDeck 2.2 以降（取り込むときは起動しておく）。
- Codex or Claude Code on the same PC, and Python 3 with Pillow (`pip install pillow`).
  同じ PC の Codex か Claude Code と、Pillow の入った Python 3。
- Codex: approve the DisplayDeck command when Codex asks to run it outside its sandbox.
  Codex: DisplayDeck の命令を囲い（サンドボックス）の外で動かしてよいか聞かれたら、許可してください。

## Install / 入れ方

Codex:

```
$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/displaydeck-pet-motion
```

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\displaydeck-pet-motion`.
Codex (by hand): copy it to `%USERPROFILE%\.codex\skills\displaydeck-pet-motion`.

Claude Code: このフォルダーを `%USERPROFILE%\.claude\skills\displaydeck-pet-motion` に写します。
Codex（手で入れるとき）: `%USERPROFILE%\.codex\skills\displaydeck-pet-motion` に写します。

## Use / 使い方

```
Add a clapping motion to my DisplayDeck pet Lumina.
Make my DisplayDeck pet's umbrella motion a red umbrella.
Turn the frames in .\wave-frames into a DisplayDeck motion called wave.
DisplayDeck のルミナに拍手の動きを足して。
DisplayDeck のペットの傘の動きを、赤い傘の絵にして。
.\wave-frames の絵を、DisplayDeck の wave という動きにして。
```

## Safety / 安全

Only pictures and their definition (pack.json) are installed - no programs. The touch screen shows the pack's name,
author, license and where it goes before you install it. Cancelling leaves no files and no setting changes. Like
everything you do with the agent, your request and the agent's work go to the agent's AI service.

入るのは絵と定義（pack.json）だけで、プログラムは入りません。入れる前に、タッチ画面にパックの名前・作者・利用条件・入れる場所が出ます。
やめたときはファイルも設定も残りません。AI の道具でするほかのことと同じく、頼んだ内容と AI の作業は、それぞれの AI のサービスに送られます。

## License

MIT (see LICENSE).
