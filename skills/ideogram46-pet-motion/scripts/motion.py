"""Prepare a native ComfyUI workflow, run it, and export a checked pack and GIF (key-colour fringe removed)."""
import argparse
import json
import re
import sys
import time
import uuid
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

SKILL = Path(__file__).resolve().parents[1]
RUNTIME = SKILL/'runtime' if (SKILL/'runtime').is_dir() else SKILL.parents[1]
sys.path.insert(0,str(RUNTIME))


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def write(path, value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def check(condition, message):
    if not condition:
        raise ValueError(message)


def input_name(name):
    check(isinstance(name,str) and bool(name.strip()),'Missing ComfyUI input filename')
    p = PurePosixPath(name)
    check(not p.is_absolute() and not any(c in name for c in ':\\') and '..' not in p.parts,
          f'Use an input-relative name with forward slashes: {name}')


def xy(value):
    check(isinstance(value,list) and len(value)==2 and all(type(n) is int for n in value)
          and 0<=value[0]<768 and 0<=value[1]<832, 'xy must be [x,y] on the 768 × 832 canvas')


def validate(s):
    check(isinstance(s,dict),'Expected a JSON object')
    allowed={'id','title','reference','background','guide','poses','effects','timeline','loop','seed','lock_below','models'}
    check(not set(s)-allowed, f'Unknown recipe fields: {sorted(set(s)-allowed)}')
    check(re.fullmatch('[a-z0-9_-]{1,32}',s['id']), 'Use 1–32 lowercase letters, digits, hyphens or underscores for id')
    check(isinstance(s['title'],str) and 1<=len(s['title'].strip())<=40,'Title must be 1–40 characters')
    input_name(s['reference'])
    check(s.get('background','blue') in ('blue','green'),'background must be blue or green')
    check(type(s.get('loop',False)) is bool,'loop must be true or false')
    check(type(s.get('seed',874)) is int and 0<=s.get('seed',874)<2**64,'Invalid seed')
    boundary = s.get('lock_below')
    check(boundary is None or (type(boundary) is int and 24<=boundary<=832),'lock_below must be 24–832 or null')
    if 'guide' in s:
        input_name(s['guide'])
    poses=s['poses']
    check(isinstance(poses,list) and 2<=len(poses)<=8,'Provide 2–8 key poses')
    effects=s.get('effects',[])
    check(isinstance(effects,list),'effects must be a list')
    for pose in poses:
        check(isinstance(pose,dict) and not set(pose)-{'label','prompt','xy'},'Invalid pose fields')
        check(all(isinstance(pose.get(k),str) and pose[k].strip() for k in ('label','prompt')),'Each pose needs a label and prompt')
        if 'xy' in pose:
            check('guide' in s,'A pose with xy needs a guide PNG')
            xy(pose['xy'])
    for effect in effects:
        check(isinstance(effect,dict) and set(effect)=={'label','image','pose','xy'},'Effects require label, image, pose and xy')
        check(isinstance(effect['label'],str) and effect['label'].strip(),'An effect needs a label')
        check(type(effect['pose']) is int and 1<=effect['pose']<=len(poses),'Invalid effect source pose')
        input_name(effect['image'])
        xy(effect['xy'])
    order=s['timeline']
    check(isinstance(order,list) and 2<=len(order)<=8,'The packed timeline has 2–8 entries')
    for entry in order:
        check(isinstance(entry,list) and len(entry)==2 and all(type(v) is int for v in entry),'Use [slot, milliseconds] in timeline')
        slot,ms=entry
        check(1<=slot<=len(poses)+len(effects) and 50<=ms<=5000 and ms%50==0,'Invalid timeline slot or duration (50 ms units)')
    check(len({slot for slot,_ in order})>=2,'Use at least two different timeline slots')
    models=s.get('models',{})
    check(isinstance(models,dict) and not set(models)-{'unet','clip','vae','magic'}
          and all(isinstance(v,str) and v.strip() for v in models.values()),'Invalid models overrides')


def prepare(spec_path, run):
    from build_pet_workflow import build
    s=read(spec_path)
    validate(s)
    graph,api=build(s)
    replacements={'UNETLoader':('unet','unet_name'),'CLIPLoader':('clip','clip_name'),
                  'VAELoader':('vae','vae_name'),'LoraLoader':('magic','lora_name')}
    for node in graph['nodes']:
        if node['type'] not in replacements:
            continue
        alias,field=replacements[node['type']]
        if alias in s.get('models',{}):
            value=s['models'][alias]
            settings=node['widgets_values_named']
            settings[field]=value
            node['widgets_values']=list(settings.values())
            api[str(node['id'])]['inputs'][field]=value
    run.mkdir(parents=True,exist_ok=False)
    for name,value in [('recipe',s),('workflow',graph),('api',api)]:
        write(run/(name+'.json'),value)
    print(run/'workflow.json')


def fetch(base, endpoint, payload=None, *, binary=False):
    body=json.dumps(payload).encode() if payload is not None else None
    try:
        with urlopen(Request(base+endpoint,body,{'Content-Type':'application/json'}),timeout=60) as response:
            return response.read() if binary else json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f'{exc.code} {endpoint}: {exc.read().decode(errors="replace")}') from exc


