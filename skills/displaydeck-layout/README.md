# DisplayDeck Layout (skill for Codex and Claude Code)

Tell your AI agent which apps you use, and it designs DisplayDeck button sets for them: it reads your current
DisplayDeck layout, writes the sets, checks them, looks at preview images of the pages, and sends them to the
DisplayDeck touch screen. Nothing is added until you press **Add** on the touch screen, and the last addition can be
undone. DisplayDeck itself has no AI and needs no API key: the agent you already use does the thinking.

よく使うアプリを AI（Codex・Claude Code）に伝えると、DisplayDeck のボタンセットを考えて作ってくれるスキルです。
今の DisplayDeck の配置を読み、セットを書いて確かめ、ページの見本の絵を見て直し、DisplayDeck のタッチ画面に送ります。
タッチ画面で **入れる** を押すまでは何も足されず、最後に入れたものは戻せます。DisplayDeck 自体は AI を持たず、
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
Blender と Figma の DisplayDeck のボタンセットを作って。
```

## What is sent / AI に渡るもの

The agent reads the names of your sets and pages, the grid, and the list of built-in actions from DisplayDeck, and
the preview images it makes (clock, music and PC values in the images are sample values). Like everything you do with
the agent, this goes to the agent's AI service.

AI には、セットとページの名前・マス目・同梱の操作の一覧と、見本の絵（時計・曲・PC の値は見本の値）が渡ります。
AI の道具でするほかのことと同じく、それぞれの AI のサービスに送られます。

## License

MIT (see LICENSE).
