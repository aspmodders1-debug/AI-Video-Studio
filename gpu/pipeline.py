"""Private loopback ComfyUI queue for the studio. Run from the project root."""
import socket, tempfile, hashlib, json, math, os, shutil, subprocess as sp, sys, time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from contextlib import contextmanager

ROOT=Path(__file__).resolve().parents[1]
MODELS=json.loads((ROOT/'gpu/models.json').read_text())
A,V,U,T,D=[Path(row[0]).name for row in MODELS]
API='http://127.0.0.1:8197'
NEG='low quality, blurry, text, watermark, logo, extra fingers, malformed hands, duplicate, distorted anatomy, still frame, flicker'
def node(kind,**kw):
    return dict(class_type=kind,inputs=kw)

def graph(prompt,seed,vertical,image=None,frames=33):
    video=image is not None
    w,h=(640,368) if video else (1216,704)
    if vertical: w,h=h,w
    g={}
    if video:
        g['1']=node('UNETLoader',unet_name=U,weight_dtype='default')
        g['2']=node('CLIPLoader',clip_name=T,type='wan',device='default')
        g['3']=node('VAELoader',vae_name=D)
        g['4']=node('LoadImage',image=image)
        g['5']=node('CLIPVisionLoader',clip_name=V)
        g['6']=node('CLIPVisionEncode',clip_vision=['5',0],image=['4',0],crop='none')
        g['7']=node('ModelSamplingSD3',model=['1',0],shift=8.0)
        g['8']=node('WanImageToVideo',positive=['9',0],negative=['10',0],vae=['3',0],
                    start_image=['4',0],clip_vision_output=['6',0],width=w,height=h,length=frames,batch_size=1)
        clip,vae,model,pos,neg,latent=['2',0],['3',0],['7',0],['8',0],['8',1],['8',2]
    else:
        g['1']=node('CheckpointLoaderSimple',ckpt_name=A)
        g['8']=node('EmptyLatentImage',width=w,height=h,batch_size=1)
        clip,vae,model,pos,neg,latent=['1',1],['1',2],['1',0],['9',0],['10',0],['8',0]
    g['9']=node('CLIPTextEncode',clip=clip,text=prompt)
    g['10']=node('CLIPTextEncode',clip=clip,text=NEG)
    g['11']=node('KSampler',model=model,positive=pos,negative=neg,latent_image=latent,seed=seed,
                 steps=20 if video else 26,cfg=5.0 if video else 7.0,denoise=1.0,
                 sampler_name='uni_pc' if video else 'euler_ancestral',scheduler='simple' if video else 'normal')
    g['12']=node('VAEDecode',samples=['11',0],vae=vae)
    g['13']=node('SaveImage',images=['12',0],filename_prefix='studio')
    return g

def install(home,indices):
    for i in indices:
        name,size,digest=MODELS[i]
        path=home/'models'/name
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            part=path.with_suffix('.part')
            offset=part.stat().st_size if part.exists() else 0
            if offset>size: raise RuntimeError(f'Oversized partial file: {part}')
            needed=size-offset+2_000_000_000
            if offset<size and shutil.disk_usage(home).free<needed:
                raise RuntimeError(f'{name} needs {needed/1e9:.2f} GB free including temporary space')
            base=('Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/ddc3310a3aea914622253a6ef0f14b114ef62f3d/split_files/'+name if i else
                  'cagliostrolab/animagine-xl-3.1/resolve/483f0c322568ed13697ed01dd0be07204746d12b/'+A)
            if offset<size:
                print(f'Downloading {name} ({(size-offset)/1e9:.2f} GB remaining)',flush=True)
                sp.run(['curl','-fsSL','--connect-timeout','30','--speed-limit','1024','--speed-time','120',
                        '--retry','4','-C','-','-o',str(part),'https://huggingface.co/'+base],check=True)
        else: part=path
        with part.open('rb') as f:
            if part.stat().st_size!=size or hashlib.file_digest(f,'sha256').hexdigest()!=digest:
                raise RuntimeError(f'Invalid download. Remove {part} and retry')
        if part!=path: part.rename(path)

