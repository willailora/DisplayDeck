"""Qwen-Image 2.1 の参照編集で、ペットの動き（DisplayDeck の動きパックと、ペット本体）を作る。

    python motion.py prepare recipe.json RUN [--models models.json]
    python motion.py render RUN [--server http://127.0.0.1:8188]
    python motion.py export RUN [--pet]

ComfyUI とは HTTP の API だけで話す（絵は /upload/image で送り、/view で受け取る）。必要なのは Pillow と NumPy。
"""
import argparse
import io
import json
import shutil
import sys
import time
import uuid
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

MODELS = {
    "unet": "qwen_image_2.1_int8_convrot.safetensors",
    "clip": "qwen3vl_8b_int8_convrot.safetensors",
    "vae": "qwen_image_2.1_vae_bf16.safetensors",
}
SIZE = (768, 832)
CELL = (192, 208)
CELL_HEIGHT, CELL_FEET = 182, 203
ROWS = ["idle", "running-right", "running-left", "waving", "jumping", "failed", "waiting", "running", "review"]
ROW_FRAMES = [6, 8, 8, 4, 5, 8, 6, 6, 6]
# DisplayDeck の基本の行のコマの長さ（プレビュー用。本体は自分の表を使う）
ROW_MS = [[280, 110, 110, 140, 140, 320], [120] * 7 + [220], [120] * 7 + [220], [140] * 3 + [280], [140] * 4 + [280],
          [140] * 7 + [240], [150] * 5 + [260], [120] * 5 + [220], [150] * 5 + [280]]
BACKGROUNDS = {"green": ("绿", (0, 255, 0), 1), "blue": ("蓝", (0, 0, 255), 2)}
DARK = (24, 26, 34)


# ---------------------------------------------------------------- レシピ

def motion_id_ok(text):
    return 1 <= len(text) <= 32 and all(c.islower() or c.isdigit() or c in "_-" for c in text) and text.isascii()


def load_recipe(path):
    recipe = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    errors = []
    if recipe.get("background", "green") not in BACKGROUNDS:
        errors.append("background は green か blue")
    seen = set()
    for m in recipe.get("motions", []):
        mid = m.get("id", "")
        if not motion_id_ok(mid) or mid in seen:
            errors.append(f"id が重複か、英小文字・数字・-・_ の 1〜32 字でない: {mid!r}")
        seen.add(mid)
        if m.get("guide") not in (None, "walk", "jump"):
            errors.append(f"{mid}: guide は walk か jump")
        if not m.get("guide") and not m.get("poses"):
            errors.append(f"{mid}: poses が無い")
        if m.get("row") not in (None, *ROWS):
            errors.append(f"{mid}: row は {', '.join(ROWS)} のどれか")
        if not 1 <= m.get("frames", 8) <= 8:
            errors.append(f"{mid}: frames は 1〜8")
    if not recipe.get("motions"):
        errors.append("motions が空")
    if errors:
        raise SystemExit("レシピを直してください:\n  " + "\n  ".join(errors))
    return recipe


def poses_of(motion):
    """指示の一覧。guide の動きは姿勢図の枚数だけ。"""
    if motion.get("guide") == "walk":
        action = motion.get("action", "侧身朝向画面右侧走路，头也朝向画面右侧露出侧脸、眼睛看前方")
        return [action] * 8
    if motion.get("guide") == "jump":
        return motion.get("actions", [
            "开心地双脚并排踩在地面上屈膝半蹲准备起跳，双手握拳收在胸前，张嘴笑着看观众",
            "开心地向上跳起，双脚踮起离地，双手抬到肩膀高度，张嘴笑着看观众",
            "开心地跳在空中，双膝弯曲双脚向后抬起，双手张开举在头两侧，张嘴笑着看观众"])
    return motion["poses"]


def chain_base_index(motion):
    return 0 if motion.get("setup") else 1


def is_chained(motion, index):
    """2 ポーズ目以降を、小物のある絵を元に描くか。"""
    return bool(motion.get("prop")) and not motion.get("guide") and index != chain_base_index(motion) and index > 0


# ---------------------------------------------------------------- ComfyUI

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
        """絵を ComfyUI の input/qwen21-pet に置いて、LoadImage の名前を返す。"""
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


