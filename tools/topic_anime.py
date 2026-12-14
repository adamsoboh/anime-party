from build_banks import *
import re
LATIN = re.compile(r"^[A-Za-z0-9À-ɏ ,.:;!?'’&\-+~×/()·☆★♥♡]+$")
ADULT_TAGS = {"hentai", "adult audience only", "erotica", "pornography"}
def good_alias(a, name):
    a = a.strip()
    return 3 <= len(a) <= 40 and LATIN.match(a) and norm(a) != norm(name) and not re.search(r"\b(season|part|episode|ova|special)\b", a, re.I)
def anime():
    B = Bank("anime")
    al = json.load(open(RAW + "/anilist/anime.json")); aod = json.load(open(RAW + "/aod.json"))["data"]
    studios = {norm(s["name"]): s for s in json.load(open(RAW + "/anilist/studios.json"))}
    by_id = {}
    for a in aod:
        for s in a["sources"]:
            m = re.match(r"https://anilist.co/anime/(\d+)", s)
            if m: by_id[int(m.group(1))] = a
    rows = []   # {name, aliases, score, adult, fmt, year, tags, studios}
    for m in al:
        if m["format"] == "MUSIC": continue
        a = by_id.get(m["id"], {}); t = m["title"]; name = t["english"] or t["romaji"]
        cand = ([t["romaji"]] if t["english"] and t["romaji"] else []) + [x for x in m["synonyms"] if good_alias(x, name)] + [x for x in a.get("synonyms", []) if good_alias(x, name)]
        al_ = []
        for x in cand:
            if norm(x) != norm(name) and good_alias(x, name) and x not in al_: al_.append(x)
        al_.sort(key=lambda x: (x != t["romaji"], len(x)))
        tags = set(a.get("tags", [])) | {g.lower() for g in m["genres"]}
        rows.append({"name": name, "aliases": al_[:2], "score": m["popularity"] or 0, "adult": m["isAdult"] or bool(tags & ADULT_TAGS), "fmt": m["format"], "year": m["seasonYear"] or (a.get("animeSeason") or {}).get("year"), "tags": tags, "studios": a.get("studios", [])})
    for a in aod:
        if any("anilist.co" in s for s in a["sources"]): continue
        tags = set(a["tags"]); name = a["title"]
        al_ = [x for x in a["synonyms"] if good_alias(x, name)][:1]
        rows.append({"name": name, "aliases": al_, "score": 0, "adult": bool(tags & ADULT_TAGS), "fmt": a["type"], "year": (a.get("animeSeason") or {}).get("year"), "tags": tags, "studios": a.get("studios", [])})
    # ties at the bottom: score by AOD average rating when popularity is unknown/equal
    def mk(rs, base=False):
        # big sub-lists drop nicknames to keep the page light; "Name an anime" keeps them
        return [dict(name=r["name"], aliases=(list(r["aliases"]) if base or len(rs) <= 2500 else []), score=r["score"], adult=r["adult"]) for r in rs]
    B.add("Name an anime", "Tens of thousands of series, movies and OVAs count. The rarer the better.", mk(rows, True))
    B.add("Name an anime movie", "Theatrical anime films of every size.", mk([r for r in rows if r["fmt"] in ("MOVIE",)]))
    for d, lab in ((1980, "1980s"), (1990, "1990s"), (2000, "2000s"), (2010, "2010s"), (2020, "2020s")):
        B.add(f"Name an anime that aired in the {lab}", "Any series, movie or OVA first released in that decade.", mk([r for r in rows if r["year"] and d <= r["year"] < d + 10]))
    TAGS = [("isekai", "an isekai anime"), ("sports", "a sports anime"), ("romance", "a romance anime"), ("mecha", "a mecha anime"), ("shounen", "a shōnen anime"), ("seinen", "a seinen anime"),
            ("shoujo", "a shōjo anime"), ("horror", "a horror anime"), ("magical girl", "a magical girl anime"), ("idols", "an idol anime"), ("samurai", "a samurai anime"), ("time travel", "a time travel anime"),
            ("detective", "a detective anime"), ("school", "a school anime"), ("vampires", "an anime with vampires"), ("cyberpunk", "a cyberpunk anime"), ("food and beverage", "an anime about food or drink"),
            ("martial arts", "a martial arts anime"), ("swordplay", "an anime with swordplay"), ("post-apocalypse", "a post-apocalyptic anime"), ("space", "a space anime"), ("ninja", "a ninja anime"), ("pirates", "an anime about pirates"),
            ("military", "a military anime"), ("psychological", "a psychological anime"), ("gambling", "an anime about gambling"), ("dragons", "an anime with dragons"), ("zombies", "a zombie anime"), ("robots", "an anime with robots"),
            ("based on a light novel", "an anime based on a light novel"), ("based on a video game", "an anime based on a video game"), ("original work", "an original anime (not based on a book)"),
            ("chinese animation", "a Chinese animation (donghua)"), ("cooking", "a cooking anime"), ("music", "a music anime"), ("mythology", "an anime based on mythology"), ("superhero", "a superhero anime"), ("kaiju", "an anime with giant monsters"),
            ("virtual reality", "an anime set in virtual reality"), ("video games", "an anime about video games"), ("yuri", "a yuri anime"), ("harem", "a harem anime"), ("steampunk", "a steampunk anime"), ("western", "a western anime"), ("slice of life", "a slice of life anime"), ("comedy", "a comedy anime"), ("fantasy", "a fantasy anime")]
    for t, lab in TAGS:
        B.add(f"Name {lab}", "Any title tagged this way counts.", mk([r for r in rows if t in r["tags"]]))
    # studios: AniList favourites for popularity, proper names from AniList
    ss = collections.defaultdict(lambda: {"fav": 0, "name": None, "n": 0})
    for r in rows:
        for s in r["studios"]:
            k = norm(s); ent = ss[k]; ent["n"] += 1; ent["name"] = (studios.get(k) or {}).get("name") or ent["name"] or s.title()
    items = [{"name": e["name"], "aliases": [], "score": (studios.get(k) or {}).get("favourites", 0) + e["n"] / 1e4} for k, e in ss.items()]
    B.add("Name an anime studio", "Big names and tiny one-show studios.", items)
    # characters from AniList (top series by popularity)
    ch = jload(RAW + "/anilist/chars.json", {}); top = {str(m["id"]): m for m in al[:500]}
    pool = {}
    for sid, nodes in ch.items():
        for c in nodes:
            nm = c["name"]["full"]
            if not nm: continue
            if c["id"] not in pool or c["favourites"] > pool[c["id"]]["score"]:
                pool[c["id"]] = {"name": nm, "aliases": [x for x in c["name"]["alternative"] if good_alias(x, nm)][:3], "score": c["favourites"]}
    B.add("Name an anime character", "Heroes, villains and side characters from the 500 most popular series.", list(pool.values()), c=1)
    def base(t):
        t = re.sub(r"\s*\([^)]*\)", "", t)
        t = re.split(r"(?<=\S{4}):|\bSeason\b|\bPart \d|\bCour\b|\bFinal\b| - | -|\bThe Final\b", t)[0]
        t = re.sub(r"\s+(II+|IV|V|VI|\d+(?:st|nd|rd|th)?|Second|Third|Z|GT|Super|Kai|Shippuu?den|Brotherhood)$", "", t.strip(), flags=re.I)
        return t.strip(" :-")
    groups = collections.OrderedDict()
    for sid, m in top.items():
        t = m["title"]["english"] or m["title"]["romaji"]; k = norm(base(t))
        g = groups.setdefault(k, {"title": base(t) or t, "chars": {}})
        for c in ch.get(sid, []):
            if c["name"]["full"] and (c["id"] not in g["chars"] or c["favourites"] > g["chars"][c["id"]]["favourites"]): g["chars"][c["id"]] = c
    for k, g in groups.items():
        if len(g["chars"]) < MIN: continue
        items = [{"name": c["name"]["full"], "aliases": [x for x in c["name"]["alternative"] if good_alias(x, c["name"]["full"])][:3], "score": c["favourites"]} for c in g["chars"].values()]
        B.add(f"Name a character from {g['title']}", f"Characters from {g['title']}. The less famous, the better.", items, c=1)
    for p in ("Name an anime food", "Name an anime trope", "Name a Japanese word anime fans know", "Name a superpower or special ability from an anime"):
        B.add_hand(p)
    return B
