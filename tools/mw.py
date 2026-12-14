"""Polite cached MediaWiki API helper. ~1 req/s, User-Agent set, every response cached in raw/_cache."""
import json, os, subprocess, time, hashlib, threading, urllib.parse, urllib.request
UA = "AnimePartyDataBot/1.0"
ROOT = os.path.join(os.path.dirname(__file__), "..", "raw")
WIKIS = {
 "naruto": "https://naruto.fandom.com/api.php",
 "onepiece": "https://onepiece.fandom.com/api.php",
 "pokemon": "https://pokemon.fandom.com/api.php",
 "lol": "https://wiki.leagueoflegends.com/en-us/api.php",
 "leaguepedia": "https://lol.fandom.com/api.php",
 "animedb": "https://anime-database.fandom.com/api.php",
 "avatar": "https://avatar.fandom.com/api.php",
 "yugioh": "https://yugioh.fandom.com/api.php",
}
_last = 0
_lock = threading.Lock()
INTERVAL = float(os.environ.get('MW_INTERVAL','0.34'))
def get(wiki, _nocache=False, **params):
    global _last
    params.update(format="json", formatversion="2")
    q = urllib.parse.urlencode(sorted(params.items()))
    url = WIKIS[wiki] + "?" + q
    cdir = os.path.join(ROOT, "_cache", wiki); os.makedirs(cdir, exist_ok=True)
    fp = os.path.join(cdir, hashlib.md5(q.encode()).hexdigest() + ".json")
    if not _nocache and os.path.exists(fp):
        return json.load(open(fp))
    for attempt in range(4):
        with _lock:
            wait = INTERVAL - (time.time() - _last)
            if wait > 0: time.sleep(wait)
            _last = time.time()
        try:
            r = subprocess.run(["curl", "-s", "--fail", "-m", "90", "-A", UA, "-H", "Accept: application/json", url], capture_output=True)
            if r.returncode: raise RuntimeError("curl %d" % r.returncode)
            data = json.loads(r.stdout)
            if not _nocache: json.dump(data, open(fp, "w"))
            return data
        except Exception as e:
            time.sleep(4 * (attempt + 1))
    raise RuntimeError("failed " + url)

def all_categories(wiki, minsize=40):
    out, cont = [], {}
    while True:
        d = get(wiki, action="query", list="allcategories", aclimit=500, acprop="size", **cont)
        for c in d["query"]["allcategories"]:
            if c["pages"] >= minsize: out.append((c["category"], c["pages"]))
        if "continue" not in d: break
        cont = d["continue"]
    return out

def members(wiki, cat, ns=None, recurse=0, _seen=None):
    _seen = _seen if _seen is not None else set()
    if cat in _seen: return []
    _seen.add(cat)
    out = _members(wiki, cat, ns)
    if recurse:
        for sc in subcats(wiki, cat):
            out += members(wiki, sc, ns, recurse-1, _seen)
    return list(dict.fromkeys(out))

def subcats(wiki, cat):
    out, cont = [], {}
    while True:
        d = get(wiki, action="query", list="categorymembers", cmtitle="Category:"+cat, cmlimit=500, cmtype="subcat", **cont)
        out += [m["title"].split(":",1)[1] for m in d["query"]["categorymembers"]]
        if "continue" not in d: break
        cont = d["continue"]
    return out

def _members(wiki, cat, ns=None):
    out, cont = [], {}
    while True:
        p = dict(action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit=500, cmprop="title|type", cmtype="page", **cont)
        if ns is not None: p["cmnamespace"] = ns
        d = get(wiki, **p)
        out += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d: break
        cont = d["continue"]
    return out