def graph(models, image, prompt, seed, guide=None):
    nodes = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": models["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": models["clip"], "type": "qwen_image", "device": "default"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": models["vae"]}},
        "4": {"class_type": "QwenImage21Cache", "inputs": {"model": ["1", 0], "device": "auto", "dtype": "default"}},
        "5": {"class_type": "LoadImage", "inputs": {"image": image}},
        "6": {"class_type": "TextEncodeQwenImage21", "inputs": {"clip": ["2", 0], "vae": ["3", 0], "prompt": prompt,
                                                               "negative_prompt": "", "resolution": 0, "images.image_1": ["5", 0]}},
        "7": {"class_type": "KSampler", "inputs": {"model": ["4", 0], "seed": seed, "steps": 25, "cfg": 1.0, "sampler_name": "euler",
                                                   "scheduler": "simple", "positive": ["6", 0], "negative": ["6", 1],
                                                   "latent_image": ["6", 2], "denoise": 1.0}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"images": ["8", 0], "filename_prefix": "qwen21-pet/pose"}},
    }
    if guide:
        nodes["10"] = {"class_type": "LoadImage", "inputs": {"image": guide}}
        nodes["6"]["inputs"]["images.image_2"] = ["10", 0]
    return nodes


def prompt_for(recipe, motion, index, action):
    word, _, _ = BACKGROUNDS[recipe.get("background", "green")]
    subject = recipe.get("subject", "角色")
    keep = ("保持角色的脸、发型、发色、配饰、" + ("" if motion.get("costume") else "服装、鞋子、")
            + f"身体比例、大小和画风完全一致。纯{word}色背景，无阴影，全身可见。")
    still = "" if motion.get("posture") else "站立的位置和脚的位置不变。"
    if motion.get("guide"):
        return (f"让<image1>中的{subject}摆出<image2>骨架图的姿势：{action}。腿和手臂的位置与骨架图一致。{keep}不要画出骨架线。")
    if is_chained(motion, index):
        return (f"修改<image1>中的{subject}：{action}。<image1>中的道具和物品必须是同一件：颜色、形状、大小、花纹完全不变，"
                f"不要添加别的物品。站立或坐着的位置不变。{keep}")
    return f"修改<image1>中的{subject}：{action}。{still}{keep}"


# ---------------------------------------------------------------- 姿勢図（OpenPose の色の棒人間）

LIMBS = [("neck", "rsho", (255, 0, 0)), ("neck", "lsho", (255, 85, 0)), ("rsho", "relb", (255, 170, 0)),
         ("relb", "rwri", (255, 255, 0)), ("lsho", "lelb", (170, 255, 0)), ("lelb", "lwri", (85, 255, 0)),
         ("neck", "rhip", (0, 255, 0)), ("rhip", "rkne", (0, 255, 85)), ("rkne", "rank", (0, 255, 170)),
         ("neck", "lhip", (0, 255, 255)), ("lhip", "lkne", (0, 170, 255)), ("lkne", "lank", (0, 85, 255)),
         ("neck", "nose", (0, 0, 255)), ("nose", "reye", (85, 0, 255)), ("reye", "rear", (170, 0, 255)),
         ("nose", "leye", (255, 0, 255)), ("leye", "lear", (255, 0, 170))]


def side(top, hipy, near, far, near_arm, far_arm, cx=390):
    """右向きの横姿（手前が右半身）。"""
    return {"nose": (cx + 34, top + 66), "neck": (cx + 2, top + 128), "reye": (cx + 22, top + 52), "leye": (cx + 38, top + 52),
            "rear": (cx - 8, top + 58), "rsho": (cx - 12, top + 150), "lsho": (cx + 14, top + 148), "rhip": (cx - 6, hipy),
            "lhip": (cx + 8, hipy), "rkne": near[0], "rank": near[1], "lkne": far[0], "lank": far[1],
            "relb": near_arm[0], "rwri": near_arm[1], "lelb": far_arm[0], "lwri": far_arm[1]}


def front(dy, hip_y, knees, ankles, elbows, wrists):
    """正面（本人の右半身は画面の左）。"""
    return {"nose": (384, 122 + dy), "neck": (384, 176 + dy), "reye": (372, 106 + dy), "leye": (396, 106 + dy),
            "rear": (360, 114 + dy), "lear": (408, 114 + dy), "rsho": (336, 190 + dy), "lsho": (432, 190 + dy),
            "rhip": (356, hip_y), "lhip": (412, hip_y), "rkne": knees[0], "lkne": knees[1], "rank": ankles[0],
            "lank": ankles[1], "relb": elbows[0], "lelb": elbows[1], "rwri": wrists[0], "lwri": wrists[1]}


