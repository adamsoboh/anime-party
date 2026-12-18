"""Round-three question families (owner ratings of Dec 18, 2026). Every list comes from raw/ files or cached wiki
API calls (Narutopedia SMW, One Piece Wiki infoboxes and categories, League wiki, PokeAPI, Pokémon Wiki, show fan wikis).
Owner rules: Naruto clans / OP jobs, crews, islands, races only with 30+ answers; League subclasses dropped; thin lists
allowed for yordles and items; Pokémon examples never past Gen 5."""
import os, re, csv, json, collections
from round2 import *
import mw

def ents(B, kind, names, new_kind=None, score_kinds=()):
    """Existing entities (keeps their popularity); unknown names become new low-popularity entities."""
    out = {}
    for n in names:
        nm = clean_title(n)
        if not nm or norm(nm) in out: continue
        e = find(B, (kind,) + tuple(score_kinds), nm) or B.entity(new_kind or kind, nm, score=0.001)
        if e: out[norm(nm)] = e
    return list(out.values())

def ranked(B, kind, names):
    """A new answer kind whose order is the list order (most common first). Items may be (name, aliases)."""
    n = len(names); out = {}
    for i, t in enumerate(names):
        t, al = t if isinstance(t, tuple) else (t, [])
        nm = clean_title(t)
        if nm and norm(nm) not in out: out[norm(nm)] = B.entity(kind, nm, [clean_title(a) for a in al], score=n - i)
    # a nickname shared by two answers (or equal to another answer's name) is dropped, so typing it is never ambiguous
    own = collections.Counter(norm(a) for e in out.values() for a in set(e["al"]))
    for e in out.values():
        e["al"] = [a for a in e["al"] if own[norm(a)] == 1 and norm(a) not in out]
    return list(out.values())

def P(B, q, n, es, kind, g, mn=10, thin_ok=True):
    B.cands = [c for c in B.cands if c["p"] != q]                # this round's version replaces an older one (and its family cap)
    B.seen_q.discard(norm(q))                                    # a name an older generator tried and later dropped
    ok = B.prompt(q, n, es, kind, g=g, prio=0, nodup=True, min_answers=mn, nogate=True)
    if not ok and os.environ.get("R3DEBUG"): print("  R3 refused:", q, len({id(e) for e in es if e}), B.dropped[-1] if B.dropped else "")
    return ok

def cm(wiki, cat, ns="0", typ=None):
    mem, cont = [], {}
    for _ in range(10):
        kw = dict(action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit="500", **cont)
        if typ: kw["cmtype"] = typ
        else: kw["cmnamespace"] = ns
        d = mw.get(wiki, **kw)
        mem += [x["title"] for x in d["query"]["categorymembers"]]
        if "continue" not in d: break
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
    return mem

