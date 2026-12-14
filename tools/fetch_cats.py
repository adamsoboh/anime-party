"""Saves the main-namespace members of every useful wiki category with >= MIN pages: raw/<wiki>/catmembers.json.
Usage: python3 fetch_cats.py <wiki> [min=30]"""
import sys, re, json, os, time, concurrent.futures as cf
from mw import *
wiki = sys.argv[1]; MINP = int(sys.argv[2]) if len(sys.argv) > 2 else 30
JUNK = re.compile(r"Redirect|Thread|Template|Talk|Blog|Stub|^Pages |Deleted|Archived|^Users|Site |Candidates|Documentation|Help|Navbox|Gallery|Citation|Missing|Without|Featured|Maintenance|Romaji|Lists?$|Changes|Disambig|Policy|Project|Wikia|Fandom|Community|Admin|Requests|Test|Semantics|Properties|Infobox|Soft |Category|File|Image|Sandbox|rights|DynamicPageList|broken|magic links|Need|Incomplete|Pending|Unreviewed|parameter|transcluding|Candidate", re.I)
out_fp = os.path.join(ROOT, wiki, "catmembers.json")
res = json.load(open(out_fp)) if os.path.exists(out_fp) else {}
cats = [(n, c) for n, c in all_categories(wiki, MINP) if not JUNK.search(n)]
todo = [n for n, c in cats if n not in res]
print(len(cats), "categories,", len(todo), "to fetch", flush=True)
t0 = time.time()
def one(n):
    if time.time() - t0 > 500: return n, None
    try: return n, members(wiki, n, ns=0)
    except Exception: return n, None
with cf.ThreadPoolExecutor(3) as ex:
    for i, (n, m) in enumerate(ex.map(one, todo)):
        if m is not None: res[n] = m
        if i % 20 == 0: json.dump(res, open(out_fp, "w"), ensure_ascii=False)
json.dump(res, open(out_fp, "w"), ensure_ascii=False)
print("saved", len(res), "left", len([n for n, c in cats if n not in res]))
