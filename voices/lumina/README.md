# Lumina's voice for DisplayDeck / DisplayDeck のルミナの声

A reference voice for **Lumina**, the pet included with DisplayDeck 2.0. With a voice engine that copies a voice from a sample
(such as Irodori through kataribe), Lumina reads your notices aloud in her own voice.
DisplayDeck 2.0 に同梱のペット **ルミナ** の参照音声です。声をまねるエンジン（kataribe の Irodori など）につなぐと、ルミナが自分の声で知らせを読み上げます。

You do not need this file to use read-aloud: DisplayDeck reads notices with the voices built into Windows, with nothing to install.
読み上げそのものにはこのファイルは要りません。DisplayDeck は、何も入れなくても Windows に入っている声で知らせを読めます。

- `lumina.wav` — 7.8 seconds, 48 kHz, 16-bit, mono (731 KB)
  SHA-256: `d8b7950c4ef3fcc51269619c1066b5d5319e5b9208e2e4fb421ae9fab44760d4`
  Since DisplayDeck 2.2 this file carries an inaudible watermark that marks it as AI-generated audio (SilentCipher, the same mark Irodori-TTS v5 adds). The voice itself is unchanged.
  DisplayDeck 2.2 から、AI で作った音声であることを示す聞こえない印（透かし。Irodori-TTS v5 が入れるのと同じ SilentCipher の印）を入れたファイルに替えました。声は同じです。

## Setting it up / 入れ方

1. Download `lumina.wav` from this folder.
   このフォルダーの `lumina.wav` をダウンロードします。
2. In DisplayDeck settings, open the **Pet** tab. Under **Speech**, turn on **Read notices aloud**.
   DisplayDeck の設定画面で「ペット」のタブを開き、「読み上げ」の「知らせを読み上げる」をオンにします。
3. Under **Speech engines**, press **Add engine** and add an engine that copies a voice (see below).
   「声のエンジン」の「エンジンを追加」で、声をまねるエンジン（下）を追加します。
4. In **Pet to configure**, choose **Lumina**, then choose the downloaded `lumina.wav` as the **Reference audio**.
   DisplayDeck copies it into the `config\voices` folder.
   「声を設定するペット」で「Lumina」を選び、「参照音声」でダウンロードした `lumina.wav` を選びます（設定のフォルダーの `config\voices` に写されます）。
5. Press **Test read** to hear it (DisplayDeck must be running).
   「試しに読む」で聞いてみてください（DisplayDeck 本体が動いているときだけ）。

## Recommended settings / おすすめの設定

The author uses **Irodori (kataribe)** ([kataribe](https://github.com/Rose3a/kataribe), Irodori-TTS for Windows) with these values.
作者は **Irodori (kataribe)**（[kataribe](https://github.com/Rose3a/kataribe)。Windows 向けの Irodori-TTS の実行環境）で、次の値を使っています。

| Setting / 欄 | Value / 値 |
|---|---|
| Speech engine type / 声のエンジンの種類 | Irodori (kataribe) |
| URL | the address kataribe listens on, e.g. `http://127.0.0.1:50022` / kataribe を起動した所（例 `http://127.0.0.1:50022`） |
| Reference audio / 参照音声 | `lumina.wav` |
| Voice instructions (Irodori) / 声の指示（Irodori） | 20代後半の若い成人女性。明瞭で知的、軽やかで柔らかい中高音。落ち着いた自信と親しみがある。自然な人間の声。急がず歯切れよく、日本語を滑らかにはっきり話す。 |
| Seed (Irodori) / シード（Irodori） | 20261029 |

Other engines that copy a voice from a sample, such as an OpenAI-compatible server or Pocket TTS with a voice-cloning model, can use the
same file. See "Read notices aloud" in the DisplayDeck manual for each engine.
OpenAI 互換のサーバーや、声をまねる版のモデルの Pocket TTS など、参照音声で声をまねるほかのエンジンでも使えます。エンジンごとの使い方は、DisplayDeck の説明書の「知らせを読み上げる」を見てください。

For Qwen3-TTS (OpenAI-compatible, with `tools\tts\qwen3_tts_server.py` in the DisplayDeck ZIP), also enter what the reference says as the **Reference transcript**.
The English voice in DisplayDeck's trailer was made this way, from the same Japanese reference.
Qwen3-TTS（OpenAI 互換。DisplayDeck の zip の `tools\tts\qwen3_tts_server.py`）では、参照音声で話している内容を「参照音声の文字起こし」に入れます。DisplayDeck の紹介動画の英語の声も、同じ日本語の参照音声からこの形で作りました。

| Setting / 欄 | Value / 値 |
|---|---|
| Reference transcript / 参照音声の文字起こし | さあ、地層の奥へ。準備はいい？ドリルの出現率を上げれば、道は見つかるはず。 |

Voice engines and models are not part of DisplayDeck. Install them yourself and follow their own terms.
声のエンジンとモデルは DisplayDeck に入っていません。それぞれの手順で入れ、それぞれの利用条件に従ってください。

## Terms / 使ってよい範囲

This voice was made with Irodori-TTS for Lumina, a character from STARLASTRA by ailora will. You may use it as Lumina's voice in
DisplayDeck. Do not use it to impersonate anyone, and do not redistribute it as your own voice data.
この声は、ailora will の STARLASTRA のキャラクター「ルミナ」のために Irodori-TTS で作ったものです。DisplayDeck のルミナの声として使ってかまいません。
だれかになりすます用途には使わないでください。自分の音声データとして配り直さないでください。
