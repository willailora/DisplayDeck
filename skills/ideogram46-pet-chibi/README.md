# Ideogram 4.6 Pet Chibi (skill for Claude Code and Codex)

A skill that makes a **full-body standing picture of a pet** (a short-bodied "chibi" figure) from an ordinary character picture
or from a text description, with Ideogram 4.6 running in your own ComfyUI. You choose the head height and the face width,
and you can remove props such as a bag. It writes a transparent PNG and a flat-background reference picture that the sibling
skill [`ideogram46-pet-motion`](../ideogram46-pet-motion/README.md) uses to make motions.

普通のキャラクター絵、または文章から、手元の ComfyUI の Ideogram 4.6 で**ペットの全身の立ち絵**（頭の大きなデフォルメ）を作るスキルです。
頭の高さと顔の幅を選べ、バッグなどの持ち物を外せます。透過 PNG と、隣の [`ideogram46-pet-motion`](../ideogram46-pet-motion/README.md) が
動きを作るときに使う単色背景の原画を書き出します。

## Read this first / 先にお読みください

- **Use a strong model. / 強いモデルで使ってください。**
  Sonnet 5.5 at xhigh effort or better is recommended. With smaller models such as Haiku 5.5 or Luna 6.0 Max the work often
  fails and can be useless.
  Sonnet 5.5 の xhigh 程度以上のモデルでの使用を推奨します。Haiku 5.5 や Luna 6.0 Max などでは失敗が多く、使い物にならないことがあります。
- **No responsibility, your own cost. / 責任は負いません・費用は自己負担です。**
  The author takes **no responsibility whatsoever** if you cannot make the picture you wanted, or if anything else goes wrong.
  **Every cost of trying is yours**: tokens, API usage, electricity, GPU, your time and anything else.
  絵が作れなかった場合も、そのほか何が起きた場合も、作者は**一切の責任を負いません**。試すのにかかった費用
  （トークン・API の使用量・電気代・GPU・時間など）は**すべて利用者の自己負担**です。
- **As is, without warranty. / 無保証です。**
  Provided as is (MIT License). Faces, hands and props can come out wrong; check every result yourself.
  現状のまま提供します（MIT ライセンス）。顔・手・小物が崩れることがあります。出来上がりは自分で確認してください。
- **Other people's terms apply. / ほかの権利・規約は利用者が確認してください。**
  Ideogram 4.6 and the other models have their own terms, and this repository contains none of the model files.
  You are also responsible for the rights to the picture you feed in. See [THIRD-PARTY.md](THIRD-PARTY.md).
  Ideogram 4.6 などのモデルにはそれぞれの規約があり、このリポジトリにモデルのファイルは入っていません。入れる絵の権利も利用者の責任です。
  詳しくは [THIRD-PARTY.md](THIRD-PARTY.md)。

## Requirements / 必要なもの

- An AI agent that can run commands and look at images: Claude Code or Codex. / コマンドを動かし画像を見られる AI エージェント（Claude Code・Codex）。
- ComfyUI with native Ideogram 4.6 support and its models (tested on ComfyUI 0.48.0 and an RTX 3090 with 24 GB, about 25 seconds per picture).
  The model names the workflows expect are listed in the [motion skill's README](../ideogram46-pet-motion/README.md);
  `prepare --models` changes them.
  Ideogram 4.6 に対応した ComfyUI とモデル（ComfyUI 0.48.0・RTX 3090 24GB で確かめました。1 枚およそ 25 秒）。ワークフローが使うモデル名は
  [モーション側の README](../ideogram46-pet-motion/README.md) にあり、`prepare --models` で変えられます。
- Python 3 with Pillow (ComfyUI's own Python has it). / Python 3 と Pillow（ComfyUI の Python に入っています）。
- Unlike the motion skill, the workflows (`templates/`) are included, so no template export is needed.
  モーション側と違い、ワークフロー（`templates/`）を同梱しているので、テンプレートのエクスポートは要りません。

## Install / 入れ方

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\ideogram46-pet-chibi`.
Codex: `$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/ideogram46-pet-chibi`,
or copy this folder to `%USERPROFILE%\.codex\skills\ideogram46-pet-chibi`.

Claude Code では、このフォルダーを `%USERPROFILE%\.claude\skills\ideogram46-pet-chibi` に写します。
Codex では上の `$skill-installer` で入れるか、`%USERPROFILE%\.codex\skills\ideogram46-pet-chibi` に写します。

## Use / 使い方

```
Use ideogram46-pet-chibi to turn this character picture into a pet standing picture (head 24%, face 75%), without the bag.
ideogram46-pet-chibi を使って、この絵をペットの立ち絵にして（頭 24%・顔 75%）。バッグは外して。
```

The agent runs `scripts/chibi.py` in three steps: `prepare`, `render` (sends it to the running ComfyUI) and `export`.
The steps, the body-proportion table and the hand-over to the motion skill are in [SKILL.md](SKILL.md).
エージェントが `scripts/chibi.py` の 3 段階（`prepare`・`render`＝動いている ComfyUI に投入・`export`）を動かします。
手順・体型の表・モーション側への引き渡しは [SKILL.md](SKILL.md) にあります。

## What is in this folder / 中身

- `SKILL.md` — the instructions for the agent. / エージェント向けの手順書。
- `scripts/chibi.py` — `prepare`, `render`, `export`. / 3 段階の道具。
- `templates/` — the ComfyUI workflows for picture-based and text-based creation (screen and API versions). / 絵から・文章から作る ComfyUI のワークフロー（画面用と API 用）。

## License / ライセンス

MIT License (see [LICENSE](LICENSE)) for the files in this folder. The models, ComfyUI and the templates the workflows were adapted from
belong to their authors ([THIRD-PARTY.md](THIRD-PARTY.md)).
このフォルダーのファイルは MIT ライセンスです（[LICENSE](LICENSE)）。モデル・ComfyUI・ワークフローの元にしたテンプレートは、それぞれの作者のものです（[THIRD-PARTY.md](THIRD-PARTY.md)）。
