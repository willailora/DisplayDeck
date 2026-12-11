"""Convert a transparent ComfyUI animation into a single DisplayDeck motion row."""
import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageSequence
import numpy as np


def preview(pack_dir, target):
    """Render the actual packed cells and timings. GIF has one-bit transparency."""
    data=json.loads((pack_dir/'pack.json').read_text(encoding='utf-8'))
    state=data['states'][0]
    with Image.open(pack_dir/data['spritesheetPath']) as sheet:
        frames=[sheet.crop((i*192,0,(i+1)*192,208)).convert('RGBA') for i in range(state['frames'])]
    reference=frames[0].convert('RGB').quantize(colors=255,method=Image.Quantize.MEDIANCUT)
    table=reference.getpalette()[:765]
    table += [0]*(765-len(table))
    table += table[:3]
    reference.putpalette(table)
    gif=[]
    masks=[]
    for rgba in frames:
        alpha=np.asarray(rgba.getchannel('A'))>=128
        indexed=np.array(rgba.convert('RGB').quantize(palette=reference,dither=Image.Dither.NONE))
        indexed[indexed==255]=0
        indexed[~alpha]=255
        frame=Image.fromarray(indexed)
        frame.putpalette(table)
        frame=frame.resize((384,416),Image.Resampling.NEAREST)
        gif.append(frame)
        masks.append(alpha)
    gif[0].save(target,save_all=True,append_images=gif[1:],duration=state['frameMs'],
                loop=0,transparency=255,background=255,disposal=2,optimize=False)
    with Image.open(target) as decoded:
        if decoded.n_frames!=len(frames):
            raise ValueError('GIF frame count changed')
        for i,frame in enumerate(ImageSequence.Iterator(decoded)):
            rgba=np.asarray(frame.convert('RGBA'))[::2,::2]
            if not np.array_equal(rgba[...,3]>0,masks[i]) or frame.info['duration']!=state['frameMs'][i]:
                raise ValueError(f'GIF timing or silhouette changed in frame {i+1}')
            delta=np.abs(rgba[...,:3].astype(float)-np.asarray(frames[i])[...,:3])
            if delta[masks[i]].mean()>7:
                raise ValueError(f'GIF color drift in frame {i+1}')


def pack(animation, destination, motion_id, title, *, loop=False):
    if not re.fullmatch('[a-z0-9_-]{1,32}',motion_id):
        raise ValueError('Use a 1–32 character lowercase motion ID')
    with Image.open(animation) as animated:
        frames = []
        times = []
        for frame in ImageSequence.Iterator(animated):
            rgba = frame.convert('RGBA')
            if rgba.size != (192,208):
                raise ValueError('Expected 192 x 208 frames')
            mask = rgba.getchannel('A')
            bounds = mask.point(lambda p:255 if p>=128 else 0).getbbox()
            if not bounds or min(bounds[:2]) < 1 or bounds[2]>=192 or bounds[3]>=208:
                raise ValueError(f'Empty or clipped frame {len(frames)+1}: {bounds}')
            if any(mask.getpixel(p)>0 for p in ((0,0),(191,0),(0,207),(191,207))):
                raise ValueError('Expected transparent frame corners')
            frames.append(rgba)
            times.append(max(40,min(5000,int(frame.info.get('duration',200)))))
    if not 2 <= len(frames) <= 8 or len({f.tobytes() for f in frames})<2:
        raise ValueError('A motion row requires 2–8 frames and visible variation')
    if destination.exists() and any(destination.iterdir()):
        raise FileExistsError(f'Choose an empty pack folder: {destination}')
    destination.mkdir(parents=True,exist_ok=True)
    sheet = Image.new('RGBA',(1536,208))
    for i,frame in enumerate(frames):
        sheet.paste(frame,(i*192,0))
    path = destination/'motions.webp'
    sheet.save(path,lossless=True,method=6,exact=True)
    with Image.open(path) as check:
        if check.convert('RGBA').tobytes() != sheet.tobytes():
            raise ValueError('The encoded motion sheet differs from its source')
    metadata = {'version':1,'id':motion_id,'name':title,'spritesheetPath':'motions.webp',
                'states':[{'id':motion_id,'name':title,'frames':len(frames),'frameMs':times,'loop':loop}]}
    (destination/'pack.json').write_text(json.dumps(metadata,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('animation',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--id',default='camera-snap')
    parser.add_argument('--title',default='カメラで撮影')
    parser.add_argument('--gif',type=Path,help='Write a 2x transparent GIF of the encoded pack')
    parser.add_argument('--loop',action='store_true',help='Repeat this motion in DisplayDeck')
    args=parser.parse_args()
    pack(args.animation,args.destination,args.id,args.title,loop=args.loop)
    if args.gif:
        preview(args.destination,args.gif)
