"""One Piece character infobox fields (bounty, age, epithet, affiliation) -> raw/onepiece/infobox.json"""
import json, os, re
from mw import *
sets = json.load(open(os.path.join(ROOT, "onepiece", "sets.json")))
ch = sets["characters"]; out = {}
for i in range(0, len(ch), 40):
    b = ch[i:i + 40]
    d = get("onepiece", action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join(b))
    for p in d["query"]["pages"]:
        if "revisions" not in p: continue
        t = p["revisions"][0]["slots"]["main"]["content"]
        f = {}
        for m in re.finditer(r"\n\|\s*([a-z0-9 ]+?)\s*=\s*(.*?)(?=\n\s*\|\s*[a-z0-9 ]+?\s*=|\n\}\})", "\n" + t[:9000], re.S):
            f[m.group(1).strip()] = re.sub(r"<ref.*?(</ref>|/>)", "", m.group(2))[:700]
        out[p["title"]] = f
json.dump(out, open(os.path.join(ROOT, "onepiece", "infobox.json"), "w"))
import collections
print(len(out)); print(collections.Counter(k for f in out.values() for k in f).most_common(40))
for t in ("Monkey D. Luffy", "Roronoa Zoro", "Tony Tony Chopper"): print(t, {k: v for k, v in out.get(t, {}).items() if k in ("bounty", "age", "affiliation", "status")})
# main characters keep their infobox in "Template:<Name> Tabs Top"
miss = [t for t, f in out.items() if "jname" not in f and "affiliation" not in f]
print("missing infobox:", len(miss))
for i in range(0, len(miss), 40):
    b = miss[i:i + 40]
    d = get("onepiece", action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join("Template:" + t + " Tabs Top" for t in b))
    for p in d["query"]["pages"]:
        if "revisions" not in p: continue
        t = p["revisions"][0]["slots"]["main"]["content"]; f = {}
        for m in re.finditer(r"\n\|\s*([a-z0-9 ]+?)\s*=\s*(.*?)(?=\n\s*\|\s*[a-z0-9 ]+?\s*=|\n\}\})", "\n" + t, re.S):
            f[m.group(1).strip()] = re.sub(r"<ref.*?(</ref>|/>)", "", m.group(2).strip())[:700]
        out[p["title"][len("Template:"):-len(" Tabs Top")]] = f
json.dump(out, open(os.path.join(ROOT, "onepiece", "infobox.json"), "w"))
for t in ("Monkey D. Luffy", "Roronoa Zoro", "Tony Tony Chopper"): print(t, {k: v[:90] for k, v in out.get(t, {}).items() if k in ("bounty", "age", "age2")})