def render(run,server):
    record=run/'job.json'
    if record.exists():
        job=read(record)
        if server:
            check(job['server']==server.rstrip('/'),'Resume on the server in job.json')
    else:
        base=(server or 'http://127.0.0.1:8188').rstrip('/')
        reply=fetch(base,'/prompt',{'prompt':read(run/'api.json'),'client_id':str(uuid.uuid4()),
                   'extra_data':{'extra_pnginfo':{'workflow':read(run/'workflow.json')}}})
        job={'server':base,'prompt_id':reply['prompt_id']}
        write(record,job)
    base,uid=job['server'],job['prompt_id']
    print(f'{base} · {uid}',flush=True)
    while True:
        item=fetch(base,'/history/'+uid).get(uid)
        if item:
            break
        queue=fetch(base,'/queue')
        if not any(row[1]==uid for row in queue['queue_running']+queue['queue_pending']):
            item=fetch(base,'/history/'+uid).get(uid)
            if item:
                break
            raise RuntimeError('Job is absent from queue and history. Inspect job.json and the server log before resubmitting.')
        time.sleep(2)
    status=item['status']
    if status['status_str']!='success':
        errors=[(m.get('node_id'),m.get('exception_message')) for k,m in status['messages'] if k=='execution_error']
        raise RuntimeError(f'ComfyUI {status["status_str"]}: {errors}')
    save_id=next(k for k,n in read(run/'api.json').items() if n['class_type']=='SaveAnimatedWEBP')
    saved=item['outputs'][save_id]['images'][0]
    query=urlencode({k:saved[k] for k in ('filename','subfolder','type')})
    data=fetch(base,'/view?'+query,binary=True)
    check(data[:4]==b'RIFF' and data[8:12]==b'WEBP','Expected a WebP from the job output')
    with TemporaryDirectory(dir=run) as tmp:
        path=Path(tmp)/'animation.webp'
        path.write_bytes(data)
        path.replace(run/'animation.webp')
    print(run/'animation.webp')


def export(run, despill=True, gif=True):
    from make_motion_pack import pack,preview
    s=read(run/'recipe.json')
    target=run/'delivery'
    check(not target.exists(),'delivery already exists; keep the existing export or use a new run')
    source=run/'animation.webp'
    if despill:
        # Chroma keying leaves a tint of the background colour on hair and clothing edges.
        # animation.webp stays untouched; the pack is built from animation.clean.webp.
        from despill import despill_animation
        key=s.get('background','blue')
        source=run/'animation.clean.webp'
        print(f'despill {key}: {despill_animation(run/"animation.webp",source,key=key)} pixels · {source}')
    with TemporaryDirectory(dir=run) as tmp:
        folder=Path(tmp)/'delivery'
        pack_dir=folder/s['id']
        pack(source,pack_dir,s['id'],s['title'],loop=s.get('loop',False))
        expected=[]
        previous=None
        for slot,ms in s['timeline']:
            if slot==previous:
                expected[-1]+=ms
            else:
                expected.append(ms)
            previous=slot
        timings=read(pack_dir/'pack.json')['states'][0]['frameMs']
        check(timings==expected, f'Packed timings {timings} differ from recipe {expected}; inspect duplicate poses or holds over 5000 ms')
        if gif:
            preview(pack_dir,folder/'preview.gif')
        folder.rename(target)
    print(target/'preview.gif' if gif else target/s['id']/'pack.json')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest='command',required=True)
    prepare_command=commands.add_parser('prepare')
    prepare_command.add_argument('recipe',type=Path)
    prepare_command.add_argument('run',type=Path)
    render_command=commands.add_parser('render')
    render_command.add_argument('run',type=Path)
    render_command.add_argument('--server')
    export_command=commands.add_parser('export')
    export_command.add_argument('run',type=Path)
    export_command.add_argument('--no-despill',action='store_true',
                                help='Keep the key-colour fringe (use when the character wears the key colour)')
    export_command.add_argument('--no-gif',action='store_true',help='Write the pack only, without preview.gif')
    args=parser.parse_args()
    if args.command=='prepare':
        prepare(args.recipe,args.run)
    elif args.command=='render':
        render(args.run,args.server)
    else:
        export(args.run,despill=not args.no_despill,gif=not args.no_gif)
