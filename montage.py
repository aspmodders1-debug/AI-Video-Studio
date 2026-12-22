from pathlib import Path
import subprocess as sp, tempfile, os

def stamp(t):
    m,ms=divmod(round(t*1000),1000)
    m,s=divmod(m,60)
    h,m=divmod(m,60)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'

def prepare(cards,voice,length,lang):
    Path(f'Export/{lang}.srt').write_text(''.join(
        f'{i}\n{stamp(a)} --> {stamp(b)}\n{line.strip()}\n\n'
        for i,(a,b,line) in enumerate(cards,1)))
    fmt=os.getenv('FORMAT','')
    if fmt in ('anime-wide','anime-vertical','gpu-plan'):
        from anime import render
        render(cards,voice,length,fmt)
        return True
    if fmt not in ('wide','vertical'): return False
    clips=sorted(Path('Raw Footage').glob('*.mp4'))
    if not clips: raise ValueError('Add numbered MP4 shots to Raw Footage')
    return assemble(cards,voice,length,fmt,clips)

def assemble(cards,voice,length,fmt,clips):
    w,h=(1920,1080) if fmt=='wide' else (1080,1920)
    def ff(*args):
        sp.run(['ffmpeg','-loglevel','error','-y',*args],check=True)
    with tempfile.TemporaryDirectory() as folder:
        root=Path(folder)
        cuts=[0]+[round(a*24) for a,_,_ in cards[1:]]+[round(length*24)]
        parts=[]
        for i,(start,end) in enumerate(zip(cuts,cuts[1:])):
            if end<=start: continue
            name=f'{i}.mp4'
            vf=f'fps=24,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1,format=yuv420p'
            if i==len(cuts)-2:
                vf+=f',fade=out:st={max(0,(end-start)/24-.45)}:d=0.45'
            ff('-stream_loop','-1','-i',str(clips[i%len(clips)]),'-an','-vf',vf,'-frames:v',str(end-start),'-preset','veryfast',str(root/name))
            parts.append('file '+name)
        listing=root/'shots.txt'
        listing.write_text('\n'.join(parts))
        ff('-f','concat','-safe','1','-i',str(listing),'-i',voice,'-c:v','copy','-c:a','aac','-movflags','+faststart','Export/reel.mp4')
    return True
