"""Full wikitext of every Naruto character page -> raw/naruto/wikitext.json (title -> text, trimmed)"""
import json, os
from mw import *
sets = json.load(open(os.path.join(ROOT, "naruto", "sets.json"))); ch = sets["characters"]; out = {}
for i in range(0, len(ch), 20):
    b = ch[i:i + 20]
    d = get("naruto", action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join(b), redirects=1)
    for p in d["query"]["pages"]:
        if "revisions" in p: out[p["title"]] = p["revisions"][0]["slots"]["main"]["content"][:60000]
json.dump(out, open(os.path.join(ROOT, "naruto", "wikitext.json"), "w"), ensure_ascii=False)
print(len(out))
