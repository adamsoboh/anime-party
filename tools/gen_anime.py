"""Anime bank: AniList + anime-offline-database -> titles, characters, studios -> 1,000+ prompts."""
import re, collections
from build_banks import *
from facets import emit, art
from topic_anime import good_alias, ADULT_TAGS
SKIP_TAGS = ADULT_TAGS | {"ecchi", "nudity", "sex", "rape", "incest", "sexual abuse", "bondage", "lolicon", "shotacon", "yaoi", "paraphilia", "prostitution", "ntr", "bdsm", "futanari", "sexual content",
    "japanese production", "present", "past", "future", "place", "earth", "asia", "multi-anime projects", "anime influenced", "plot continuity", "cast", "target audience", "no plot", "unknown", "internet",
    "chinese production", "korean production", "western animation", "ona", "ova", "tv", "movie", "special", "tba", "comic", "web", "novel", "game", "no", "nsfw", "parody anime", "remake anime", "sequel"}
NICE = {"isekai": "an isekai", "sports": "a sports", "romance": "a romance", "mecha": "a mecha", "shounen": "a shōnen", "seinen": "a seinen", "shoujo": "a shōjo", "horror": "a horror",
        "magical girl": "a magical girl", "idols": "an idol", "samurai": "a samurai", "time travel": "a time travel", "detective": "a detective", "school": "a school", "vampires": "a vampire",
        "cyberpunk": "a cyberpunk", "food and beverage": "a food and drink", "martial arts": "a martial arts", "swordplay": "a swordplay", "post-apocalypse": "a post-apocalyptic", "space": "a space",
        "ninja": "a ninja", "pirates": "a pirate", "military": "a military", "psychological": "a psychological", "gambling": "a gambling", "dragons": "a dragon", "zombies": "a zombie", "robots": "a robot",
        "based on a light novel": "an anime based on a light novel", "based on a video game": "an anime based on a video game", "original work": "an original", "chinese animation": "a Chinese animation (donghua)",
        "cooking": "a cooking", "music": "a music", "mythology": "a mythology", "superhero": "a superhero", "kaiju": "a kaiju", "virtual reality": "a virtual reality", "video games": "a video game",
        "yuri": "a yuri", "harem": "a harem", "steampunk": "a steampunk", "western": "a western", "slice of life": "a slice of life", "comedy": "a comedy", "fantasy": "a fantasy", "action": "an action",
        "adventure": "an adventure", "drama": "a drama", "sci-fi": "a sci-fi", "mystery": "a mystery", "thriller": "a thriller", "supernatural": "a supernatural", "historical": "a historical", "kids": "a kids'"}

