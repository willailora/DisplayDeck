# Qwen-Image 2.1 Pet Chibi (skill for Claude Code and Codex)

A skill that redraws an ordinary character picture as a **pet's full-body standing picture** at the head-to-body ratio you choose,
with Qwen-Image 2.1 reference editing in your own ComfyUI. It writes a transparent PNG and a flat-background reference picture
that the sibling skill [`qwen21-pet-motion`](../qwen21-pet-motion/README.md) uses to make motions.

普通のキャラクター絵を、手元の ComfyUI の Qwen-Image 2.1 の参照編集で、好きな頭身の**ペットの全身の立ち絵**に描き替えるスキルです。
透過 PNG と、隣の [`qwen21-pet-motion`](../qwen21-pet-motion/README.md) が動きを作るときに使う単色背景の原画を書き出します。

## Read this first / 先にお読みください

- **Model license / モデルの利用条件**
  Please check the original license: https://huggingface.co/Qwen/Qwen-Image-2.1/blob/main/LICENSE
  元のライセンスを確認してください（上のリンク）。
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
  Faces, hands and props can come out wrong; check every result yourself. You are responsible for the rights to the picture you feed in.
  顔・手・小物が崩れることがあります。出来上がりは自分で確認してください。入れる絵の権利は利用者の責任です。

## Requirements / 必要なもの

- Claude Code or Codex. / Claude Code か Codex。
- ComfyUI with native Qwen-Image 2.1 support and its models (tested on ComfyUI 0.48.0, RTX 3090 24 GB).
  Model names: see the [motion skill's README](../qwen21-pet-motion/README.md); `prepare --models` changes them.
  Qwen-Image 2.1 に対応した ComfyUI とモデル。モデル名は[動きの側の README](../qwen21-pet-motion/README.md) にあり、`prepare --models` で変えられます。
- Python 3 with Pillow and NumPy. / Python 3 と Pillow・NumPy。

## Install / 入れ方

Claude Code: copy this folder to `%USERPROFILE%\.claude\skills\qwen21-pet-chibi`.
Codex: `$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/qwen21-pet-chibi`,
or copy this folder to `%USERPROFILE%\.codex\skills\qwen21-pet-chibi`.

Claude Code では、このフォルダーを `%USERPROFILE%\.claude\skills\qwen21-pet-chibi` に写します。
Codex では上の `$skill-installer` で入れるか、`%USERPROFILE%\.codex\skills\qwen21-pet-chibi` に写します。

## Use / 使い方

```
Use qwen21-pet-chibi to turn this character picture into a 6-head pet standing picture, without the bag.
qwen21-pet-chibi を使って、この絵を 6 頭身のペットの立ち絵にして。バッグは外して。
```

## License / ライセンス

MIT License (see [LICENSE](LICENSE)) for the files in this folder. The models and ComfyUI belong to their authors
([THIRD-PARTY.md](THIRD-PARTY.md)). This repository contains no character art.
このフォルダーのファイルは MIT ライセンスです（[LICENSE](LICENSE)）。モデルと ComfyUI は、それぞれの作者のものです（[THIRD-PARTY.md](THIRD-PARTY.md)）。
このリポジトリにキャラクターの絵は入っていません。
