"""Fetch wikitext 40 pages per request and store each page's outgoing main-namespace links (and length).
Backlink counts are then computed locally (count_links.py) from the answer corpus."""
import sys, json, os, re, time
from mw import *
wiki = sys.argv[1]; DEADLINE = time.time() + float(os.environ.get("BUDGET", "500"))
out = os.path.join(ROOT, wiki); sets = json.load(open(os.path.join(out, "sets.json")))
titles = sorted({t for v in sets.values() for t in v})
fp = os.path.join(out, "outlinks.json"); res = json.load(open(fp)) if os.path.exists(fp) else {}
todo = [t for t in titles if t not in res]
LINK = re.compile(r"\[\[([^\[\]|#]+)")
bad = 0
for i in range(0, len(todo), 40):
    if time.time() > DEADLINE: break
    b = todo[i:i+40]
    try:
        d = get(wiki, _nocache=True, action="query", prop="revisions", rvprop="content", rvslots="main", titles="|".join(b))
    except Exception as e:
        bad += 1; print("fail", repr(e)[:80], flush=True)
        if bad > 3: break
        continue
    for p in d["query"]["pages"]:
        t = p["title"]
        txt = p["revisions"][0]["slots"]["main"]["content"] if p.get("revisions") else ""
        links = {re.sub(r"\s+", " ", m.group(1).replace("_", " ")).strip() for m in LINK.finditer(txt)}
        links = [l for l in links if ":" not in l[:12] and l]
        res[t] = {"n": len(txt), "l": links}
    if (i // 40) % 10 == 0: json.dump(res, open(fp, "w")); print(len(res), "/", len(titles), flush=True)
json.dump(res, open(fp, "w")); left = len([t for t in titles if t not in res]); print("left", left)
sys.exit(2 if left else 0)