def guide_points(kind, i):
    """姿勢図の 1 枚（足元 y=812・身長約 686 の下書き）。"""
    if kind == "jump":
        return [
            front(100, 540, ((346, 660), (422, 660)), ((362, 785), (406, 785)), ((290, 400), (478, 400)), ((352, 356), (416, 356))),
            front(20, 430, ((364, 610), (404, 610)), ((368, 785), (400, 785)), ((284, 316), (484, 316)), ((318, 236), (450, 236))),
            front(20, 430, ((346, 590), (422, 590)), ((344, 690), (424, 690)), ((262, 262), (506, 262)), ((266, 158), (502, 158))),
        ][i]
    front_leg, back_leg = ((462, 590), (540, 778)), ((340, 592), (262, 746))
    stand, swing = ((394, 590), (390, 790)), ((452, 562), (388, 696))
    ahead, behind = ((452, 384), (506, 448)), ((340, 386), (292, 452))
    mid_a, mid_b = ((380, 392), (384, 470)), ((410, 390), (440, 462))
    keys = [side(134, 412, front_leg, back_leg, behind, ahead), side(118, 398, stand, swing, mid_a, mid_b),
            side(134, 412, back_leg, front_leg, ahead, behind), side(118, 398, swing, stand, mid_b, mid_a)]
    a, b = keys[i // 2], keys[(i // 2 + i % 2) % 4]
    return {k: ((a[k][0] + b[k][0]) / 2, (a[k][1] + b[k][1]) / 2) for k in a}


def guide_image(kind, i, body):
    """参照元の人物の高さと位置に合わせて姿勢図を描く。"""
    factor = 1.14 * body["height"] / 784
    image = Image.new("RGB", SIZE, (0, 0, 0))
    d = ImageDraw.Draw(image)
    points = {k: (body["center"] + (x - 384) * factor, body["feet"] - (812 - y) * factor)
              for k, (x, y) in guide_points(kind, i).items()}
    for a, b, color in LIMBS:
        if a in points and b in points:
            d.line([points[a], points[b]], fill=tuple(int(c * 0.75) for c in color), width=14)
    for x, y in points.values():
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(255, 255, 255))
    return image


# ---------------------------------------------------------------- 絵の加工

def cutout(image, channel):
    """単色の下地（channel=1 緑・2 青）を抜いた RGBA にする。"""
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


def measure(keyed):
    """人物（下地でない所）の足元・高さ・上半身の中心。"""
    rows, cols = np.nonzero(np.array(keyed.getchannel("A")) > 128)
    if not rows.size:
        raise ValueError("下地以外の画素がありません")
    top, feet = int(rows.min()), int(rows.max()) + 1
    upper = rows < top + (feet - top) * 0.4
    return {"feet": feet, "height": feet - top, "center": float(np.median(cols[upper]))}


def settle(pose, base):
    """描いた絵の、変わっていない所を元の画素へ戻す。変わった所が大きければ描いたまま。"""
    pose, base = np.array(pose.convert("RGB")).astype(float), np.array(base.convert("RGB")).astype(float)
    if pose.shape != base.shape:
        return Image.fromarray(pose.astype(np.uint8))
    h, w = pose.shape[:2]
    top, bottom, left, right = int(h * 0.625), int(h * 0.96), int(w * 0.26), int(w * 0.74)
    target = base[top:bottom, left:right]
    # ずれの探索は比べる範囲だけを切り出して行う（画像全体を動かすと遅い）
    _, dx, dy = min((np.abs(pose[top - dy:bottom - dy, left - dx:right - dx] - target).mean(), dx, dy)
                    for dx in range(-4, 5) for dy in range(-4, 5))
    aligned = np.roll(pose, (dy, dx), (0, 1))
    mask = Image.fromarray(((np.abs(aligned - base).max(axis=2) > 26) * 255).astype(np.uint8))
    mask = mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))
    if float((np.array(mask) > 128).mean()) > 0.12:
        return Image.fromarray(pose.astype(np.uint8))
    mask = mask.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(3))
    weight = np.array(mask).astype(float)[..., None] / 255.0
    return Image.fromarray((base * (1 - weight) + aligned * weight).round().astype(np.uint8))