# ---------------------------------------------------------------- Naruto
def naruto(B):
    d = load("naruto/smw_all.json"); C, J = d["chars"], d["jutsu"]
    def pages(v):
        out = []
        for x in v:
            if isinstance(x, str): out.append(x)
            elif isinstance(x, dict) and "fulltext" in x: out.append(x["fulltext"])
        return out
    def chars(p, val): return ents(B, "char", [n for n, o in C.items() if val in pages(o.get(p, []))])
    def jutsu(p, val): return ents(B, "jutsu", [n for n, o in J.items() if val in pages(o.get(p, []))])
    for rank, lab in [("Genin", "a genin"), ("Chūnin", "a chunin"), ("Anbu", "an ANBU member"), ("Kage", "a Kage"), ("Academy Student", "an Academy student")]:
        P(B, f"Name a Naruto character who has been {lab}", "Counts if they held the rank at any point.", chars("Ninja Rank", rank), "char", "naruto rank held", mn=20)
    P(B, "Name a member of the Uchiha clan", "Anyone born or married into the clan, like Itachi.", chars("Clan", "Uchiha Clan"), "char", "naruto clan", mn=30)
    for cls, lab, h in [("Taijutsu", "a taijutsu (hand-to-hand) technique", "Physical moves, no chakra shaping needed, like Leaf Hurricane."),
                        ("Genjutsu", "a genjutsu (illusion) technique", "Illusions that trap the mind, like Tsukuyomi."),
                        ("Fūinjutsu", "a sealing technique", "Seals, from paper tags to the Reaper Death Seal."),
                        ("Senjutsu", "a Sage technique", "Anything using natural energy, like Sage Mode."),
                        ("Kinjutsu", "a forbidden jutsu", "Techniques banned for their cost or danger, like Shadow Clones."),
                        ("Medical Ninjutsu", "a medical jutsu", "Healing and medical techniques, like Mystical Palm."),
                        ("Space–Time Ninjutsu", "a space-time jutsu", "Teleporting, summoning and other space-bending moves."),
                        ("Clone Techniques", "a clone jutsu", "Any technique that makes copies of the user."),
                        ("Kenjutsu", "a sword technique", "Kenjutsu: techniques fought with blades."),
                        ("Barrier Ninjutsu", "a barrier jutsu", "Barriers and protective walls, as the wiki files them."),
                        ("Dōjutsu", "an eye technique", "Powers of the Sharingan, Byakugan, Rinnegan and other eyes."),
                        ("Cooperation Ninjutsu", "a combination jutsu", "Techniques done by two or more users together.")]:
        P(B, f"Name {lab}", h, jutsu("Jutsu classification", cls), "jutsu", "naruto jutsu type", mn=30)
    ju = load("naruto/jutsu_users.json", {}); byu = collections.defaultdict(list)
    for j, us in ju.items():
        for u in us: byu[u].append(j)
    have = {c["p"] for c in B.cands}
    for u in ["Naruto Uzumaki", "Sasuke Uchiha", "Kakashi Hatake", "Sakura Haruno", "Madara Uchiha", "Orochimaru", "Jiraiya", "Gaara", "Obito Uchiha", "Tsunade", "Rock Lee", "Might Guy", "Itachi Uchiha", "Minato Namikaze"]:
        q = f"Name a jutsu used by {u}"
        if q in have: continue
        first = u if u in ("Might Guy", "Rock Lee") else u.split()[0]
        P(B, q, f"Techniques the wiki lists {first} as using, in the anime or manga.", ents(B, "jutsu", byu.get(u, [])), "jutsu", "jutsu by user", mn=30)

