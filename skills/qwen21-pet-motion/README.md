# Qwen-Image 2.1 Pet Motion (skill for Claude Code and Codex)

A skill that makes **pet animations** with Qwen-Image 2.1 reference editing in your own ComfyUI. Your AI agent plans the key poses,
ComfyUI edits your character's reference art, and the skill turns the result into a **DisplayDeck motion pack**
(`pack.json` + `motions.webp`) and, optionally, the pet itself (the 9 base rows and extra motions).
Props stay the same between frames, and walking and jumping are posed with stick-figure guides.

ペットの動き（アニメ）を、手元の ComfyUI の Qwen-Image 2.1 の参照編集で作るスキルです。AI エージェントがキーポーズを考え、
ComfyUI が原画を編集し、スキルが **DisplayDeck の動きパック**（`pack.json` と `motions.webp`）と、必要ならペット本体（基本の 9 行と拡張の動き）に
仕上げます。小物はコマをまたいで同じ形に保ち、歩きと跳ぶは棒人間の姿勢図で描きます。

## Read this first / 先にお読みください

- **Model license / モデルの利用条件**
  Please check the original license: https://huggingface.co/Qwen/Qwen-Image-2.1/blob/main/LICENSE
  元のライセンスを確認してください（上のリンク）。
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
  Props can disappear or double, arms can break, left and right can swap. Check every motion yourself and re-roll.
  小物が消える・増える、腕が崩れる、左右が逆になる、などが起こります。出来上がりは 1 動きずつ自分で確かめ、描き直してください。

## Requirements / 必要なもの

- An AI agent that can run commands and look at images: Claude Code or Codex. / コマンドを動かし画像を見られる AI エージェント（Claude Code・Codex）。
- **ComfyUI with native Qwen-Image 2.1 support** (the nodes `TextEncodeQwenImage21` and `QwenImage21Cache`), running on your PC.
  Tested on ComfyUI 0.48.0 with an RTX 3090 (24 GB): about 12–20 seconds per picture.
  Qwen-Image 2.1 に対応した ComfyUI（ComfyUI 0.48.0・RTX 3090 24GB で確かめました。1 枚およそ 12〜20 秒）。
  - Model names the workflow expects (change with `prepare --models`): / ワークフローが使うモデル名（`prepare --models` で変更）:
    `qwen_image_2.1_int8_convrot.safetensors`, `qwen3vl_8b_int8_convrot.safetensors`, `qwen_image_2.1_vae_bf16.safetensors`
- Python 3 with Pillow and NumPy (ComfyUI's own Python has them). / Python 3 と Pillow・NumPy（ComfyUI の Python に入っています）。
- Reference art on a flat green or blue background, 768 × 832. The sibling skill
  [`qwen21-pet-chibi`](../qwen21-pet-chibi/README.md) makes it from an ordinary picture.
  単色（緑か青）の下地の 768 × 832 の原画。普通の絵からは隣の [`qwen21-pet-chibi`](../qwen21-pet-chibi/README.md) で作れます。

## Install / 入れ方

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\qwen21-pet-motion`.
Codex: `$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/qwen21-pet-motion`,
or copy this folder to `%USERPROFILE%\.codex\skills\qwen21-pet-motion`.

Claude Code では、このフォルダーを `%USERPROFILE%\.claude\skills\qwen21-pet-motion` に写します。
Codex では上の `$skill-installer` で入れるか、`%USERPROFILE%\.codex\skills\qwen21-pet-motion` に写します。

## Use / 使い方

```
Use qwen21-pet-motion to make motions for my pet from reference.png: thumbs up, holding a parasol, walking and jumping.
qwen21-pet-motion を使って、reference.png のうちの子の「いいね」「日傘」「歩く」「跳ぶ」を作って。
```

The agent writes a recipe (`examples/example.json` is a sample) and runs `prepare`, `render` and `export` from `scripts/motion.py`.
エージェントがレシピ（見本は `examples/example.json`）を書き、`scripts/motion.py` の `prepare`・`render`・`export` を動かします。
詳しくは [SKILL.md](SKILL.md) と [references/recipe.md](references/recipe.md)。

## License / ライセンス

MIT License (see [LICENSE](LICENSE)) for the files in this folder. The models and ComfyUI belong to their authors
([THIRD-PARTY.md](THIRD-PARTY.md)). This repository contains no character art.
このフォルダーのファイルは MIT ライセンスです（[LICENSE](LICENSE)）。モデルと ComfyUI は、それぞれの作者のものです（[THIRD-PARTY.md](THIRD-PARTY.md)）。
このリポジトリにキャラクターの絵は入っていません。