def make_cell(keyed, body, scale, lift=0, torso=False):
    """192×208 のコマ。body は足元と左右の中心。torso は、その絵の上半身の中心で左右をそろえる。"""
    center = measure(keyed)["center"] if torso else body["center"]
    big = keyed.resize((round(keyed.width * scale * 4), round(keyed.height * scale * 4)), Image.LANCZOS)
    canvas = Image.new("RGBA", (CELL[0] * 4, CELL[1] * 4), (0, 0, 0, 0))
    canvas.paste(big, (round((CELL[0] / 2 - center * scale) * 4), round((CELL_FEET - lift - body["feet"] * scale) * 4)))
    out = canvas.resize(CELL, Image.LANCZOS)
    alpha = np.array(out.getchannel("A"))
    touched = bool((alpha[1] > 64).any() or (alpha[-2] > 64).any() or (alpha[:, 1] > 64).any() or (alpha[:, -2] > 64).any())
    alpha[0, :] = alpha[-1, :] = 0
    alpha[:, 0] = alpha[:, -1] = 0
    out.putalpha(Image.fromarray(alpha))
    return out, touched


# ---------------------------------------------------------------- prepare / render

def pose_path(run, motion, index, recipe):
    seed = motion.get("seeds", {}).get(str(index), recipe.get("seed", 874))
    return run / "poses" / motion["id"] / f"{index}-{seed}.png", seed


def prepare(args):
    recipe = load_recipe(args.recipe)
    run = Path(args.run)
    run.mkdir(parents=True, exist_ok=True)
    source = Path(recipe["reference"])
    if not source.is_absolute():
        source = Path(args.recipe).resolve().parent / source
    reference = Image.open(source).convert("RGB")
    if reference.size != SIZE:
        raise SystemExit(f"reference は {SIZE[0]}×{SIZE[1]} の単色の下地の絵にしてください（今は {reference.size}）")
    reference.save(run / "reference.png")
    models = dict(MODELS)
    if args.models:
        models.update(json.loads(Path(args.models).read_text(encoding="utf-8-sig")))
    (run / "models.json").write_text(json.dumps(models, ensure_ascii=False, indent=2), encoding="utf-8")
    shutil.copy2(args.recipe, run / "recipe.json")
    body = measure(cutout(reference, BACKGROUNDS[recipe.get("background", "green")][2]))
    count = sum(len(poses_of(m)) + bool(m.get("setup")) for m in recipe["motions"])
    print(f"準備しました: 動き {len(recipe['motions'])}・描く枚数 {count}（人物の高さ {body['height']}px・足元 {body['feet']}px）")


def render(args):
    run = Path(args.run)
    recipe = load_recipe(run / "recipe.json")
    models = json.loads((run / "models.json").read_text(encoding="utf-8"))
    channel = BACKGROUNDS[recipe.get("background", "green")][2]
    reference = Image.open(run / "reference.png").convert("RGB")
    body = measure(cutout(reference, channel))
    comfy = Comfy(args.server)
    original = comfy.upload(reference, f"{run.name}-reference.png")
    done, failed = 0, []
    for motion in recipe["motions"]:
        poses = poses_of(motion)
        base_name = None
        indices = ([0] if motion.get("setup") else []) + list(range(1, len(poses) + 1))
        for index in indices:
            target, seed = pose_path(run, motion, index, recipe)
            if target.exists():
                continue
            action = motion["setup"] if index == 0 else poses[index - 1]
            try:
                image, guide = original, None
                if motion.get("guide"):
                    guide = comfy.upload(guide_image(motion["guide"], index - 1, body), f"{run.name}-{motion['id']}-{index}-guide.png")
                elif is_chained(motion, index):
                    if base_name is None:
                        base_path, _ = pose_path(run, motion, chain_base_index(motion), recipe)
                        base = Image.open(base_path).convert("RGB")
                        base = base if motion.get("costume") else settle(base, reference)
                        base_name = comfy.upload(base, f"{run.name}-{motion['id']}-base.png")
                    image = base_name
                comfy.render(graph(models, image, prompt_for(recipe, motion, index, action), seed, guide), target)
                done += 1
                print(f"描いた {motion['id']} {index}", flush=True)
            except Exception as error:  # 1 枚の失敗で止めない
                failed.append(f"{motion['id']}/{index}: {str(error)[:200]}")
                print("失敗", failed[-1], flush=True)
    print(f"描いた {done} 枚・失敗 {len(failed)} 枚")
    if failed:
        sys.exit(1)


# ---------------------------------------------------------------- export