# ---------------------------------------------------------------- One Piece
def onepiece(B):
    op = load("onepiece/infobox.json")
    def parts(v):
        v = re.sub(r"<ref.*?(</ref>|/>)", "", v or ""); v = re.sub(r"\{\{[^}]*\}\}", "", v); v = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", v); v = re.sub(r"\([^)]*\)", "", v)
        return [x.strip(" ;'") for x in re.split(r"<br\s*/?>|;|,", v) if x.strip(" ;'")]
    def having(f, val): return ents(B, "char", [n for n, o in op.items() if isinstance(o, dict) and val in parts(o.get(f))])
    for sea, lab in [("East Blue", "East Blue"), ("North Blue", "North Blue"), ("West Blue", "West Blue"), ("South Blue", "South Blue"), ("Grand Line", "the Grand Line"), ("Sky Islands", "a Sky Island")]:
        P(B, f"Name a One Piece character from {lab}", "Where they were born.", having("origin", sea), "char", "op char sea")
    P(B, "Name a One Piece character who is a samurai", "Swordsmen of Wano and beyond, like Kin'emon.", having("occupation", "Samurai"), "char", "op char job", mn=30)
    P(B, "Name a Marine Vice Admiral", "Anyone who has held the rank just below Admiral, like Garp.", having("occupation", "Vice Admiral"), "char", "op char job", mn=30)
    P(B, "Name a member of the Charlotte family (Big Mom's family)", "Big Mom, her husbands and her children.", having("affiliation", "Charlotte Family"), "char", "op char crew", mn=30)
    P(B, "Name a member of the Kozuki family or one of its retainers", "Oden's family and the Nine Red Scabbards' side.", having("affiliation", "Kouzuki Family"), "char", "op char crew", mn=30)
    P(B, "Name a member of the Straw Hat Grand Fleet", "The seven crews that swore loyalty to Luffy after Dressrosa, plus the Straw Hats.", having("affiliation", "Straw Hat Grand Fleet"), "char", "op char crew", mn=30)
    P(B, "Name a One Piece character who lives in Wano", "Where the wiki lists them living.", having("residence", "Wano Country"), "char", "op char island", mn=30)
    P(B, "Name a One Piece character who lives in Elbaph", "Where the wiki lists them living.", having("residence", "Elbaph"), "char", "op char island", mn=30)
    P(B, "Name a merfolk (mermaid or merman) in One Piece", "Fish-tailed people, like Shirahoshi or Camie.", ents(B, "char", cm("onepiece", "Merfolk")), "char", "op char race", mn=30)
    swords = [t for t in cm("onepiece", "Swords") if t != "Swords"]
    P(B, "Name a named sword in One Piece", "Swords with their own names, like Wado Ichimonji or Enma.", ents(B, "wk:weapon", swords, new_kind="wk:weapon"), "wk:weapon", "op sword", mn=20)
    for c, lab in [("Armament Haki Users", "Armament Haki"), ("Observation Haki Users", "Observation Haki")]:
        P(B, f"Name a One Piece character who can use {lab}", "Shown using it in the story.", ents(B, "char", load(f"cat-onepiece-{c}.json", [])), "char", "op haki", mn=30)
    zo = cm("onepiece", "Zoan") + cm("onepiece", "Mythical Zoan") + cm("onepiece", "Ancient Zoan") + cm("onepiece", "Artificial Zoan")
    P(B, "Name a Zoan-type Devil Fruit", "Animal fruits, Mythical and Ancient ones included. Japanese or English names.", ents(B, "fruit", [t for t in zo if "Zoan" not in t]), "fruit", "op fruit type", mn=20)

# ---------------------------------------------------------------- League of Legends
def lol(B):
    reg = load("lol/regions2.json", {})
    for r, lab in [("Ionia", "Ionia"), ("Noxus", "Noxus"), ("Freljord", "the Freljord"), ("Demacia", "Demacia"), ("Shurima", "Shurima"), ("Zaun", "Zaun"), ("Shadow Isles", "the Shadow Isles"), ("Bilgewater", "Bilgewater"), ("The Void", "the Void")]:
        o = reg.get(r, {})
        if len(o.get("home", [])) < 8: continue   # pages without a clear home list are skipped
        P(B, f"Name a champion who is from or has been to {lab}", "Their home region, or a place in their lore (the wiki's related champions).", ents(B, "champ", o["home"] + o["related"]), "champ", "lol champ region", mn=15)
    sp = load("lol/universe.json", {})
    P(B, "Name a yordle champion", "The small, furry folk of Bandle City, like Teemo.", ents(B, "champ", [c for c, o in sp.items() if "Yordle" in o["species"]]), "champ", "lol champ species")
    it = json.load(open(os.path.join(RAW, "ddragon/item.json")))["data"]
    def items(tag): return ents(B, "item", list(dict.fromkeys(v["name"] for v in it.values() if v.get("maps", {}).get("11") and v.get("gold", {}).get("purchasable") and tag in v.get("tags", []) and v.get("gold", {}).get("total", 0) >= 300)))
    for tag, lab in [("Armor", "armor"), ("SpellBlock", "magic resist"), ("CriticalStrike", "critical strike chance"), ("LifeSteal", "life steal"), ("Mana", "mana"), ("ArmorPenetration", "lethality or armor penetration"), ("OnHit", "an on-hit effect")]:
        P(B, f"Name a League of Legends item that gives {lab}", "Items you can buy on Summoner's Rift right now.", items(tag), "item", "lol item stat")
    P(B, "Name a pair of League of Legends boots", "Boots you can buy on Summoner's Rift right now.", items("Boots"), "item", "lol item stat")

