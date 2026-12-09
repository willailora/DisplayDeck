# DisplayDeck Pet Extra (Codex skill)

A Codex skill that draws **extended motions** for a DisplayDeck pet: up to 25 extra animation rows such as sleeping,
talking, being patted, cheering, holding an umbrella, and thinking, reading, writing, searching or running commands
while an AI agent works. It writes `extra.png` and `extra.json` into the pet folder and leaves the pet's own
`pet.json` and spritesheet untouched. DisplayDeck 2.0.1 or later uses them; other apps keep working as before.

DisplayDeck のペットに「拡張の動き」を足す Codex のスキルです。眠る・喋る・撫でられる・応援する・傘をさす、
AI が作業している間の考える・読む・書く・探す・コマンドを動かす、など最大 25 の動きを描き、ペットのフォルダーに
`extra.png` と `extra.json` を書きます。ペットの `pet.json` と今の絵は変えません。DisplayDeck 2.0.1 以降で使えます。

The bundled pet Lumina already has extended motions. Use this skill for your own pets.
同梱のルミナには拡張の動きが入っています。このスキルは、自分のペットに動きを足すときに使います。

## Requirements / 必要なもの

- Codex with image generation (`$imagegen`) and the `hatch-pet` skill. Generating 25 rows uses your own Codex usage.
  画像を作れる Codex と、`hatch-pet` のスキル。25 行を作るには、それなりの使用量を使います。
- Python 3 with Pillow. / Python 3 と Pillow。
- A pet folder (`pet.json` and its spritesheet, the Codex pet format). In DisplayDeck it is in `pets\` next to `config\`.
  ペットのフォルダー（Codex のペットと同じ形）。DisplayDeck では `config\` の隣の `pets\` の中です。

## Install / 入れ方

Ask Codex / Codex に頼みます:

```
$skill-installer install https://github.com/willailora/DisplayDeck/tree/main/skills/displaydeck-pet-extra
```

Or copy this folder to `%USERPROFILE%\.codex\skills\displaydeck-pet-extra`.
または、このフォルダーを `%USERPROFILE%\.codex\skills\displaydeck-pet-extra` に写します。

## Use / 使い方

```
$displaydeck-pet-extra Add extended motions to my pet at <pet folder>.
```

Codex measures the pet, generates one row at a time, aligns every frame to the pet's idle size and feet, checks the
result and shows previews. You can ask for only some motions (for example `sleep, talk, petted, think`).
Then reopen DisplayDeck, or import the files in the settings window (Pet tab).

Codex がペットの大きさを測り、1 行ずつ描いて、待機の絵と大きさ・足元をそろえ、確かめて見本を見せます。
一部の動きだけ頼むこともできます（例 `sleep, talk, petted, think`）。できたら DisplayDeck を開き直すか、
設定画面の「ペット」で取り込みます。

## Files / 中身

- `SKILL.md` — the instructions Codex follows. / Codex が従う手順。
- `motions.json` — the motions, their frame counts, timings and pose prompts. / 動きの一覧（コマ数・長さ・ポーズ）。
- `scripts/prepare_extra.py`, `scripts/build_extra.py` — measuring, alignment, checks and assembly (they use hatch-pet's scripts).
  測る・そろえる・確かめる・組み立てる台本（hatch-pet の台本を使います）。

MIT License (see `LICENSE`). `hatch-pet` is not included; it is a separate Codex skill.
MIT ライセンス。`hatch-pet` は入っていません（別の Codex のスキルです）。
