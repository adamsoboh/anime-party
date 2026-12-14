"""One Piece episode/chapter pages are named 'Episode N'; reads the real titles from the page boxes -> raw/onepiece/titles.json"""
import json, os, re, sys, concurrent.futures as cf
from mw import *
S = json.load(open(os.path.join(ROOT, "onepiece", "sets.json")))
fp = os.path.join(ROOT, "onepiece", "titles.json"); res = json.load(open(fp)) if os.path.exists(fp) else {}
todo = [t for t in S["episodes"] + S["chapters"] if t not in res]
def field(txt, names):
    for n in names:
        m = re.search(r"\|\s*" + n + r"\s*=\s*([^\n|]*)", txt)
        if m and m.group(1).strip(): return re.sub(r"<[^>]+>|\{\{.*?\}\}", "", m.group(1)).strip()
def batch(b):
    d = get("onepiece", action="query", prop="revisions", rvprop="content", rvslots="main", rvsection=0, titles="|".join(b))
    out = {}
    for p in d["query"]["pages"]:
        if not p.get("revisions"): out[p["title"]] = None; continue
        txt = p["revisions"][0]["slots"]["main"]["content"]
        if p["title"].startswith("Episode"): out[p["title"]] = field(txt, ["English", "EnglishOdex", "Translation"])
        else: out[p["title"]] = field(txt, ["title", "ename"])
    return out
bs = [todo[i:i+25] for i in range(0, len(todo), 25)]
with cf.ThreadPoolExecutor(3) as ex:
    for i, o in enumerate(ex.map(batch, bs)):
        res.update(o)
        if i % 10 == 0: json.dump(res, open(fp, "w"), ensure_ascii=False)
json.dump(res, open(fp, "w"), ensure_ascii=False)
print(len(res), sum(1 for v in res.values() if v), [ (k, v) for k, v in list(res.items())[:4]])