# curated tags. PRE: phrase -> tags, used as "Name a(n) <phrase> anime". SUF: phrase -> tags, used as "Name an anime <phrase>".
PRE = {"comedy": ["comedy"], "fantasy": ["fantasy"], "action": ["action"], "adventure": ["adventure"], "drama": ["drama"], "music": ["music"], "slice of life": ["slice of life"], "romance": ["romance"],
 "school": ["school", "school life", "high school"], "shōnen": ["shounen"], "seinen": ["seinen"], "shōjo": ["shoujo"], "josei": ["josei"], "mecha": ["mecha"], "supernatural": ["supernatural"], "historical": ["historical"],
 "tragedy": ["tragedy"], "psychological": ["psychological"], "mystery": ["mystery"], "military": ["military"], "war": ["war"], "crime": ["crime"], "sports": ["sports"], "horror": ["horror"], "harem": ["harem"],
 "thriller": ["thriller"], "isekai": ["isekai"], "magical girl": ["magical girl", "mahou shoujo"], "idol": ["idol", "idols", "idols (female)", "idols (male)"], "detective": ["detective", "detectives"],
 "samurai": ["samurai"], "ninja": ["ninja"], "vampire": ["vampire", "vampires"], "yuri": ["yuri", "girls love", "girls' love", "shoujo ai", "shoujo-ai"], "boys' love": ["boys love", "boys' love", "bl", "shounen-ai", "shounen ai"],
 "cyberpunk": ["cyberpunk"], "steampunk": ["steampunk"], "kaiju": ["kaiju", "daikaijuu", "kaijuu"], "mythology": ["mythology"], "post-apocalyptic": ["post-apocalyptic", "post apocalypse", "post-apocalypse", "apocalyptic fiction"],
 "space": ["space", "outer space"], "robot": ["robot", "robots"], "superhero": ["superhero", "superheroes"], "martial arts": ["martial arts"], "swordplay": ["swordplay"], "parody": ["parody"], "slapstick": ["slapstick"],
 "coming-of-age": ["coming of age", "coming-of-age"], "urban fantasy": ["urban fantasy"], "dark fantasy": ["dark fantasy"], "high fantasy": ["high fantasy"], "epic fantasy": ["epic fantasy"], "space opera": ["space opera"],
 "romantic comedy": ["romantic comedy"], "action comedy": ["action comedy"], "dark comedy": ["dark comedy", "black humour"], "surreal comedy": ["surreal comedy"], "cooking": ["cooking", "gourmet"], "racing": ["racing", "motorsport"],
 "gambling": ["gambling"], "mafia": ["mafia", "yakuza", "organized crime"], "police": ["police", "cops", "policeman"], "tournament": ["tournament", "tournaments"], "survival": ["survival", "struggle to survive"],
 "battle royale": ["battle royale", "death game"], "dystopian": ["dystopian", "dystopia"], "virtual reality": ["virtual reality", "virtual world"], "super power": ["super power", "superpowers"], "cyborg and android": ["cyborg", "cyborgs", "android", "androids"],
 "baseball": ["baseball"], "basketball": ["basketball"], "soccer": ["football", "soccer", "association football"], "tennis": ["tennis"], "volleyball": ["volleyball"], "swimming": ["swimming"], "boxing": ["boxing"], "wrestling": ["wrestling"],
 "cycling": ["cycling", "bicycling"], "fishing": ["fishing"], "card game": ["card games", "card battle", "card battles"], "board game": ["board games"], "mahjong": ["mahjong"], "magic": ["magic", "spellcasting", "sorcery"], "magic school": ["magic school"],
 "demon": ["demon", "demons"], "ghost": ["ghost", "ghosts", "ghost stories"], "youkai": ["youkai"], "dragon": ["dragon", "dragons"], "zombie": ["zombie", "zombies", "undead"], "witch": ["witch", "witches"], "elf": ["elf", "elves"],
 "angel": ["angel", "angels"], "alien": ["alien", "aliens", "humanoid alien"], "time travel": ["time travel", "time loop", "time manipulation"], "reincarnation": ["reincarnation"], "revenge": ["revenge"], "iyashikei": ["iyashikei", "iyashi-kei"],
 "cute girls doing cute things": ["cute girls doing cute things", "cgdct"], "monster": ["monster", "monsters", "monster girl", "monster boy"], "fairy tale": ["fairy tale", "based on a fairy tale"], "wuxia and xianxia": ["wuxia", "xianxia", "cultivation"],
 "gods and deities": ["gods", "deity", "celestial being"], "vtuber": ["vtuber", "vtubers"], "pirate": ["pirate", "pirates", "space pirates"], "knight": ["knight", "knights"], "assassin": ["assassin", "assassins", "contract killer / assassin"],
 "medical": ["medical", "medicine", "doctors", "hospital"], "workplace": ["workplace", "office", "office lady", "working life", "work life"], "family": ["family", "family life", "family friendly"], "friendship": ["friendship"],
 "love triangle": ["love triangle", "love polygon"], "amnesia": ["amnesia"], "revenge": ["revenge"], "conspiracy": ["conspiracy"], "heist and thievery": ["thievery", "thief", "thieves"], "espionage": ["espionage"], "artificial intelligence": ["artificial intelligence"]}
