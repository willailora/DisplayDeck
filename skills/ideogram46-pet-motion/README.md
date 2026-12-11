# Ideogram 4.6 Pet Motion (skill for Claude Code and Codex)

A skill that makes **pet animations** with Ideogram 4.6 running in your own ComfyUI. Your AI agent plans the key poses and the
timing, ComfyUI redraws your character from the same reference art for every pose, and the skill turns the result into a
transparent GIF and a **DisplayDeck motion pack** (`pack.json` + `motions.webp`).

ペットの動き（アニメ）を、手元の ComfyUI で動かす Ideogram 4.6 で作るスキルです。AI エージェントがキーポーズと間（ま）を考え、
ComfyUI が同じ原画から各ポーズを描き直し、スキルが透過 GIF と **DisplayDeck の動きパック**（`pack.json` と `motions.webp`）に仕上げます。

## Read this first / 先にお読みください

- **Use a strong model. / 強いモデルで使ってください。**
  Sonnet 5.5 at xhigh effort or better is recommended. With smaller models such as Haiku 5.5 or Luna 6.0 Max the work often
  fails and can be useless.
  Sonnet 5.5 の xhigh 程度以上のモデルでの使用を推奨します。Haiku 5.5 や Luna 6.0 Max などでは失敗が多く、使い物にならないことがあります。
- **No responsibility, your own cost. / 責任は負いません・費用は自己負担です。**
  The author takes **no responsibility whatsoever** if you cannot make the motion you wanted, or if anything else goes wrong.
  **Every cost of trying is yours**: tokens, API usage, electricity, GPU, your time and anything else.
  動きが作れなかった場合も、そのほか何が起きた場合も、作者は**一切の責任を負いません**。試すのにかかった費用
  （トークン・API の使用量・電気代・GPU・時間など）は**すべて利用者の自己負担**です。
- **As is, without warranty. / 無保証です。**
  This skill is provided as is (MIT License). Results vary: arms can break, left and right can swap, a prop can float.
  Plan to re-roll poses and to check every motion yourself.
  このスキルは現状のまま提供します（MIT ライセンス）。腕が崩れる・左右が逆になる・小物が浮く、などが起こり得ます。
  ポーズの描き直しと、出来上がりの確認は自分で行ってください。
- **Other people's terms apply. / ほかの権利・規約は利用者が確認してください。**
  Ideogram 4.6, the community conversions, the text encoder and the VAE each have their own terms. This repository contains
  none of the model files. Read them yourself and use the results at your own risk. See [THIRD-PARTY.md](THIRD-PARTY.md).
  You are also responsible for the rights to the character art you feed in.
  Ideogram 4.6・変換版のモデル・文章エンコーダー・VAE には、それぞれの規約があります。このリポジトリにモデルのファイルは入っていません。
  規約は自分で確認し、自己責任で使ってください。入れる原画の権利も利用者の責任です。詳しくは [THIRD-PARTY.md](THIRD-PARTY.md)。

## Requirements / 必要なもの

- An AI agent that can run commands and look at images: Claude Code or Codex. / コマンドを動かし画像を見られる AI エージェント（Claude Code・Codex）。
- **ComfyUI with native Ideogram 4.6 support** and the models it needs, running on your PC (tested on ComfyUI 0.48.0 and an RTX 3090 with 24 GB;
  a 1024 × 1024 Turbo edit measured a VRAM peak of about 17.5 GB there).
  Ideogram 4.6 に対応した ComfyUI と必要なモデル（ComfyUI 0.48.0・RTX 3090 24GB で確かめました。そこで測った Turbo・1024 × 1024 の編集の VRAM のピークは約 17.5GB）。
  - The workflow expects these loader names (change them per recipe with `"models"`, see [references/recipe.md](references/recipe.md)):
    ワークフローが使うローダーの名前です（レシピの `"models"` で変えられます）。
    `Ideogram-4.6\ideogram_4.6_int8_convrot_gptq.safetensors`, `qwen3vl_8b_int8_convrot.safetensors`,
    `flux2-vae.safetensors`, `Ideogram-4.6\ideogram46_magic_prompt_bf16.safetensors`
