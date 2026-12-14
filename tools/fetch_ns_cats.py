"""LoL wiki categories whose members live in the TFT (3000), LoR (3002), WR (3004) namespaces -> raw/lol/nscats.json"""
import json, os, re, time, concurrent.futures as cf
from mw import *
fp = os.path.join(ROOT, "lol", "nscats.json")
cats = [n for n, c in all_categories("lol", 25) if re.match(r"(TFT|LoR|WR|Wild Rift)", n) and not re.search(r"patch|Redirect|Template|Stub|cosmetic|Emote", n, re.I)]
print(len(cats), "categories", flush=True)
res = json.load(open(fp)) if os.path.exists(fp) else {}
t0 = time.time()
def one(n):
    if time.time() - t0 > 480: return n, None
    out = []
    for ns in (3000, 3002, 3004):
        try: out += members("lol", n, ns=ns)
        except Exception: pass
    return n, out
with cf.ThreadPoolExecutor(3) as ex:
    for n, m in ex.map(one, [c for c in cats if c not in res]):
        if m is not None: res[n] = m
json.dump(res, open(fp, "w"), ensure_ascii=False)
print("saved", len(res), sorted(((len(v), k) for k, v in res.items()), reverse=True)[:40])