def sequence(motion, count, has_still):
    """コマの並び（0 = 最初の絵）。has_still は 0 番を前後に挟むか。"""
    frames = motion.get("frames", 8)
    if motion.get("timeline"):
        return motion["timeline"]
    if motion.get("guide") == "walk":
        return [1, 2, 3, 4, 5, 6, 7, 8]
    if motion.get("guide") == "jump":
        return [1, 2, 3, 1, 0]
    body = list(range(1, count + 1))
    if len(body) > 2:
        body += [body[-2]]
    if motion.get("loop", True) or not has_still:
        return [body[i % len(body)] for i in range(frames)]
    if frames < 3:
        return [0, 1][:frames]
    return [0] + [body[i % len(body)] for i in range(frames - 2)] + [0]


def motion_cells(run, recipe, motion, reference, channel, warnings):
    """動きのコマ（番号 → 192×208）と並び。"""
    body = measure(cutout(reference, channel))
    scale = CELL_HEIGHT / body["height"]
    poses = poses_of(motion)
    moves = bool(motion.get("guide") or motion.get("posture"))
    base = None
    if motion.get("prop") and not motion.get("guide"):
        base = Image.open(pose_path(run, motion, chain_base_index(motion), recipe)[0]).convert("RGB")
        base = base if motion.get("costume") else settle(base, reference)
        base_body = measure(cutout(base, channel))
    images = {}
    for index in ([0] if motion.get("setup") else []) + list(range(1, len(poses) + 1)):
        path = pose_path(run, motion, index, recipe)[0]
        if not path.exists():
            raise SystemExit(f"まだ描いていない絵があります: {path}")
        image = Image.open(path).convert("RGB")
        if base is not None and index == chain_base_index(motion):
            image = base
        elif not motion.get("guide") and not motion.get("costume"):
            image = settle(image, base if is_chained(motion, index) else reference)
        images[index] = image
    if base is None:
        images.setdefault(0, reference)
    elif not motion.get("setup"):
        images[0] = base
    cells = {}
    for index, image in images.items():
        keyed = cutout(image, channel)
        place = dict(body)
        if moves:
            place["feet"] = measure(keyed)["feet"]
        elif base is not None:
            place["feet"] = base_body["feet"]
        lift = [0, 8, 16][index - 1] if motion.get("guide") == "jump" and index > 0 else 0
        cells[index], touched = make_cell(keyed, place, scale, lift=lift, torso=moves)
        if touched:
            warnings.append(f"{motion['id']}: {index} 番の絵がコマの端に触れています（切れていないか確かめる）")
    order = sequence(motion, len(poses), base is None)
    if base is not None and not motion.get("setup"):
        order = [1 if i == 0 else i for i in order]
    return cells, order


def write_sheet(rows, path):
    sheet = Image.new("RGBA", (CELL[0] * 8, CELL[1] * len(rows)), (0, 0, 0, 0))
    for y, cells in enumerate(rows):
        for x, cell in enumerate(cells[:8]):
            sheet.paste(cell, (x * CELL[0], y * CELL[1]))
    sheet.save(path, "WEBP", lossless=True, exact=True, method=6)


def write_gif(cells, ms, path):
    frames = []
    for cell in cells:
        canvas = Image.new("RGB", CELL, DARK)
        canvas.paste(cell, (0, 0), cell)
        frames.append(canvas.resize((CELL[0] * 2, CELL[1] * 2), Image.LANCZOS))
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0, disposal=1)


