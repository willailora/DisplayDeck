"""Qwen-Image 2.1 の参照編集で、キャラクター絵を指定の頭身のペットの原画（768×832・単色の下地）にする。

    python chibi.py prepare RUN --reference art.png --heads 6 [--sample heads.png] [--keep "…"] [--remove "…"]
    python chibi.py render RUN [--server http://127.0.0.1:8188]
    python chibi.py export RUN --pick <seed> [--name my-pet]

--keep・--remove は中国語で書く（英語の指示では体つきがほとんど変わらない）。
"""
import argparse
import io
import json
import time
import uuid
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageFilter

MODELS = {
    "unet": "qwen_image_2.1_int8_convrot.safetensors",
    "clip": "qwen3vl_8b_int8_convrot.safetensors",
    "vae": "qwen_image_2.1_vae_bf16.safetensors",
}
SIZE = (768, 832)
BACKGROUNDS = {"green": ("绿", (0, 255, 0), 1), "blue": ("蓝", (0, 0, 255), 2)}


class Comfy:
    def __init__(self, server):
        self.server = server.rstrip("/")

    def call(self, path, payload=None, data=None, headers=None, raw=False):
        if payload is not None:
            data, headers = json.dumps(payload).encode(), {"Content-Type": "application/json"}
        with urlopen(Request(self.server + path, data, headers or {}), timeout=60) as reply:
            body = reply.read()
        return body if raw else json.loads(body)

    def upload(self, image, name):
        buffer = io.BytesIO()
        image.save(buffer, "PNG")
        boundary = uuid.uuid4().hex
        parts = []
        for key, value in (("overwrite", "true"), ("subfolder", "qwen21-pet")):
            parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{key}"\r\n\r\n{value}\r\n'.encode())
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="image"; filename="{name}"\r\n'
                     "Content-Type: image/png\r\n\r\n".encode() + buffer.getvalue() + b"\r\n")
        parts.append(f"--{boundary}--\r\n".encode())
        reply = self.call("/upload/image", data=b"".join(parts),
                          headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        return f'{reply["subfolder"]}/{reply["name"]}' if reply.get("subfolder") else reply["name"]

    def render(self, graph, target):
        pid = self.call("/prompt", {"prompt": graph, "client_id": str(uuid.uuid4())})["prompt_id"]
        started = time.time()
        while True:
            item = self.call(f"/history/{pid}").get(pid)
            if item:
                break
            if time.time() - started > 900:
                raise TimeoutError("15 分たっても終わりません")
            time.sleep(1)
        if item["status"]["status_str"] != "success":
            raise RuntimeError(str(item["status"]["messages"])[-800:])
        saved = next(v for v in item["outputs"].values() if v.get("images"))["images"][0]
        data = self.call("/view?" + urlencode({k: saved[k] for k in ("filename", "subfolder", "type")}), raw=True)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)


def graph(models, images, prompt, seed):
    nodes = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": models["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": models["clip"], "type": "qwen_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": models["vae"]}},
        "4": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "5": {"class_type": "LoadImage", "inputs": {"image": images[0]}},
        "6": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt,
                                                               "negative_prompt": "", "resolution": 0, "images.image_1": ["5", 0]}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": seed, "steps": 25, "cfg": 1.0, "sampler_name": "euler",
                                                   "scheduler": "simple", "positive": ["6", 0], "negative": ["6", 1],
                                                   "latent_image": ["6", 2], "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "qwen21-pet/chibi"}},
    }
    if len(images) > 1:
        nodes["10"] = {"class_type": "LoadImage", "inputs": {"image": images[1]}}
        nodes["6"]["inputs"]["images.image_2"] = ["10", 0]
    return nodes


def prompt_for(job):
    word = BACKGROUNDS[job["background"]][0]
    subject = job["subject"]
    text = (f"把<image1>中的{subject}改画成{job['heads']}头身的游戏宠物角色，按照这个头身比例调整头的大小、身高和腿的长度，"
            "站姿自然，正面全身可见。保持脸型、五官、发型、发色、服装、鞋子和配饰。")
    if job.get("sample"):
        text += "<image2>只用来参考头身比例，不要参考它的脸、服装、发型和颜色。"
    if job.get("remove"):
        text += f"去掉{job['remove']}，空出的手自然放在身体旁边。"
    if job.get("keep"):
        text += f"{job['keep']}。"
    return text + f"纯{word}色背景，无阴影，整个身体在画面中间，头顶和脚下留少许空白。"


