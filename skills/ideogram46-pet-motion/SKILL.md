---
name: ideogram46-pet-motion
description: Ideogram 4.6 を指定されたペットの動作・仕草・スプライトアニメを、ローカルの ComfyUI で描画し、透過 GIF と DisplayDeck の追加モーションパックに仕上げる。既存モーションのポーズ・間・発光の修正にも使う。
---

# Ideogram 4.6 でペットの動作を作る

> **推奨モデルと免責 / Recommended model and disclaimer**
> Sonnet 5.5 の xhigh 程度以上のモデルでの使用を推奨します。Haiku 5.5 や Luna 6.0 Max などでは失敗が多く、使い物にならないことがあります。
> 作成に失敗しても、作者は一切の責任を負いません。作成にかかった費用（トークン・API・電気代・GPU・時間など）はすべて利用者の自己負担です。無保証で提供します。詳しくは README.md。
> We recommend a model at the level of Sonnet 5.5 at xhigh effort or better; smaller models such as Haiku 5.5 or Luna 6.0 Max often fail and may be useless for this.
> The author takes no responsibility whatsoever if the result cannot be made, and every cost (tokens, API, electricity, GPU, time) is yours. Provided as is, without warranty. See README.md.

LLMはポーズと再生順を設計し、ComfyUIのIdeogram 4.6が原画を編集する。LLMに内蔵の画像生成ツールは不要。このスキルの scripts/motion.py はワークフローの生成、キューへの投入、実パックからのGIF書き出しまで担当する。別方式で作る既存スキルは displaydeck-pet-motion。

## 最初に決めること

1. キャラクター、元絵、どこを動かすかを特定する。「今までにない動作」なら、DisplayDeck のデータフォルダーにある `pets\<ペットID>\extra.json` と `pet-motions\<ペットID>\*\pack.json` の states を確認し、Codex標準の待機・手振り・ジャンプなどとも照合する。DisplayDeck がどの場面でどの動きを出すか、決まった動きと同じ id を付けたときの扱い、回すか 1 回かは [動きの一覧](references/motions.md) で決める。
2. 導入済みのネイティブIdeogram 4.6対応ComfyUIと、原画を使える端末を選ぶ。ComfyUI のフォルダーを以下 `<ComfyUI>` と書く。原画とモデルの選択名をその環境に合わせる。標準入力先は ComfyUI/input。モデルのファイル名は [レシピ仕様](references/recipe.md) で変更できる。
   **最初に一度だけ**: このスキルは ComfyUI のテンプレートを同梱していない。ComfyUI でテンプレート「Ideogram 4.6 Image Edit」（`image_ideogram_4_6_image_edit`）を開き、ワークフローを JSON でエクスポートして `runtime/sources/image_ideogram_4_6_image_edit.json` に保存する（無いと `prepare` が止まって場所を案内する）。`prepare` が読むのはこのテンプレートの ReferenceMultiLatent ノードの入力の形だけ。ComfyUI を更新してノードの形が変わったら、新しいテンプレートで置き換える。
3. 動作を見分けられるキーポーズに分ける。原画、構図、体の大きさを全コマで共有する。どの手がどの高さで何に触れるか、反対の手・衣装・足はどうするかを書く。アクションと、その後の「留め」の長さを別に決める。

## 作成・実行

[目を閉じて微笑む作例](examples/hikari-smile.json) を作業フォルダーへコピーし、動作ごとに新しい id、title、reference、poses、timeline を書く。小物を持たせる場合、全身を動かす場合、発光を加える場合は [レシピ仕様](references/recipe.md) を読む。人物と一緒にソファなどの大きな物を描く動作は、先に人物＋物の絵を 1 枚作って reference にする（[座る物・大きな小物は参照画像でそろえる](references/recipe.md)）。数十本を一度に作るときは「たくさん作るとき」、両腕・全身を使う動作や小物の指示の書き方は「指示の書き方（実績）」を読む。撮影の実例は腰・胸・顎・目元の4ポーズで、各ポーズを**同じ原画**から描き直した。

以下はPowerShellで、スキルのフォルダーをカレントディレクトリにした例。別環境では Pillow と NumPy が使える Python で同じコマンドを実行できる。run は新しい作業フォルダー名とする。

~~~powershell
$comfy = '<ComfyUI のフォルダー>'
$py = "$comfy\venv\Scripts\python.exe"
$tool = (Resolve-Path '.\scripts\motion.py').Path
$run = '<作業フォルダー>\smile-run-01'
& $py $tool prepare .\examples\hikari-smile.json $run
& $py $tool render $run --server http://127.0.0.1:8188
& $py $tool export $run
~~~

- **prepare** は recipe.json、ComfyUI画面で開く workflow.json、API投入用 api.json を書く。日本語指示と座標の調整はレシピに戻して、新しい run に反映する。
- **render** は起動済みのComfyUIに投入し、自分の prompt_id を job.json に保存する。中断後は同じ run で render を再開できる。成功したジョブの出力から animation.webp を取得する。サーバーの実際のポートを指定する。ComfyUI は先に起動しておく。
- **export** は実用の delivery/<id>/pack.json と motions.webp、表示用の delivery/preview.gif を作る。GUIで手動実行した場合も、そのジョブの透過アニメWebPを run/animation.webp に置けば export から使える。作る前に、緑・青の背景を抜いたあと髪や服の縁に残る背景色の縁取りを除く（`despill.py`。レシピの background の色が対象。元の animation.webp は変えず、animation.clean.webp からパックを作る）。キャラクターがその色を身に着けているときは `--no-despill`、GIF が要らないときは `--no-gif`。

## 合否と修正

- 納品するパックから作った **preview.gif を実際に再生**する。動作の意味、指先と小物の接触、左右、服・髪飾り、小物の移動、足元、消えるべき元の手の残像、戻り際を確認する。判断しにくいコマは1枚ずつ拡大する。髪・服の縁に背景色（緑・青）の縁取りが残っていないかを、暗い地と明るい地の両方で見る。確認用の一覧画像は作らない。
- 手や小物が浮く場合は、完成形に近い手と小物の透過PNGを位置ガイドにし、肩→肘→手首がつながる姿勢を指示する。足だけが動く場合は原画に戻す境界を調整する。動きが読めるが速い場合は timeline のミリ秒だけを直す。構えて一拍止める、短く光る、余韻を残すという撮影の間は撮影用の演出である。
- export は空のコマ、端での切れ、四隅の透過、パック画像の一致、GIFのコマ数・表示時間・色・シルエットを検査する。見た目にも合格したら、**最終GIFを会話に埋め込み**、ワークフローとパックへのリンク、コマ数、再生時間を渡す。チャットで再生できない環境には同じGIFをファイルで渡す。
- 不合格の run のフォルダーと画像は消さない。どのポーズがなぜ不合格だったか（左右の取り違え・腕の破綻・表情・瞳の色など）を記録しておくと、指示の直し方と成功率の集計に使える。直す指示の書き方は [レシピ仕様](references/recipe.md) の「指示の書き方（実績）」にまとめてある。
- 実験・作成の依頼では、完成パックを作業フォルダーに納品する。DisplayDeckへの導入や動作の割り当ても依頼された場合は、利用者が使っている設定画面の「動きパック」で取り込む（DisplayDeck 2.2 以降）。Codex標準スプライトの固定行と、DisplayDeckの追加パックは別の形式である。
