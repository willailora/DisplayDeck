# DisplayDeck MOD (skill for Codex and Claude Code)

Tell your AI agent what a DisplayDeck button should show or do, and it writes a MOD for it - the small program behind
a button - runs it once the way DisplayDeck does, fixes it, and sends it to the DisplayDeck touch screen. Nothing is
installed until you check it there and press **Install and use**. DisplayDeck itself has no AI and needs no API key:
the agent you already use does the work.

DisplayDeck のボタンに何を出したいか・何をさせたいかを AI（Codex・Claude Code）に伝えると、そのボタンの裏で動く
小さなプログラム（MOD）を書いてくれるスキルです。DisplayDeck と同じ動かし方で 1 回試して直し、DisplayDeck のタッチ画面に送ります。
タッチ画面で中身を確かめて **入れて使う** を押すまでは何も入りません。DisplayDeck 自体は AI を持たず、API キーも要りません。

## Requirements / 必要なもの

- DisplayDeck with the `--ai mod-check` and `--ai mod-install` commands (2.2 or later), running.
  `--ai mod-check` と `--ai mod-install` のある DisplayDeck（2.2 以降。起動しておく）。
- Codex or Claude Code on the same PC. / 同じ PC の Codex か Claude Code。
- Codex: approve the DisplayDeck commands when Codex asks to run them outside its sandbox.
  Codex: DisplayDeck の命令を囲い（サンドボックス）の外で動かしてよいか聞かれたら、許可してください。

## Install / 入れ方

Codex:

```
$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/displaydeck-mod
```

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\displaydeck-mod`.
Codex (by hand): copy it to `%USERPROFILE%\.codex\skills\displaydeck-mod`.

Claude Code: このフォルダーを `%USERPROFILE%\.claude\skills\displaydeck-mod` に写します。
Codex（手で入れるとき）: `%USERPROFILE%\.codex\skills\displaydeck-mod` に写します。

## Use / 使い方

```
Make a DisplayDeck button that shows how much space is left on drive C.
Make a DisplayDeck tile that flips a coin and has my pet say the result.
C ドライブの空き容量を出す DisplayDeck のボタンを作って。
コインを投げて、結果をペットに言わせる DisplayDeck のボタンを作って。
```

## Safety / 安全

A MOD runs on your PC as a program with your permissions. The touch screen shows what the MOD runs, the hosts it says
it connects to, the actions it may ask DisplayDeck for, where it is installed and the start of its script. Install
only what you understand. Like everything you do with the agent, your request and the agent's work go to the agent's
AI service.

MOD はこの PC のプログラムとして、あなたと同じ権限で動きます。タッチ画面には、動かすファイル・通信先（MOD が書いたもの）・
DisplayDeck に頼める動作・入れる場所・動かすファイルの頭が出ます。分かるものだけ入れてください。
AI の道具でするほかのことと同じく、頼んだ内容と AI の作業は、それぞれの AI のサービスに送られます。

## License

MIT (see LICENSE).