SUF = {"featuring cats": ["cats", "domestic cat", "cat person"], "featuring dogs": ["dogs"], "featuring bears": ["bears"], "featuring birds": ["birds"], "featuring rabbits": ["rabbits"], "featuring foxes": ["foxes", "kitsune"],
 "featuring wolves": ["wolves"], "featuring pandas": ["pandas"], "featuring penguins": ["penguins"], "featuring dinosaurs": ["dinosaurs", "dinosaur", "prehistoric"], "featuring insects": ["insects"], "featuring frogs": ["frogs"],
 "featuring pigs": ["pigs"], "featuring talking animals": ["talking animals", "talking animal", "animal protagonists", "animal protagonist"], "featuring mermaids": ["mermaid", "mermaids"], "featuring angels and demons": ["angels", "demons"],
 "set in Tokyo": ["tokyo"], "set in Kyoto": ["kyoto"], "set in Okinawa": ["okinawa"], "set in Hokkaido": ["hokkaido"], "set in Europe": ["europe"], "set in China": ["china", "ancient china"], "set in the United States": ["united states", "america", "americas"],
 "set in France": ["france"], "set in Germany": ["germany"], "set in England": ["england", "united kingdom", "london"], "set in Italy": ["italy"], "set in Russia": ["russia"], "set on an island": ["island"], "set in a desert": ["desert"],
 "set in the ocean or underwater": ["ocean", "underwater"], "set in the countryside": ["countryside", "rural"], "set in space": ["space travel", "on spaceship", "space colony", "other planet"], "set in the Edo period": ["edo period", "tokugawa period"],
 "set in the Sengoku period": ["sengoku period", "feudal warfare"], "set in feudal Japan": ["feudal japan"], "set in the Middle Ages": ["medieval", "middle ages", "european middle ages"], "set during World War II": ["world war ii", "world war 2", "world wars"],
 "set at a boarding school": ["boarding school", "all-girls school", "all girls school", "all-boys school"], "set at a university": ["university", "college"], "set in a restaurant or cafe": ["restaurant", "restaurants", "cafe", "bar"], "set in a prison": ["prison"],
 "set at a school club": ["school club", "school clubs", "club"], "set in a dungeon": ["dungeon"], "set in a game world": ["game elements", "mmorpg", "rpg"], "set at Christmas": ["christmas"], "set in the summer": ["summer"], "set in the winter": ["winter"],
 "with a male protagonist": ["male protagonist"], "with a female protagonist": ["female protagonist"], "with a primarily female cast": ["primarily female cast", "predominantly female cast"], "with a primarily male cast": ["primarily male cast", "predominantly male cast"],
 "with child protagonists": ["child protagonists", "primarily child cast"], "with no dialogue": ["no dialogue"], "with a tsundere": ["tsundere"], "with a yandere": ["yandere"], "with a kuudere": ["kuudere"], "with a tomboy": ["tomboy"], "with maids": ["maids", "maid"],
 "with twins": ["twins"], "with an orphan protagonist": ["orphan", "orphans"], "with amnesia": ["amnesia"], "with a time skip": ["time skip"], "with a love triangle": ["love triangle"], "with a villainess": ["villainess"], "with gender-bending": ["gender bender", "gender bending", "crossdressing", "cross-dressing"],
 "featuring cooking and food": ["food", "food and beverage", "food preparation", "gourmet"], "featuring cars": ["cars"], "featuring trains": ["trains"], "featuring ships": ["ships", "shipboard"], "featuring aviation": ["aviation", "air force", "air combat"], "featuring tanks": ["tanks", "tank warfare"],
 "featuring swords": ["sword", "swords & co", "spearplay"], "featuring guns": ["guns", "gunfights", "girls with guns"], "featuring exorcists": ["exorcism", "exorcists"], "featuring shrine maidens": ["shrine maiden"], "featuring cosplay": ["cosplay", "cosplaying"],
 "about the otaku culture": ["otaku culture", "otaku"], "about the entertainment industry": ["showbiz", "entertainment industry", "filmmaking"], "about dancing": ["dancing"], "about photography": ["photography"], "about painting and art": ["painting", "drawing", "visual arts", "art"],
 "about hikikomori": ["hikikomori"], "about bullying": ["bullying"], "about suicide": ["suicide"], "about religion": ["religion", "buddhism", "christianity", "shintoism"], "about politics": ["politics", "political", "court politics"], "about economics and money": ["money", "economics"],
 "about rivalry": ["rivalry"], "about teamwork": ["teamwork"], "about following your dream": ["following one's dream", "aim for the top"], "about found family": ["found family"], "about fashion": ["fashion"], "about fitness and training": ["fitness", "training"],
 "based on a manga": ["based on a manga", "manga"], "based on a light novel": ["based on a light novel"], "based on a video game": ["based on a video game", "game", "video game"], "based on a visual novel": ["based on a visual novel", "visual novel"], "based on a web novel": ["based on a web novel"],
 "based on a novel": ["based on a novel", "novel"], "based on a mobile game": ["based on a mobile game"], "based on a 4-koma manga": ["based on a 4-koma manga", "4-koma manga"], "based on a real event": ["based on real events"], "that is an original work": ["original work"],
 "that is a Chinese animation (donghua)": ["chinese animation"], "with very short episodes": ["short episodes", "shorts"], "that has CGI animation": ["cgi", "cg animation", "full cgi", "3d cg animation"], "that has a stop-motion look": ["stop motion animation", "stop motion"],
 "that has a chibi style": ["chibi", "chibi style", "super deformed"], "that was in Weekly Shōnen Jump": ["weekly shounen jump"], "with a Vocaloid theme": ["vocaloid"], "with a nearly almighty protagonist": ["nearly almighty protagonist", "overpowered main characters", "almighty hero"],
 "with a mecha pilot": ["piloted robot", "real robot", "super robot", "super robots", "real robots", "transforming mecha", "combining mecha"], "with an LGBTQ+ theme": ["lgbtq+", "lgbtqia+", "lgbtq", "lgbt themes"], "that is a stand-alone movie": ["stand-alone movie"], "with a happy ending": ["happy ending"]}
