# DisplayDeck MOD 仕様書 / DisplayDeck MOD Specification

MOD を作る人向けの仕様です。DisplayDeck 1.8.0 のコードで確かめた内容です（当てはまる版は最後の節）。
This is the specification for people who make MODs. It was checked against the DisplayDeck 1.8.0 code (see the last section for versions).

- [日本語](#日本語)
- [English](#english)

---

## 日本語

### 1. MOD とは

MOD は、DisplayDeck とは別に配る小さなプログラムです。利用者が mods フォルダーに入れ、設定画面で「この MOD を確かめて使う」を押したものだけが動きます。

種類は 2 つです。

| 種類（`kind`） | 使われる所 | いつ動くか |
|---|---|---|
| `tile` | タイル。設定画面でタイルの種類を「MOD（追加の機能）」にして選ぶ。結果をタイルに出す（長押しの動作にしたときは、画面の下の知らせに出す） | タイルを押したとき（1.8 から、`intervalSeconds` を書くと決めた間隔ごとにも。5 節） |
| `weather` | 天気の取り先。「その他の設定…」→「時計・予定・OBS」→「天気」の「取り先」で選ぶ。時計のカードの天気の行・天気のタイル・天気の部品に出る | 決めた間隔ごと |

天気の MOD を取り先にしている間は、気象庁の警報・注意報は出ません。

### 2. フォルダーの形と置き場所

```
mods\
  my-mod\          ← フォルダーの名前は何でもよい（MOD を見分けるのは mod.json の id）
    mod.json       ← このフォルダーの直下に置く
    my-mod.ps1     ← mod.json の command に書いたファイル（直下）
    icon.png       ← 任意（直下）
```

| 場所 | どこか |
|---|---|
| 利用者の mods | ふつうは `%APPDATA%\DisplayDeck\mods\`。持ち運び用の設定（portable.txt）では `<DisplayDeck のフォルダー>\mods\`。設定画面の「MOD のフォルダーを開く」で開く（無ければ作る） |
| プログラムの場所の mods | `<DisplayDeck のフォルダー>\mods\`。配布用の zip に入っているダイス MOD はここ |

- 同じ id の MOD が両方にあるときは、利用者の mods のほうを使います。
- 同じ場所に同じ id の MOD が 2 つあると、片方しか読みません。id は、種類（tile・weather）が違っても重ねないでください。
- 一覧は名前の順です。設定画面を開いたまま MOD を入れたときは「一覧を更新」を押します。

**一覧に出る条件**（1 つでも外れると、知らせを出さずに一覧から外れます）

- `mods\<フォルダー>\mod.json` がある。もう 1 段深い所は読みません（zip を展開してフォルダーが 2 段になっていないか確かめてください）。
- mod.json が 64KB 以下で、JSON のオブジェクトとして読める。
- `kind`・`id`・`command` が 3 節の決まりどおりで、command のファイルがある。
- MOD のフォルダー・mod.json・command のファイルが、リンク（シンボリックリンク・ジャンクション）でない。

一覧に出ても、「確かめて使う」にはさらに次が要ります（8 節）: フォルダーの中が全部で 200 ファイル・20MB まで、サブフォルダーは 8 段まで、どこにもリンクが無い。

**MOD 集（いくつもの MOD をまとめて配る）**（1.8 から）

利用者は、タイルの設定の「MOD 集から選ぶ…」で MOD 集を開き、選んだ MOD を利用者の mods に写して、まとめて確かめられます。MOD 集は、MOD のフォルダーを並べたフォルダーか、その ZIP です。

```
my-collection\     ← または my-collection.zip
  dice\
    mod.json
    dice.ps1
  counter\
    mod.json
    counter.ps1
```

- MOD 集の直下のフォルダーを 1 つずつ MOD として読みます。ZIP の中身が 1 つのフォルダーに包まれていて、その中に mod.json のあるフォルダーがあれば、その中を読みます。
- ZIP は 64MB まで、広げた中身は全部で 256MB までです。ZIP のいちばん上に置いたファイル（MOD 集の説明書など）は写しません。ZIP の中に使えない名前（Windows のファイル名に使えない文字を含む・「.」か空白で終わる・Windows が特別扱いする名前（CON・PRN・AUX・NUL・COM0〜9・LPT0〜9。「CON.txt」のように拡張子が付いても同じ））があると、ZIP ごと開けません。
- 一覧には直下のフォルダーがすべて出ます。上の「一覧に出る条件」に合わないものは灰色になり、理由が出ます（取り込めません）。写すときは 8 節の上限（200 ファイル・20MB・8 段・リンクなし）も見ます。
- 写す先は、利用者の mods の中の、MOD 集と同じ名前のフォルダーです（その名前を別の MOD が使っていれば `-2` などを付けます）。同じ id の MOD が利用者の mods にあれば、置き換えるか聞いてから、そのフォルダーと入れ替えます。
- まとめて確かめられるのは、その画面で取り込んだ MOD だけです。確かめる画面には、選んだ MOD の 8 節の内容をまとめて出します。既定のボタンは「いいえ」です。

### 3. mod.json

- 文字コードは UTF-8（BOM はあってもなくてもよい）。
- 項目の名前は、大文字・小文字まで表のとおりに書きます。表に無い項目は読みません。
- 文字の項目に数などを書いたとき・空の文字のときは、書かなかったのと同じです。

| 項目 | 型 | 必須 | 既定 | 決まり |
|---|---|---|---|---|
| `id` | 文字 | 必須 | — | 1〜40 文字。英小文字か数字で始まり、そのあとは英小文字・数字・`_`・`-` だけ |
| `kind` | 文字 | 必須 | — | `tile` か `weather`（小文字） |
| `name` | 文字 | | id | 一覧とタイルに出る名前。40 文字で切る |
| `name_ja` | 文字 | | `name` | 画面が日本語のときの名前 |
| `version` | 文字 | | 空 | 名前の隣に出す版。20 文字で切る |
| `tags` | 文字の配列 | | なし | 分類（下の「`tags`（分類）」）。MOD を選ぶ画面で分類ごとに絞り込める。いくつ付けてもよい（1.8 から） |
| `command` | 文字 | 必須 | — | 動かすファイルの名前。MOD のフォルダーの直下のファイルだけ（`\`・`/`・`:` を含めない。`.`・`..` も不可）。拡張子は `.ps1` か `.exe`（`.bat`・`.cmd` は不可） |
| `icon` | 文字 | | DisplayDeck の MOD のアイコン | タイルのアイコン。直下の `.png`・`.jpg`・`.webp`（`.webp` は 1.8 から）、2MB まで。または `mdi:<名前>`（Rust 版 2.0 から。4 節）。合わないときは既定のアイコン |
| `iconTint` | 真偽 | | `false` | `true` のとき、MOD が同梱した `.png` のアイコンをテーマの色に付け替える（4 節。1.8 から） |
| `hosts` | 文字の配列 | | なし | 通信先。確かめる画面と設定画面に出す。1 つ 100 文字で切り、10 個まで（それより多いと「…」）。出すだけで、DisplayDeck は通信を確かめたり止めたりしない |
| `actions` | 文字の配列 | | なし | タイルだけ（2.0 から）。DisplayDeck に頼める動作を宣言する。例 `"actions": ["openUrl", "page", "sound"]`。`openUrl` はブラウザー、`page` はページ・セット移動、`sound` は音。未対応の名前は無視し、同じ名前は 1 つにまとめる（7・8 節） |
| `settings` | 配列 | | なし | 設定の欄（下の表） |
| `intervalMinutes` | 整数 | | `30` | 天気だけ。動かす間隔（分）。15〜360 に収める。`30.0` や `"30"` と書くと読まずに 30 |
| `intervalSeconds` | 整数 | | なし | タイルだけ。書くと、タイルが見えている間、この間隔（秒）ごとにも自動で動く（5 節）。30〜3600 に収める（0 や負の数も 30 になるので、自動で動かさないときは書かない）。`30.0` や `"30"` と書くと読まず、自動では動かない（1.8 から） |
| `hold` | 真偽 | | `false` | タイルだけ。`true` なら、タイルを長押しすると、この MOD を `DISPLAYDECK_TRIGGER` が `hold` で動かす（5 節。1.8 から） |
| `cursor` | 真偽 | | `false` | タイルだけ。`true` なら、動かすたびにマウスカーソルの情報を環境変数で渡す（6 節。1.8 から） |
| `input` | オブジェクトか配列 | | なし | タイルだけ。入力の窓（下の「`input`（入力の窓）」と 5 節。1.8 から） |
| `credit` | 文字 | | なし | 天気だけ。出典。200 文字で切る。設定画面と「このアプリについて」に出す。`creditShort` が無ければ天気の隣にも出す |
| `credit_ja` | 文字 | | `credit` | 画面が日本語のときの出典 |
| `creditUrl` | 文字 | | なし | 天気だけ。出典のページ。`https://` で始まるものだけ使う（ほかは無視）。天気の行・天気のタイルを押すと開く |
| `creditShort` | 文字 | | `credit` | 天気だけ。天気の隣に出す短い出典。40 文字で切る |

**`settings` の各欄**

| 項目 | 型 | 必須 | 既定 | 決まり |
|---|---|---|---|---|
| `key` | 文字 | 必須 | — | 1〜30 文字の英字・数字・`_`。環境変数の名前になる（6 節）。大文字・小文字だけ違う key は 1 つ目だけ使う |
| `label` | 文字 | | key | 欄の名前。60 文字で切る |
| `label_ja` | 文字 | | `label` | 画面が日本語のときの欄の名前 |
| `default` | 文字 | | なし | 欄が空のときに渡す値。200 文字で切る |
| `choices` | 文字の配列 | | なし | 選ぶ形にする（1.8 から）。1〜50 個、1 つ 100 文字まで。合わない（数が多い・長い・文字でないものがある）ときは無いのと同じ（自由に打てる欄のまま）。`default` は選択肢の中の値にする |

- `choices` があると、設定画面でその欄は一覧から選ぶ形になり、選んだ値をそのまま渡します（大文字・小文字もそのまま）。保存されている値が選択肢に無いときは `default`、それも無ければ最初の選択肢になります。古い版の DisplayDeck は `choices` を読み飛ばし、自由に打てる欄のままです。
- 使う欄は 3 つまでです（4 つ目からは無視。key が決まりに合わない欄は数えずに飛ばします）。
- 利用者が欄に入れられるのは 200 文字までです。タイルの設定では、空の欄に `default` を薄い字で出します。

**`tags`（分類）**（1.8 から）

MOD を選ぶ画面（タイルの設定の MOD の欄・左の「MOD…」・「MOD 集から選ぶ…」）で、分類ごとに絞り込むための項目です。MOD が 100 個を超える MOD 集でも、探しやすくなります。

- 分類の名前を文字の配列で書きます。例: `"tags": ["hobby", "fortune"]`。1 つの MOD にいくつ付けてもかまいません。
- 下の表の名前（決まった分類）は、DisplayDeck が画面の言語の名前で出します。まず「用途」から 1 つ以上、次に合う「分野」をいくつか付けてください。
- 表に無い名前も書けます（英小文字・数字・`-` の 1〜30 文字）。その名前のまま、決まった分類の後に出します。合わない名前（大文字・空白・日本語など）は読み飛ばします。同じ名前は 1 つにまとめます。
- `tags` を書かない MOD は「分類なし」に入ります。古い版の DisplayDeck は `tags` を読み飛ばします。

| 名前 | 日本語 | 英語 | まとまり | 目安 |
|---|---|---|---|---|
| `hobby` | ホビー | Hobby | 用途 | 遊び・楽しみ・趣味のもの |
| `learning` | 学習 | Learning | 用途 | 覚える・知る・調べるためのもの |
| `utility` | 実用 | Utility | 用途 | ふだんの作業・暮らしに役立つもの |
| `creative` | 制作 | Creative work | 用途 | 動画・音・絵・ゲームなどを作る人向けのもの |
| `time` | 時計・日付 | Time & date | 分野 |  |
| `record` | 記録 | Logs & tracking | 分野 |  |
| `text` | 文字・クリップボード | Text & clipboard | 分野 |  |
| `calc` | 計算 | Calculators | 分野 |  |
| `pc` | PC・ネット | PC & network | 分野 |  |
| `color` | 色・デザイン | Color & design | 分野 |  |
| `image` | 画像・印刷 | Images & print | 分野 |  |
| `video` | 動画 | Video | 分野 |  |
| `audio` | 音・音楽 | Audio & music | 分野 |  |
| `gamedev` | ゲーム制作 | Game development | 分野 |  |
| `game` | ゲーム・遊び | Games | 分野 |  |
| `fortune` | 占い・くじ | Fortune & draws | 分野 |  |
| `words` | ことば・知識 | Words & trivia | 分野 |  |
| `health` | 健康・暮らし | Health & home | 分野 |  |

**`input`（入力の窓）**（1.8 から）

押したときに、タッチ画面で数などを入れてもらってから動かすための項目です。入れた値は `DISPLAYDECK_INPUT_<KEY>` で渡します（6 節）。

`input` は 1 つのオブジェクト（窓が 1 つ）か、2 つまでのオブジェクトの配列（押したときの窓と長押しの窓）です。配列のときは `when` が `tap` のものと `hold` のものを 1 つずつ書きます（同じ `when` の 2 つ目は無視）。配列は 1.8 から使えます。

| 項目 | 型 | 必須 | 既定 | 決まり |
|---|---|---|---|---|
| `when` | 文字 | | `tap` | `tap`: 押すたびに入力の窓を出す。`hold`: 長押しで入力の窓を出し、押したときは前に入れた値で動く |
| `fields` | 配列 | 必須 | — | 入れる欄。1〜3 個（4 つ目からは無視）。下の表 |

| `fields` の項目 | 型 | 必須 | 既定 | 決まり |
|---|---|---|---|---|
| `key` | 文字 | 必須 | — | settings の key と同じ決まり（1〜30 文字の英字・数字・`_`）。環境変数の名前になる |
| `label` | 文字 | | key | 欄の名前。40 文字で切る |
| `label_ja` | 文字 | | `label` | 画面が日本語のときの欄の名前 |
| `keys` | 文字 | | `0123456789.` | 入力の窓に並べるキー。1〜40 文字の英字・数字・記号（空白と制御文字は不可。同じ文字は 1 つにまとめる） |
| `choices` | 文字の配列 | | なし | あれば、キーの代わりに選ぶボタンを出す。1〜12 個、1 つ 20 文字まで |
| `default` | 文字 | | 空 | 前に入れた値が無いときに入っている値 |
| `maxLength` | 整数 | | `20` | 入れられる文字数。1〜40 |

- 合わない欄（key が決まりに合わない・`keys` も `choices` も使えない）は飛ばします。使える欄が 1 つも無ければ、`input` が無いのと同じです。
- 入れられるのは、その欄の `keys` の文字（`choices` があればそのどれか）だけで、`maxLength` までです。`default` がこれに合わないときは、空として扱います。
- 2 つの窓の欄は、どちらも毎回 `DISPLAYDECK_INPUT_<KEY>` で渡します（開かなかった窓の欄は、覚えている値か `default`）。2 つの窓で同じ key を使うと、同じ値として扱います（`default` が違うときは、押したときの窓のもの）。

**日本語の項目（`_ja`）**: `name_ja`・`label_ja`・`credit_ja` は、DisplayDeck の画面の言語が日本語のときだけ使います（無ければ `_ja` の無いほう）。ほかの言語の項目（`name_de` など）はありません。`creditShort` に `_ja` はありません。

**文字の扱い**: 画面に出す文字（name・version・credit・creditShort・hosts・label）は、制御文字（改行など）を空白にし、前後の空白を取ってから長さを切ります。`default` は制御文字を空白にするだけです。

### 4. アイコン（ボタンの画像）

#### 今の決まり

- 使うのはタイルの MOD だけです（天気の MOD の `icon` は使いません）。
- 画像ファイルを使うときは、`icon` に MOD のフォルダーの直下のファイルの名前を書きます。`.png`・`.jpg`・`.webp`（`.jpeg` は不可。`.webp` は 1.8 から。Windows の WebP の部品が無い PC では出ない）、2MB まで、リンクは不可です。書かないとき・合わないときは、DisplayDeck の MOD のアイコンを出します。
- Rust 版 2.0 から、`mdi:weather-cloudy` のように `mdi:<名前>` で内蔵の MDI の記号を指定できます。タイルで選んだ記号と同じ角丸の板と白い記号で描き、テーマとタイルのアイコンの色設定が効きます。`iconTint` を省いた場合も色設定が効きます。記号集に名前が無ければ既定のアイコンを出します。旧版は `mdi:…` を画像のファイル名として探すため、見つからず既定のアイコンを出します。
- 正方形の絵として描きます（正方形でない絵は正方形に引き伸ばされます）。同梱のアイコンと同じ、384×384・透明の地の PNG がおすすめです。
- 大きさはタイルの大きさと「アイコンの大きさ」の設定で決まります。名前はふつうアイコンの下です（設定で重ねる・出さないもできます）。
- 一度押すと、アイコンの所に結果を出します（7 節）。1.8 から、出力の `icon` で、結果と並べて別のアイコンを出せます（7 節）。
- 利用者はタイルごとにアイコンを別の画像に替えられます。MOD のタイルでは「アイコンの出し方」の「タイルいっぱい」は使えません。
- MOD が同梱した画像をテーマの色（「背景・テーマ…」の「アイコンの色」と、タイルごとの「アイコンの色」）に付け替えるには、`.png` を使い、mod.json に `"iconTint": true` と書きます（1.8 から。下の「テーマの色に付け替わるアイコンの作り方」）。書かないとき・`.jpg` のときは、元の色のまま出ます。
  - `icon` を書かない MOD が出す既定のアイコンは DisplayDeck の同梱のアイコンなので、こちらはいつも付け替わります。

#### テーマの色に付け替わるアイコンの作り方

mod.json に `"iconTint": true` を書くと、その MOD の PNG を DisplayDeck の同梱のアイコンと同じように付け替えます（DisplayDeck 1.8 から。1.8 より前の版はこの項目を読み飛ばします）。付け替えるのは、利用者が「この MOD を確かめて使う」を押した MOD の PNG です。下は、その付け替えの決まり（コードにあるもの）です。見本は同梱のダイス MOD（1.1.0 から `iconTint` を使っています）。

**付け替えのしくみ**

1. アイコンの縁の少し内側の帯（下の表）から、「板の色」（色合い・鮮やかさ・明るさ）を拾います。
2. 板の色合いに近く、鮮やかな画素だけを、テーマの色合いに塗り替えます。白・灰色・黒の所と、板と違う色合いの所はそのままです。
3. 塗り替えた板の明るさと鮮やかさは、決まった幅にそろえます（平均の輝度を 48〜92（0〜255 のうち）、鮮やかさの平均を 0.62。利用者がタイルごとに色を選んだときは鮮やかさ 0.12〜0.95・輝度 40〜120）。画素ごとの明るさの違い（グラデーション・陰影）は、比で残ります。
4. 「単色（灰色）」のときは、板の画素を灰色にします。
5. 付け替えは、絵を 64〜384px の正方形にしてから行います（384px より大きく作っても細かくはなりません）。

**板の色を拾う帯**（絵の幅・高さに対する割合）

| 帯 | 縦の範囲 | 横の範囲 |
|---|---|---|
| 上 | 6〜11% | 20〜80% |
| 下 | 92〜95% | 20〜80% |
| 左 | 20〜80% | 6〜11% |
| 右 | 20〜80% | 89〜94% |

- 数えるのは不透明な画素（アルファ 200 以上）だけです。白に近い画素（明るさ 0.9 より上で鮮やかさ 0.12 未満）は数えません。
- 数えた画素が 20 より少ないと、付け替えません。

**作り方**

- 384×384 の PNG、地は透明にします。
- 角丸の色付きの板を、絵のほぼ全体に敷きます。同梱のアイコンは、縁から 14px の所に 356×356・角の丸み 64px の板、縁取りは 3px（板と同じ色合いの明るい色）です。
- 板は 1 色か、同じ系統の 2 色のグラデーションにします（同梱のアイコンは斜め 45° のグラデーション）。灰色の板でもかまいません。
- 上の表の 4 つの帯は、板の色だけにします。記号・文字・ほかの色をそこに描かないでください（そこで板の色を拾うため）。
- 記号は白にします（同梱のアイコンは RGB 240, 246, 255）。白・灰色・黒は付け替わりません。
- 意味のある色（閉じるの赤など）は、板と違う色合いにすると残ります。板の色合いからおよそ 30° 以上離れた色は塗り替えません（色合いは 10° ずつの区切りで比べます）。確実に残すには 40° 以上離してください。鮮やかさが低い色（0.04 以下）も塗り替えません。
- 灰色の板のときは、板と同じくらいの鮮やかさで、板より明るすぎない所が塗り替わります。白い記号は残ります。
- キー名などの帯を入れるときは、下の帯（92〜95%）より上に置きます（同梱のアイコンは 300〜346px）。

### 5. 動かし方

| | `.ps1` | `.exe` |
|---|---|---|
| 起動のしかた | `%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<.ps1 のフルパス>"`（Windows PowerShell 5.1。PowerShell 7 の pwsh ではない） | そのファイルをそのまま起動 |
| 引数 | なし | なし |

- 窓を出さない指定で起動します（シェルは通しません）。自分で窓を開くプログラムは窓が出ます。
- 作業フォルダーは決めていません（DisplayDeck を起動したときのフォルダーのままで、MOD のフォルダーとは限りません）。自分のファイルは、スクリプトの場所（`$PSScriptRoot`）や exe の場所から開いてください。
- 標準入力には何も渡しません。標準エラー出力は読み捨てます（画面にもログにも出ません）。
- 実行ポリシーは Bypass なので、.ps1 に署名は要りません。
- .ps1 に日本語などを書くときは、BOM 付きの UTF-8 で保存してください（Windows PowerShell 5.1 は BOM の無い UTF-8 を読み違えます）。
- 打ち切り: タイルは 15 秒、天気は 20 秒。過ぎたら、MOD が起動した子プロセスごと止めます。
- MOD のプロセスが終わると、そのとき残っている子プロセスも止めます（裏で動き続けるものは作れません）。

**いつ動くか**

- タイル: 押したとき（長押しの動作にしたときは長押しで）と、設定画面の「今すぐ試す」。1.8 から、mod.json に `intervalSeconds` を書いた MOD は自動でも動きます（下）。
  - 動いている間に同じタイルを押しても受け付けません（自動で動いている間も同じ）。
  - 同じ MOD のタイルを 2 枚置いたときや「今すぐ試す」とは、同時に動くことがあります。
- タイルが自動で動くとき（`intervalSeconds`。1.8 から）:
  - タッチ画面にタイルが見えている間だけ動きます（今のページのタイルと、共通のボタン）。画面を暗くしている間・隠れている間・PC のロック中・詳細やミキサーなどの画面で覆われている間・ほかのページを出している間は動きません。長押しの動作にした MOD は、自動では動きません。
  - タイルが見えるようになったとき、まだ動いていないか、前の回が終わってから `intervalSeconds` が過ぎていれば、すぐ動きます。そのあとは、前の回（押して動かした回も含む）が終わってから `intervalSeconds` ごとです。
  - タイルごとに数えます（同じ MOD のタイルを 2 枚置けば、それぞれ動きます）。設定を変えると、結果を消して最初から数えます。
  - 自動で動いている間は前の結果をそのまま出し、「実行しています…」は出しません。失敗したときは、押したときと同じく失敗の文を出します。
  - まだ確かめていない MOD は、何も出さずに動きません（10 秒ごとに見直します）。
  - 自動で動いた回は `DISPLAYDECK_TRIGGER` が `interval` になります（6 節）。押すと数や記録が変わる MOD（カウンターなど）に `intervalSeconds` を付けるときは、`interval` の回は何も変えずに今の値を出すだけにしてください。`DISPLAYDECK_TRIGGER` が空（古い版）のときは、押したときと同じに扱ってください。自動で動いた回は、入力の窓を出さずに前に入れた値で動きます。
- タイルを長押ししたとき（`hold`。1.8 から）:
  - mod.json に `"hold": true` と書いた MOD のタイルは、長押しで `DISPLAYDECK_TRIGGER` が `hold` で動きます。長押しの時間と輪の見せ方は、ほかのタイルと同じです。タイルの右上に、長押しできる印（点 3 つ）を出します。
  - 設定画面でそのタイルに長押しの動作を決めたときは、そちらが先です（MOD の長押しは動きません）。
- 入力の窓（`input`。1.8 から）:
  - `when` が `tap` なら押したとき、`hold` なら長押ししたときに、タッチ画面のマス目を覆う入力の窓を出します。窓には MOD の名前、欄の名前と今の値（押すとその欄を選ぶ）、選んだ欄のキー（`keys`）か選ぶボタン（`choices`）、1 字消す・全部消す、「OK」「やめる」があります。30 秒さわらなければ、またはページを切り替えると「やめる」と同じです。
  - 「OK」で、入れた値を `DISPLAYDECK_INPUT_<KEY>` に入れて動かします（`DISPLAYDECK_TRIGGER` は `when` が `tap` なら `tap`、`hold` なら `hold`）。「やめる」なら動かしません。
  - 入れた値はタイルごとに覚え、設定と一緒に保存します。次に窓を出すときはその値が入っています。窓を出さずに動くとき（`when` が `hold` で押したとき・自動・「今すぐ試す」）も、覚えている値（無ければ `default`）を渡します。
  - `when` が `hold` のタイルに、設定画面で長押しの動作を決めたときは、窓は出せません（覚えている値か `default` で動きます）。`"hold": true` と `when: "hold"` を両方書いたときは、長押しで窓を出し、「OK」で `hold` として動きます。
  - `input` を配列にして押したときの窓と長押しの窓を書いたときは、押すと `tap` の窓、長押しで `hold` の窓を出します（`"hold": true` を書かなくても長押しできます）。
- 天気: 「天気を時計の下に出す」・天気のタイル・天気の部品のどれかを使っていて、取り先にこの MOD を選んでいるときだけ動きます。
  - DisplayDeck を起動したときと、取り先・天気の MOD の設定を変えたときにすぐ動きます。うまくいったら、そのあとは `intervalMinutes` ごとです。
  - 失敗したら 5 分後にもう一度。MOD が見つからない・まだ確かめていないときは、30 秒ごとに見直します。
  - 天気の MOD は 1 つずつ動きます。「その他の設定」の「試しに読む」とは同時に動くことがあります。
- 動かすたびに mod.json を読み直し、確かめた印（8 節）も見直します。

### 6. 環境変数

| 名前 | 中身 | 例 |
|---|---|---|
| `DISPLAYDECK_SETTING_<KEY>` | 設定の欄の値。`<KEY>` は settings の key を大文字にしたもの。利用者の値が空なら `default`、それも無ければ空の文字。宣言した欄の分は必ず作る。制御文字は空白にし、200 文字まで。前後の空白は消さない | key が `place` なら `DISPLAYDECK_SETTING_PLACE` |
| `DISPLAYDECK_TRIGGER` | 何で動いたか（1.8 から）。`tap`（タイルを押した）・`hold`（長押しの動作にした MOD か、`"hold": true` の MOD を長押しした）・`interval`（`intervalSeconds` で自動で動いた。天気の MOD は決まった間隔・起動したとき・設定を変えたとき）・`test`（設定画面の「今すぐ試す」「試しに読む」）。古い版では作られない（空） | `interval` |
| `DISPLAYDECK_INPUT_<KEY>` | 入力の窓で入れた値（1.8 から。3・5 節）。`<KEY>` は `fields` の key を大文字にしたもの。`input` に書いた欄の分は必ず作る（値が無ければ空）。古い版では作られない | key が `pages` なら `DISPLAYDECK_INPUT_PAGES` |
| `DISPLAYDECK_CURSOR_X`・`DISPLAYDECK_CURSOR_Y` | `"cursor": true` のときだけ（1.8 から）。動かす直前のマウスカーソルの位置（すべての画面をまとめた座標。物理ピクセル。負の数もある） | `2560`、`-1200` |
| `DISPLAYDECK_CURSOR_SCREEN` | `"cursor": true` のときだけ。カーソルのある画面の大きさ `幅x高さ`（物理ピクセル） | `3840x2160` |
| `DISPLAYDECK_CURSOR_HZ` | `"cursor": true` のときだけ。その画面のリフレッシュレート（整数の Hz。取れなければ空） | `144` |
| `DISPLAYDECK_CURSOR_COLOR` | `"cursor": true` のときだけ。カーソルの下の 1 点の色 `#RRGGBB`（取れなければ空） | `#3A86FF` |
| `DISPLAYDECK_CURSOR_WINDOW` | `"cursor": true` のときだけ。カーソルの下のいちばん外側の窓の大きさ `幅x高さ`（物理ピクセル）。DisplayDeck 自身の窓・デスクトップ・取れないときは空。窓の名前は渡さない | `1280x720` |
| `DISPLAYDECK_LANG` | DisplayDeck の画面の言語のコード。`ja`・`en`・同梱の言語（`zh-CN`・`zh-TW`・`ko`・`es`・`fr`・`de`・`it`・`pt-BR`・`ru`）か、利用者が足した言語ファイルのコード | `ja`、`pt-BR` |
| `DISPLAYDECK_USER_AGENT` | 通信するときに使える User-Agent | `DisplayDeck/1.6.0 (+https://github.com/willailora/DisplayDeck)` |
| `DISPLAYDECK_MOD_DATA` | MOD が書き込みに使ってよいフォルダー。`<設定のフォルダー>\data\mods\<id>`（ふつうは `%APPDATA%\DisplayDeck\data\mods\<id>`、持ち運び用の設定では `<DisplayDeck のフォルダー>\data\mods\<id>`）。動かす前に作る | `…\DisplayDeck\data\mods\counter` |

- DisplayDeck はタッチしてもマウスカーソルを動かさないので、「マウスで指してから、タッチ画面のタイルを押す」で、指した所の画面・色・窓を測れます。カーソルの情報は、動かす直前に 1 回だけ取ります（自動で動く回も同じ）。
- このほか、DisplayDeck が受け継いだふつうの環境変数（`PATH` など）は、そのまま引き継がれます。
- 設定の値は、タイルの MOD ではタイルごとです（2 枚置けば別々の値）。天気の MOD の値は、天気の MOD すべてで 1 つの表（key ごと）に保存するので、同じ key を使う天気の MOD どうしは値を分け合います。
- 値の前後の空白は消さないので、要るなら MOD の側で取り除いてください。言語は `-` の前（`pt-BR` なら `pt`）で見ると扱いやすくなります。

### 7. 出力

- 標準出力に、JSON のオブジェクトを 1 つ書きます。
- 文字コードは UTF-8 にします（BOM はあってもよい）。UTF-8 として読めないときは、Windows の OEM のコードページ（日本語の Windows なら Shift_JIS）として読みます。
- 読むのは先頭の 4,000 文字までです（約 16KB で読むのをやめます）。長すぎると JSON が途中で切れて読めません。
- 前後の空白を取ってから、最初の `{` から最後の `}` までを JSON として読みます。JSON のほかには何も書かないでください。
- 項目の名前は大文字・小文字まで表のとおりに書きます。

**タイル**

| 項目 | 型 | 省けるか | 意味 |
|---|---|---|---|
| `text` | 文字 | `text` か `sub` のどちらか（下記の例外あり） | タイルに大きく出す結果。24 文字で切る。短いほど大きく出る（4 文字まで・8 文字まで・それより長い、の 3 段）。`\n` を入れると、そこで行を分けて出す（入りきらない長い結果は、改行が無くても折り返す） |
| `sub` | 文字 | 〃 | 下に小さく出す補足。80 文字で切る。タイルの名前と同じなら出さない |
| `error` | 文字か null | 省ける | うまくいかなかったときの短い説明。空でない文字なら、ほかの項目は見ずにこれを出す。120 文字で切る |
| `icon` | 文字 | 省ける | 結果と並べて出すアイコン（1.8 から）。MOD のフォルダーの直下の `.png`・`.jpg`・`.webp` のファイル名（2MB まで、リンクは不可）、または `mdi:<名前>`（Rust 版 2.0 から）。合わないときは出さない（失敗にはしない）。MDI の記号と、mod.json の `iconTint` が `true` のときの `.png` はテーマの色に付け替わる（4 節） |
| `tileImage` | 文字 | 省ける | 広いタイルに出す画像（2.0 から）。MOD の直下のファイル名か、`data/graph.png` のように `DISPLAYDECK_MOD_DATA` の直下を指す名前。下の「タイル画像」参照 |
| `actions` | オブジェクトの配列 | 省ける | 押した回・長押しした回に DisplayDeck に頼む動作（2.0 から）。下の「連携動作」参照 |
| `state` | 文字 | 省ける | 結果の状態（1.8 から）。`ok`（ふつうの枠）・`warn`（黄色の枠。失敗のときと同じ色）・`alert`（赤の枠）のどれか（小文字）。ほかの値・無いときは `ok` と同じ |
| `progress` | 数 | 省ける | 進み具合（1.8 から）。0〜100 の数（小数も可）。外の値は近い端に寄せる。`"50"` のような文字は読まない。タイルの下の端の内側に細いバーで出す。色は `state` に合わせる（`ok`・無し＝アクセントの色、`warn`＝黄色、`alert`＝赤） |
| `color` | 文字 | 省ける | 結果を出している間のタイルの地の色（1.8 から）。`#RRGGBB`。文字は見やすい白か黒になる。形が合わなければ使わない |
| `colors` | 文字の配列 | 省ける | 2〜5 個の `#RRGGBB`（1.8 から）。タイルの地を同じ幅の縦の帯に塗り分ける（配色の見本など）。`color` より先。合わない色は飛ばし、2 個に満たなければ使わない |
| `detail` | 文字 | 省ける | タイルに入りきらない長い文（説明・意味など。1.8 から）。400 文字まで（それより後は切る）。`\n` で行を分けられる。押した・長押しした回にあれば、メインの画面に小さな窓で出す（下） |
| `detailImage` | 文字 | 省ける | detail の窓に出す絵（1.8 から）。MOD のフォルダーの直下の `.png`・`.jpg`・`.webp` のファイル名。2MB まで、リンクは不可。読めないときは出さない（失敗にはしない）。`detail` が無くても、これだけで窓を開く |
| `say` | 文字 | 省ける | ペットに話させる一言（運勢・ひとこと・できあがりの知らせ・札の意味など。1.8 から）。長さの決まりはない（吹き出しが文に合わせて大きくなる）。`\n` で行を分けられる。押した・長押しした回にあれば、ペットが吹き出しで話す（下） |
| `sayImage` | 文字 | 省ける | 吹き出しの文の左に出す絵（1.8 から。タロットの札など）。MOD のフォルダーの直下の `.png`・`.jpg`・`.webp` のファイル名。2MB まで、リンクは不可。読めないときは出さない（失敗にはしない）。`say` があるときだけ使う |
| `motion` | 文字 | 省ける | ペットの動きの id（2.2 から）。決まった 26 種類か利用者の動き。例 `"motion":"praise"` |
| `reaction` | 文字 | 省ける | 利用者が設定した `Pet.Reactions` のリアクションの id（2.2 から）。例 `"reaction":"yay"`。両方あれば `reaction` を使う |

- `text`・`sub` は文字で書きます（数の `57` は読みません。`"57"` と書きます）。
- 出し方: 上に名前を小さく、真ん中に `text`、下に `sub`。動いている間は前の結果を薄く出します（まだ結果が無ければ「実行しています…」）。高さの低いタイルでは `text` だけです。長押しの動作にしたときは、画面の下の知らせに `text` と `sub` を並べて出します。
- 結果は DisplayDeck が覚えておくだけで、保存しません。DisplayDeck を起動し直したときや設定を変えたときは、アイコンと名前の表示に戻ります（`icon`・`state` も消えます）。
- 1.8 から、`state` が無し・`ok` から `warn`・`alert` に、または `warn` から `alert` に変わったとき、使う人がペットを置いて「MOD の知らせ」をオンにしていれば、ペットが「<タイルの名前>: <`text`>」と吹き出しで知らせ、知らせの履歴に残します（タイルに名前が無ければ MOD の `name`、`text` が無ければ `sub`。同じ `state` が続く間と `ok` に戻ったときは知らせません）。
- `icon` があれば、結果の文字の左に正方形で出します（高さの低いタイルでも出します）。大きさは、結果の欄の幅の 3 分の 1 と高さの小さいほうに、「アイコンの大きさ」の設定を掛けたものです。
- `icon` に画像ファイルを使うときは、MOD のフォルダーに先に入れておき、その中から名前を選んで返します。動いたときに MOD のフォルダーへ絵を書き込むと、確かめ直しになって動かなくなります（8 節）。`DISPLAYDECK_MOD_DATA` の中の絵は使えません。
- Rust 版 2.0 からは、例えば `{"text":"曇り","icon":"mdi:weather-cloudy"}` で内蔵の記号を出せます。記号集に名前が無ければ結果の文字だけを出します。旧版は `mdi:…` を画像のファイル名として探すため、見つからず結果の文字だけを出します。
- `error` を書いたとき・`text` と `sub` がどちらも無いときは、`icon`・`state`・`progress`・`color`・`colors` も使いません。起動し直したときや設定を変えたときは、これらも消えます。`color`・`colors` の地の上に、`state` の枠と `progress` のバーを描きます。
- `detail` の窓（1.8 から）: 押した・長押しした回の出力に `detail` があると、メインの画面のマウスカーソルの近くに、文の量に合わせた大きさの小さな窓を開きます（タッチ画面とは別の、本物の窓。カーソルがタッチ画面にあるときは、いちばん主な画面に開きます）。タッチ画面のボタンは何も隠しません。作業中の窓のフォーカスは奪いません。窓には、`detailImage` の絵（あれば。文の左に、縦横比のまま小さめに）と、タイルの名前・結果の `text`（`detail` が同じ文で始まるときは出さない）・`detail` の文を出します。窓をクリックするか、タッチ画面に触れるか、1 分たつと閉じます。次の `detail` が来たら中身を入れ替えます。自動で動いた回と「今すぐ試す」・`error` のときは出しません。窓は閉じると消えるので、大事な結果はタイルの `text`・`sub` にも出してください。
- `say`（1.8 から）: 押した・長押しした回の出力に `say` があり、使う人がペットを置いて「MOD の知らせ」をオンにしていれば、ペットが `say` の文をそのまま吹き出しで話し、知らせの履歴に残します（タイルの名前は付けません。吹き出しは文の量と `sayImage` の絵に合わせて大きくなり（タッチ画面いっぱいまで。それでも入らないときだけ字を縮め、最後を「…」にします）、使う人が決めた「吹き出しを出す時間」だけ出ます。吹き出しを押すと閉じます（下のボタンは動きません）。「知らせの文を伏せる」がオンのときや、配信中に伏せる設定のときは伏せます）。ペットが話せないとき（ペットを置いていない・「MOD の知らせ」か「吹き出しを出す」がオフ）は、`say` の文を `detail` の窓に出します（`detail` もあれば、その前の行に足します。`sayImage` は、`detailImage` が無ければ窓の絵にします）。`detail` も返したときは、ペットが話すのに加えて `detail` の窓も開きます。小窓ではなくペットに話させたい短い結果（今日の運勢など）は、`say` だけを返してください。ひとことなら全角 40 字ほどまでが読みやすい長さです。札の意味のような説明も書けますが、吹き出しが大きいほどタッチ画面のボタンを隠すので、長い説明は `detail` の窓に分けることも考えてください。自動で動いた回・「今すぐ試す」・`error` のときは話しません。
- 知らせが重なったとき: ペットの知らせは順番待ちになり、来た順に 1 つずつ、使う人が決めた「吹き出しを出す時間」だけ出します（10 件が一度に来たら 10 件を順に。吹き出しを押すと次へ進みます。どの知らせも履歴に残ります）。吹き出しの時間を「無期限」にしているときは、最後の 1 つは押すまで出したままにし、後ろに待っている知らせがあれば、今の知らせを決まった時間（使う人が選ぶ。既定は 10 秒）出してから次へ進みます。`say` は押した結果なので、順番待ちに入らず、今出ている知らせに割り込んですぐ話します（DisplayDeck 自身の、押した結果の知らせも同じ）。割り込まれた知らせは消えずに順番待ちの先頭に戻り、`say` の後にもう一度出ます。`say` 同士は新しい一言にすぐ置き換わります（続けてダイスを振ったときなど）。押した結果が後から遅れて話されることはありません。使う人は、割り込まずに `detail` の窓に出すようにも変えられます（ほかの知らせが出始めてから決まった時間の間だけ窓に出す・いつも窓に出す）。
- 見本: ダイス MOD 1.2.0 から、1D6 を振ったときに出た目の絵（`dice-1.png`〜`dice-6.png`）を `icon` で返します。

**ペットのしぐさ（2.2 から）**

- id は英小文字・数字・`_`・`-` の 1〜32 字です。しぐさだけを返すときは `text` と `sub` を省けます。
- 決まった動きの id は `sleep`・`sleepy`・`greet`・`petted`・`praise`・`cheer`・`comfort`・`stretch`・`talk`・`hush`・`drag`・`look`・`listen`・`medicine`・`dance`・`umbrella`・`snow`・`onair`・`ring`・`alarm`・`worried`・`think`・`read`・`write`・`search`・`command` です。そのペットに入っている利用者の動きの id も使えます。
- リアクションは設定の `Pet.Reactions` に、たとえば `{"Id":"yay","Name":"お祝い","Motion":"praise","Say":"やったね！","Effect":"confetti","Seconds":3}` と書きます。`Id` を MOD の `reaction` で指定します。`Name`・`Motion`・`Say`・`Sound`・`Effect`・`Seconds` は省けます。`Speak: false` で読み上げを止められます。`Effect` は `confetti`・`hearts`・`stars`・`ring`、繰り返す動きの `Seconds` は 1〜60 秒（既定は 3 秒）です。
- 押した回・長押しした回、または定期更新で結果が変わった回に、「MOD の知らせ」を受け持つペット（設定「ペット」の「知らせを受け持つペット」。初めは 1 体目。受け持つペットが出ていなければ 1 体目）が 1 回しぐさを出します。定期更新では前回の定期更新と JSON の中身を比べます。空白や項目の並び順だけが変わったときは同じ結果として扱います。
- 設定「ペット」の「MOD の結果でしぐさを出す」でオン・オフを選べます（`Pet.ModMotion`。既定はオン）。「この画面に固定」中、ペットが出ていないとき、id が使えないとき、指定の動きに絵が無いときはしぐさを出しません。タイルは結果を通常どおり表示します。`reaction` の id が使えない場合も `motion` には切り替わりません。
- 「今すぐ試す」と `--ai mod-check --run` ではペットはしぐさを出しません。`mod-check --run` の `run.result` に `motion`・`reaction` が出ます。書式に合わない id は `warnings` に出ます。

**タイル画像（2.0 から）**

- `.png`・`.jpg`・`.webp` の 4 MB までです。リンク、`..`、ファイル名の中の区切り文字は使えません。`data/` だけが使える接頭辞です。条件に合わない画像や読めない画像は飛ばし、ほかの結果は通常どおり扱います。
- 横か縦が 2 マス以上のタイルで、縦横比を保ったままタイルいっぱいに収めます。余白はテーマの色で、`text` があれば下端の帯に小さく重ねます。1 マスのタイルは通常のアイコンと文字で表示します。
- 出力を受け取るたびに、ファイルの更新時刻とサイズを確かめます。同じ名前でもどちらかが変われば読み直します。実行するたびに描くグラフなどは `DISPLAYDECK_MOD_DATA` に書き、`data/graph.png` のように返してください。
- 2.0 では `say`、`tileImage`、`actions` を返すときに `text` と `sub` を省けます。1×1 のタイルにも結果を表示したいときは `text` を添えてください。旧版でも出力エラーを避けるには、`tileImage` や `actions` と一緒に `text` または `sub` を返してください。

**連携動作（2.0 から）**

| 出力の例 | mod.json の宣言 | 動き |
|---|---|---|
| `{"type":"openUrl","url":"https://example.org/"}` | `openUrl` | 既定のブラウザーで開く。HTTP・HTTPS の URL のみで、1 回の出力につき 1 件まで |
| `{"type":"page","page":2}` | `page` | 現在のセットのページ番号（1 から）へ移る。`"next"`・`"prev"` は次・前のページへ移り、端で一周する |
| `{"type":"set","set":"仕事","page":1}` | `page` | 名前でセットを選び、指定のページ番号（1 から）へ移る |
| `{"type":"sound","file":"ding.wav"}` | `sound` | MOD のフォルダーの直下にある 2 MB までの `.wav` を、押下音と同じ方式・音量で鳴らす。リンクやサブフォルダーは不可 |

- 配列の先頭から、宣言と書式が合う動作を最大 3 件扱います。存在しないセット・ページや読めない音は飛ばします。宣言していない動作はログに残します。自動実行（`interval`）、試験（`test`）、`error` の出力からは動作を起こしません。

**天気**

| 項目 | 型 | 省けるか | 意味 |
|---|---|---|---|
| `area` | 文字 | 省ける | 地域の名前。40 文字で切る |
| `weather` | 文字 | ※ | 天気の文（例「くもり」）。40 文字で切る |
| `icon` | 文字 | 省ける | 天気のアイコン。`sun`・`partly`（晴れ時々くもり）・`cloud`・`rain`・`snow`・`thunder`・`fog` のどれか（小文字）。ほかの値・空はアイコンなし |
| `max` | 数 | ※ | 最高気温（℃）。整数に丸める |
| `min` | 数 | ※ | 最低気温（℃）。整数に丸める |
| `pop` | 数 | 省ける | 降水確率（%）。整数に丸める。無ければ「—」 |
| `now` | 数 | 省ける | 今の気温（℃）。小数 1 桁に丸める。-70〜70 の外は出さない |
| `tomorrow` | 真偽 | 省ける | `true` なら明日の予報として「明日」を付ける（真偽の `true` のときだけ） |
| `error` | 文字か null | 省ける | タイルと同じ |

※ `weather`・`max`・`min` のうち、1 つは要ります。

- 出し方: 時計のカードに「明日 地域 天気 今 15.3°（18°/9°） 降水10%」のような 1 行と、その隣に出典（`creditShort`）。天気のタイル・天気の部品には、アイコンと気温・降水確率と出典。
- 結果は 12 時間まで出します。それより古くなると出しません。

**うまくいかなかったとき**（画面に出る文）

| 何が起きたか | タイル | 天気 |
|---|---|---|
| JSON が読めない・要る項目が無い・何も書かずに終了コード 0 | 「MOD の出力を読めません」 | 「天気の MOD の出力を読めません」 |
| `error` に文字がある | その文 | その文 |
| 何も書かずに、終了コードが 0 以外 | 「終了コード N」 | 同じ |
| 時間切れ | 「15秒たっても終わらないので止めました」 | 「20秒たっても…」 |
| 起動できない | 「動かせません: …」 | 同じ |
| MOD が見つからない | 「MOD が見つかりません（mods フォルダーに入っていません）」 | 「天気の MOD が見つかりません」 |
| まだ確かめていない | 「まだ確かめていない MOD です（設定画面で確認すると動きます）」 | 「まだ確かめていない天気の MOD です（設定画面で確認すると動きます）」 |

- 何か書いて終わったときは、終了コードを見ません。うまくいかなかったときも、`error` を入れた JSON を書いて 0 で終わるのがおすすめです（見本の MOD もそうしています）。
- タイルは、失敗の文を出して枠の色を変えます。失敗は DisplayDeck のログ（`<設定のフォルダー>\logs\displaydeck-yyyyMMdd.log`）にも「MOD の失敗: <id> <文>」と残ります。
- 天気は、前にうまくいった結果（12 時間以内）があれば、失敗してもそれを出したままにします。無ければ、失敗の文を天気の行に出します。

### 8. 安全と確かめ

- MOD は、この PC で、利用者と同じ権限のふつうのプログラムとして動きます。DisplayDeck は MOD を囲いません（ファイル・通信・ほかのプログラムについて、利用者ができることは MOD もできます）。ふだんの実行では、「この MOD を確かめて使う」や「入れて使う」で確かめた MOD だけが動きます。
- **確かめる画面に出すもの**: 名前と版、フォルダー（フルパス）、実行するファイル（フルパス）、通信先（`hosts`。無ければ「-」）と、「MOD はこの PC でプログラムとして動きます。信頼できる配布元のものだけを使ってください。」。既定のボタンは「いいえ」です。
- **連携動作（2.0 から）**: 確かめる画面には mod.json の `actions` に宣言した動作も表示します。DisplayDeck が動かすのは、承認済みのタイル MOD が押した回・長押しした回に返した、宣言済みの動作だけです。宣言の追加などで mod.json を変えると確かめ直しが必要です。
- **AI に作ってもらった MOD（2.2 から）**: 利用者の AI の道具が `DisplayDeck.exe --ai mod-install <フォルダー>` を動かすと、タッチ画面に確かめのカード（名前・種類・動かすファイル・通信先・頼める動作・入れる場所・動かすファイルの頭）が出ます。カードを出す前に `mods\.ai-mod-stage-…` に写し、「入れて使う」で同じ写しを入れて確かめた印を記録します。
- **AI の試しの実行**では、`--ai mod-check <フォルダー>` で形を確かめます。`--run` を付けると、タッチ画面で確かめる前でも 1 回動かします。この試しでスクリプトは通信やファイルの書き込みができます。`DISPLAYDECK_MOD_DATA` には `%TEMP%\displaydeck-mod-test\<id>` を渡します。
- **確かめた印**: MOD のフォルダーの中のすべてのファイル（README・画像・サブフォルダーの中も）を、名前の順に、相対パス・大きさ・中身ごと SHA-256 でハッシュしたものです。`<id> <ハッシュ>` の 1 行を `<設定のフォルダー>\data\mod-approved.txt` に足します。
- 確かめる画面を出す前にハッシュを取り、それを許可します（画面を出している間に中身が変わっても、見た中身だけを許可します）。
- **確かめ直しになるとき**: 中のファイルを 1 つでも書き換える・足す・消す・名前を変える、id を変える。もう一度押すまで動きません（前に確かめた中身に戻せば、また動きます）。設定の欄の値を変えても、確かめ直しは要りません。
  - だから MOD は、自分のフォルダーの中に書き込まないでください（記録・キャッシュは `DISPLAYDECK_MOD_DATA` へ）。
- **使えない MOD**: ファイルが 200 より多い・全部で 20MB より大きい・サブフォルダーが 8 段より深い・リンクを含む・読めない MOD は、「この MOD は使えません（…）」と出て確かめられません。作っている途中のフォルダーに `.git` などを置いたままだと、200 ファイルを超えやすくなります。
- 確かめた印はこの PC だけのものです。配った先では、使う人がそれぞれ押します。
- **DisplayDeck が MOD に渡すもの**は、6 節の環境変数と、DisplayDeck が受け継いだふつうの環境変数だけです。DisplayDeck の設定ファイルの中身・ほかのタイルの設定・カレンダーの URL や OBS のパスワードのような秘密は渡しません（ただし MOD は利用者の権限で動くので、利用者が読めるファイルは MOD も読めます）。
- 設定の欄の値は、暗号化せずに設定ファイル（`config\layout.json`）に保存され、設定の書き出しにも入ります。

### 9. 作る人へのお願い

決まりではなく、お願いです。

- 利用者の情報（ファイルの中身・場所・PC の名前など）を、利用者に分からない形で送らないでください。
- 通信する先は、すべて `hosts` に正直に書いてください（DisplayDeck は `hosts` を確かめないので、書いてあることが頼りです）。
- ほかのサービス（天気の API など）を使うときは、そのサービスの規約・回数の制限・出典の表示の決まりを守ってください。出典は `credit`・`creditShort`・`creditUrl` に書きます。非公開の API や、ほかのアプリのログイン情報（トークン・Cookie など）は使わないでください。
- 通信するときは `DISPLAYDECK_USER_AGENT` を使ってください。
- 出力は UTF-8 の JSON を 1 つ。失敗したときも、`error` を入れた JSON を書いてください。
- 打ち切り（タイル 15 秒・天気 20 秒）より十分早く終わるようにしてください。通信には自分で短い時間切れを付けてください（見本の MOD は 10 秒）。
- 同じ問い合わせを何度も繰り返さないでください（結果を `DISPLAYDECK_MOD_DATA` にためるなど）。天気の `intervalMinutes` とタイルの `intervalSeconds` は、使うサービスの制限に合わせてください。
- 同じ MOD が同時に動くことがあるので、`DISPLAYDECK_MOD_DATA` のファイルが壊れない書き方にしてください。
- 一覧などの大きなデータは、スクリプトに書き込まず、MOD のフォルダーの中のファイル（zip に圧縮してよい。Windows PowerShell 5.1 なら System.IO.Compression で読める）に入れて、動くたびに必要な分だけ読むと、スクリプトが小さく速いままになります。MOD のフォルダー全体の上限（8 節）は守ってください。
- `"cursor": true` は、カーソルの情報を使う MOD だけにしてください（動かすたびに画面の 1 点を読みます）。カーソルの情報を保存したり送ったりしないでください。
- パスワードや API キーのような秘密を、設定の欄で受け取らないでください（暗号化されずに保存・書き出しされます）。
- `error` などの文は、`DISPLAYDECK_LANG` を見て利用者の言語で出してください（無理なら英語で）。

### 10. 最小の例

どちらも通信しません。フォルダーごと mods に入れ、「一覧を更新」→ 選ぶ →「この MOD を確かめて使う」→「今すぐ試す」（天気は「試しに読む」）で試せます。.ps1 は英数字だけで書いてあるので、BOM が無くても動きます。

**タイル: 押すたびに数を数える**（`mods\counter\`）

`mod.json`

```json
{
  "id": "counter",
  "kind": "tile",
  "name": "Counter",
  "name_ja": "カウンター",
  "version": "1.0.0",
  "command": "counter.ps1",
  "hosts": [],
  "settings": [
    { "key": "step", "label": "Step", "label_ja": "増やす数", "default": "1" }
  ]
}
```

`counter.ps1`

```powershell
# Counts up each time the tile is pressed. No network.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

$step = 0
if (-not [int]::TryParse($env:DISPLAYDECK_SETTING_STEP.Trim(), [ref]$step)) {
    Out-Json @{ error = 'Step must be a whole number' }
    exit 0
}
$file = Join-Path $env:DISPLAYDECK_MOD_DATA 'count.txt'
$n = 0
if (Test-Path -LiteralPath $file) { $n = [int](Get-Content -LiteralPath $file -Raw) }
$n += $step
Set-Content -LiteralPath $file -Value $n -Encoding ASCII
Out-Json @{ text = [string]$n; sub = 'step ' + $step }
```

**天気: 決まった天気を返す**（`mods\sample-weather\`）

`mod.json`

```json
{
  "id": "sample-weather",
  "kind": "weather",
  "name": "Sample weather",
  "name_ja": "見本の天気",
  "version": "1.0.0",
  "command": "weather.ps1",
  "intervalMinutes": 60,
  "credit": "Sample data (not real weather)",
  "credit_ja": "見本のデータ（本当の天気ではありません）",
  "creditShort": "Sample",
  "hosts": [],
  "settings": [
    { "key": "area", "label": "Area name", "label_ja": "地域の名前", "default": "Sample City" }
  ]
}
```

`weather.ps1`

```powershell
# Returns a fixed forecast. A real MOD would read a weather service here.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

Out-Json @{
    area = $env:DISPLAYDECK_SETTING_AREA.Trim()
    weather = 'Sunny'
    icon = 'sun'
    max = 18; min = 9; pop = 10; now = 15.3
    tomorrow = $false
    error = $null
}
```

**見本のリポジトリ**

- ダイス MOD（タイル）: https://github.com/willailora/DiceDisplayDeckMOD — 設定の読み方、言語ごとの文、アイコン、UTF-8 での出し方の見本。DisplayDeck の配布用 zip にも入っています。
- Open-Meteo MOD（天気）: https://github.com/willailora/Open-MeteoDisplayDeckMOD — 通信して天気を取る MOD の作り方の見本です（`hosts`・出典・`DISPLAYDECK_MOD_DATA` へのためおき・通信の時間切れ）。DisplayDeck の機能ではありません。

### 11. この仕様が当てはまる版

- MOD は DisplayDeck 1.0.0（2026 年 11 月）で入りました。ダイス MOD を配布用 zip に入れ、プログラムの場所の mods も読むのも 1.0.0 からです。
- この仕様書は 1.8.0 のコードで確かめました（7 節の「知らせが重なったとき」の順番待ちと割り込みも）。1.0.0 から 1.6.0 まで、mod.json・環境変数・出力の決まりは変わっていません。1.8 で足した項目は下の 1.8.0 の行にあります。
- 1.2.0: 確かめる画面の既定のボタンを「いいえ」にしました。
- 1.5.0: アイコンの色の付け替えが入りましたが、MOD のアイコンは対象外です（4 節）。
- 1.7 は出さず、1.7 として作っていたものは 1.8 にまとめました（2026-12-01）。前に「1.7 から」と書いていた項目は、どれも 1.8 からです。
- 1.8.0（2026-12-02 公開）: mod.json に `iconTint`（4 節）と `intervalSeconds`（3・5 節）と分類の `tags`（3 節）、設定の欄に `choices`（3 節）、`hold`・`cursor`・`input`（3・5 節）、環境変数 `DISPLAYDECK_TRIGGER`・`DISPLAYDECK_INPUT_<KEY>`・`DISPLAYDECK_CURSOR_*`（6 節）、タイルの出力に `icon`・`state`・`progress`・`color`・`colors`・`detail`・`say`・`sayImage`（7 節）が入ります。`input` は 2 つの窓（押したとき・長押し）も書けます。MOD 集からまとめて取り込む画面も入ります（2 節）。古い版の DisplayDeck は、これらの項目を読み飛ばします（アイコンは元の色のまま、タイルは押したときだけ動き、設定は自由に打つ欄、`DISPLAYDECK_TRIGGER` は空、結果は文字だけ。長押し・入力の窓・カーソルの情報は無い）。
- 2.0（Rust 版）: タイルの出力に `tileImage` と `actions`、mod.json に連携動作の宣言 `actions` を追加（3・7・8 節）。旧版はこれらの項目を読み飛ばすため、旧版でも出力エラーを避けるには `text` または `sub` を添えてください。
- 2.1 は出さず、2.0.1 の次は 2.2 です。
- 2.2: タイルの出力に、ペットのしぐさの `motion`・`reaction` を追加（7 節）。AI の道具から `--ai mod-check`・`--ai mod-install` で MOD を確かめて入れる口を追加（8 節）。旧版はこれらの項目を読み飛ばします。しぐさだけを返す MOD も、旧版で出力エラーを避けるには `text` または `sub` を添えてください。

---

## English

### 1. What a MOD is

A MOD is a small program distributed separately from DisplayDeck. The user puts it in the mods folder, and only MODs the user approves with "Verify and use this MOD" in the settings ever run.

There are two kinds.

| Kind (`kind`) | Where it is used | When it runs |
|---|---|---|
| `tile` | A tile. In the settings, set a tile's type to "MOD (add-on)" and choose it. The result is shown on the tile (when set as the long-press action, it is shown in the notice at the bottom of the screen) | When the tile is pressed (from 1.8, also at a fixed interval if `intervalSeconds` is set; section 5) |
| `weather` | A weather source. Choose it under "Other settings…" → "Clock, Calendar, OBS" → "Weather" → "Source". It appears in the weather line of the clock card, the weather tile and the weather part | At a fixed interval |

While a weather MOD is the source, the Japan Meteorological Agency's warnings and advisories are not shown.

### 2. Folder layout and location

```
mods\
  my-mod\          <- any folder name (a MOD is identified by the id in mod.json)
    mod.json       <- directly inside this folder
    my-mod.ps1     <- the file named in "command" (directly inside)
    icon.png       <- optional (directly inside)
```

| Location | Where |
|---|---|
| The user's mods | Usually `%APPDATA%\DisplayDeck\mods\`. With portable settings (portable.txt): `<DisplayDeck folder>\mods\`. "Open the MOD folder" in the settings opens it (and creates it if missing) |
| The program's mods | `<DisplayDeck folder>\mods\`. The Dice MOD included in the release zip is here |

- If both contain a MOD with the same id, the one in the user's mods is used.
- If one location has two MODs with the same id, only one of them is read. Do not reuse an id, even across kinds (tile and weather).
- The list is sorted by name. If the settings were open while you added a MOD, press "Refresh list".

**Conditions for appearing in the list** (if any one fails, the MOD is silently left out)

- `mods\<folder>\mod.json` exists. Deeper levels are not read (check that unzipping did not create a nested folder).
- mod.json is 64 KB or smaller and parses as a JSON object.
- `kind`, `id` and `command` follow the rules in section 3, and the command file exists.
- The MOD folder, mod.json and the command file are not links (symbolic links, junctions).

Even when listed, approving it also requires (section 8): at most 200 files and 20 MB in total, subfolders at most 8 levels deep, and no links anywhere.

**MOD collections (distributing several MODs together)** (since 1.8)

With "Browse MOD collection…" in the tile settings, the user opens a MOD collection, copies the chosen MODs into the user's mods and approves them together. A MOD collection is a folder of MOD folders, or a ZIP of one.

```
my-collection\     <- or my-collection.zip
  dice\
    mod.json
    dice.ps1
  counter\
    mod.json
    counter.ps1
```

- Each folder directly inside the collection is read as one MOD. If the ZIP's contents are wrapped in a single folder that contains folders with mod.json, those inner folders are read.
- The ZIP can be up to 64 MB, and up to 256 MB in total when expanded. Files at the top level of the ZIP (such as a readme for the collection) are not copied. If the ZIP contains a name that cannot be used (characters not allowed in Windows file names, ending in "." or a space, or a name Windows reserves for devices: CON, PRN, AUX, NUL, COM0–9 or LPT0–9, also with an extension such as "CON.txt"), the whole ZIP cannot be opened.
- Every folder directly inside appears in the list. Folders that do not meet the "Conditions for appearing in the list" above are grayed out with the reason (they cannot be imported). Copying also checks the limits in section 8 (200 files, 20 MB, 8 levels, no links).
- Each MOD is copied into a folder in the user's mods with the same name as in the collection (if another MOD already uses that name, `-2` or similar is added). If a MOD with the same id is in the user's mods, DisplayDeck asks before replacing that folder.
- Only MODs imported in that window can be approved together. The approval screen shows the section 8 details of all chosen MODs together. The default button is "No".

### 3. mod.json

- Encoding: UTF-8 (with or without BOM).
- Write field names exactly as in the table, including case. Fields not in the table are ignored.
- A text field given a number (or any non-string), or an empty string, counts as not written.

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `id` | text | yes | — | 1–40 characters. Starts with a lowercase letter or digit; after that only lowercase letters, digits, `_` and `-` |
| `kind` | text | yes | — | `tile` or `weather` (lowercase) |
| `name` | text | | id | Name shown in the list and on the tile. Cut at 40 characters |
| `name_ja` | text | | `name` | Name used when the screen is in Japanese |
| `version` | text | | empty | Version shown next to the name. Cut at 20 characters |
| `tags` | array of text | | none | Categories (see "`tags` (categories)" below). The windows for choosing MODs can filter by them. Any number may be given (since 1.8) |
| `command` | text | yes | — | Name of the file to run. Only a file directly inside the MOD folder (no `\`, `/` or `:`; not `.` or `..`). Extension `.ps1` or `.exe` (`.bat` and `.cmd` are not allowed) |
| `icon` | text | | DisplayDeck's MOD icon | Tile icon. A `.png`, `.jpg` or `.webp` (`.webp` since 1.8) directly inside the folder, up to 2 MB, or `mdi:<name>` (since Rust 2.0, section 4). Otherwise the default icon |
| `iconTint` | boolean | | `false` | When `true`, the MOD's own `.png` icons are recolored to the theme (section 4, since 1.8) |
| `hosts` | array of text | | none | Hosts it talks to. Shown on the approval screen and in the settings. Each is cut at 100 characters; up to 10 (more are shown as "…"). Display only: DisplayDeck does not check or block network access |
| `actions` | array of text | | none | Tiles only (since 2.0). Declares actions the MOD can request from DisplayDeck. Example: `"actions": ["openUrl", "page", "sound"]`. `openUrl` opens the browser, `page` navigates pages and sets, and `sound` plays audio. Unknown names are ignored and duplicates are combined (sections 7 and 8) |
| `settings` | array | | none | Setting fields (table below) |
| `intervalMinutes` | integer | | `30` | Weather only. Interval in minutes, kept within 15–360. Written as `30.0` or `"30"`, it is ignored and 30 is used |
| `intervalSeconds` | integer | | none | Tile only. When set, the MOD also runs on its own every this many seconds while the tile is visible (section 5). Kept within 30–3600 (0 and negative numbers also become 30, so leave it out if the MOD should not run on its own). Written as `30.0` or `"30"`, it is ignored and the MOD does not run on its own (since 1.8) |
| `hold` | boolean | | `false` | Tile only. When `true`, a long press on the tile runs this MOD with `DISPLAYDECK_TRIGGER` set to `hold` (section 5; since 1.8) |
| `cursor` | boolean | | `false` | Tile only. When `true`, each run receives information about the mouse cursor in environment variables (section 6; since 1.8) |
| `input` | object or array | | none | Tile only. The input window (see "`input` (input window)" below and section 5; since 1.8) |
| `credit` | text | | none | Weather only. Attribution. Cut at 200 characters. Shown in the settings and in "About DisplayDeck…". Also shown next to the weather when `creditShort` is missing |
| `credit_ja` | text | | `credit` | Attribution used when the screen is in Japanese |
| `creditUrl` | text | | none | Weather only. Attribution page. Used only if it starts with `https://` (otherwise ignored). Opened when the weather line or the weather tile is tapped |
| `creditShort` | text | | `credit` | Weather only. Short attribution shown next to the weather. Cut at 40 characters |

**Each entry of `settings`**

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `key` | text | yes | — | 1–30 letters, digits or `_`. Becomes the environment variable name (section 6). Keys that differ only in case: only the first is used |
| `label` | text | | key | Field name. Cut at 60 characters |
| `label_ja` | text | | `label` | Field name used when the screen is in Japanese |
| `default` | text | | none | Value passed when the field is empty. Cut at 200 characters |
| `choices` | array of text | | none | Makes the field a list to choose from (since 1.8). 1 to 50 items, each up to 100 characters. If it does not fit these rules (too many, too long, or an item that is not text), it is the same as no `choices` (a free text field). Make `default` one of the choices |

- With `choices`, the field in the settings becomes a drop-down list, and the chosen value is passed as it is (case included). If the saved value is not one of the choices, `default` is used, or the first choice if there is no `default`. Older versions of DisplayDeck skip `choices` and keep a free text field.
- Up to 3 fields are used (from the 4th on they are ignored; entries with an invalid key are skipped and not counted).
- Users can type up to 200 characters. In tile settings, an empty field shows `default` as faint placeholder text.

**`tags` (categories)** (since 1.8)

Lets the windows for choosing MODs (the MOD field in the tile settings, "MOD…" on the left, and "Choose from a MOD collection…") filter by category. This helps when a MOD collection has more than 100 MODs.

- Write the category names as an array of text. Example: `"tags": ["hobby", "fortune"]`. A MOD may have any number of tags.
- The names in the table below (standard categories) are shown by DisplayDeck in the screen language. Give at least one "Purpose" tag first, then any "Field" tags that fit.
- Other names are allowed too (1 to 30 lowercase letters, digits or `-`). They are shown as written, after the standard ones. Names that do not fit (capital letters, spaces, Japanese and so on) are skipped. Duplicates are merged.
- MODs without `tags` go under "Uncategorized". Older versions of DisplayDeck skip `tags`.

| Name | Japanese | English | Group | Meaning |
|---|---|---|---|---|
| `hobby` | ホビー | Hobby | Purpose | For fun and hobbies |
| `learning` | 学習 | Learning | Purpose | For learning and looking things up |
| `utility` | 実用 | Utility | Purpose | Practical everyday tools |
| `creative` | 制作 | Creative work | Purpose | For people who make video, audio, art, games and so on |
| `time` | 時計・日付 | Time & date | Field |  |
| `record` | 記録 | Logs & tracking | Field |  |
| `text` | 文字・クリップボード | Text & clipboard | Field |  |
| `calc` | 計算 | Calculators | Field |  |
| `pc` | PC・ネット | PC & network | Field |  |
| `color` | 色・デザイン | Color & design | Field |  |
| `image` | 画像・印刷 | Images & print | Field |  |
| `video` | 動画 | Video | Field |  |
| `audio` | 音・音楽 | Audio & music | Field |  |
| `gamedev` | ゲーム制作 | Game development | Field |  |
| `game` | ゲーム・遊び | Games | Field |  |
| `fortune` | 占い・くじ | Fortune & draws | Field |  |
| `words` | ことば・知識 | Words & trivia | Field |  |
| `health` | 健康・暮らし | Health & home | Field |  |

**`input` (input window)** (since 1.8)

Lets the user enter values, such as numbers, on the touch screen before the MOD runs. The values are passed as `DISPLAYDECK_INPUT_<KEY>` (section 6).

`input` is either one object (one window) or an array of up to two objects (a window for a press and a window for a long press). In an array, write one with `when` set to `tap` and one with `hold` (a second one with the same `when` is ignored). The array form is available from 1.8.

| Field | Type | Required | Default | Rules |
|---|---|---|---|---|
| `when` | text | | `tap` | `tap`: show the input window on every press. `hold`: show it on a long press; a normal press runs with the values entered last time |
| `fields` | array | required | — | The fields to enter. 1 to 3 (from the 4th on, ignored). See the table below |

| Item of `fields` | Type | Required | Default | Rules |
|---|---|---|---|---|
| `key` | text | required | — | Same rules as a settings key (1–30 letters, digits or `_`). Becomes the environment variable name |
| `label` | text | | key | Field name. Cut at 40 characters |
| `label_ja` | text | | `label` | Field name used when the screen is in Japanese |
| `keys` | text | | `0123456789.` | The keys shown in the input window. 1–40 letters, digits or symbols (no spaces or control characters; duplicates are merged) |
| `choices` | array of text | | none | If present, choice buttons are shown instead of keys. 1–12 items, each up to 20 characters |
| `default` | text | | empty | The value used when nothing has been entered yet |
| `maxLength` | integer | | `20` | How many characters can be entered. 1–40 |

- Fields that do not fit the rules (a key that breaks the rules, or neither `keys` nor `choices` usable) are skipped. If no field is usable, it is the same as no `input`.
- Only the characters in the field's `keys` (or one of its `choices`) can be entered, up to `maxLength`. A `default` that does not fit this is treated as empty.
- The fields of both windows are passed in `DISPLAYDECK_INPUT_<KEY>` on every run (fields of a window that was not opened get the remembered value or `default`). If both windows use the same key, they share one value (if their `default` differs, the press window's is used).

**Japanese fields (`_ja`)**: `name_ja`, `label_ja` and `credit_ja` are used only when DisplayDeck's screen language is Japanese (otherwise, or if missing, the field without `_ja`). There are no fields for other languages (such as `name_de`). `creditShort` has no `_ja`.

**Text handling**: text shown on screen (name, version, credit, creditShort, hosts, label) has control characters (line breaks, etc.) turned into spaces and is trimmed before being cut. `default` only has control characters turned into spaces.

### 4. Icon (the button image)

#### Current rules

- Only tile MODs use it (a weather MOD's `icon` is not used).
- To use an image file, set `icon` to the name of a regular `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB. Use the `.jpg` extension for JPEG images. The `.webp` format requires version 1.8 or later and the Windows WebP component. If the icon is missing or invalid, DisplayDeck shows its default MOD icon.
- Starting with the Rust edition 2.0, `mdi:<name>` selects a built-in MDI symbol, for example `mdi:weather-cloudy`. It uses the same rounded plate and white symbol as selected tile icons and follows the theme and per-tile icon colors even when `iconTint` is omitted. An unknown symbol shows the default icon. Older versions look up `mdi:…` as an image filename, fail to find it, and show the default icon.
- It is drawn as a square (a non-square image is stretched to a square). A 384×384 PNG with a transparent background, like the bundled icons, is recommended.
- The size depends on the tile size and the "Icon size" setting. The name is usually below the icon (the settings can also overlay it or hide it).
- After the first press, the result is shown where the icon was (section 7). From 1.8, the output's `icon` can show a different icon next to the result (section 7).
- Users can replace the icon per tile. MOD tiles cannot use "Fill the tile" under "Icon display".
- To make a MOD's own image file follow the theme ("Icon color" in "Background and theme…" and the per-tile "Icon color"), use a `.png` and set `"iconTint": true` in mod.json (since 1.8, see "Making an icon that follows the theme color" below). Other image files and PNGs without this setting keep their original colors.
  - The default icon shown for a MOD without `icon` is one of DisplayDeck's bundled icons, so that one is always recolored.

#### Making an icon that follows the theme color

Writing `"iconTint": true` in mod.json makes DisplayDeck recolor the MOD's PNG icons the same way as its bundled icons. This is available since DisplayDeck 1.8. Earlier versions skip this field. Recoloring applies to PNG icons from MODs that the user has approved ("Verify and use this MOD"). The rules below describe how DisplayDeck recolors these images. The bundled Dice MOD uses `iconTint` since its version 1.1.0, as a sample.

**How recoloring works**

1. It picks up the "plate color" (hue, saturation, brightness) from bands just inside the icon's edges (table below).
2. Only pixels close to the plate's hue and saturated enough are repainted in the theme hue. White, gray and black areas, and areas with a hue different from the plate, are left as they are.
3. The repainted plate's brightness and saturation are brought into a fixed range (average luminance 48–92 out of 0–255, average saturation 0.62; when the user picks a color for the tile, saturation 0.12–0.95 and luminance 40–120). Brightness differences between pixels (gradients, shading) are kept as ratios.
4. With "Single color (gray)", plate pixels become gray.
5. Recoloring is done after the image is resized to a 64–384 px square (making it larger than 384 px does not add detail).

**Bands where the plate color is picked up** (as a fraction of the image width and height)

| Band | Vertical range | Horizontal range |
|---|---|---|
| Top | 6–11% | 20–80% |
| Bottom | 92–95% | 20–80% |
| Left | 20–80% | 6–11% |
| Right | 20–80% | 89–94% |

- Only opaque pixels (alpha 200 or more) are counted. Near-white pixels (brightness above 0.9 and saturation below 0.12) are not counted.
- If fewer than 20 pixels are counted, the icon is not recolored.

**How to make one**

- A 384×384 PNG with a transparent background.
- Put a colored plate with rounded corners over almost the whole image. The bundled icons use a 356×356 plate placed 14 px from each edge, with a 64 px corner radius and a 3 px outline (a lighter color of the same hue).
- Make the plate one color, or a gradient of two shades of the same family (the bundled icons use a 45° diagonal gradient). A gray plate is fine too.
- Keep the four bands in the table plate-colored only. Do not draw symbols, text or other colors there (that is where the plate color is picked up).
- Make the symbol white (the bundled icons use RGB 240, 246, 255). White, gray and black are not recolored.
- Colors with a meaning (such as a red "close") stay if their hue differs from the plate. Colors roughly 30° or more away from the plate hue are not repainted (hues are compared in 10° steps). To be sure they stay, keep them 40° or more away. Colors with low saturation (0.04 or less) are not repainted either.
- With a gray plate, areas about as saturated as the plate and not much brighter than it are repainted. White symbols stay.
- If you add a strip for a key name or similar, place it above the bottom band (92–95%) (the bundled icons use 300–346 px).

### 5. How MODs are run

| | `.ps1` | `.exe` |
|---|---|---|
| How it starts | `%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass -File "<full path of the .ps1>"` (Windows PowerShell 5.1, not PowerShell 7 / pwsh) | The file is started directly |
| Arguments | none | none |

- It is started with no window (not through a shell). A program that opens its own window will show it.
- The working folder is not set (it stays whatever folder DisplayDeck was started in, not necessarily the MOD folder). Open your own files relative to the script's location (`$PSScriptRoot`) or the exe's location.
- Nothing is passed on standard input. Standard error is read and discarded (shown neither on screen nor in the log).
- The execution policy is Bypass, so a .ps1 does not need to be signed.
- If a .ps1 contains non-ASCII text (such as Japanese), save it as UTF-8 with BOM (Windows PowerShell 5.1 misreads UTF-8 without BOM).
- Time limit: 15 seconds for tiles, 20 seconds for weather. After that, the MOD is stopped together with any child processes it started.
- When the MOD's process ends, any child processes still running are stopped too (you cannot leave something running in the background).

**When it runs**

- Tile: when pressed (or long-pressed, when set as the long-press action), and with "Try it now" in the settings. From 1.8, a MOD whose mod.json has `intervalSeconds` also runs on its own (below).
  - Pressing the same tile while it is running is ignored (also while it is running on its own).
  - With two tiles of the same MOD, or with "Try it now", it can run at the same time.
- When a tile runs on its own (`intervalSeconds`; since 1.8):
  - It runs only while the tile is visible on the touch screen (tiles on the current page and shared buttons). It does not run while the screen is dimmed, while DisplayDeck is hidden, while the PC is locked, while a screen such as details or the mixer covers it, or while another page is shown. A MOD set as a long-press action does not run on its own.
  - When the tile becomes visible, it runs right away if it has not run yet or if `intervalSeconds` have passed since the previous run finished. After that, it runs every `intervalSeconds` counted from the end of the previous run (runs started by pressing count too).
  - Each tile keeps its own count (two tiles of the same MOD each run). Changing the settings clears the results and starts counting again.
  - While it runs on its own, the previous result stays as it is and "Running..." is not shown. If it fails, the failure text is shown, the same as when pressed.
  - A MOD that has not been approved yet does not run and shows nothing (it is checked again every 10 seconds).
  - When it runs on its own, `DISPLAYDECK_TRIGGER` is `interval` (section 6). If you add `intervalSeconds` to a MOD whose count or record changes when pressed (a counter, for example), make the `interval` runs change nothing and only show the current value. Treat an empty `DISPLAYDECK_TRIGGER` (older versions) the same as a press. Runs on its own do not show the input window; they use the values entered last time.
- When the tile is long-pressed (`hold`; since 1.8):
  - A tile of a MOD whose mod.json has `"hold": true` runs it with `DISPLAYDECK_TRIGGER` set to `hold` on a long press. The long-press time and ring are the same as other tiles. The tile shows the long-press mark (three dots) at the top right.
  - If a long-press action is set for that tile in the settings, that action wins (the MOD's long press does not run).
- The input window (`input`; since 1.8):
  - With `when` set to `tap` on a press, or `hold` on a long press, an input window covering the grid appears on the touch screen. It shows the MOD name, each field's name and current value (press one to select it), the keys (`keys`) or choice buttons (`choices`) of the selected field, delete-one and clear, and "OK" and "Cancel". After 30 seconds without a touch, or when the page is switched, it is the same as "Cancel".
  - "OK" runs the MOD with the entered values in `DISPLAYDECK_INPUT_<KEY>` (`DISPLAYDECK_TRIGGER` is `tap` when `when` is `tap`, and `hold` when it is `hold`). "Cancel" does not run it.
  - The entered values are remembered per tile and saved with the settings, and are filled in the next time the window opens. Runs without the window (a press when `when` is `hold`, runs on its own, "Try it now") also receive the remembered values (or `default`).
  - If a long-press action is set in the settings for a tile whose `when` is `hold`, the window cannot be opened (the remembered values or `default` are used). With both `"hold": true` and `when: "hold"`, a long press opens the window, and "OK" runs it as `hold`.
  - When `input` is an array with a press window and a long-press window, a press opens the `tap` window and a long press opens the `hold` window (a long press works even without `"hold": true`).
- Weather: only while "Show the weather under the clock", a weather tile or the weather part is in use and this MOD is chosen as the source.
  - It runs right away when DisplayDeck starts and when the source or the weather MOD's settings change. After a success, it runs every `intervalMinutes`.
  - After a failure it tries again 5 minutes later. If the MOD is not found or not approved yet, it checks again every 30 seconds.
  - Weather MOD runs happen one at a time. It can run at the same time as "Test read" in "Other settings".
- Every run re-reads mod.json and re-checks the approval (section 8).

### 6. Environment variables

| Name | Content | Example |
|---|---|---|
| `DISPLAYDECK_SETTING_<KEY>` | A setting field's value. `<KEY>` is the settings key in upper case. If the user's value is empty, `default`; if there is none, an empty string. Always created for every declared field. Control characters become spaces; up to 200 characters. Leading and trailing spaces are kept | For key `place`: `DISPLAYDECK_SETTING_PLACE` |
| `DISPLAYDECK_TRIGGER` | What made the MOD run (since 1.8). `tap` (the tile was pressed), `hold` (a MOD set as a long-press action, or a MOD with `"hold": true`, was long-pressed), `interval` (it ran on its own because of `intervalSeconds`; for weather MODs, at the fixed interval, at startup and after a settings change), `test` ("Try it now" or "Test read" in the settings). Not set (empty) in older versions | `interval` |
| `DISPLAYDECK_INPUT_<KEY>` | A value entered in the input window (since 1.8; sections 3 and 5). `<KEY>` is the `fields` key in upper case. Always created for every field in `input` (empty if there is no value). Not set in older versions | For key `pages`: `DISPLAYDECK_INPUT_PAGES` |
| `DISPLAYDECK_CURSOR_X`, `DISPLAYDECK_CURSOR_Y` | Only with `"cursor": true` (since 1.8). The mouse cursor position just before the run (coordinates across all screens, in physical pixels; can be negative) | `2560`, `-1200` |
| `DISPLAYDECK_CURSOR_SCREEN` | Only with `"cursor": true`. Size of the screen under the cursor, `WIDTHxHEIGHT` (physical pixels) | `3840x2160` |
| `DISPLAYDECK_CURSOR_HZ` | Only with `"cursor": true`. That screen's refresh rate (an integer in Hz; empty if unknown) | `144` |
| `DISPLAYDECK_CURSOR_COLOR` | Only with `"cursor": true`. The color of the one pixel under the cursor, `#RRGGBB` (empty if unknown) | `#3A86FF` |
| `DISPLAYDECK_CURSOR_WINDOW` | Only with `"cursor": true`. Size of the outermost window under the cursor, `WIDTHxHEIGHT` (physical pixels). Empty for DisplayDeck's own windows, the desktop, or when unknown. The window title is not passed | `1280x720` |
| `DISPLAYDECK_LANG` | Language code of DisplayDeck's screen: `ja`, `en`, a bundled language (`zh-CN`, `zh-TW`, `ko`, `es`, `fr`, `de`, `it`, `pt-BR`, `ru`), or the code of a language file the user added | `ja`, `pt-BR` |
| `DISPLAYDECK_USER_AGENT` | User-Agent to use for network requests | `DisplayDeck/1.6.0 (+https://github.com/willailora/DisplayDeck)` |
| `DISPLAYDECK_MOD_DATA` | A folder the MOD may write to: `<settings folder>\data\mods\<id>` (usually `%APPDATA%\DisplayDeck\data\mods\<id>`; with portable settings `<DisplayDeck folder>\data\mods\<id>`). Created before each run | `…\DisplayDeck\data\mods\counter` |

- DisplayDeck does not move the mouse cursor when touched, so "point with the mouse, then press the tile on the touch screen" measures the screen, color or window at that point. The cursor information is read once, just before each run (including runs on their own).
- Besides these, the ordinary environment variables DisplayDeck inherited (such as `PATH`) are passed on as they are.
- For tile MODs, settings are per tile (two tiles can have different values). Weather MOD values are stored in a single table (by key) shared by all weather MODs, so weather MODs that use the same key share the value.
- Leading and trailing spaces are not removed, so trim them in the MOD if needed. For the language, looking at the part before `-` (`pt` for `pt-BR`) is easiest.

### 7. Output

- Write one JSON object to standard output.
- Use UTF-8 (a BOM is fine). If the output is not valid UTF-8, it is read in Windows' OEM code page (Shift_JIS on Japanese Windows).
- Only the first 4,000 characters are read (reading stops at about 16 KB). If it is longer, the JSON is cut off and cannot be read.
- After trimming, everything from the first `{` to the last `}` is parsed as JSON. Do not write anything other than the JSON.
- Write field names exactly as in the tables, including capitalization.

**Tile**

| Field | Type | Optional | Meaning |
|---|---|---|---|
| `text` | text | at least one of `text` and `sub` (see exceptions below) | The result, shown large on the tile. Cut at 24 characters. The shorter, the larger (three steps: up to 4 characters, up to 8, longer). A `\n` starts a new line there (a long result also wraps without one) |
| `sub` | text | 〃 | A note shown small below. Cut at 80 characters. Not shown if it equals the tile's name |
| `error` | text or null | yes | A short message when something went wrong. If it is a non-empty string, it is shown and the other fields are ignored. Cut at 120 characters |
| `icon` | text | yes | An icon shown next to the result (since 1.8). Use the name of a regular `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, or `mdi:<name>` (since Rust 2.0). An invalid or missing icon is omitted and the result still succeeds. MDI symbols and PNGs with `"iconTint": true` in mod.json are recolored to the theme (section 4) |
| `tileImage` | text | yes | An image for a tile spanning multiple cells (since 2.0). Use a filename directly inside the MOD folder, or a name like `data/graph.png` for a file directly inside `DISPLAYDECK_MOD_DATA`. See “Tile images” below |
| `actions` | array of objects | yes | Actions to request from DisplayDeck in a run triggered by a press or long press (since 2.0). See “Integration actions” below |
| `state` | text | yes | The result's state (since 1.8). One of `ok` (normal border), `warn` (yellow border, the same color as a failure) and `alert` (red border), in lowercase. Any other value, or none, is the same as `ok` |
| `progress` | number | yes | Progress (since 1.8). A number from 0 to 100 (decimals allowed). Values outside are moved to the nearest end. Text such as `"50"` is not read. Shown as a thin bar inside the bottom edge of the tile, in the color of `state` (`ok` or none = accent color, `warn` = yellow, `alert` = red) |
| `color` | text | yes | The tile's background color while the result is shown (since 1.8). `#RRGGBB`. The text becomes white or black, whichever is easier to read. Not used if it does not fit the format |
| `colors` | array of text | yes | 2 to 5 `#RRGGBB` values (since 1.8). The tile's background is split into vertical bands of equal width (for a palette preview, for example). Takes priority over `color`. Values that do not fit are skipped; not used if fewer than 2 remain |
| `detail` | text | yes | Long text that does not fit on the tile (an explanation, a meaning, and so on; since 1.8). Up to 400 characters (the rest is cut). Lines can be split with `\n`. On runs from a press or long press, it is shown in a small window on the main screen (below) |
| `detailImage` | text | yes | A picture shown in the detail window (since 1.8). The name of a `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, not a link. Not shown if it cannot be read (not treated as a failure). Opens the window by itself even without `detail` |
| `say` | text | yes | Words for the pet to say (a fortune, a one-liner, a "done" message, the meaning of a card, and so on; since 1.8). No length limit (the speech bubble grows to fit). Lines can be split with `\n`. On runs from a press or long press, the pet says it in a speech bubble (below) |
| `sayImage` | text | yes | A picture shown to the left of the text in the speech bubble (since 1.8; a tarot card, for example). The name of a `.png`, `.jpg` or `.webp` file directly inside the MOD folder, up to 2 MB, not a link. Not shown if it cannot be read (not treated as a failure). Used only when there is `say` |
| `motion` | text | yes | The ID of a pet motion (since 2.2), from the 26 built-in motions or a custom motion. Example `"motion":"praise"` |
| `reaction` | text | yes | The ID of a reaction the user configured in `Pet.Reactions` (since 2.2). Example `"reaction":"yay"`. When both fields are present, `reaction` takes priority |

- Write `text` and `sub` as strings (the number `57` is not read; write `"57"`).
- Layout: the name small at the top, `text` in the middle, `sub` at the bottom. While running, the previous result is shown faded ("Running..." if there is no result yet). On low tiles only `text` is shown. When used as the long-press action, `text` and `sub` are shown side by side in the notice at the bottom of the screen.
- DisplayDeck only keeps the result in memory and does not save it. After DisplayDeck restarts or the settings change, the tile goes back to showing the icon and name (`icon` and `state` are cleared too).
- From 1.8, when `state` changes from none or `ok` to `warn` or `alert`, or from `warn` to `alert`, and the user has placed a pet with "MOD notifications" turned on, the pet shows "<tile name>: <`text`>" in a speech bubble and keeps it in its notification history (the MOD's `name` if the tile has no name, and `sub` if there is no `text`; nothing is shown while the same `state` continues or when it goes back to `ok`).
- If there is an `icon`, it is drawn as a square to the left of the result text (also on low tiles). Its size is the smaller of one third of the result area's width and its height, multiplied by the "Icon size" setting.
- To use an image file for `icon`, put it in the MOD folder in advance and return its name. If the MOD writes an image into its own folder when it runs, the MOD needs approval again and stops running (section 8). Images in `DISPLAYDECK_MOD_DATA` cannot be used.
- Starting with the Rust edition 2.0, a result such as `{"text":"Cloudy","icon":"mdi:weather-cloudy"}` displays a built-in symbol. An unknown symbol leaves the result text on its own. Older versions look up `mdi:…` as an image filename, fail to find it, and display the result text on its own.
- When `error` is written, or when neither `text` nor `sub` is present, `icon`, `state`, `progress`, `color` and `colors` are not used either. These are also cleared after DisplayDeck restarts or the settings change. The `state` border and the `progress` bar are drawn over the `color`/`colors` background.
- The `detail` window (since 1.8): when the output of a run from a press or long press has `detail`, a small window sized to the text opens near the mouse pointer on the main screen (a real window, separate from the touch screen; if the pointer is on the touch screen, it opens on the primary screen). It hides nothing on the touch screen and does not take the focus from the window you are working in. It shows the `detailImage` picture (if any; to the left of the text, small, keeping its aspect ratio), the tile name, the result `text` (omitted if `detail` already starts with it) and the `detail` text. Clicking the window, touching the touch screen, or 1 minute passing closes it. A new `detail` replaces its contents. It is not shown for runs on their own, "Try it now", or with `error`. The window disappears when closed, so also put important results in the tile's `text` and `sub`.
- `say` (since 1.8): when the output of a run from a press or long press has `say`, and the user has placed a pet with "MOD notifications" turned on, the pet says the `say` text as is in a speech bubble and keeps it in its notification history (the tile name is not added; the bubble grows to fit the text and the `sayImage` picture, up to the whole touch screen, and only if it still does not fit is the text made smaller and cut with "…"; it stays for the user's "Speech bubble duration", and touching the bubble closes it without pressing the button under it; it is hidden when "Hide notification text" is on or while streaming if the user chose to hide notifications then). When the pet cannot say it (no pet placed, or "MOD notifications" or "Show speech bubbles" off), the `say` text is shown in the `detail` window instead (added as the line before `detail` if there is one; `sayImage` becomes the window's picture if there is no `detailImage`). If you also return `detail`, the `detail` window opens as well as the pet speaking. For short results the pet should say instead of a small window (such as today's fortune), return only `say`. For a one-liner, around 40 characters is easy to read. You can also write an explanation such as the meaning of a card, but the bigger the bubble, the more buttons on the touch screen it covers, so consider putting long explanations in the `detail` window instead. Nothing is said for runs on their own, "Try it now", or with `error`.
- When notifications overlap: the pet's notifications wait in line and are shown one at a time in the order they came, each for the user's "Speech bubble duration" (if 10 come at once, all 10 are shown in turn; touching the bubble moves to the next one; every notification stays in the history). When the bubble time is set to "no limit", the last one stays until touched, and if others are waiting, the current one is shown for a set time (chosen by the user; 10 seconds by default) before moving on. Because `say` is the result of a press, it does not wait in line: it interrupts the notification being shown and is said at once (the same goes for DisplayDeck's own notifications about the result of a press). The interrupted notification is not lost; it goes back to the front of the line and is shown again after the `say`. A new `say` replaces an earlier `say` at once (for example when dice are rolled in a row). A result from a press is never said later after a delay. The user can change this so that `say` goes to the `detail` window instead of interrupting (only within the set time after another notification started showing, or always).
- Sample: from Dice MOD 1.2.0, rolling 1D6 returns the image of the face that came up (`dice-1.png` to `dice-6.png`) as `icon`.

**Pet gestures (since 2.2)**

- IDs are 1–32 characters long and use lowercase ASCII letters, digits, `_` and `-`. A gesture-only result can omit `text` and `sub`.
- The built-in motion IDs are `sleep`, `sleepy`, `greet`, `petted`, `praise`, `cheer`, `comfort`, `stretch`, `talk`, `hush`, `drag`, `look`, `listen`, `medicine`, `dance`, `umbrella`, `snow`, `onair`, `ring`, `alarm`, `worried`, `think`, `read`, `write`, `search`, `command`. You can also use custom motion IDs installed for the pet.
- Set up a reaction in `Pet.Reactions`, for example `{"Id":"yay","Name":"Celebrate","Motion":"praise","Say":"Well done!","Effect":"confetti","Seconds":3}`. Use its `Id` in the MOD's `reaction` output. `Name`, `Motion`, `Say`, `Sound`, `Effect` and `Seconds` are optional. Set `Speak` to `false` to disable speech for that reaction. Effects are `confetti`, `hearts`, `stars` and `ring`. Looping motions can run for 1–60 seconds (3 by default).
- The pet that reads MOD notices (**Notification readers** in the **Pet** tab; the first pet unless changed, or when the assigned pet is not shown) performs the gesture once after each tap or hold, or when the JSON result changes from the previous scheduled refresh. Changes to formatting or object key order alone count as the same result.
- In the **Pet** tab, **Play pet gestures from MOD results** controls this behavior (`Pet.ModMotion`, on by default). DisplayDeck skips the gesture while the screen is locked to the current page, when the pet is hidden, when the ID is unusable, or when the requested motion has no artwork. The tile displays the result as usual. An unusable `reaction` ID also prevents a fallback to `motion`.
- **Try it now** and `--ai mod-check --run` leave the pet as is. `mod-check --run` includes `motion` and `reaction` in `run.result` and reports IDs that fail the format check in `warnings`.

**Tile images (since 2.0)**

- Use a `.png`, `.jpg` or `.webp` file up to 4 MB. Links, `..` and path separators inside filenames are disallowed. The only permitted prefix is `data/`. Unreadable or invalid images are skipped and the rest of the result is handled as usual.
- On a tile at least two cells wide or tall, the image fills as much of the tile as its aspect ratio allows. The theme color fills any margins, and a small strip at the bottom displays `text` if supplied. A one-cell tile displays its usual icon and text.
- The file's modification time and size are checked on every output. If either changes, the image is reloaded even if the name stays the same. For a graph drawn on each run, write it to `DISPLAYDECK_MOD_DATA` and return a value like `data/graph.png`.
- In 2.0, you can omit both `text` and `sub` when returning `say`, `tileImage` or `actions`. Include `text` to display a result on a 1×1 tile. To avoid an output error in earlier versions, include `text` or `sub` when returning `tileImage` or `actions`.

**Integration actions (since 2.0)**

| Example output | Declaration in mod.json | Action |
|---|---|---|
| `{"type":"openUrl","url":"https://example.org/"}` | `openUrl` | Opens the default browser. HTTP and HTTPS URLs only. At most one per output |
| `{"type":"page","page":2}` | `page` | Goes to a page in the current set, numbered from 1. Use `"next"` or `"prev"` to step between pages and wrap at the ends |
| `{"type":"set","set":"Work","page":1}` | `page` | Switches to the named set and the specified page, numbered from 1 |
| `{"type":"sound","file":"ding.wav"}` | `sound` | Plays a `.wav` file up to 2 MB directly inside the MOD folder, using the tap sound playback and volume. Links and subfolders are disallowed |

- DisplayDeck considers the array in order and handles up to three actions with matching declarations and valid syntax. Missing sets or pages and unreadable sounds are skipped. Undeclared actions are logged. No actions are performed for scheduled (`interval`) or test (`test`) runs, or from output containing an `error`.

**Weather**

| Field | Type | Optional | Meaning |
|---|---|---|---|
| `area` | text | yes | Area name. Cut at 40 characters |
| `weather` | text | * | Weather description (e.g. "Cloudy"). Cut at 40 characters |
| `icon` | text | yes | Weather icon: one of `sun`, `partly` (partly cloudy), `cloud`, `rain`, `snow`, `thunder`, `fog` (lowercase). Any other value or empty means no icon |
| `max` | number | * | High temperature (°C). Rounded to an integer |
| `min` | number | * | Low temperature (°C). Rounded to an integer |
| `pop` | number | yes | Chance of precipitation (%). Rounded to an integer. "—" if missing |
| `now` | number | yes | Current temperature (°C). Rounded to one decimal. Not shown outside -70 to 70 |
| `tomorrow` | boolean | yes | If `true`, shown as tomorrow's forecast (only for the boolean `true`) |
| `error` | text or null | yes | Same as for tiles |

\* At least one of `weather`, `max` and `min` is needed.

- Layout: one line on the clock card such as "Tomorrow Area Weather Now 15.3° (18°/9°) rain 10%", with the attribution (`creditShort`) next to it. The weather tile and weather part show the icon, temperatures, chance of precipitation and attribution.
- A result is shown for up to 12 hours. After that it is no longer shown.

**When something goes wrong** (text shown on screen)

| What happened | Tile | Weather |
|---|---|---|
| JSON cannot be read, a needed field is missing, or nothing was written and the exit code is 0 | "Cannot read the MOD's output" | "Cannot read the weather MOD's output" |
| `error` contains text | That text | That text |
| Nothing was written and the exit code is not 0 | "Exit code N" | Same |
| Time limit exceeded | "Stopped: it did not finish within 15 seconds" | "…within 20 seconds" |
| It cannot be started | "Cannot run: …" | Same |
| MOD not found | "MOD not found (it is not in the mods folder)" | "The weather MOD was not found" |
| Not approved yet | "This MOD has not been approved yet (approve it in the settings to use it)" | "This weather MOD has not been approved yet (approve it in the settings to use it)" |

- If something was written, the exit code is not looked at. Even when something goes wrong, it is best to write JSON with `error` and exit with 0 (the sample MODs do this).
- A tile shows the failure text and changes its frame color. Failures are also written to DisplayDeck's log (`<settings folder>\logs\displaydeck-yyyyMMdd.log`) as "MOD の失敗: <id> <text>".
- For weather, if there is an earlier successful result (within 12 hours), it stays on screen after a failure. If there is none, the failure text is shown in the weather line.

### 8. Safety and approval

- A MOD runs on this PC as an ordinary program with the same rights as the user. DisplayDeck does not sandbox MODs (whatever the user can do with files, the network and other programs, a MOD can do too). In normal use, DisplayDeck runs MODs approved with **Verify and use this MOD** or **Install and use**.
- **The approval screen shows**: name and version, the folder (full path), the file that will run (full path), the hosts (`hosts`, or "-" if none), and "A MOD runs as a program on this PC. Only use MODs from sources you trust." The default button is "No".
- **Integration actions (since 2.0)**: The approval screen also lists actions declared in mod.json under `actions`. DisplayDeck only performs declared actions returned by an approved tile MOD after a press or long press. Changes to mod.json, including new action declarations, require approval again.
- **MODs made by your AI (since 2.2)**: When your AI agent runs `DisplayDeck.exe --ai mod-install <folder>`, the touch screen shows an approval card (name, kind, the file it runs, hosts, the actions it may request, where it goes and the start of the file it runs). DisplayDeck stages a copy in `mods\.ai-mod-stage-…` before showing the card. **Install and use** puts that copy in place and records its approval mark.
- To **test a MOD made by your AI**, use `--ai mod-check <folder>` to check the format. With `--run`, it runs the MOD once, even before touch-screen approval. The script can make network requests and write files during the test. `DISPLAYDECK_MOD_DATA` points to `%TEMP%\displaydeck-mod-test\<id>`.
- **The approval mark**: a SHA-256 hash over every file in the MOD folder (README, images and subfolders included), in name order, covering each relative path, size and content. One line, `<id> <hash>`, is added to `<settings folder>\data\mod-approved.txt`.
- The hash is taken before the approval screen is shown, and that hash is what gets approved (if the contents change while the screen is open, only what was shown is approved).
- **When approval is needed again**: changing, adding, removing or renaming any file in the folder, or changing the id. The MOD will not run until it is approved again (going back to contents that were approved before makes it run again). Changing values in the setting fields does not need re-approval.
  - So a MOD should not write into its own folder (put logs and caches in `DISPLAYDECK_MOD_DATA`).
- **MODs that cannot be used**: more than 200 files, more than 20 MB in total, subfolders deeper than 8 levels, any links, or unreadable files. The message "This MOD cannot be used (…)" appears and it cannot be approved. Leaving `.git` or similar in a folder you are working on makes it easy to go over 200 files.
- The approval mark belongs to this PC only. Wherever you distribute a MOD, each user approves it themselves.
- **What DisplayDeck passes to a MOD** is only the environment variables in section 6 and the ordinary environment variables DisplayDeck inherited. It does not pass the contents of DisplayDeck's settings file, other tiles' settings, or secrets such as the calendar URL or the OBS password (but since a MOD runs with the user's rights, it can read any file the user can).
- Values in the setting fields are stored unencrypted in the settings file (`config\layout.json`) and are included in settings exports.

### 9. Requests to MOD makers

These are requests, not rules.

- Do not send the user's information (file contents, locations, the PC's name, etc.) in ways the user cannot see.
- List every host you connect to in `hosts`, honestly (DisplayDeck does not check `hosts`, so users rely on what you write).
- When using another service (a weather API, etc.), follow its terms, rate limits and attribution rules. Put the attribution in `credit`, `creditShort` and `creditUrl`. Do not use private APIs or other apps' login data (tokens, cookies, etc.).
- Use `DISPLAYDECK_USER_AGENT` for network requests.
- Output one UTF-8 JSON object. Even on failure, write JSON with `error`.
- Finish well within the time limit (15 seconds for tiles, 20 for weather). Give network requests your own short timeout (the sample MODs use 10 seconds).
- Do not repeat the same request over and over (keep results in `DISPLAYDECK_MOD_DATA`, for example). Set a weather MOD's `intervalMinutes` and a tile MOD's `intervalSeconds` to fit the service's limits.
- The same MOD can run more than once at the same time, so write files in `DISPLAYDECK_MOD_DATA` in a way that does not corrupt them.
- Put large data such as lists in a file inside the MOD folder (it may be a compressed zip; Windows PowerShell 5.1 can read it with System.IO.Compression) instead of writing it into the script, and read only what you need on each run. This keeps the script small and fast. Keep within the limits for the whole MOD folder (section 8).
- Use `"cursor": true` only in MODs that use the cursor information (each run reads one pixel of the screen). Do not save or send the cursor information.
- Do not ask for secrets such as passwords or API keys in the setting fields (they are stored and exported unencrypted).
- Show `error` and other text in the user's language by looking at `DISPLAYDECK_LANG` (English if that is not possible).

### 10. Minimal examples

Neither uses the network. Put the folder in mods, then "Refresh list" → choose it → "Verify and use this MOD" → "Try it now" ("Test read" for weather). The .ps1 files use only ASCII, so they work without a BOM.

**Tile: counts up on each press** (`mods\counter\`)

`mod.json`

```json
{
  "id": "counter",
  "kind": "tile",
  "name": "Counter",
  "name_ja": "カウンター",
  "version": "1.0.0",
  "command": "counter.ps1",
  "hosts": [],
  "settings": [
    { "key": "step", "label": "Step", "label_ja": "増やす数", "default": "1" }
  ]
}
```

`counter.ps1`

```powershell
# Counts up each time the tile is pressed. No network.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

$step = 0
if (-not [int]::TryParse($env:DISPLAYDECK_SETTING_STEP.Trim(), [ref]$step)) {
    Out-Json @{ error = 'Step must be a whole number' }
    exit 0
}
$file = Join-Path $env:DISPLAYDECK_MOD_DATA 'count.txt'
$n = 0
if (Test-Path -LiteralPath $file) { $n = [int](Get-Content -LiteralPath $file -Raw) }
$n += $step
Set-Content -LiteralPath $file -Value $n -Encoding ASCII
Out-Json @{ text = [string]$n; sub = 'step ' + $step }
```

**Weather: returns a fixed forecast** (`mods\sample-weather\`)

`mod.json`

```json
{
  "id": "sample-weather",
  "kind": "weather",
  "name": "Sample weather",
  "name_ja": "見本の天気",
  "version": "1.0.0",
  "command": "weather.ps1",
  "intervalMinutes": 60,
  "credit": "Sample data (not real weather)",
  "credit_ja": "見本のデータ（本当の天気ではありません）",
  "creditShort": "Sample",
  "hosts": [],
  "settings": [
    { "key": "area", "label": "Area name", "label_ja": "地域の名前", "default": "Sample City" }
  ]
}
```

`weather.ps1`

```powershell
# Returns a fixed forecast. A real MOD would read a weather service here.
$ErrorActionPreference = 'Stop'

function Out-Json($obj) {
    $json = ConvertTo-Json -InputObject $obj -Compress
    $bytes = (New-Object System.Text.UTF8Encoding($false)).GetBytes($json)
    $out = [Console]::OpenStandardOutput()
    $out.Write($bytes, 0, $bytes.Length)
    $out.Flush()
}
trap { Out-Json @{ error = 'Failed' }; exit 0 }

Out-Json @{
    area = $env:DISPLAYDECK_SETTING_AREA.Trim()
    weather = 'Sunny'
    icon = 'sun'
    max = 18; min = 9; pop = 10; now = 15.3
    tomorrow = $false
    error = $null
}
```

**Sample repositories**

- Dice MOD (tile): https://github.com/willailora/DiceDisplayDeckMOD — an example of reading settings, per-language text, icons and UTF-8 output. It is also included in DisplayDeck's release zip.
- Open-Meteo MOD (weather): https://github.com/willailora/Open-MeteoDisplayDeckMOD — an example of how to make a weather MOD that fetches data over the network (`hosts`, attribution, caching in `DISPLAYDECK_MOD_DATA`, network timeouts). It is not a DisplayDeck feature.

### 11. Versions this specification applies to

- MODs were added in DisplayDeck 1.0.0 (November 2026). Bundling the Dice MOD in the release zip, and also reading the program's mods folder, started in 1.0.0.
- This specification was checked against the 1.8.0 code (including the waiting line and interruption in "When notifications overlap" in section 7). From 1.0.0 to 1.6.0, the rules for mod.json, environment variables and output did not change. What 1.8 added is in the 1.8.0 line below.
- 1.2.0: the default button on the approval screen became "No".
- 1.5.0: icon recoloring was added, but MOD icons are not included (section 4).
- There is no 1.7; what was being built as 1.7 comes together in 1.8 (December 1, 2026). Items that earlier said "since 1.7" are all since 1.8.
- 1.8.0 (released December 2, 2026): `iconTint` (section 4), `intervalSeconds` (sections 3 and 5) and the categories `tags` (section 3) are added to mod.json, `choices` to setting fields (section 3), `hold`, `cursor` and `input` (sections 3 and 5), the environment variables `DISPLAYDECK_TRIGGER`, `DISPLAYDECK_INPUT_<KEY>` and `DISPLAYDECK_CURSOR_*` (section 6), and `icon`, `state`, `progress`, `color`, `colors`, `detail`, `say` and `sayImage` to the tile output (section 7). `input` can also describe two windows (press and long press). A window for importing MODs from a MOD collection is added too (section 2). Older versions of DisplayDeck skip these (the icon keeps its own colors, the tile runs only when pressed, settings are free text fields, `DISPLAYDECK_TRIGGER` is empty, and the result is text only; there is no long press, input window or cursor information).
- 2.0 (Rust edition): Adds `tileImage` and `actions` to tile output and the `actions` declaration to mod.json (sections 3, 7 and 8). Earlier versions skip these fields. Include `text` or `sub` to avoid an output error in earlier versions.
- There is no 2.1; 2.2 follows 2.0.1.
- 2.2: Adds the pet gesture fields `motion` and `reaction` to tile output (section 7), and the `--ai mod-check` and `--ai mod-install` commands for checking and installing a MOD from an AI agent (section 8). Earlier versions skip these fields. Even for a MOD that returns only a gesture, include `text` or `sub` to avoid an output error in earlier versions.