def request(route,data=None):
    req=Request(API+route,None if data is None else json.dumps(data).encode(),{'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=60) as r: return json.load(r)
    except HTTPError as e: raise RuntimeError(e.read().decode()[:2000]) from e

@contextmanager
def server(home,cpu=False):
    with socket.socket() as check:
        check.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        try: check.bind(('127.0.0.1',8197))
        except OSError as err: raise RuntimeError('Port 8197 is busy. Stop the previous render first.') from err
    proc=sp.Popen([sys.executable,'main.py','--listen','127.0.0.1','--port','8197','--cpu' if cpu else '--lowvram',
                   '--disable-partner-nodes','--disable-all-custom-nodes','--preview-method','none'],cwd=home)
    try:
        for _ in range(180):
            if proc.poll() is not None: raise RuntimeError('ComfyUI stopped during startup')
            try: request('/system_stats'); break
            except OSError: time.sleep(1)
        else: raise TimeoutError('ComfyUI startup')
        yield proc
    finally:
        proc.terminate()
        try: proc.wait(30)
        except sp.TimeoutExpired: proc.kill(); proc.wait()

def generate(home,proc,g):
    key=request('/prompt',{'prompt':g})['prompt_id']
    for _ in range(3600):
        if proc.poll() is not None: raise RuntimeError('ComfyUI exited. Check GPU and system RAM.')
        item=request('/history/'+key).get(key)
        if item:
            if '13' not in item['outputs']: raise RuntimeError(str(item['status'])[-1500:])
            return [home/'output'/x['subfolder']/x['filename'] for x in item['outputs']['13']['images']]
        time.sleep(2)
    raise TimeoutError('Shot exceeded two hours')

def run(home,preview=False):
    home=Path(home).resolve()
    os.chdir(ROOT)
    vertical=os.environ.get('LAYOUT','vertical')=='vertical'
    plan=json.loads(Path('Export/storyboard.json').read_text())
    hero=os.getenv('HERO','adult traveler, short indigo hair, amber eyes, crimson scarf, ivory jacket')
    hints=os.getenv('VISUALS','').split('|')
    if not plan.get('scenes'): raise ValueError('No storyboard scenes')
    if any(s['end']<=s['start'] for s in plan['scenes']): raise ValueError('Invalid shot duration')
    jobs=[]
    for i,s in enumerate(plan['scenes']):
        hint=hints[i].strip() if i<len(hints) else ''
        if not hint and os.getenv('VIDEO_LANG')=='en': hint=s['line']
        desc=', '.join([hero,'with a friend' if s['pair'] else 'solo',s['place'],s['light'],
                        'rain' if s['rain'] else 'soft light',s['action'],hint])
        prompt='original character, cinematic anime film still, '+desc+', detailed background, rim light, masterpiece, best quality'
        motion=desc+'. Natural body movement, hair and fabric moving in wind, gentle tracking camera, continuous anime shot.'
        frames=min(81,1+4*max(4,math.ceil((s['end']-s['start'])*4)))
        duration=s['end']-s['start']
        cache_input=(graph(prompt,7139,vertical),graph(motion,7140+i,vertical,'still.png',frames),duration)
        key=hashlib.sha256(json.dumps(cache_input,sort_keys=True).encode()).hexdigest()[:20]
        folder=ROOT/'gpu-cache'/key
        folder.mkdir(parents=True,exist_ok=True)
        jobs.append((folder,prompt,motion,frames))
        if preview: break
    if any(not (j[0]/'still.png').exists() for j in jobs):
        install(home,[0])
        with server(home) as proc:
            for folder,prompt,_,_ in jobs:
                if not (folder/'still.png').exists():
                    still=generate(home,proc,graph(prompt,7139,vertical))[0]
                    shutil.copy(still,folder/'pending.png')
                    (folder/'pending.png').replace(folder/'still.png')
    shutil.copy(jobs[0][0]/'still.png','Export/preview.png')
    if preview: return
    if any(not (j[0]/'shot.mp4').exists() for j in jobs):
        install(home,range(1,5))
        with server(home) as proc:
            for i,(folder,_,motion,frames) in enumerate(jobs):
                if (folder/'shot.mp4').exists(): continue
                name=folder.name+'.png'
                shutil.copy(folder/'still.png',home/'input'/name)
                images=generate(home,proc,graph(motion,7140+i,vertical,name,frames))
                if len(images)!=frames: raise RuntimeError('Incomplete animation')
                duration=plan['scenes'][i]['end']-plan['scenes'][i]['start']
                with tempfile.TemporaryDirectory(dir=folder) as stage:
                    for j,image in enumerate(images):
                        target=Path(stage)/f'{j:04}.png'
                        try: os.link(image,target)
                        except OSError: shutil.copy(image,target)
                    sp.run(['ffmpeg','-y','-loglevel','error','-framerate',str(frames/duration),'-i',str(Path(stage)/'%04d.png'),
                            '-vf','fps=24','-pix_fmt','yuv420p',str(folder/'pending.mp4')],check=True)
                (folder/'pending.mp4').rename(folder/'shot.mp4')
    sys.path.insert(0,str(ROOT))
    from montage import assemble
    cards=[(s['start'],s['end'],s['line']) for s in plan['scenes']]
    assemble(cards,'scene/voice.wav',plan['length'],'vertical' if vertical else 'wide',[j[0]/'shot.mp4' for j in jobs])