# ---------------------------------------------------------------- Pokémon
def pokemon(B):
    PA = os.path.join(RAW, "pokeapi") + "/"
    Pk = {r["id"]: r for r in csv.DictReader(open(PA + "pokemon.csv"))}
    S = {r["id"]: r for r in csv.DictReader(open(PA + "pokemon_species.csv"))}
    EN = {r["pokemon_species_id"]: r["name"] for r in csv.DictReader(open(PA + "pokemon_species_names.csv")) if r["local_language_id"] == "9"}
    TN = {r["id"]: r["identifier"].title() for r in csv.DictReader(open(PA + "types.csv"))}
    types = collections.defaultdict(list)
    for r in csv.DictReader(open(PA + "pokemon_types.csv")): types[r["pokemon_id"]].append(TN[r["type_id"]])
    dflt = {pid: r for pid, r in Pk.items() if r["is_default"] == "1"}
    name = lambda pid: EN[dflt[pid]["species_id"]]
    # examples on screen never show anything past Gen 5
    old = {norm(EN[s]) for s, r in S.items() if int(r["generation_id"]) <= 5 and s in EN}
    mvn = {r["move_id"]: r["name"] for r in csv.DictReader(open(PA + "move_names.csv")) if r["local_language_id"] == "9"}
    mv = list(csv.DictReader(open(PA + "moves.csv")))
    old |= {norm(mvn[m["id"]]) for m in mv if m["id"] in mvn and int(m["generation_id"]) <= 5}
    abn = {r["ability_id"]: r["name"] for r in csv.DictReader(open(PA + "ability_names.csv")) if r["local_language_id"] == "9"}
    old |= {norm(abn[a["id"]]) for a in csv.DictReader(open(PA + "abilities.csv")) if a["id"] in abn and a["generation_id"] and int(a["generation_id"]) <= 5}
    B.ex_ok = lambda e: e["kind"] not in ("pokemon", "move", "ability") or norm(e["name"]) in old
    # type from a region replaces the "introduced in Generations ..." prompts
    drop(B, r"-type Pokémon introduced in Generations?", "replaced by type-from-a-region prompts")
    REG = {1: "Kanto", 2: "Johto", 3: "Hoenn", 4: "Sinnoh", 5: "Unova"}
    for t in sorted(set(TN.values()) - {"Unknown", "Shadow", "Stellar"}):
        for g, rg in REG.items():
            a = [name(pid) for pid, r in dflt.items() if t in types[pid] and int(S[r["species_id"]]["generation_id"]) == g]
            if len(a) >= 12:
                P(B, f"Name {'an' if t[0] in 'AEIOU' else 'a'} {t}-type Pokémon from {rg}", f"Pokémon first found in {rg}, including part-{t} ones.", ents(B, "pokemon", a), "pokemon", "pk:type region")
    byab = collections.defaultdict(list)
    for r in csv.DictReader(open(PA + "pokemon_abilities.csv")):
        if r["pokemon_id"] in dflt: byab[abn.get(r["ability_id"], "")].append(name(r["pokemon_id"]))
    have = {c["p"] for c in B.cands}
    for ab in ["Keen Eye", "Inner Focus", "Thick Fat", "Flash Fire", "Water Absorb", "Volt Absorb", "Pressure", "Guts", "Rock Head", "Run Away", "Shed Skin", "Technician", "Poison Point", "Cute Charm", "Pickup", "Hustle", "Sand Veil", "Flame Body", "Rain Dish"]:
        q = f"Name a Pokémon with the ability {ab}"
        if any(ab in h for h in have): continue
        P(B, q, "Normal or hidden ability, any generation.", ents(B, "pokemon", byab[ab]), "pokemon", "pk:ability well known", mn=15)
    P(B, "Name a move that always goes first (a priority move)", "Moves with raised priority, like Quick Attack or Protect.", ents(B, "move", [mvn[m["id"]] for m in mv if m["priority"] and int(m["priority"]) > 0 and int(m["id"]) < 10000 and m["id"] in mvn]), "move", "pk:move priority", mn=20)
    P(B, "Name a move with 120 or more power", "Big hitters, like Hyper Beam or Blast Burn.", ents(B, "move", [mvn[m["id"]] for m in mv if m["power"] and int(m["power"]) >= 120 and int(m["id"]) < 10000 and m["id"] in mvn]), "move", "pk:move power", mn=20)
    ash = [re.sub(r"\s*\(.*\)", "", t.split("'s ", 1)[1]) for t in cm("pokemon", "Ash's Pokémon") if t.startswith("Ash's ")]
    P(B, "Name a Pokémon that Ash caught or owned in the anime", "Any of Ash's Pokémon, from Pikachu onward.", ents(B, "pokemon", ash), "pokemon", "pk:anime ash", mn=20)
    balls = [t for t in cm("pokemon", "Poké Balls") if t not in ("Poké Balls",)]
    P(B, "Name a type of Poké Ball", "Every kind counts, from Great Ball to the rare ones.", ents(B, "wk:item", balls), "wk:item", "pk:item ball", mn=20)
    P(B, "Name a fossil Pokémon", "Revived from a fossil, and their evolutions.", ents(B, "pokemon", [t for t in cm("pokemon", "Fossil Pokémon")]), "pokemon", "pk:fossil", mn=15)
    prof = list(dict.fromkeys(re.sub(r"\s*\(.*\)", "", t) for t in cm("pokemon", "Pokémon Professors") if t != "Pokémon Professor"))
    P(B, "Name a Pokémon professor", "Oak, Elm, Birch and the rest, from the games and anime.", ents(B, "wk:char", prof), "wk:char", "pk:professor", mn=15)
    P(B, "Name a baby Pokémon", "Babies that hatch from eggs, like Pichu or Togepi.", ents(B, "pokemon", [t for t in cm("pokemon", "Baby Pokémon") if t != "Baby Pokémon"]), "pokemon", "pk:baby", mn=15)

