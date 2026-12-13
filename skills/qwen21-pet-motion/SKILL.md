---
name: qwen21-pet-motion
description: Qwen-Image 2.1 を指定されたとき、手元の ComfyUI の参照編集でペットの動き（仕草・歩き・跳ぶ）を作り、DisplayDeck の動きパックと、必要ならペット本体（基本の 9 行・拡張の動き）にする。小物がコマごとに変わらないように描き、棒人間の姿勢図で歩きと跳ぶを描く。
---

# Qwen-Image 2.1 でペットの動きを作る

LLM はポーズと間（ま）を考え、ComfyUI の Qwen-Image 2.1 が原画を編集する。`scripts/motion.py` がレシピから、ComfyUI への投入・
緑抜き・192×208 のコマ・`pack.json`＋`motions.webp`・確認用の一覧まで作る。

## 始める前に

1. **原画は 768×832・単色（緑か青）の下地・全身**。普通の絵からは隣の `qwen21-pet-chibi` で作る。
2. 起動済みの ComfyUI（Qwen-Image 2.1 のモデル入り）。モデルのファイル名が違うときは `prepare --models models.json`
   （`{"unet": "...", "clip": "...", "vae": "..."}`）。
3. Python と Pillow・NumPy（ComfyUI の Python に入っている）。

## 進め方

~~~powershell
$py = '<ComfyUI>\venv\Scripts\python.exe'
& $py scripts\motion.py prepare recipe.json run
& $py scripts\motion.py render run --server http://127.0.0.1:8188
& $py scripts\motion.py export run --pet
~~~

- `render` は描けた絵を飛ばすので、何度流しても続きから。描き直す絵は `run\poses\<id>\` から消すか、レシピの `seeds` で別のシードにする。
  レシピを直したら `run\recipe.json` にも反映する（`prepare` をやり直すか、手で写す）。
- `export` の `--pet` は、`row` を書いた動きで基本の 9 行の `spritesheet.webp` を、`extra: true` の動きで `extra.json` を作る。
- **出来上がりは必ず `run\delivery\review-*.png` を開いて、1 動きずつ確かめる**（下の合否の基準）。動き方は `delivery\preview\<id>.gif`。

## レシピ（詳しくは references/recipe.md）

| 項目 | 意味 |
|---|---|
| `reference` | 原画（レシピからの相対パスか絶対パス） |
| `subject` | 指示文で指す言葉（`女性`・`男性`・`角色`） |
| `motions[].poses` | ポーズの指示（**中国語**） |
| `prop` | 小物・効果がある動きは true。2 ポーズ目以降を 1 ポーズ目の絵を元に描き、小物をそろえる |
| `setup` | 最初から置く物（ゴミ箱など）がある絵の指示。最初のコマになる |
| `costume` | 服や靴が替わる（水着など）。元の服を保たせず、貼り戻しもしない |
| `posture` | 座る・跳ぶなど姿勢が大きく変わる |
| `guide` | `walk`（右向き 8 コマ）か `jump`（3 ポーズ）。棒人間の姿勢図を 2 枚目の参照にする |
| `row` | 基本の行（`idle`・`running-right`・`waving`・`jumping`・`failed`・`waiting`・`running`・`review`）。`running-left` は右の左右反転 |

## 指示の書き方

- 中国語で書く。「<image1>中の…を修改」の形は台本が付けるので、**ポーズには「何をするか」だけ**を書く。
- どちらの手を使うかは「画面右側の手」のように画面の向きで書く。
- 小物は色と大きさまで書く（`红色头戴式耳机`）。暗い色の小物は暗い画面で見えない。
- 2 ポーズ目で小物が消える・増えるときは、`只改变脸部表情：…，身体、双手和手里的东西完全不动` のように**表情だけ**を変える。
- 連想に注意（実際に起きた）: 「旗」→国旗（`纯色小三角旗，没有任何图案和文字`）、書→でたらめな漢字（1 字を指定する）、
  お札→外国の紙幣（`出租车票` のように別の物にする）、頭を撫でる→自分の頭を触る。
- 数は「一共只有两颗骰子」「一共只有一把扇子」のように言い切る。

## 合否の基準（review の絵で 1 動きずつ）

- 小物の**色・形・大きさ・数**がコマで同じ。急に現れたり消えたりしない。
- 腕は 2 本、指や手の形、小物と手が離れていない。
- 左右（指す向き・持つ手）が指示どおり。
- コマの端で切れていない（`export` の注意を見る）。
- 2 ポーズがほぼ同じ絵になっていないか（動かない動き）。同じなら 2 ポーズ目の動きを大きく変える。
- 歩き: 顔の向きがそろい、脚が順に入れ替わる。跳ぶ: しゃがみ → 踏み切り → 宙の順。

## 納品

`run\delivery\pet-motions\<ペットID>\<パック>\` を DisplayDeck の設定の「ペット → 動きパック」で取り込む（2.2 以降）。
`--pet` で作った `run\delivery\pets\<ペットID>\` は DisplayDeck のデータのフォルダーの `pets\` に写す。
利用者の DisplayDeck への導入は、頼まれたときだけ行う。
