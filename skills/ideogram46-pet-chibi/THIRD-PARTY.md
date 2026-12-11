# Third-party software and models / 第三者のソフトとモデル

The two Ideogram skills (`ideogram46-pet-motion`, `ideogram46-pet-chibi`) contain scripts, recipes and workflow files only.
**They contain no model files.** You download the models yourself and you agree to their terms.
この 2 つのスキルに入っているのは、スクリプト・レシピ・ワークフローのファイルだけです。**モデルのファイルは入っていません。**
モデルは自分でダウンロードし、その規約に自分で同意することになります。

| What / 何 | By / 作者 | Terms and source / 規約と入手先 |
|---|---|---|
| Ideogram 4.6 (the image model) | Ideogram, Inc. | Ideogram 4.6 is provided under and subject to the Ideogram Non-Commercial Model Agreement available at https://github.com/ideogram-oss/ideogram4.6/blob/main/model_licenses/LICENSE-IDEOGRAM-4-6-NON-COMMERCIAL . All rights reserved. Copyright © Ideogram, Inc. |
| `ideogram_4.6_int8_convrot_gptq.safetensors` (INT8 conversion of Ideogram 4.6; unofficial, modified from the original) | tjpa | https://huggingface.co/tjpa/Ideogram-4.6-dev-int8-GPTQ |
| `ideogram46_magic_prompt_bf16.safetensors` (Magic Prompt LoRA; unofficial conversion for ComfyUI) | AI-Joe-git | https://huggingface.co/AI-Joe-git/Ideogram-4.6-dev-ComfyUI-INT8 |
| Qwen3-VL-8B INT8 (text and image encoder), FLUX.2 VAE | their authors / 各作者 | Each has its own license. Read the pages you downloaded them from. / それぞれの規約があります。入手したページで確かめてください。 |
| ComfyUI | https://github.com/comfyanonymous/ComfyUI | The skills talk to a running ComfyUI through its HTTP API and contain no ComfyUI code. / 動いている ComfyUI と HTTP の API で話すだけで、ComfyUI のコードは入っていません。 |
| ComfyUI templates for Ideogram 4.6 | Comfy-Org (https://github.com/Comfy-Org/workflow_templates) | `ideogram46-pet-chibi/templates/*.json` are workflow graphs adapted from them. `ideogram46-pet-motion` reads one node's input layout from the template you export yourself and ships no copy. / `ideogram46-pet-chibi/templates/*.json` は、これを元に作ったワークフローです。`ideogram46-pet-motion` は、自分でエクスポートしたテンプレートから 1 つのノードの入力の形を読むだけで、写しは同梱していません。 |

This repository is not affiliated with, and is not endorsed by, Ideogram, Inc., ComfyUI, or the authors above.
Check the terms yourself before you use the results for anything beyond your own use. Everything is at your own risk.
このリポジトリは、Ideogram, Inc.・ComfyUI・上の作者とは無関係で、承認も受けていません。自分で使う範囲を超えて使うときは、規約を自分で確認してください。すべて自己責任です。