def studio_key(s):
    s = re.sub(r"\b(co\.?,? ?ltd\.?|inc\.?|studios?|animation|pictures|productions?|entertainment|corporation|company)\b", " ", s.lower()); return norm(s) or norm(s)
def clean_studio(s): return re.sub(r"\s+", " ", re.sub(r"[,.]?\s*(co\.?,? ?ltd\.?|inc\.?)\s*$", "", s, flags=re.I)).strip().title()
WORDSTOP = set("the of and to in a an no wa ga de ni wo na is for on at by with from tv ova ona movie special season part final new".split())
def run():
    B = Bank("anime", min_answers=30)
    al = json.load(open(RAW + "/anilist/anime.json")); aod = json.load(open(RAW + "/aod.json"))["data"]
    studios = {norm(s["name"]): s for s in json.load(open(RAW + "/anilist/studios.json"))}
    by_id = {}
    for a in aod:
        for s in a["sources"]:
            m = re.match(r"https://anilist.co/anime/(\d+)", s)
            if m: by_id[int(m.group(1))] = a
    rows = []
    def row(name, aliases, score, adult, a, fmt, year):
        tags = {t for t in a.get("tags", [])}
        sc = (a.get("score") or {}).get("arithmeticMean") or 0
        rows.append({"name": name, "al": aliases, "score": score, "adult": adult or bool(tags & ADULT_TAGS), "fmt": fmt, "year": year, "tags": tags,
                     "studios": {studio_key(s): clean_studio(s) for s in a.get("studios", [])}, "prod": {studio_key(s): clean_studio(s) for s in a.get("producers", [])},
                     "season": (a.get("animeSeason") or {}).get("season"), "eps": a.get("episodes") or 0, "rating": sc, "status": a.get("status"), "aid": a.get("_id")})
    for m in al:
        if m["format"] == "MUSIC": continue
        a = by_id.get(m["id"], {}); t = m["title"]; name = t["english"] or t["romaji"]
        cand = ([t["romaji"]] if t["english"] and t["romaji"] else []) + [x for x in m["synonyms"] if good_alias(x, name)] + [x for x in a.get("synonyms", []) if good_alias(x, name)]
        als = []
        for x in cand:
            if norm(x) != norm(name) and good_alias(x, name) and x not in als: als.append(x)
        als.sort(key=lambda x: (x != t["romaji"], len(x)))
        a = dict(a); a["_id"] = m["id"]; a["tags"] = list(set(a.get("tags", [])) | {g.lower() for g in m["genres"]})
        row(name, als[:2], m["popularity"] or 0, bool(m["isAdult"]), a, m["format"], m["seasonYear"] or (a.get("animeSeason") or {}).get("year"))
    for a in aod:
        if any("anilist.co" in s for s in a["sources"]): continue
        row(a["title"], [x for x in a["synonyms"] if good_alias(x, a["title"])][:1], ((a.get("score") or {}).get("arithmeticMean") or 0) / 1000, False, a, a["type"], (a.get("animeSeason") or {}).get("year"))
    # sequels, edits and spin-offs of an adult title are adult too (matched on the first words of the title)
    norm_title = lambda n: n.lower().replace("ō", "o").replace("ū", "u").replace("ou", "o").replace("uu", "u")
    def stem(n):
        w = re.findall(r"[a-z0-9]+", norm_title(n)); return w[0] if w and len(w[0]) >= 8 else None
    tot, adc = collections.Counter(), collections.Counter()
    for r in rows:
        st = stem(r["name"])
        if st: tot[st] += 1; adc[st] += bool(r["adult"])
    stems = {st for st in adc if adc[st] and adc[st] / tot[st] >= 0.6}
    n0 = sum(r["adult"] for r in rows)
    for r in rows:
        if not r["adult"] and stem(r["name"]) in stems: r["adult"] = True
    print("anime rows", len(rows), "adult", n0, "->", sum(r["adult"] for r in rows))
    # short forms: "Demon Slayer" for "Demon Slayer: Kimetsu no Yaiba" goes to the most popular entry that starts that way
    byp = collections.defaultdict(list)
    for r in rows:
        pre = re.split(r"\s*[:\-–]\s", r["name"], 1)[0].strip()
        if pre != r["name"] and (len(pre.split()) >= 2 or len(pre) >= 9) and not r["adult"]: byp[norm(pre)].append((r, pre))
    taken = {norm(r["name"]) for r in rows} | {norm(a_) for r in rows for a_ in r["al"]}
    for k, lst in byp.items():
        if k in taken: continue
        mx = max(r["score"] for r, _ in lst)
        r, pre = min((x for x in lst if x[0]["score"] >= mx / 3), key=lambda x: (len(x[0]["name"]), -x[0]["score"]))
        r["al"] = list(r["al"]) + [pre]
    E = {}
    for i, r in enumerate(rows):
        e = B.entity("anime", r["name"], r["al"], r["score"] + (i * 0), r["adult"])
        if e: r["e"] = e; E[i] = e
    def S(f): return {i for i, r in enumerate(rows) if i in E and f(r)}
    atoms = []
    def add(fam, kind, text, st, prio=3): atoms.append((fam, kind, text, st, prio))
    TV, MOV = {"TV"}, {"MOVIE"}
    for f, t in (("TV", "TV anime"), ("MOVIE", "anime movie"), ("OVA", "OVA"), ("ONA", "ONA (web) anime"), ("SPECIAL", "TV special or short")): add("format", "suf", f"that is {art(t)} {t}", S(lambda r, f=f: r["fmt"] == f), 1)
    for y in range(1970, 2027): add("year", "suf", f"that first aired in {y}", S(lambda r, y=y: r["year"] == y), 3)
    for d in range(1960, 2030, 10): add("decade", "suf", f"that first aired in the {d}s", S(lambda r, d=d: r["year"] and d <= r["year"] < d + 10), 1)
    for y in range(1990, 2027):
        for se in ("WINTER", "SPRING", "SUMMER", "FALL"): add("season", "suf", f"from the {se.title()} {y} season", S(lambda r, y=y, se=se: r["year"] == y and r["season"] == se), 3)
    for se in ("WINTER", "SPRING", "SUMMER", "FALL"): add("season", "suf", f"that premiered in a {se.title()} season (any year)", S(lambda r, se=se: r["season"] == se), 2)
    for lo, hi, t in ((1, 1, "with a single episode"), (2, 6, "with 2 to 6 episodes"), (7, 11, "with 7 to 11 episodes"), (12, 12, "with exactly 12 episodes"), (13, 13, "with exactly 13 episodes"), (24, 26, "with 24 to 26 episodes"),
                      (27, 51, "with 27 to 51 episodes"), (52, 99, "with 52 to 99 episodes"), (100, 9999, "with 100 or more episodes"), (200, 9999, "with 200 or more episodes"), (4, 4, "with exactly 4 episodes"), (3, 3, "with exactly 3 episodes"), (2, 2, "with exactly 2 episodes")):
        add("episodes", "suf", t, S(lambda r, lo=lo, hi=hi: lo <= r["eps"] <= hi), 3)
    for th in (6, 6.5, 7, 7.5, 8): add("rating", "suf", f"with an average rating of {th} or higher (out of 10)", S(lambda r, th=th: r["rating"] >= th), 3)
    for th in (4, 5, 5.5): add("rating", "suf", f"with an average rating below {th} (out of 10)", S(lambda r, th=th: 0 < r["rating"] < th), 3)
    add("status", "suf", "that is still airing", S(lambda r: r["status"] == "ONGOING"), 3); add("status", "suf", "that hasn't aired yet", S(lambda r: r["status"] == "UPCOMING"), 3)
    # tags (curated)
    TAGSETS = {}
    for ph, tl in PRE.items(): TAGSETS[("pre", ph)] = S(lambda r, tl=tl: any(t in r["tags"] for t in tl))
    for ph, tl in SUF.items(): TAGSETS[("suf", ph)] = S(lambda r, tl=tl: any(t in r["tags"] for t in tl))
    for (kd, ph), st in TAGSETS.items():
        if len(st) >= 30: add("tag", kd, ph, st, 1 if kd == "pre" else 3)
    # studios and producers
    sc, pc = collections.Counter(), collections.Counter(); nm = {}
    for r in rows:
        for k, v in r["studios"].items(): sc[k] += 1; nm.setdefault(k, v)
        for k, v in r["prod"].items(): pc[k] += 1; nm.setdefault("p" + k, v)
    for k, n in sorted(sc.items(), key=lambda x: -x[1])[:110]:
        if n >= 30 and k: add("studio", "suf", f"produced by {nm[k]}", S(lambda r, k=k: k in r["studios"]), 3)
    for k, n in sorted(pc.items(), key=lambda x: -x[1])[:60]:
        if n >= 30 and k and k not in sc and len(k) > 2: add("producer", "suf", f"with {nm['p' + k]} as a producer", S(lambda r, k=k: k in r["prod"]), 3)
    # title words and letters
    def tw(r): return {w for w in re.findall(r"[a-z]{3,}", norm_title(r["name"])) if w not in WORDSTOP}
    def norm_title(s): return re.sub(r"[^a-z ]", " ", s.lower())
    wc = collections.Counter(w for r in rows for w in tw(r))
    for w, n in sorted(wc.items(), key=lambda x: -x[1])[:150]:
        if 30 <= n and not (w in WORDSTOP): add("title", "suf", f"with “{w.title()}” in its title", S(lambda r, w=w: w in tw(r)), 3)
    for c in "abcdefghijklmnopqrstuvwxyz": add("letters", "suf", f"whose title starts with {c.upper()}", S(lambda r, c=c: norm_title(r["name"]).strip()[:1] == c), 3)
    for n in range(1, 8): add("length", "suf", f"whose title has {n} word{'s' if n > 1 else ''}", S(lambda r, n=n: len(r["name"].split()) == n), 3)
    add("length", "suf", "whose title has a number in it", S(lambda r: re.search(r"\d", r["name"]) is not None), 3)
    add("length", "suf", "whose title has a colon in it", S(lambda r: ":" in r["name"]), 3)
    add("length", "suf", "whose title ends with an exclamation mark", S(lambda r: r["name"].rstrip().endswith("!")), 3)
    add("length", "suf", "whose title is a single word", S(lambda r: len(r["name"].split()) == 1), 2)
    add("length", "suf", "whose title has 8 or more words", S(lambda r: len(r["name"].split()) >= 8), 3)
    notes = {"tag": "Any title with this tag counts.", "format": "Series, movies and OVAs all count when the format fits."}
    fam = {"format": "anime format", "year": "anime year", "decade": "anime decade", "season": "anime season", "episodes": "anime episodes", "rating": "anime rating", "status": "anime status", "tag": "anime tag",
           "studio": "anime studio", "producer": "anime producer", "title": "anime title words", "letters": "anime title letters", "length": "anime title shape"}
    def fmt(pre, suf):
        if pre and suf: return f"Name {art(pre)} {pre} anime {suf}"
        if pre: return f"Name {art(pre)} {pre} anime"
        return f"Name an anime {suf}"
    B.prompt("Name an anime", "Tens of thousands of series, movies and OVAs count. The rarer the better.", list(E.values()), "anime", g="anime:all", prio=0)
    n = emit(B, atoms, E, "anime", fmt, notes, fam, room=500, seed=5)
    print("anime title prompts", n)
    # ---- studios as answers ----
    ss = collections.defaultdict(lambda: {"fav": 0, "name": None, "n": 0})
    for r in rows:
        for k, s in r["studios"].items():
            if k: ss[k]["n"] += 1; ss[k]["name"] = (studios.get(norm(s)) or {}).get("name") or ss[k]["name"] or s
    items = [{"name": e["name"], "aliases": [], "score": (studios.get(norm(e["name"])) or {}).get("favourites", 0) + e["n"] / 1e4} for k, e in ss.items()]
    B.add("Name an anime studio", "Big names and tiny one-show studios.", items, kind="studio", g="studio:all", prio=0)
    # ---- characters ----
    ch = jload(RAW + "/anilist/chars.json", {}); top = {str(m["id"]): m for m in al[:500]}
    CE = {}; cdata = {}
    for sid, nodes in ch.items():
        for c in nodes:
            nm_ = c["name"]["full"]
            if not nm_: continue
            if c["id"] not in CE:
                CE[c["id"]] = B.entity("char", nm_, [x for x in c["name"]["alternative"] if good_alias(x, nm_)][:3], c["favourites"])
                cdata[c["id"]] = {"g": c.get("gender"), "name": nm_}
            else: B.entity("char", nm_, [], c["favourites"])
    print("characters", len(CE))
    B.prompt("Name an anime character", "Heroes, villains and side characters from the 500 most popular series.", list(CE.values()), "char", g="char:all", c=1, prio=0)
    def base(t):
        t = re.sub(r"\s*\([^)]*\)", "", t)
        t = re.split(r"(?<=\S{4}):|\bSeason\b|\bPart \d|\bCour\b|\bFinal\b| - | -|\bThe Final\b", t)[0]
        t = re.sub(r"\s+(II+|IV|V|VI|\d+(?:st|nd|rd|th)?|Second|Third|Z|GT|Super|Kai|Shippuu?den|Brotherhood)$", "", t.strip(), flags=re.I)
        return t.strip(" :-")
    groups = collections.OrderedDict()
    for sid, m in top.items():
        t = m["title"]["english"] or m["title"]["romaji"]; k = norm(base(t))
        g = groups.setdefault(k, {"title": base(t) or t, "chars": set(), "ids": []}); g["ids"].append(int(sid))
        g["chars"] |= {c["id"] for c in ch.get(sid, []) if c["name"]["full"]}
    # sequels and "FINAL SEASON" style titles join the franchise whose name they start with
    keys = sorted(groups, key=len)
    for k in keys:
        if k not in groups: continue
        for j in keys:
            if j != k and j in groups and len(j) >= 4 and k.startswith(j) and len(k) > len(j):
                groups[j]["chars"] |= groups[k]["chars"]; groups[j]["ids"] += groups[k]["ids"]; del groups[k]; break
    row_by_aid = {r["aid"]: r for r in rows if r["aid"]}
    catoms = []
    def cadd(fam_, kind, text, st, prio=3): catoms.append((fam_, kind, text, st, prio))
    allc = set(CE)
    for k, g in groups.items():
        if len(g["chars"]) >= 30:
            B.prompt(f"Name a character from {g['title']}", f"Characters from {g['title']}. The less famous, the better.", [CE[i] for i in g["chars"]], "char", g=f"franchise:{k}"[:0] + "char franchise", c=1, prio=1)
            for gen, lab in (("Female", "female"), ("Male", "male")):
                st = {i for i in g["chars"] if cdata[i]["g"] == gen}
                B.prompt(f"Name a {lab} character from {g['title']}", f"{lab.title()} characters from {g['title']}.", [CE[i] for i in st], "char", g="char franchise gender", c=1, prio=3)
    cadd("gender", "pre", "female", {i for i in allc if cdata[i]["g"] == "Female"}, 1); cadd("gender", "pre", "male", {i for i in allc if cdata[i]["g"] == "Male"}, 1)
    cadd("gender", "pre", "nonbinary or unspecified-gender", {i for i in allc if cdata[i]["g"] not in ("Female", "Male")}, 4)
    CL = lambda i: norm_title(cdata[i]["name"]).strip()
    for c in "abcdefghijklmnopqrstuvwxyz": cadd("cletters", "suf", f"whose name starts with {c.upper()}", {i for i in allc if CL(i)[:1] == c}, 3)
    for c in "abcdefghijklmnopqrstuvwxyz": cadd("cletters", "suf", f"whose name ends with {c.upper()}", {i for i in allc if CL(i).replace(' ', '')[-1:] == c}, 3)
    for n_ in (1, 2, 3, 4): cadd("clength", "suf", f"whose name has {n_} word{'s' if n_ > 1 else ''}", {i for i in allc if len(cdata[i]["name"].split()) == n_}, 3)
    for n_ in range(4, 12): cadd("clength", "suf", f"whose name has {n_} letters", {i for i in allc if len(CL(i).replace(' ', '')) == n_}, 3)
    for n_ in (12, 14, 16): cadd("clength", "suf", f"whose name has {n_} or more letters", {i for i in allc if len(CL(i).replace(' ', '')) >= n_}, 3)
    for sub in ("ko", "ka", "ta", "ra", "ri", "mi", "ki", "sa", "na", "shi", "chi", "tsu", "ru", "ro", "yu", "ha", "ma", "da", "ya", "an", "en", "er", "el", "ar", "on", "in", "ie", "ou", "uu"):
        cadd("csub", "suf", f"with “{sub}” in their name", {i for i in allc if sub in CL(i).replace(" ", "")}, 4)
    cadd("clength", "suf", "whose name has a J, Q, X or Z", {i for i in allc if re.search(r"[jqxz]", CL(i))}, 3)
    cadd("clength", "suf", "with a double letter in their name", {i for i in allc if re.search(r"(.)\1", CL(i))}, 3)
    # by series attributes (union of the series' characters)
    sc_map = collections.defaultdict(set)
    for sid, m in top.items():
        r = row_by_aid.get(int(sid))
        if not r: continue
        ids = {c["id"] for c in ch.get(sid, []) if c["name"]["full"]}
        for ph, tl in PRE.items():
            if any(t in r["tags"] for t in tl): sc_map["a:" + ph] |= ids
        for ph, tl in SUF.items():
            if any(t in r["tags"] for t in tl): sc_map["x:" + ph] |= ids
        if r["year"]: sc_map["d:" + str(r["year"] // 10 * 10)] |= ids; sc_map["y:" + str(r["year"])] |= ids
        for k, v in r["studios"].items(): sc_map["s:" + v] |= ids
        if r["fmt"]: sc_map["f:" + r["fmt"]] |= ids
    for k, ids in sc_map.items():
        if len(ids) < 30: continue
        kind_, v = k.split(":", 1)
        if kind_ == "a": cadd("cseries", "suf", f"from {art(v)} {v} anime", ids, 3)
        elif kind_ == "x": cadd("cseries", "suf", f"from an anime {v}", ids, 3)
        elif kind_ == "d": cadd("cseries", "suf", f"from an anime that first aired in the {v}s", ids, 1)
        elif kind_ == "y": cadd("cseries", "suf", f"from an anime that first aired in {v}", ids, 3)
        elif kind_ == "s": cadd("cseries", "suf", f"from an anime produced by {v}", ids, 3)
        elif kind_ == "f" and v in ("TV", "MOVIE", "OVA"): cadd("cseries", "suf", f"from {'a TV anime' if v == 'TV' else 'an anime movie' if v == 'MOVIE' else 'an OVA'}", ids, 3)
    def cfmt(pre, suf):
        if pre and suf: return f"Name a {pre} anime character {suf}"
        if pre: return f"Name a {pre} anime character"
        return f"Name an anime character {suf}"
    cfam = {"gender": "char gender", "cletters": "char name letters", "clength": "char name shape", "csub": "char name letters", "cseries": "char series"}
    n = emit(B, catoms, CE, "char", cfmt, {"cseries": "Characters from the 500 most popular series."}, cfam, room=300, seed=9, c=1)
    print("character prompts", n)
    for p in ("Name an anime food", "Name an anime trope", "Name a Japanese word anime fans know", "Name a superpower or special ability from an anime"):
        B.add_hand(p)
    return B
if __name__ == "__main__":
    B = run(); B.write(max_prompts=1500)
