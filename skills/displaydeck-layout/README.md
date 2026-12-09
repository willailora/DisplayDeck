# DisplayDeck Layout (skill for Codex and Claude Code)

Tell your AI agent which apps you use, and it designs DisplayDeck button sets for them: it reads your current
DisplayDeck layout, writes the sets, checks them, looks at preview images of the pages, and sends them to the
DisplayDeck touch screen. It can also tidy up your existing sets and change the look, the parts and the grid.
Nothing changes until you press **Add** on the touch screen, and the last change can be undone. DisplayDeck itself
has no AI and needs no API key: the agent you already use does the thinking.

よく使うアプリを AI（Codex・Claude Code）に伝えると、DisplayDeck のボタンセットを考えて作ってくれるスキルです。
今の DisplayDeck の配置を読み、セットを書いて確かめ、ページの見本の絵を見て直し、DisplayDeck のタッチ画面に送ります。
今あるセットの整理や、見た目・部品・マス目の変更も頼めます。
タッチ画面で **入れる** を押すまでは何も変わらず、最後に入れたものは戻せます。DisplayDeck 自体は AI を持たず、
API キーも要りません（考えるのは、いつも使っている AI です）。

## Requirements / 必要なもの

- DisplayDeck with the `--ai` commands, running. / `--ai` の命令がある版の DisplayDeck（起動しておく）。
- Codex or Claude Code on the same PC. / 同じ PC の Codex か Claude Code。
- Codex: approve the DisplayDeck commands when Codex asks to run them outside its sandbox (the sandbox cannot reach the DisplayDeck window).
  Codex: DisplayDeck の命令を囲い（サンドボックス）の外で動かしてよいか聞かれたら、許可してください（囲いの中からは DisplayDeck の窓に届きません）。

## Install / 入れ方

Codex:

```
$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/displaydeck-layout
```

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\displaydeck-layout`.
Codex (by hand): copy it to `%USERPROFILE%\.codex\skills\displaydeck-layout`.

Claude Code: このフォルダーを `%USERPROFILE%\.claude\skills\displaydeck-layout` に写します。
Codex（手で入れるとき）: `%USERPROFILE%\.codex\skills\displaydeck-layout` に写します。

## Use / 使い方

```
Make DisplayDeck button sets for Blender and Figma.
Tidy up my DisplayDeck Excel set: the buttons I use most at the top.
Blender と Figma の DisplayDeck のボタンセットを作って。
DisplayDeck の Excel のセットを、よく使うボタンが上に来るように整理して。
```

## What is sent / AI に渡るもの

The agent reads the names of your sets and pages, the grid, the parts, the look and the list of built-in actions
from DisplayDeck, and the preview images it makes (clock, music and PC values in the images are sample values).
To tidy up a set it also reads the set's buttons. In DisplayDeck (Other → Ask an AI) you choose whether it also gets
what the buttons contain (text to type, URLs, arguments, MOD settings; off = marks like `<hidden 1>`), and whether DisplayDeck counts
how often you press each button on this PC (off by default) so the agent can put often used buttons first.
Like everything you do with the agent, this goes to the agent's AI service.

AI には、セットとページの名前・マス目・部品・見た目・同梱の操作の一覧と、見本の絵（時計・曲・PC の値は見本の値）が渡ります。
セットを整理するときは、そのセットのボタンも渡ります。ボタンの中身（送る文・URL・引数・MOD の設定。オフなら `<hidden 1>` のような印）を渡すかと、
押した回数をこの PC で数えるか（既定はオフ）は、DisplayDeck の「その他 → AI に頼む」で選べます。
AI の道具でするほかのことと同じく、それぞれの AI のサービスに送られます。

## License

MIT (see LICENSE).
