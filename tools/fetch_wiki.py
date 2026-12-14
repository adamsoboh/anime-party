import sys, json, os, re, time, concurrent.futures as cf
from mw import *
from specs import SPECS
wiki = sys.argv[1]; DEADLINE = time.time() + float(os.environ.get("BUDGET", "520"))
out = os.path.join(ROOT, wiki); os.makedirs(out, exist_ok=True)
def jl(n, default):
    p = os.path.join(out, n); return json.load(open(p)) if os.path.exists(p) else default
def js(n, o): json.dump(o, open(os.path.join(out, n), "w"))
allcats = None
sets = jl("sets.json", {})
for key, spec in SPECS[wiki].items():
    if key in sets: continue
    if isinstance(spec, dict): cats, rec = spec["cats"], spec.get("rec", 0)
    else: cats, rec = spec, 0
    titles = []
    for c in cats:
        if isinstance(c, dict):
            if allcats is None: allcats = all_categories(wiki, 8)
            c = [n for n, _ in allcats if re.search(c["re"], n)]
        else: c = [c]
        for cc in c: titles += members(wiki, cc, ns=0, recurse=rec)
    sets[key] = list(dict.fromkeys(titles)); print(key, len(sets[key]), flush=True)
js("sets.json", sets)
titles = sorted({t for v in sets.values() for t in v}); print("unique titles", len(titles), flush=True)
# redirects (aliases), batched
red = jl("redirects.json", {})
todo = [t for t in titles if t not in red]
def red_batch(b):
    r = {t: [] for t in b}; cont = {}
    while True:
        d = get(wiki, action="query", prop="redirects", titles="|".join(b), rdlimit=500, rdnamespace=0, **cont)
        for p in d["query"]["pages"]:
            r[p["title"]] = r.get(p["title"], []) + [x["title"] for x in p.get("redirects", [])]
        if "continue" not in d: break
        cont = d["continue"]
    return r
batches = [todo[i:i+40] for i in range(0, len(todo), 40)]
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(red_batch, batches):
        red.update(r)
        if time.time() > DEADLINE: break
js("redirects.json", red); print("redirects", len(red), "/", len(titles), flush=True)
if os.environ.get("NOLINKS"): sys.exit(0)
PRIORITY = {'pokemon': ['pokemon','chars','gymleaders','elite4','antagonists','legendary','moves','abilities','items'], 'onepiece': ['characters','fruits','places','crews']}
# backlinks: batched. One request covers many titles; titles the response did not finish are retried in smaller groups.
links = jl("links.json", {})
order = list(dict.fromkeys(t for k in PRIORITY.get(wiki, list(sets)) + list(sets) for t in sets.get(k, [])))
todo = [t for t in order if t not in links]
def bl_batch(b, depth=0):
    if time.time() > DEADLINE: return {}
    try:
        d = get(wiki, action="query", prop="linkshere", titles="|".join(b), lhlimit=500, lhnamespace=0, lhprop="title")
    except Exception: return {}
    pages = d["query"]["pages"]; cont = d.get("continue", {}).get("lhcontinue")
    cut = cont
    got, rest = {}, []
    if cont is None:
        for p in pages: got[p["title"]] = len(p.get("linkshere", [])) if "missing" not in p else 0
    else:   # overflowed: pages that returned links are complete except the last (partial) one; everything else is retried
        partial = str(cont).split("|")[0].replace("_", " ")
        for p in pages:
            if p.get("linkshere") and p["title"] != partial: got[p["title"]] = len(p["linkshere"])
            else: rest.append(p["title"])
    if len(b) == 1 and cut is not None:   # one popular page: count one more page, then stop (~1000 is plenty)
        n = 500; d2 = get(wiki, action="query", prop="linkshere", titles=b[0], lhlimit=500, lhnamespace=0, lhprop="title", **{"lhcontinue": cont, "continue": d["continue"]["continue"]})
        got[b[0]] = n + len(d2["query"]["pages"][0].get("linkshere", [])); return got
    if rest:
        h = max(1, len(rest) // 2) if len(rest) > 1 else 1
        for i in range(0, len(rest), h): got.update(bl_batch(rest[i:i+h], depth + 1))
    return got
batches = [todo[i:i+50] for i in range(0, len(todo), 50)]
n = 0
with cf.ThreadPoolExecutor(int(os.environ.get("W", "3"))) as ex:
    for got in ex.map(bl_batch, batches):
        links.update(got); n += 1
        if n % 5 == 0: js("links.json", links)
js("links.json", links); left = len([t for t in titles if t not in links])
print("links", len(links), "left", left, flush=True)
sys.exit(2 if left else 0)