# ---------------------------------------------------------------- All Anime: show-specific lists from each show's fan wiki
SHOW_WIKIS = {"fma": "fma", "sao": "swordartonline", "rezero": "rezero", "yyh": "yuyuhakusho", "frieren": "frieren", "tensura": "tensura", "dn": "deathnote", "avatar": "avatar", "jjk": "jujutsu-kaisen", "ds": "kimetsu-no-yaiba", "bleach": "bleach", "jojo": "jojo", "mha": "myheroacademia", "db": "dragonball",
              "aot": "attackontitan", "csm": "chainsaw-man", "opm": "onepunchman", "hxh": "hunterxhunter"}
NOT_ONE = re.compile(r"^Category:(Terminology|Concepts?|Groups|Organi[sz]ations|Teams|Squads|Lists|Disambiguation|Real[- ]world.*|Races|Species|Abilities|Factions|Locations|Items|Objects|Weapons|Stand Types|Transformations by type)$", re.I)
def show_list(wiki, cat):
    """Members of a wiki category, minus sub-pages, list pages, subcategory names and pages filed as groups or concepts; most linked first."""
    subs = {t.split(":", 1)[1].lower() for t in cm(wiki, cat, typ="subcat")}
    ts = [t for t in cm(wiki, cat) if "/" not in t and not t.startswith("List of") and t.lower() not in subs and t.lower() != cat.lower() and t.lower().rstrip("s") != cat.lower().rstrip("s")]
    links, cats = {t: 0 for t in ts}, {}
    for i in range(0, len(ts), 50):
        cont = {}
        for _ in range(40):
            d = mw.get(wiki, action="query", prop="linkshere|categories", titles="|".join(ts[i:i + 50]), lhnamespace="0", lhlimit="500", lhshow="!redirect", cllimit="500", **cont)
            for p in d["query"]["pages"]:
                links[p["title"]] = links.get(p["title"], 0) + len(p.get("linkshere", []))
                cats.setdefault(p["title"], []).extend(c["title"] for c in p.get("categories", []))
            if "continue" not in d: break
            cont = dict(d["continue"])
    ts = [t for t in ts if not any(NOT_ONE.search(c) for c in cats.get(t, [])) and t not in SKIP]
    al = collections.defaultdict(list)    # other names players use (wiki redirects), e.g. All Might -> Toshinori Yagi
    for i in range(0, len(ts), 50):
        cont = {}
        for _ in range(20):
            d = mw.get(wiki, action="query", prop="redirects", titles="|".join(ts[i:i + 50]), rdnamespace="0", rdlimit="500", **cont)
            for p in d["query"]["pages"]:
                al[p["title"]] += [r["title"] for r in p.get("redirects", []) if "/" not in r["title"] and "(" not in r["title"] and len(r["title"]) <= 40]
            if "continue" not in d: break
            cont = dict(d["continue"])
    return [(t, al[t]) for t in sorted(ts, key=lambda t: -links.get(t, 0))]
