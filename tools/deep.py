"""Second pass: exact backlink counts (up to ~4000) for titles that hit the 1000 cap in the first pass."""
import sys, json, os, time, concurrent.futures as cf
from mw import *
wiki = sys.argv[1]; keys = sys.argv[2].split(",") if len(sys.argv) > 2 else None
DEADLINE = time.time() + float(os.environ.get("BUDGET", "480"))
d0 = os.path.join(ROOT, wiki); sets = json.load(open(d0 + "/sets.json")); api = json.load(open(d0 + "/links.json"))
fp = d0 + "/deep.json"; deep = json.load(open(fp)) if os.path.exists(fp) else {}
titles = list(dict.fromkeys(t for k in (keys or sets) for t in sets[k]))
todo = [t for t in titles if api.get(t, 0) >= 1000 and t not in deep]
def one(t):
    if time.time() > DEADLINE: return t, None
    try:
        n, cont = 0, {}
        for i in range(8):
            d = get(wiki, _nocache=True, action="query", prop="linkshere", titles=t, lhlimit=500, lhnamespace=0, lhprop="title", **cont)
            n += len(d["query"]["pages"][0].get("linkshere", []))
            if "continue" not in d: break
            cont = d["continue"]
        return t, n
    except Exception: return t, None
k = 0
with cf.ThreadPoolExecutor(3) as ex:
    for t, n in ex.map(one, todo):
        if n is not None: deep[t] = n
        k += 1
        if k % 25 == 0: json.dump(deep, open(fp, "w"))
json.dump(deep, open(fp, "w")); left = len([t for t in todo if t not in deep]); print(wiki, "deep", len(deep), "left", left); sys.exit(2 if left else 0)