def write_review(entries, folder):
    """目で確かめる一覧（違う絵だけを並べる）。"""
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/YuGothB.ttc", 17)
    except OSError:
        font = ImageFont.load_default()
    width, height = CELL[0] * 4 + 16, CELL[1] + 24
    for page in range(0, len(entries), 18):
        part = entries[page:page + 18]
        sheet = Image.new("RGB", (width * 2, height * ((len(part) + 1) // 2)), DARK)
        d = ImageDraw.Draw(sheet)
        for k, (label, cells) in enumerate(part):
            x, y = (k % 2) * width, (k // 2) * height
            d.text((x + 6, y + 2), label, font=font, fill=(255, 230, 120))
            seen = []
            for cell in cells:
                if cell.tobytes() not in [s.tobytes() for s in seen]:
                    seen.append(cell)
            for i, cell in enumerate(seen[:8]):
                if i >= 4:
                    break
                sheet.paste(cell, (x + CELL[0] * i, y + 24), cell)
            d.line([(x + width - 4, y), (x + width - 4, y + height)], fill=(90, 100, 130), width=2)
        sheet.save(folder / f"review-{page // 18}.png")


def export(args):
    run = Path(args.run)
    recipe = load_recipe(run / "recipe.json")
    channel = BACKGROUNDS[recipe.get("background", "green")][2]
    reference = Image.open(run / "reference.png").convert("RGB")
    out = run / "delivery"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    warnings, review, rows, extra, pack = [], [], {}, [], []
    body = measure(cutout(reference, channel))
    still = make_cell(cutout(reference, channel), body, CELL_HEIGHT / body["height"])[0]
    for motion in recipe["motions"]:
        cells, order = motion_cells(run, recipe, motion, reference, channel, warnings)
        row = motion.get("row")
        frames = ROW_FRAMES[ROWS.index(row)] if row else len(order)
        line = [cells[order[i % len(order)]] for i in range(min(frames, 8))]
        ms = motion.get("frameMs") or [motion.get("ms", 200)] * len(line)
        entry = {"id": motion["id"], "name": motion.get("name", motion["id"]), "frames": len(line), "frameMs": ms,
                 "loop": motion.get("loop", True), "cells": line}
        review.append((motion["id"], line))
        if row and args.pet:
            rows[row] = entry
        elif motion.get("extra") and args.pet:
            extra.append(entry)
        else:
            pack.append(entry)
    state = lambda e: {k: e[k] for k in ("id", "name", "frames", "frameMs", "loop")}
    pet_id = recipe.get("pet_id", recipe.get("id", "my-pet"))
    if args.pet:
        folder = out / "pets" / pet_id
        folder.mkdir(parents=True)
        table = []
        for number, name in enumerate(ROWS):
            if name in rows:
                table.append(rows[name]["cells"])
            elif name == "running-left" and "running-right" in rows:
                table.append([c.transpose(Image.FLIP_LEFT_RIGHT) for c in rows["running-right"]["cells"]])
            else:
                table.append([still] * ROW_FRAMES[number])
                warnings.append(f"基本の行 {name} の動きがレシピに無いので、立ち絵を並べました")
        write_sheet(table, folder / "spritesheet.webp")
        (folder / "pet.json").write_text(json.dumps({
            "id": pet_id, "displayName": recipe.get("pet_name", pet_id), "description": recipe.get("description", ""),
            "spritesheetPath": "spritesheet.webp", "spriteVersionNumber": 1, "kind": "person"},
            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if extra:
            write_sheet([e["cells"] for e in extra], folder / "extra.webp")
            (folder / "extra.json").write_text(json.dumps(
                {"version": 1, "spritesheetPath": "extra.webp", "states": [state(e) for e in extra[:64]]},
                ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pack_id = recipe.get("id", "my-motions")
    for number in range(0, len(pack), 64):
        part = pack[number:number + 64]
        name = pack_id if number == 0 else f"{pack_id}-{number // 64 + 1}"
        folder = out / "pet-motions" / pet_id / name
        folder.mkdir(parents=True)
        write_sheet([e["cells"] for e in part], folder / "motions.webp")
        (folder / "pack.json").write_text(json.dumps({
            "version": 1, "id": name, "name": recipe.get("name", name), "author": recipe.get("author", ""),
            "license": recipe.get("license", "Personal use"), "spritesheetPath": "motions.webp",
            "states": [state(e) for e in part]}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    previews = out / "preview"
    previews.mkdir()
    for entry in pack + extra + list(rows.values()):
        write_gif(entry["cells"], entry["frameMs"], previews / f"{entry['id']}.gif")
    write_review(review, out)
    print(f"書き出しました: {out}（パックの動き {len(pack)}・基本の行 {len(rows)}・拡張 {len(extra)}）")
    for line in warnings:
        print("注意:", line)


def main():
    parser = argparse.ArgumentParser(description="Qwen-Image 2.1 でペットの動きを作る")
    commands = parser.add_subparsers(dest="command", required=True)
    p = commands.add_parser("prepare")
    p.add_argument("recipe")
    p.add_argument("run")
    p.add_argument("--models")
    p.set_defaults(run_command=prepare)
    p = commands.add_parser("render")
    p.add_argument("run")
    p.add_argument("--server", default="http://127.0.0.1:8188")
    p.set_defaults(run_command=render)
    p = commands.add_parser("export")
    p.add_argument("run")
    p.add_argument("--pet", action="store_true", help="ペット本体（基本の 9 行と extra.json）も書き出す")
    p.set_defaults(run_command=export)
    args = parser.parse_args()
    args.run_command(args)


if __name__ == "__main__":
    main()
