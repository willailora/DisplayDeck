---
name: ideogram46-pet-chibi
description: Ideogram 4.6を指定されたとき、普通のキャラクター画像や文章からペット用の全身立ち絵を作る。ユーザーが頭の高さと顔幅を選び、バッグなどの持ち物を外せる。透過PNGと後続モーション用の単色背景原画を出力する。
---

# Ideogram 4.6でペットの原画を作る

> **推奨モデルと免責 / Recommended model and disclaimer**
> Sonnet 5.5 の xhigh 程度以上のモデルでの使用を推奨します。Haiku 5.5 や Luna 6.0 Max などでは失敗が多く、使い物にならないことがあります。
> 作成に失敗しても、作者は一切の責任を負いません。作成にかかった費用（トークン・API・電気代・GPU・時間など）はすべて利用者の自己負担です。無保証で提供します。詳しくは README.md。
> We recommend a model at the level of Sonnet 5.5 at xhigh effort or better; smaller models such as Haiku 5.5 or Luna 6.0 Max often fail and may be useless for this.
> The author takes no responsibility whatsoever if the result cannot be made, and every cost (tokens, API, electricity, GPU, time) is yours. Provided as is, without warranty. See README.md.

この工程の成果物は静止したキャラクター原画。入力が画像なら reference、文章だけでゼロから作るなら text を使う。動作も依頼されていれば、完成した単色背景原画を ideogram46-pet-motion の reference に渡す。

## 体型を選ぶ

ComfyUIで対応する workflow.json を開くと、左上に2つの数値欄がある。数字はそれぞれ独立に変更できる。ユーザーから数値や希望の画風を指定された場合はそれに合わせる。

| 数値欄 | 何を測るか | 選択の目安 |
|---|---|---|
| 頭の高さ ÷ 全身の高さ（％） | 頭頂からあごまで／頭頂から靴底まで | 20＝5頭身、25＝4頭身、33＝約3頭身、43＝約2.3頭身。小さくすると頭が小さくなる。 |
| 顔の横幅 ÷ 肩幅（％） | 髪と耳を除いた両頬の横幅／左右の肩先の間隔 | 65＝細め、75＝中間、90＝丸め。頭の高さを保ったまま顔幅だけを変えられる。 |

初期値は **24％・75％**（約4.2頭身を目標）。両方とも描画に渡す目標値。髪のボリューム、顔の向き、モデルの追従により仕上がりは変わる。「顔が大きい」なら頭頂・あご・両頬・肩先を実物で見て、縦の比率と横の比率のどちらを直すか判断する。比較では原画・指示・シードを揃える。

## 入力と描画

画像では残す髪型、表情、服、アクセサリーを特定する。外す小物は本体・持ち手・ストラップまで書き、空いた手の位置も指定する。背景は衣装や小物に少ない色を green または blue から選ぶ。透明化は生成が終わってから行う。

ComfyUI のフォルダーを以下 `<ComfyUI>` と書く。このスキルのフォルダー単体で動く。必要な環境は Python、Pillow、Ideogram 4.6 と Magic Prompt に対応したComfyUIとモデル。別環境でモデルの選択名が違う場合、GUIの各ローダーを変更するか、unet、clip、vae、magic をキーとするJSONを prepare --models に渡す。

以下はスキルフォルダーからのPowerShell例。入力ファイル名と作業先は実在するものに置き換える。

~~~powershell
$comfy = '<ComfyUI のフォルダー>'
$py = "$comfy\venv\Scripts\python.exe"
$tool = (Resolve-Path '.\scripts\chibi.py').Path
$run = '<作業フォルダー>\my-chibi-01'
& $py $tool prepare $run --reference 'D:\art\character.webp' --input-dir "$comfy\input" --head-percent 24 --face-percent 75 --keep '髪型、フープピアス、服と靴' --remove 'バッグと持ち手を外し、空いた手を体の横に下ろす'
& $py $tool render $run --server http://127.0.0.1:8188
& $py $tool export $run "$run\delivery" --name my-character --input-dir "$comfy\input"
~~~

文章だけなら、prepare の --reference と --input-dir を --text 'キャラクターの説明' に替える。参照モードの追加演出は --direction、背景色は --background、バリエーションは --seed で変えられる。prepare は新規作業先に画面用 workflow.json とAPI用 api.json を作る。render は job.json に記録した同一ジョブから再開できる。timing.json の server_seconds はComfyUIの実行開始から3枚のPNGの保存終了まで。3枚は1回の推論から派生する。初回と再生成を比較する場合はシードを変え、モデルや指示のキャッシュ条件も併記する。

## 納品とモーションへの引き渡し

1. 出力を単体で開き、顔と肩のバランス、衣装、空いた手の指、バッグの残り、足先までの余白を確認する。192×208でもシルエットが読み取れることを確認する。比較時は個別の画像リンクを使う。
2. export は可視部分を縦横比を保って配置し、足元を揃える。delivery/character.png は768×832の透過立ち絵、sprite.png は実寸、reference.png は同じ位置・同じ倍率の単色背景原画。元の生成PNGは run に残る。四隅の透明度、前景、端での切れを検査してから提出する。
3. --input-dir 付きで export すると、次のモーション用に原画をComfyUI入力へ配置する。delivery/motion-input.json にある reference と background を動作レシピへコピーする。採用画像、設定値、生成時間を報告する。
