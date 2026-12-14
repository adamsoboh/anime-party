import json, os, re
from mw import *
sets = json.load(open(os.path.join(ROOT,"naruto","sets.json")))
ch = sets["characters"]; out = {}
for i in range(0, len(ch), 40):
    b = ch[i:i+40]
    d = get("naruto", action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join("Infobox:"+t for t in b))
    for p in d["query"]["pages"]:
        if "revisions" not in p: continue
        t = p["revisions"][0]["slots"]["main"]["content"]
        f = {}
        for m in re.finditer(r"\n\|([a-z ]+)=([^\n]*)", "\n"+t):
            f[m.group(1).strip()] = re.sub(r"<ref.*?(</ref>|/>)", "", m.group(2))[:200]
        out[p["title"][len("Infobox:"):]] = f
json.dump(out, open(os.path.join(ROOT,"naruto","infobox.json"),"w"))
import collections
print(len(out)); c = collections.Counter(k for f in out.values() for k in f); print(c.most_common(45))
for k in ("gender","status","affiliation","village","occupation"):
    print(k, collections.Counter(f.get(k,"")[:30] for f in out.values()).most_common(8))