def fit(path, color):
    """絵を 768×832 の単色の下地の中央に収める（出力は参照の大きさになる）。"""
    image = Image.open(path).convert("RGBA")
    image.thumbnail(SIZE, Image.LANCZOS)
    canvas = Image.new("RGBA", SIZE, color + (255,))
    canvas.alpha_composite(image, ((SIZE[0] - image.width) // 2, SIZE[1] - image.height))
    return canvas.convert("RGB")


def prepare(args):
    run = Path(args.run)
    run.mkdir(parents=True, exist_ok=True)
    color = BACKGROUNDS[args.background][1]
    fit(args.reference, color).save(run / "input.png")
    if args.sample:
        fit(args.sample, color).save(run / "sample.png")
    models = dict(MODELS)
    if args.models:
        models.update(json.loads(Path(args.models).read_text(encoding="utf-8-sig")))
    job = {"heads": args.heads, "background": args.background, "subject": args.subject, "keep": args.keep, "remove": args.remove,
           "sample": bool(args.sample), "seeds": [args.seed + i for i in range(args.count)], "models": models}
    (run / "job.json").write_text(json.dumps(job, ensure_ascii=False, indent=2), encoding="utf-8")
    (run / "prompt.txt").write_text(prompt_for(job) + "\n", encoding="utf-8")
    print(prompt_for(job))


def render(args):
    run = Path(args.run)
    job = json.loads((run / "job.json").read_text(encoding="utf-8"))
    comfy = Comfy(args.server)
    images = [comfy.upload(Image.open(run / "input.png"), f"{run.name}-input.png")]
    if job["sample"]:
        images.append(comfy.upload(Image.open(run / "sample.png"), f"{run.name}-sample.png"))
    text = prompt_for(job)
    for seed in job["seeds"]:
        target = run / "candidates" / f"{seed}.png"
        if target.exists():
            continue
        comfy.render(graph(job["models"], images, text, seed), target)
        print("描いた", target.name, flush=True)


def cutout(image, channel):
    arr = np.array(image.convert("RGB")).astype(float)
    others = [c for c in range(3) if c != channel]
    background = np.median(np.concatenate([arr[:4].reshape(-1, 3), arr[-4:].reshape(-1, 3)]), axis=0)
    strength = background[channel] - max(background[others[0]], background[others[1]])
    key = arr[..., channel] - np.maximum(arr[..., others[0]], arr[..., others[1]])
    alpha = np.clip(1.0 - (key - 8.0) / max(strength - 40.0, 60.0), 0.0, 1.0)
    solid = np.array(Image.fromarray(((key < 40) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(7))) == 255
    alpha[solid] = 1.0
    soft = (alpha > 0.15) & (alpha < 1.0)
    unmixed = (arr - (1.0 - alpha[..., None]) * background) / np.maximum(alpha[..., None], 0.15)
    arr = np.where(soft[..., None], np.clip(unmixed, 0, 255), arr)
    limit = np.maximum(arr[..., others[0]], arr[..., others[1]])
    arr[..., channel] = np.where(~solid, np.minimum(arr[..., channel], limit + 6), arr[..., channel])
    near = np.array(Image.fromarray(((alpha > 0.5) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13)))
    alpha[near == 0] = 0.0
    return Image.fromarray(np.dstack([arr, alpha * 255]).round().astype(np.uint8), "RGBA")


def export(args):
    run = Path(args.run)
    job = json.loads((run / "job.json").read_text(encoding="utf-8"))
    color, channel = BACKGROUNDS[job["background"]][1], BACKGROUNDS[job["background"]][2]
    keyed = cutout(Image.open(run / "candidates" / f"{args.pick}.png"), channel)
    box = keyed.getchannel("A").point(lambda a: 255 if a > 128 else 0).getbbox()
    figure = keyed.crop(box)
    # 頭の上と足元に少し空きを残し、足元を y=812 にそろえる（動きの台本の前提）
    scale = min(784 / figure.height, 720 / figure.width)
    figure = figure.resize((round(figure.width * scale), round(figure.height * scale)), Image.LANCZOS)
    out = run / "delivery"
    out.mkdir(parents=True, exist_ok=True)
    character = Image.new("RGBA", SIZE, (0, 0, 0, 0))
    character.alpha_composite(figure, ((SIZE[0] - figure.width) // 2, 812 - figure.height))
    character.save(out / "character.png")
    flat = Image.new("RGBA", SIZE, color + (255,))
    flat.alpha_composite(character)
    flat.convert("RGB").save(out / "reference.png")
    sprite = Image.new("RGBA", (192, 208), (0, 0, 0, 0))
    small_scale = 182 / figure.height
    small = figure.resize((round(figure.width * small_scale), 182), Image.LANCZOS)
    sprite.alpha_composite(small.crop((0, 0, min(small.width, 192), 182)), ((192 - min(small.width, 192)) // 2, 203 - 182))
    sprite.save(out / "sprite.png")
    (out / "name.txt").write_text((args.name or "my-pet") + "\n", encoding="utf-8")
    print(f"書き出しました: {out}（reference.png を動きのレシピの reference にします）")


def main():
    parser = argparse.ArgumentParser(description="Qwen-Image 2.1 でペットの原画を作る")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("prepare")
    p.add_argument("run")
    p.add_argument("--reference", required=True)
    p.add_argument("--heads", type=float, default=6)
    p.add_argument("--sample", help="頭身の見本の絵（2 枚目の参照。顔や服は使わせない）")
    p.add_argument("--subject", default="角色", help="例: 女性・男性・角色")
    p.add_argument("--keep", default="", help="中国語で、必ず残す物")
    p.add_argument("--remove", default="", help="中国語で、外す物（例: 手提包和包带）")
    p.add_argument("--background", default="green", choices=list(BACKGROUNDS))
    p.add_argument("--seed", type=int, default=874)
    p.add_argument("--count", type=int, default=4)
    p.add_argument("--models")
    p.set_defaults(run_command=prepare)
    p = commands.add_parser("render")
    p.add_argument("run")
    p.add_argument("--server", default="http://127.0.0.1:8188")
    p.set_defaults(run_command=render)
    p = commands.add_parser("export")
    p.add_argument("run")
    p.add_argument("--pick", type=int, required=True)
    p.add_argument("--name")
    p.set_defaults(run_command=export)
    args = parser.parse_args()
    if args.command == "prepare" and args.heads == int(args.heads):
        args.heads = int(args.heads)
    args.run_command(args)


if __name__ == "__main__":
    main()