- **ComfyUI's own template, once. / ComfyUI のテンプレートを 1 回だけ。**
  This skill does not ship it. In ComfyUI open the template **Ideogram 4.6 Image Edit** (`image_ideogram_4_6_image_edit`),
  export the workflow as JSON and save it as `runtime/sources/image_ideogram_4_6_image_edit.json`. Without it `prepare` stops and tells you where.
  テンプレートは同梱していません。ComfyUI でテンプレート **Ideogram 4.6 Image Edit**（`image_ideogram_4_6_image_edit`）を開き、
  ワークフローを JSON でエクスポートして `runtime/sources/image_ideogram_4_6_image_edit.json` に保存してください。無いと `prepare` が止まり、場所を案内します。
- Python 3 with Pillow and NumPy (ComfyUI's own Python has them). / Python 3 と Pillow・NumPy（ComfyUI の Python に入っています）。
- Reference art of your character on a flat blue or green background, 768 × 832. The sibling skill
  [`ideogram46-pet-chibi`](../ideogram46-pet-chibi/README.md) makes it from an ordinary picture or a description.
  単色（青か緑）の背景の、768 × 832 のキャラクターの原画。普通の絵や文章から作るには、隣の [`ideogram46-pet-chibi`](../ideogram46-pet-chibi/README.md) を使います。

## Install / 入れ方

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\ideogram46-pet-motion`.
Codex: `$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/ideogram46-pet-motion`,
or copy this folder to `%USERPROFILE%\.codex\skills\ideogram46-pet-motion`.

Claude Code では、このフォルダーを `%USERPROFILE%\.claude\skills\ideogram46-pet-motion` に写します。
Codex では上の `$skill-installer` で入れるか、`%USERPROFILE%\.codex\skills\ideogram46-pet-motion` に写します。

## Use / 使い方

```
Use ideogram46-pet-motion to make a motion for my pet: she closes her eyes and smiles. Show me the GIF made from the real pack.
ideogram46-pet-motion を使って、うちの子が目を閉じて微笑む動きを作って。実際のパックから作った GIF も見せて。
```

The agent writes a recipe (`examples/hikari-smile.json` is a sample), then runs three steps from `scripts/motion.py`:
`prepare` (workflow), `render` (sends it to the running ComfyUI) and `export` (pack + preview GIF, with checks).
You compare the GIF, ask for fixes, and import the finished pack in DisplayDeck's settings (**Pet → Motion packs**, DisplayDeck 2.2 or later).
Details for the agent are in [SKILL.md](SKILL.md); the recipe format and what we learned about wording poses are in
[references/recipe.md](references/recipe.md); which motion shows when in DisplayDeck is in [references/motions.md](references/motions.md).

エージェントがレシピ（見本は `examples/hikari-smile.json`）を書き、`scripts/motion.py` の 3 段階（`prepare`＝ワークフロー作り、
`render`＝動いている ComfyUI に投入、`export`＝パックとプレビュー GIF の書き出しと検査）を動かします。GIF を見比べ、直しを頼み、
出来たパックは DisplayDeck の設定（**ペット → 動きパック**。DisplayDeck 2.2 以降）で取り込みます。エージェント向けの手順は
[SKILL.md](SKILL.md)、レシピの形とポーズの書き方の実績は [references/recipe.md](references/recipe.md)、DisplayDeck でどの動きがいつ出るかは
[references/motions.md](references/motions.md) にあります。

## What is in this folder / 中身

- `SKILL.md` — the instructions for the agent. / エージェント向けの手順書。
- `scripts/motion.py` — `prepare`, `render`, `export`. / 3 段階の道具。
- `runtime/` — workflow builder, key-colour fringe remover (`despill.py`), pack writer. / ワークフロー作成・背景色の縁取り除去・パック書き出し。
- `references/` — recipe format and the motion list. / レシピの仕様と動きの一覧。
- `examples/hikari-smile.json` — a sample recipe. / 見本のレシピ。

## Characters / キャラクター

The pets in the examples (Lumina, Sana, Hikari) are given away free of charge on the DisplayDeck download pages (see the
[top README](../../README.md)). This repository contains no character art; bring your own.
見本に出てくるペット（ルミナ・サナ・ヒカリ）は、DisplayDeck の配布ページで無償配布します（[トップの README](../../README.md) を見てください）。
このリポジトリにキャラクターの絵は入っていません。自分の原画を使ってください。

## License / ライセンス

MIT License (see [LICENSE](LICENSE)) for the files in this folder. The models, ComfyUI and its templates belong to their authors
([THIRD-PARTY.md](THIRD-PARTY.md)).
このフォルダーのファイルは MIT ライセンスです（[LICENSE](LICENSE)）。モデル・ComfyUI・そのテンプレートは、それぞれの作者のものです（[THIRD-PARTY.md](THIRD-PARTY.md)）。
