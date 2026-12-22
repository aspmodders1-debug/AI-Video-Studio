import json,os,urllib.request
from pathlib import Path
payload=dict(model="openai/gpt-4.1-mini",messages=[
 dict(role="system",content="Write a short original Hindi story in Devanagari. Six short sentences, each on a new line. Maximum eight words per sentence. No titles or formatting."),
 dict(role="user",content=os.environ["TOPIC"][:500])])
req=urllib.request.Request("https://models.github.ai/inference/chat/completions",json.dumps(payload).encode(),{"Authorization":"Bearer "+os.environ["TOKEN"],"Content-Type":"application/json"})
with urllib.request.urlopen(req,timeout=60) as response:
 story=json.load(response)["choices"][0]["message"]["content"].strip()
if not story: raise ValueError("Empty story")
Path("script.txt").write_text(story)