SKIP = {"Air Nomads", "Squad Mike", "Squad Levi", "Miscellaneous Quincy", "Power of the Titans"}
SHOWS = [("jojo", "Stands", "Name a JoJo's Bizarre Adventure Stand", "Any Stand from any part, like Star Platinum.", "an:jojo stand"),
         ("mha", "Quirks", "Name a My Hero Academia Quirk", "Any Quirk, like One For All or Explosion.", "an:mha quirk"),
         ("mha", "Pro Heroes", "Name a pro hero from My Hero Academia", "Licensed heroes, like All Might or Endeavor. Hero or real names.", "an:mha hero"),
         ("mha", "Villains", "Name a villain from My Hero Academia", "Members of the League of Villains and others, like Shigaraki.", "an:mha villain"),
         ("bleach", "Zanpakutō", "Name a Bleach Zanpakutō", "Soul Reaper swords, like Zangetsu or Senbonzakura.", "an:bleach zanpakuto"),
         ("bleach", "Shinigami", "Name a Soul Reaper (Shinigami) from Bleach", "Any Soul Reaper, like Ichigo or Rukia.", "an:bleach shinigami"),
         ("bleach", "Arrancar", "Name an Arrancar from Bleach", "Hollows who removed their masks, like Grimmjow.", "an:bleach arrancar"),
         ("aot", "Survey Corps", "Name a member of the Survey Corps (Attack on Titan)", "Scouts, past or present, like Levi or Hange.", "an:aot scout"),
         ("csm", "Devils", "Name a devil from Chainsaw Man", "Any devil or fiend's devil, like Pochita or the Gun Devil.", "an:csm devil"),
         ("csm", "Devil Hunters", "Name a devil hunter from Chainsaw Man", "Public or private devil hunters, like Aki.", "an:csm hunter"),
         ("opm", "Heroes", "Name a hero from One-Punch Man", "Hero Association members, like Genos or Tatsumaki.", "an:opm hero"),
         ("jjk", "Jujutsu Sorcerers", "Name a jujutsu sorcerer from Jujutsu Kaisen", "Sorcerers, like Gojo or Yuji.", "an:jjk sorcerer"),
         ("ds", "Breathing Styles", "Name a Breathing Style from Demon Slayer", "Like Water Breathing or Flame Breathing.", "an:ds breathing"),
         ("db", "Transformations", "Name a Dragon Ball transformation", "Power-up forms, like Super Saiyan or Ultra Instinct.", "an:db form")]
def anime(B):
    for k, v in SHOW_WIKIS.items(): mw.WIKIS.setdefault(k, f"https://{v}.fandom.com/api.php")
    for wiki, cat, q, h, kind in SHOWS + load("anime/more_shows.json", []):
        names = show_list(wiki, cat)
        P(B, q, h, ranked(B, kind, names), kind, kind, mn=10)

def extend3(B):
    if os.environ.get("KINDS"): print("KINDS", B.topic, collections.Counter(e["kind"] for e in B.ents.values()).most_common(30))
    fn = {"naruto": naruto, "onepiece": onepiece, "lol": lol, "pokemon": pokemon, "anime": anime}.get(B.topic)
    if fn: fn(B)
