"""Build a native ComfyUI four-keyframe edit and transparent forward/return loop."""
import json
import uuid
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parent
# Model names as shown in the ComfyUI loaders. A recipe can override them with "models".
SUB = 'Ideogram-4.6\\'
DIT = SUB + 'ideogram_4.6_int8_convrot_gptq.safetensors'
MAGIC = SUB + 'ideogram46_magic_prompt_bf16.safetensors'
TEMPLATE_NAME = 'image_ideogram_4_6_image_edit'
TEMPLATE = ROOT/'sources'/(TEMPLATE_NAME + '.json')

def reference_template():
    """Return the ReferenceMultiLatent node of ComfyUI's own Ideogram 4.6 image-edit template.

    The template is not bundled with this skill. In ComfyUI open the template "Ideogram 4.6 Image Edit"
    (image_ideogram_4_6_image_edit), export the workflow as JSON and save it as
    runtime/sources/image_ideogram_4_6_image_edit.json.
    このスキルは ComfyUI のテンプレートを同梱していません。ComfyUI でテンプレート「Ideogram 4.6 Image Edit」
    (image_ideogram_4_6_image_edit) を開き、ワークフローを JSON でエクスポートして
    runtime/sources/image_ideogram_4_6_image_edit.json に保存してください。
    """
    if not TEMPLATE.is_file():
        raise SystemExit(
            'Missing ' + str(TEMPLATE) + '\n'
            'Open the ComfyUI template ' + TEMPLATE_NAME + ' (Ideogram 4.6 Image Edit), export the workflow and save it there. '
            '/ ComfyUI のテンプレート ' + TEMPLATE_NAME + ' を開き、ワークフローをエクスポートして、上の場所に保存してください。')
    nodes = json.loads(TEMPLATE.read_text(encoding='utf-8-sig')).get('nodes', [])
    node = next((n for n in nodes if n.get('type') == 'ReferenceMultiLatent'), None)
    if node is None:
        raise SystemExit(
            str(TEMPLATE) + ' has no ReferenceMultiLatent node. Export the Ideogram 4.6 image-edit template again. '
            '/ ReferenceMultiLatent のノードがありません。Ideogram 4.6 の画像編集テンプレートを、もう一度エクスポートしてください。')
    return node


class Graph:
    def __init__(self):
        self.nodes = {}
        self.links = []
        self.api = {}
        self.groups = []
        self.reference_template = reference_template()

    def add(self, kind, title, x, y, *, inputs=(), settings=None, outputs=(), size=(350,100)):
        idx = len(self.nodes)+1
        settings = settings or {}
        n = dict(id=idx,type=kind,title=title,pos=[x,y],size=list(size),flags={},order=idx-1,mode=0,
                 inputs=[],outputs=[],properties={'Node name for S&R':kind},widgets_values=list(settings.values()),widgets_values_named=settings)
        self.nodes[idx] = n
        params = {k:v for k,v in settings.items() if k not in ('upload','control_after_generate')}
        if kind=='ReferenceMultiLatent':
            n['inputs'] = deepcopy(self.reference_template['inputs'])
            for inp in n['inputs']:
                inp['link'] = None
        for name,source,src_slot in inputs:
            output = self.nodes[source]['outputs'][src_slot]
            typ = output['type']
            num = len(self.links)+1
            slot = next((j for j,p in enumerate(n['inputs']) if p['name']==name),len(n['inputs']))
            if slot == len(n['inputs']):
                n['inputs'].append(dict(name=name,type=typ,link=num))
            else:
                n['inputs'][slot]['link']=num
            output['links'].append(num)
            self.links.append([num,source,src_slot,idx,slot,typ])
            params[name] = [str(source),src_slot]
        for slot,typ in enumerate(outputs):
            n['outputs'].append(dict(name=typ,type=typ,slot_index=slot,links=[]))
        if kind!='MarkdownNote':
            self.api[str(idx)] = {'class_type':kind,'inputs':params}
        return idx

    def group(self,title,x,y,w,h):
        self.groups.append(dict(id=len(self.groups)+1,title=title,bounding=[x,y,w,h],color='#487581',font_size=24,flags={}))

    def workflow(self):
        return dict(id=str(uuid.uuid5(uuid.NAMESPACE_URL,'local-comfyui/pet-motion')),revision=0,last_node_id=len(self.nodes),
                    last_link_id=len(self.links),nodes=list(self.nodes.values()),links=self.links,groups=self.groups,
                    config={},extra={'ds':{'scale':0.68,'offset':[35,130]}},version=0.4)


