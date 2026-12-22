import json,os,urllib.request
from pathlib import Path
lang=os.getenv("VIDEO_LANG","hi")
language="English" if lang=="en" else "Hindi in Devanagari"
payload=dict(response_format=dict(type="json_object"),model="openai/gpt-4.1-mini",messages=[
 dict(role="system",content=f"Write a short original story in {language}. Six short sentences, each on a new line. Maximum eight words per sentence. Return only a JSON object with a scenes array. Each scene has line (narration), place (sea, forest, city, mountain or meadow), light (day, sunset or night), action (run, walk, wave, jump, smile or idle), pair (boolean for a companion), rain (boolean). Stage a human traveler in these locations. Use original characters."),
 dict(role="user",content=os.environ["TOPIC"][:500])])
req=urllib.request.Request("https://models.github.ai/inference/chat/completions",json.dumps(payload).encode(),{"Authorization":"Bearer "+os.environ["TOKEN"],"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=60) as response:
 story=json.load(response)["choices"][0]["message"]["content"].strip()
shots=json.loads(story)['scenes']
if not isinstance(shots,list) or not 1<=len(shots)<=10: raise ValueError('Invalid shot count')
lines=[' '.join(s['line'].split()) for s in shots]
if not all(0<len(line)<=180 for line in lines): raise ValueError('Invalid narration')
Path('direction.json').write_text(json.dumps(shots))
Path("script.en.txt" if lang=="en" else "script.txt").write_text('\n'.join(lines))
