"""Build a shot list from narration. No remote calls for local scripts."""
import json, os, subprocess, hashlib
from pathlib import Path

places = dict(sea='sea ocean beach waves पानी समुद्र लहर किनार', forest='forest woods tree जंगल वन पेड़', city='city street train town शहर सड़क स्टेशन', mountain='hill mountain peak पहाड़ पर्वत', meadow='field meadow फूल मैदान')
moves = dict(run='ran run दौड़ भाग', walk='walk चल कदम', wave='waved waving हाथ नमस्ते', jump='jump leap कूद छलांग', smile='smil laugh happy हँस मुस्क खु')
lights = dict(night='night dark moon stars रात चाँद अंधेर तारे', sunset='sunset dusk evening शाम ढल', day='day morning sunrise सुबह दिन')
def choose(text, table, default):
    return next((k for k,words in table.items() if any(w in text.lower() for w in words.split())),default)

def render(cards, voice, length, fmt):
    plan=Path('direction.json')
    notes=json.loads(plan.read_text()) if plan.exists() else []
    place,light='meadow','sunset'
    scenes=[]
    for i,(a,b,line) in enumerate(cards):
        note=notes[i] if i<len(notes) and isinstance(notes[i],dict) else {}
        def pick(key, table, default):
            return note[key] if (note.get(key) in table or (key=='action' and note.get(key)=='idle')) else choose(line,table,default)
        place=pick('place',places,place)
        light=pick('light',lights,light)
        action=pick('action',moves,'idle')
        pair=note.get('pair') is True or any(x in line.lower() for x in ('friend','together','दोस्त','दोनों','साथ'))
        rain=note.get('rain') is True or 'rain' in line.lower() or 'बारिश' in line
        scenes.append(dict(start=a,end=b,line=line,place=place,light=light,action=action,pair=pair,rain=rain))
    seed=int(hashlib.sha256(''.join(c[2] for c in cards).encode()).hexdigest()[:7],16)
    data=dict(seed=seed,scenes=scenes,length=length,vertical=fmt=='anime-vertical')
    Path('Export/storyboard.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
    size='1080:1920' if data['vertical'] else '1920:1080'
    if fmt=='gpu-plan': return
    with subprocess.Popen(['node','anime.mjs'],stdout=subprocess.PIPE) as frames:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','24','-i','-','-i',voice,'-vf','scale='+size,'-c:v','libx264','-preset','veryfast','-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart','Export/reel.mp4'],stdin=frames.stdout,check=True)
        if frames.wait(): raise RuntimeError('Animation failed')
