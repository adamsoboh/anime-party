import json, os, sys, time, hashlib, urllib.request, urllib.error
ROOT = os.path.join(os.path.dirname(__file__), "..", "raw", "anilist"); os.makedirs(ROOT, exist_ok=True)
DEADLINE = time.time() + float(os.environ.get("BUDGET", "520"))
def q(query, **vars):
    key = hashlib.md5((query + json.dumps(vars, sort_keys=True)).encode()).hexdigest()
    fp = os.path.join(ROOT, key + ".json")
    if os.path.exists(fp): return json.load(open(fp))
    body = json.dumps({"query": query, "variables": vars}).encode()
    for a in range(8):
        time.sleep(0.75)
        try:
            r = urllib.request.Request("https://graphql.anilist.co", body, {"Content-Type": "application/json", "Accept": "application/json", "User-Agent": "AnimePartyDataBot/1.0"})
            d = json.load(urllib.request.urlopen(r, timeout=60)); json.dump(d, open(fp, "w")); return d
        except urllib.error.HTTPError as e:
            time.sleep(int(e.headers.get("Retry-After", 20)) if e.code == 429 else 5 * (a + 1))
        except Exception: time.sleep(5 * (a + 1))
    raise RuntimeError("anilist failed")
LIST = """query($p:Int,$a:FuzzyDateInt,$b:FuzzyDateInt){Page(page:$p,perPage:50){pageInfo{hasNextPage}media(type:ANIME,sort:POPULARITY_DESC,startDate_greater:$a,startDate_lesser:$b){id idMal title{romaji english} synonyms popularity isAdult format seasonYear genres}}}"""
if sys.argv[1] == "list":
    fp = os.path.join(ROOT, "anime.json"); out = []
    ranges = [(0, 19400000)] + [(y * 10000, (y + 1) * 10000) for y in range(1940, 2028)]
    for a, b in ranges:
        p = 1
        while True:
            if time.time() > DEADLINE: print("partial", a); sys.exit(2)
            d = q(LIST, p=p, a=a, b=b)["data"]["Page"]; out += d["media"]
            if not d["pageInfo"]["hasNextPage"] or p >= 100: break
            p += 1
    seen = {}
    for m in out: seen[m["id"]] = m
    out = sorted(seen.values(), key=lambda m: -(m["popularity"] or 0))
    json.dump(out, open(fp, "w")); print("done", len(out)); sys.exit(0)
if sys.argv[1] == "chars":
    top = json.load(open(os.path.join(ROOT, "anime.json")))[:500]; chars = {}
    CH = "characters(page:%d,perPage:25,sort:FAVOURITES_DESC){pageInfo{hasNextPage}nodes{id name{full alternative} favourites gender}}"
    fp = os.path.join(ROOT, "chars.json"); chars = json.load(open(fp)) if os.path.exists(fp) else {}
    for i in range(0, 500, 4):
        grp = [m for m in top[i:i+4] if str(m["id"]) not in chars]
        if not grp: continue
        if time.time() > DEADLINE: print("partial", len(chars)); json.dump(chars, open(fp, "w")); sys.exit(2)
        for pg in range(1, 5):
            qs = "query{" + " ".join(f"m{m['id']}:Media(id:{m['id']}){{{CH % pg}}}" for m in grp) + "}"
            d = q(qs)["data"]
            for m in grp:
                r = d.get(f"m{m['id']}") or {}
                c = r.get("characters") or {}
                chars.setdefault(str(m["id"]), []).extend(c.get("nodes") or [])
        json.dump(chars, open(fp, "w"))
    print("done", len(chars)); sys.exit(0)

if sys.argv[1] == "studios":
    Q = "query($p:Int){Page(page:$p,perPage:50){pageInfo{hasNextPage}studios(sort:FAVOURITES_DESC){name favourites isAnimationStudio media(perPage:1,sort:POPULARITY_DESC){nodes{popularity}}}}}"
    out, p = [], 1
    while p <= 100:
        d = q(Q, p=p)["data"]["Page"]; out += d["studios"]
        if not d["pageInfo"]["hasNextPage"]: break
        p += 1
    json.dump(out, open(os.path.join(ROOT, "studios.json"), "w")); print("studios", len(out))
