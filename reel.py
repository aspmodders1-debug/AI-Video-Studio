from pathlib import Path
import subprocess as sp, json,html,sys,os
os.chdir(Path(__file__).resolve().parent)
import shutil
os.environ["HYPERFRAMES_CACHE_DIR"]=str(Path(".hf-cache").resolve())
shutil.copy("/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf","scene/hi.ttf")
shutil.copy("node_modules/gsap/dist/gsap.min.js","scene/gsap.min.js")
Path("Export").mkdir(exist_ok=True)
os.environ['XDG_CACHE_HOME']=str(Path('.cache').resolve())
def run(*args): sp.run(args,check=True)
def duration(f): return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
from montage import prepare
lang=os.getenv('VIDEO_LANG','hi')
edge_voice='en-US-JennyNeural' if lang=='en' else 'hi-IN-SwaraNeural'
voice='scene/voice.wav'
cards=[]
if len(sys.argv)>1:
 from faster_whisper import WhisperModel
 run('ffmpeg','-loglevel','error','-y','-i',sys.argv[1],'-vn','-ar','22050','-ac','1',voice)
 segments,_=WhisperModel('./model' if Path('model/model.bin').exists() else 'tiny',device='cpu',compute_type='int8').transcribe(voice,word_timestamps=True)
 for s in segments:
  for i in range(0,len(s.words),6):
   w=s.words[i:i+6]
   cards.append((w[0].start,w[-1].end,''.join(x.word for x in w)))
else:
 files=[]
 t=0
 for line in Path('script.en.txt' if lang=='en' else 'script.txt').read_text().splitlines():
  if not line.strip():continue
  f=f'scene/{len(files)}.wav'
  if os.getenv('EDGE')=='true':
   try:
    sp.run(['edge-tts','--voice',edge_voice,'--text',line,'--write-media','scene/temp.mp3'],timeout=25,check=True)
    run('ffmpeg','-loglevel','error','-y','-i','scene/temp.mp3','-ar','22050','-ac','1',f)
   except (sp.SubprocessError,OSError):
    run('node','voice.mjs',line,f)
  else: run('node','voice.mjs',line,f)
  files.append(f)
  end=t+duration(f)
  cards.append((t,end,line))
  t=end
 Path('scene/list.txt').write_text(''.join(f'file {Path(f).name}\n' for f in files))
 run('ffmpeg','-loglevel','error','-y','-f','concat','-i','scene/list.txt',voice)
assert cards,'No speech'
if prepare(cards,voice,duration(voice),lang): sys.exit(0)
page=Path('template.html').read_text().replace('@D',str(duration(voice))).replace('@TIMING',json.dumps([c[:2] for c in cards])).replace('@CARDS',''.join(f'<article>{html.escape(c)}</article>' for a,b,c in cards))
Path('scene/index.html').write_text(page)
if os.getenv('LOCAL_ISOLATED'):
 import http.server,threading,functools
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory='scene'))
 threading.Thread(target=server.serve_forever,daemon=True).start()
 with sp.Popen(['node','capture.mjs',str(duration(voice)),f'http://127.0.0.1:{server.server_port}/'],stdout=sp.PIPE) as frames:
  sp.run(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','24','-i','-','-i',voice,'-vf','scale=1080:1920','-pix_fmt','yuv420p','-preset','veryfast','-movflags','+faststart','Export/reel.mp4'],stdin=frames.stdout,check=True)
  if frames.wait(): raise RuntimeError('Capture failed')
else:
 run('node_modules/.bin/hyperframes','render','scene','-w','2','-f','24','-o','Export/base.mp4')
 run('ffmpeg','-y','-loglevel','error','-i','Export/base.mp4','-i',voice,'-map','0:v','-map','1:a','-vf','scale=1080:1920','-pix_fmt','yuv420p','-movflags','+faststart','Export/reel.mp4')
