---
name: qwen21-pet-chibi
description: Qwen-Image 2.1 を指定されたとき、手元の ComfyUI の参照編集で、キャラクターの絵を指定の頭身のペットの原画（768×832・単色の下地の全身）に描き替える。顔・髪・服を保ち、外す持ち物を指定できる。
---

# Qwen-Image 2.1 でペットの原画を作る

出来上がりは静止した原画。動きは隣の `qwen21-pet-motion` で作る。

## 進め方

~~~powershell
$py = '<ComfyUI>\venv\Scripts\python.exe'
& $py scripts\chibi.py prepare run --reference art.png --heads 6 --subject 女性 --remove '手提包和包带'
& $py scripts\chibi.py render run --server http://127.0.0.1:8188
& $py scripts\chibi.py export run --pick 874 --name my-pet
~~~

- `render` は `run\candidates\<シード>.png` を `--count` 枚描く。**全部を開いて見比べて**、利用者に選んでもらう。
- `export` の `delivery\reference.png`（単色の下地）を、動きのレシピの `reference` にする。`character.png` は透過、`sprite.png` は実寸。

## うまく描くために

- **指示は中国語**で書く（`--keep`・`--remove`・`--subject`）。英語の指示では体つきがほとんど変わらなかった。
- `--heads` は目標の頭身。小さいほど頭が大きくなるが、数のとおりになるとは限らない（3 頭身の指定で約 4 頭身になった例がある）。
  もっと寄せたいときは、その体型の絵を `--sample` に付ける（2 枚目の参照。顔や服は使わせない）。
- 元の絵の化粧や飾りが濃いと感じるときは、指示で抑える言葉を足しすぎない（逆に強まることがある）。
- 顔・髪・服・手の指、外した物の残り、足先の余白を目で確かめる。
- 利用条件を利用者に伝える（README.md・THIRD-PARTY.md）。入れる絵の権利は利用者のもの。
