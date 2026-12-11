"""Prepare a still-image pet reference, render it using local ComfyUI, and measure it."""
import argparse
import hashlib
import json
import re
import shutil
import tempfile
import time
import uuid
from pathlib import Path
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageChops

SKILL = Path(__file__).resolve().parents[1]
EXAMPLE = '小さなパン職人の赤いキツネ。クリーム色の頬、白いコック帽、赤いスカーフ。両手を空けて微笑んでいる。'
TITLES = {'単色背景 · モーション用原画':'reference','透過PNG · 768 × 832':'character','ペット用 · 192 × 208':'sprite'}


def write(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def configure(graph, api, *, mode, description, keep, remove, key, image, seed, slug, head_percent=24, face_percent=75):
    color = {'green':'鮮やかな純緑 (#00ff00)','blue':'鮮やかな純青 (#0000ff)'}[key]
    brief = ['元絵の人物の雰囲気と年齢感を残して、全身をアニメRPGのペット用キャラクタースプライト風に描き直す。' if mode=='reference' else '次の説明から新しい全身のペット用キャラクタースプライトを描く。']
    brief += ['明快なシルエット、整理した線とセル塗り。目の形と顔立ちを自然に保つ。体は指定されたプロポーションに合わせる。',
              'ひとりだけを中央に、頭頂と靴底までを余白込みで収める。正面に近い自然な立ち姿。床・影・文字のない均一な'+color+'の背景。']
    if description:
        brief.append(description)
    if keep:
        brief.append('残す特徴：'+keep)
    if remove:
        brief.append('外すもの：'+remove+'。取り除いた跡も自然に描き直す。')
    channels = [key,'red','blue' if key=='green' else 'green']
    for n in graph['nodes']:
        kind,title=n['type'],n['title']
        values={}
        if kind=='PrimitiveStringMultiline':
            values['value']='\n'.join(brief)
        elif kind=='PrimitiveInt':
            values['value']=head_percent if title.startswith('頭の高さ') else face_percent
        elif kind=='RandomNoise':
            values['noise_seed']=seed
        elif kind=='LoadImage':
            values['image']=image
        elif kind=='ImageToMask':
            values['channel']=channels[int(title.split()[-1])-1]
        elif kind=='SaveImage':
            values['filename_prefix']=f'Ideogram-4.6/Chibi/{slug}/{TITLES[title]}'
        if values:
            n['widgets_values_named'].update(values)
            n['widgets_values']=list(n['widgets_values_named'].values())
            api[str(n['id'])]['inputs'].update(values)
    return graph,api


def put_input(path, input_dir):
    # Decode to a normal orientation and first frame for ComfyUI's LoadImage.
    from PIL import ImageOps
    with Image.open(path) as src:
        rgb=ImageOps.exif_transpose(src).convert('RGBA')
        prepared=Image.new('RGB',rgb.size,'white')
        prepared.paste(rgb,mask=rgb.getchannel('A'))
    signature=hashlib.sha256(f'{prepared.size}:'.encode()+prepared.tobytes()).hexdigest()[:20]
    name=f'Ideogram-4.6/Chibi/source-{signature}.png'
    dest=input_dir/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not dest.exists():
        prepared.save(dest)
    return name


def prepare(args):
    if args.run.exists():
        raise FileExistsError(f'Choose a new run folder: {args.run}')
    if args.reference and not args.input_dir:
        raise ValueError('Supply the input directory of the ComfyUI instance with --input-dir')
    if not 0<=args.seed<2**64:
        raise ValueError('Seed must be an unsigned 64-bit integer')
    if not (0<args.head_percent<100 and args.face_percent>0):
        raise ValueError('Head height must be between 0 and 100%, and face width must be positive.')
    mode='reference' if args.reference else 'text'
    image=put_input(args.reference,args.input_dir) if args.reference else None
    graph=read(SKILL/'templates'/f'{mode}.workflow.json')
    api=read(SKILL/'templates'/f'{mode}.api.json')
    slug=f'{mode}-{args.seed}'
    configure(graph,api,mode=mode,description=args.text or args.direction,keep=args.keep,remove=args.remove,
              key=args.background,image=image,seed=args.seed,slug=slug,head_percent=args.head_percent,face_percent=args.face_percent)
    if args.models:
        replacements={'UNETLoader':('unet','unet_name'),'CLIPLoader':('clip','clip_name'),
                      'VAELoader':('vae','vae_name'),'LoraLoader':('magic','lora_name')}
        overrides=read(args.models)
        if not isinstance(overrides,dict) or not set(overrides)<={v[0] for v in replacements.values()} or not all(isinstance(v,str) and v.strip() for v in overrides.values()):
            raise ValueError('Model overrides must map unet, clip, vae or magic to local loader names')
        for node in graph['nodes']:
            if node['type'] in replacements:
                alias,field=replacements[node['type']]
                if alias in overrides:
                    node['widgets_values_named'][field]=overrides[alias]
                    node['widgets_values']=list(node['widgets_values_named'].values())
                    api[str(node['id'])]['inputs'][field]=overrides[alias]
    args.run.mkdir(parents=True)
    write(args.run/'workflow.json',graph)
    write(args.run/'api.json',api)
    write(args.run/'settings.json',{'mode':mode,'background':args.background,'seed':args.seed,'input':image,
                                    'head_percent':args.head_percent,'face_percent':args.face_percent})
    print(args.run/'workflow.json',flush=True)


def fetch(base, endpoint, payload=None, binary=False):
    data=json.dumps(payload).encode() if payload is not None else None
    try:
        with urlopen(Request(base+endpoint,data,{'Content-Type':'application/json'}),timeout=60) as r:
            return r.read() if binary else json.load(r)
    except HTTPError as exc:
        raise RuntimeError(f'{endpoint} HTTP {exc.code}: {exc.read().decode(errors="replace")}') from exc


def render(args):
    run=args.run
    graph=read(run/'workflow.json')
    record=run/'job.json'
    if record.exists():
        saved=read(record)
        uid,base=saved['prompt_id'],saved['server']
        if args.server and base!=args.server.rstrip('/'):
            raise ValueError('Resume this job on the server in job.json')
    else:
        base=(args.server or 'http://127.0.0.1:8188').rstrip('/')
        payload={'prompt':read(run/'api.json'),'client_id':str(uuid.uuid4()),'extra_data':{'extra_pnginfo':{'workflow':graph}}}
        uid=fetch(base,'/prompt',payload)['prompt_id']
        write(record,{'prompt_id':uid,'server':base})
    print(uid,flush=True)
    while True:
        entry=fetch(base,'/history/'+uid).get(uid)
        if entry:
            break
        q=fetch(base,'/queue')
        if not any(row[1]==uid for row in q['queue_running']+q['queue_pending']):
            entry=fetch(base,'/history/'+uid).get(uid)
            if entry:
                break
            raise RuntimeError('Job missing from queue and history; check server and job.json')
        time.sleep(0.5)
    events=entry['status']['messages']
    if entry['status']['status_str']!='success':
        raise RuntimeError([(p.get('node_id'),p.get('exception_message')) for k,p in events if k=='execution_error'])
    times={k:v['timestamp'] for k,v in events if 'timestamp' in v}
    metrics={'server_seconds':(times['execution_success']-times['execution_start'])/1000,
             'cached_nodes':next((p.get('nodes',[]) for k,p in events if k=='execution_cached'),[])}
    for node in graph['nodes']:
        if node['type']!='SaveImage':
            continue
        role=TITLES[node['title']]
        item=entry['outputs'][str(node['id'])]['images'][0]
        q=urlencode({k:item[k] for k in ('filename','subfolder','type')})
        data=fetch(base,'/view?'+q,binary=True)
        if not data.startswith(b'\x89PNG\r\n\x1a\n'):
            raise ValueError('Expected PNG')
        temp=run/(role+'.part')
        temp.write_bytes(data)
        temp.replace(run/(role+'.png'))
    write(run/'timing.json',metrics)
    print(f"{metrics['server_seconds']:.2f} s · {run/'character.png'}",flush=True)


def export(args):
    started=time.perf_counter()
    if args.destination.exists():
        raise FileExistsError(f'Choose a new destination: {args.destination}')
    if not re.fullmatch('[A-Za-z0-9_-]{1,64}',args.name):
        raise ValueError('Use letters, digits, underscores or hyphens for --name')
    settings=read(args.run/'settings.json')
    with Image.open(args.run/'character.png') as source, Image.open(args.run/'reference.png') as chroma:
        if source.size!=(768,832) or source.mode!='RGBA':
            raise ValueError('Expected the high-resolution 768 × 832 RGBA result')
        if ImageChops.difference(source.convert('RGB'),chroma.convert('RGB')).getbbox():
            raise ValueError('Reference and cutout RGB differ; select the same generation')
        alpha=source.getchannel('A')
        bbox=alpha.getbbox()
        if not bbox or alpha.getextrema()!=(0,255):
            raise ValueError('No foreground or transparent background. Check background color and key.')
        if bbox[0]==0 or bbox[1]==0 or bbox[2]==source.width or bbox[3]==source.height:
            raise ValueError('Silhouette meets the edge. Inspect the raw frame for clipping or stray background before export.')
        matte=source.crop(bbox)
    # Leave space around the head and both sides for subsequent motion; align soles at y=203.
    scale=min(704/matte.width,784/matte.height)
    size=(round(matte.width*scale),round(matte.height*scale))
    pose=matte.resize(size,Image.Resampling.LANCZOS)
    canvas=Image.new('RGBA',(768,832))
    canvas.paste(pose,((768-pose.width)//2,812-pose.height))
    solid=Image.new('RGB',canvas.size,{'green':'#00ff00','blue':'#0000ff'}[settings['background']])
    solid.paste(canvas,mask=canvas.getchannel('A'))
    small=canvas.resize((192,208),Image.Resampling.LANCZOS)
    args.destination.parent.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=args.destination.parent) as tmp:
        dest=Path(tmp)/'out'
        dest.mkdir()
        solid.save(dest/'reference.png')
        canvas.save(dest/'character.png')
        small.save(dest/'sprite.png')
        report={'background':settings['background'],'seed':settings['seed'],'source_box':bbox,
                'sprite_box_alpha128':small.getchannel('A').point(lambda a:255 if a>=128 else 0).getbbox(),
                'server_seconds':read(args.run/'timing.json')['server_seconds']}
        if args.input_dir:
            digest=hashlib.sha256((dest/'reference.png').read_bytes()).hexdigest()[:12]
            rel=f'Ideogram-4.6/Chibi/{args.name}-{digest}.png'
            target=args.input_dir/rel
            target.parent.mkdir(parents=True,exist_ok=True)
            if target.exists() and target.read_bytes()!=(dest/'reference.png').read_bytes():
                raise FileExistsError(target)
            if not target.exists():
                shutil.copyfile(dest/'reference.png',target)
            write(dest/'motion-input.json',{'reference':rel,'background':settings['background']})
        report['export_seconds']=round(time.perf_counter()-started,3)
        write(dest/'report.json',report)
        dest.rename(args.destination)
    print(args.destination/'character.png',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    p=commands.add_parser('prepare')
    p.add_argument('run',type=Path)
    source=p.add_mutually_exclusive_group(required=True)
    source.add_argument('--reference',type=Path)
    source.add_argument('--text')
    p.add_argument('--input-dir',type=Path)
    p.add_argument('--direction',default='')
    p.add_argument('--keep',default='')
    p.add_argument('--remove',default='')
    p.add_argument('--background',choices=('green','blue'),default='green')
    p.add_argument('--seed',type=int,default=246810)
    p.add_argument('--head-percent',type=int,default=24,help='Crown to chin as percent of full standing height')
    p.add_argument('--face-percent',type=int,default=75,help='Cheek-to-cheek width as percent of shoulder width')
    p.add_argument('--models',type=Path,help='Optional JSON with local model-loader filenames')
    r=commands.add_parser('render')
    r.add_argument('run',type=Path)
    r.add_argument('--server')
    e=commands.add_parser('export')
    e.add_argument('run',type=Path)
    e.add_argument('destination',type=Path)
    e.add_argument('--name',default='pet-chibi')
    e.add_argument('--input-dir',type=Path)
    args=parser.parse_args()
    if args.command=='prepare':
        prepare(args)
    elif args.command=='render':
        render(args)
    else:
        export(args)
