import json,os,urllib.request
from pathlib import Path
lang=os.getenv("VIDEO_LANG","hi")
language="English" if lang=="en" else "Hindi in Devanagari"
payload=dict(model="openai/gpt-4.1-mini",messages=[
 dict(role="system",content=f"Write a short original story in {language}. Six short sentences, each on a new line. Maximum eight words per sentence. No titles or formatting."),
 dict(role="user",content=os.environ["TOPIC"][:500])])
req=urllib.request.Request("https://models.github.ai/inference/chat/completions",json.dumps(payload).encode(),{"Authorization":"Bearer "+os.environ["TOKEN"],"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=60) as response:
 story=json.load(response)["choices"][0]["message"]["content"].strip()
if not story: raise ValueError("Empty story")
Path("script.en.txt" if lang=="en" else "script.txt").write_text(story)