def build(spec):
    """Build the workflow for a motion described by the skill's JSON recipe."""
    stages = spec['poses']
    reference = spec['reference']
    prop_image = spec.get('guide')
    boundary = spec.get('lock_below')
    key_channel = spec.get('background', 'blue')
    key_name = {'blue':'青', 'green':'緑'}[key_channel]
    g = Graph()
    add = g.add
    model = add('UNETLoader','画像モデル · INT8',0,150,settings={'unet_name':DIT,'weight_dtype':'default'},outputs=['MODEL'])
    clip = add('CLIPLoader','文章エンコーダー',0,470,settings={'clip_name':'qwen3vl_8b_int8_convrot.safetensors','type':'ideogram4','device':'default'},outputs=['CLIP'])
    magic = add('LoraLoader','指示を解釈するMagic Prompt用LoRA',0,310,inputs=[('model',model,0),('clip',clip,0)],settings={'lora_name':MAGIC,'strength_model':0.0,'strength_clip':1.0},outputs=['MODEL','CLIP'])
    vae = add('VAELoader','VAE',0,630,settings={'vae_name':'flux2-vae.safetensors'},outputs=['VAE'])
    base = add('LoadImage',f'参照キャラクター · {key_name}背景',0,820,settings={'image':reference,'upload':'image'},outputs=['IMAGE','MASK'],size=(350,360))
    ref = add('ImageScale','共通キャンバス',0,1250,inputs=[('image',base,0)],settings={'upscale_method':'lanczos','width':768,'height':832,'crop':'disabled'},outputs=['IMAGE'])
    noise = add('RandomNoise','全ポーズ共通のシード',0,1430,settings={'noise_seed':spec.get('seed',874),'control_after_generate':'fixed'},outputs=['NOISE'])
    sampler = add('KSamplerSelect','サンプラー',0,1570,settings={'sampler_name':'euler'},outputs=['SAMPLER'])
    sigmas = add('Ideogram4Scheduler','768 × 832 · 標準12ステップ',0,1720,settings={'steps':12,'width':768,'height':832,'mu':1.25,'std':2.25,'alpha':0.25},outputs=['SIGMAS'])
    if prop_image:
        prop = add('LoadImage','位置ガイド · 手と小物の透過PNG',0,1980,settings={'image':prop_image,'upload':'image'},outputs=['IMAGE','MASK'],size=(350,235))
        opacity = add('InvertMask','小物の不透明部分',0,2280,inputs=[('mask',prop,1)],outputs=['MASK'])
    if boundary is not None:
        area = add('SolidMask','固定する下半身との境界',0,2440,settings={'value':1.0,'width':768,'height':boundary},outputs=['MASK'])
        area = add('FeatherMask','境界をぼかす',0,2620,inputs=[('mask',area,0)],settings={'left':0,'top':0,'right':0,'bottom':24},outputs=['MASK'])
        full = add('SolidMask','原画サイズのマスク',0,2820,settings={'value':0.0,'width':768,'height':832},outputs=['MASK'])
        area = add('MaskComposite','描き直す範囲 · 上半身',0,3000,inputs=[('destination',full,0),('source',area,0)],settings={'x':0,'y':0,'operation':'add'},outputs=['MASK'])
    g.group('共有モデル・原画・位置ガイド',-20,70,400,3130)
    add('MarkdownNote','別の動作を作るには',0,-220,settings={'text':'青背景の原画と、持たせる小物の透過PNGを指定。各列の「位置」で小物の左上座標を、「撮影指示」で姿勢を指定します。指示は日本語でも編集できます。\n\n4枚とも同じ原画から生成します。足元を原画から戻し、構え・発光・余韻を含む透過WebPを保存します。時間は右端の各「表示時間」で調整できます。1単位は50ミリ秒です。'},size=(360,195))
    poses = []
    note = g.nodes[len(g.nodes)]
    guide_text = '各ポーズの指示と右端の表示時間を変更できます。1単位は50ミリ秒です。'
    note['widgets_values'] = [guide_text]
    note['widgets_values_named']['text'] = guide_text
    for i,stage in enumerate(stages):
        label = stage['label']
        x = 470 + i*475
        guided = ref
        if 'xy' in stage:
            px,py = stage['xy']
            guided = add('ImageCompositeMasked',f'{i+1} · 小物の位置',x,150,inputs=[('destination',ref,0),('source',prop,0),('mask',opacity,0)],settings={'x':px,'y':py,'resize_source':False},outputs=['IMAGE'],size=(350,160))
        writer = add('Ideogram46MagicPrompt','ポーズ指示 · '+label,x,400,inputs=[('clip',magic,1),('images.image1',guided,0)],settings={'prompt':stage['prompt'],'seed':42,'control_after_generate':'fixed','max_length':2048,'temperature':0.7,'top_k':20,'top_p':0.8},outputs=['STRING'],size=(385,280))
        txt = add('CLIPTextEncode','描画用の指示',x,765,inputs=[('clip',clip,0),('text',writer,0)],settings={'text':''},outputs=['CONDITIONING'])
        latent = add('ReferenceMultiLatent','ガイドと原画を参照',x,960,inputs=[('positive',txt,0),('vae',vae,0),('images.image0',guided,0)],settings={'resolution':'keep resolution'},outputs=['CONDITIONING','CONDITIONING','LATENT'],size=(350,170))
        guide = add('BasicGuider','参照と指示を適用',x,1200,inputs=[('model',model,0),('conditioning',latent,0)],outputs=['GUIDER'])
        sample = add('SamplerCustomAdvanced','ポーズを生成',x,1380,inputs=[('noise',noise,0),('guider',guide,0),('sampler',sampler,0),('sigmas',sigmas,0),('latent_image',latent,2)],outputs=['LATENT','LATENT'],size=(350,150))
        decode = add('VAEDecode','画像に復号',x,1620,inputs=[('samples',sample,0),('vae',vae,0)],outputs=['IMAGE'])
        # Use the same original background outside the edited parts.
        pose = add('Ideogram46Snapback','変更の小さい領域を保持',x,1790,inputs=[('image',decode,0),('reference',guided,0)],
                  settings={'change_threshold':15.0,'blur':8.0,'feather':60.0,'shade_match':True},outputs=['IMAGE'],size=(350,170))
        if boundary is not None:
            pose = add('ImageCompositeMasked','足元を原画で固定',x,2040,inputs=[('destination',ref,0),('source',pose,0),('mask',area,0)],settings={'x':0,'y':0,'resize_source':False},outputs=['IMAGE'])
        poses.append(pose)
        g.group(f'{i+1}　{label}',x-15,70,420,2150)
    post_node = len(g.nodes)
    post_group = len(g.groups)
    effects = spec.get('effects',[])
    for i,effect in enumerate(effects):
        name = effect['label']
        px,py = effect['xy']
        exposure = poses[effect['pose']-1]
        y=1240+i*540
        texture=add('LoadImage',name+'の光',2420,y,settings={'image':effect['image'],'upload':'image'},outputs=['IMAGE','MASK'],size=(350,200))
        alpha=add('InvertMask',name+'の強さ',2820,y,inputs=[('mask',texture,1)],outputs=['MASK'])
        lit=add('ImageCompositeMasked',name+'の位置',2820,y+170,inputs=[('destination',exposure,0),('source',texture,0),('mask',alpha,0)],settings={'x':px,'y':py,'resize_source':False},outputs=['IMAGE'])
        poses.append(lit)
    if effects:
        g.group('追加効果',2370,1160,860,540*len(effects)-40)
    batch = poses[0]
    for i,pose in enumerate(poses[1:]):
        batch = add('ImageBatch',f'素材を連結 · {i+2}枚目',2420,150+i*145,inputs=[('image1',batch,0),('image2',pose,0)],outputs=['IMAGE'])
    channels = {k:add('ImageToMask',title,2850,150+i*145,inputs=[('image',batch,0)],settings={'channel':k},outputs=['MASK']) for i,(k,title) in enumerate([('blue','青成分'),('red','赤成分'),('green','緑成分')])}
    masks = []
    for i,k in enumerate(k for k in ('red','green','blue') if k!=key_channel):
        d = add('MaskComposite',key_name+'と他の色の差',3280,150+i*320,inputs=[('destination',channels[key_channel],0),('source',channels[k],0)],settings={'x':0,'y':0,'operation':'subtract'},outputs=['MASK'])
        masks.append(add('ThresholdMask','背景判定',3280,300+i*320,inputs=[('mask',d,0)],settings={'value':0.16},outputs=['MASK']))
    key = add('MaskComposite',key_name+'背景のマスク',3700,150,inputs=[('destination',masks[0],0),('source',masks[1],0)],settings={'x':0,'y':0,'operation':'multiply'},outputs=['MASK'])
    rgba = add('JoinImageWithAlpha','キャラクターを透過',3700,370,inputs=[('image',batch,0),('alpha',key,0)],outputs=['IMAGE'])
    small = add('ImageScale','ペット表示サイズ',3700,570,inputs=[('image',rgba,0)],settings={'upscale_method':'area','width':192,'height':208,'crop':'disabled'},outputs=['IMAGE'])
    g.group(key_name+'背景の切り抜き・表示サイズ',2370,70,1750,1050)
    labels = [s['label'] for s in stages + effects]
    timeline = [(slot-1,ms//50,labels[slot-1]) for slot,ms in spec['timeline']]
    sequence=[]
    for i,(slot,ticks,label) in enumerate(timeline):
        y=150+i*185
        frame=add('ImageFromBatch',label,4260,y,inputs=[('image',small,0)],settings={'batch_index':slot,'length':1},outputs=['IMAGE'])
        hold=add('RepeatImageBatch','表示時間 · '+label,4670,y,inputs=[('image',frame,0)],settings={'amount':ticks},outputs=['IMAGE'])
        sequence.append(hold)
    anim=sequence[0]
    for i,frame in enumerate(sequence[1:]):
        anim=add('ImageBatch',f'再生順 · {i+2}',5080,150+i*185,inputs=[('image1',anim,0),('image2',frame,0)],outputs=['IMAGE'])
    prefix = 'Ideogram-4.6/Pets/'+spec['id']
    add('SaveAnimatedWEBP',spec.get('title','撮影とフラッシュ')+' · 透過アニメ',5500,150,inputs=[('images',anim,0)],settings={'filename_prefix':prefix,'fps':20.0,'lossless':True,'quality':100,'method':'default'},outputs=['IMAGE'],size=(350,200))
    g.group('表示時間 · 1単位50ミリ秒',4220,70,1660,max(1460,len(timeline)*185+70))
    graph = g.workflow()
    graph['id'] = str(uuid.uuid5(uuid.NAMESPACE_URL,'local-comfyui/pet-motion/'+spec['id']))
    dx = (len(stages)-4)*475
    for n in graph['nodes'][post_node:]:
        n['pos'][0] += dx
    for group in graph['groups'][post_group:]:
        group['bounding'][0] += dx
    return graph,g.api

