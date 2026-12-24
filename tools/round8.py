"""Round 8 trial types for the three games furthest from 1,000 (RULES.md: clear-cut, complete, more than 30 answers).
Writes /tmp/r8_onepiece.json, /tmp/r8_lol.json, /tmp/r8_naruto.json."""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
import mw
from batch import Bank, unpack
RAW = os.path.join(os.path.dirname(__file__), "..", "raw")
def mk(game):
    b = Bank(game, "2026-12-26"); asked = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
    out = []
    def add(fam, p, note, names, src, ex=None, aliases=None, order_new=None):
        if p in asked: print("  asked:", p); return
        seen = list(dict.fromkeys(n for n in names if n))
        pos = {n: i for i, n in enumerate(seen)}
        seen.sort(key=lambda n: (b.by.get(n.lower(), 10**6), pos[n]))
        if len(seen) <= 30: print(f"  too few ({len(seen)}):", p); return
        out.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(seen), "all": seen, "ex": ex if ex in seen else seen[0], "aliases": aliases or {}, "owners": {}})
    return b, add, out

# ---------------- One Piece
b, add, OUT = mk("onepiece")
I = json.load(open(f"{RAW}/onepiece/infobox.json"))
def members(cat):
    o, cont = [], {}
    while True:
        d = mw.get("onepiece", action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit="500", cmnamespace="0", **cont)
        o += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d: return o
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
NC = set(members("Non-Canon Male Characters") + members("Non-Canon Female Characters"))
def debut(v):
    m = re.search(r"Chapter (\d+)", v.get("first") or ""); return int(m.group(1)) if m else None
SAGAS = [("East Blue Saga", 1, 100, "Luffy's first crewmates, Buggy, Kuro, Krieg, Arlong", "Nami"), ("Arabasta Saga", 101, 217, "Laboon to Arabasta: Vivi, Crocodile, Chopper, Baroque Works", "Nefertari Vivi"),
         ("Sky Island Saga", 218, 302, "Jaya and Skypiea: Enel, Bellamy, Wyper", "Enel"), ("Water 7 Saga", 303, 441, "Water 7 and Enies Lobby: Franky, CP9, Iceburg", "Franky"),
         ("Thriller Bark Saga", 442, 489, "Brook, Gecko Moria, Perona and the zombies", "Brook"), ("Summit War Saga", 490, 597, "Sabaody, Amazon Lily, Impel Down and Marineford", "Boa Hancock"),
         ("Fish-Man Island Saga", 598, 653, "Fish-Man Island: Shirahoshi, Hody Jones, Neptune", "Shirahoshi"), ("Dressrosa Saga", 654, 801, "Punk Hazard and Dressrosa: Doflamingo, Law's allies, the Colosseum", "Donquixote Doflamingo"),
         ("Whole Cake Island Saga", 802, 908, "Zou and Whole Cake Island: Big Mom's family, the Minks, the Vinsmokes", "Charlotte Katakuri"), ("Wano Country Saga", 909, 1057, "Wano: Kaidou, Orochi, the Scabbards", "Kozuki Oden"),
         ("Final Saga", 1058, 99999, "Egghead, Elbaph and beyond", "Vegapunk")]
for saga, a, z, what, ex in SAGAS:
    add("Debut by saga", f"Name a One Piece character who first appeared in the {saga}", f"Debuted in chapters {a}–{z if z < 99999 else 'now'}: {what}.", [t for t, v in I.items() if (debut(v) or 0) and a <= debut(v) <= z], "One Piece Wiki debut chapters", ex=ex)
for cat, p, ex in [("New World Residents", "Name a One Piece character who lives in the New World", "Kaidou"), ("Paradise Residents", "Name a One Piece character who lives in Paradise (the first half of the Grand Line)", "Iceburg")]:
    add("Lives there", p, "Residents the wiki lists for that half of the Grand Line.", [n for n in members(cat) if n not in NC], "One Piece Wiki residents category", ex=ex)
ZOAN = [t for t, v in I.items() if "Zoan" in (v.get("dftype") or "")]
add("Devil Fruits", "Name a Zoan Devil Fruit user", "Anyone who ate a Zoan fruit: Chopper, Lucci, Kaidou, Marco, Luffy and more.", ZOAN, "One Piece Wiki infobox Devil Fruit type", ex="Tony Tony Chopper")
def page(t):
    d = mw.get("onepiece", action="query", prop="revisions", rvprop="content", rvslots="main", titles=t, redirects="1")
    return d["query"]["pages"][0].get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("content", "")
jin = list(dict.fromkeys(re.findall(r"^\*+\s*\{\{Nihongo\|'''([^'|]+)'''", page("Fish-Man Karate"), re.M) + re.findall(r"^\*+\s*\{\{Nihongo\|'''([^'|]+)'''", page("Fish-Man Jujutsu"), re.M)))
add("Attacks by a Straw Hat", "Name an attack used by Jinbe", "Jinbe's Fish-Man Karate and Fish-Man Jujutsu techniques.", jin, "One Piece Wiki technique pages", ex="Five Thousand Brick Fist")
json.dump(OUT, open("/tmp/r8_onepiece.json", "w"), ensure_ascii=False)
print("onepiece", len(OUT)); [print(f"  {o['n']:4} {o['p']} | {o['all'][:4]}") for o in OUT]

# ---------------- League: items by component anywhere in the recipe, current and removed
b, add, OUT = mk("lol")
IT = json.load(open(f"{RAW}/lol/itemdata_wiki.json"))
REC = {}
for part in ("current", "removed"):
    for n, v in IT[part].items():
        if v.get("recipe") and "classic sr 5v5" in (v.get("modes") or {"classic sr 5v5": True}): REC.setdefault(n, set()).update(v["recipe"])
def tree(n, seen=None):
    seen = seen or set()
    for r in REC.get(n, ()):
        if r not in seen: seen.add(r); tree(r, seen)
    return seen
for comp, ex in [("Long Sword", "Infinity Edge"), ("Ruby Crystal", "Sunfire Aegis"), ("Amplifying Tome", "Rabadon's Deathcap"), ("Dagger", "Phantom Dancer"), ("Cloth Armor", "Thornmail"),
                 ("Null-Magic Mantle", "Maw of Malmortius"), ("Pickaxe", "Black Cleaver"), ("Kindlegem", "Sunfire Aegis"), ("B. F. Sword", "Infinity Edge"), ("Sapphire Crystal", "Manamune")]:
    add("Items by recipe", f"Name an item that uses a {comp} in its recipe (current or removed)", f"Any item with a {comp} anywhere in its build path, including items that have since been removed.",
        [n for n in REC if comp in tree(n) and not re.search(r"\((Ornn|Trinket|Turret)", n)], "LoL wiki item data (recipes, current and removed)", ex=ex)
json.dump(OUT, open("/tmp/r8_lol.json", "w"), ensure_ascii=False)
print("lol", len(OUT)); [print(f"  {o['n']:4} {o['p']} | {o['all'][:4]}") for o in OUT]

# ---------------- Naruto: users of a jutsu kind; Senju clan jutsu
b, add, OUT = mk("naruto")
NI = json.load(open(f"{RAW}/naruto/infobox.json")); S = json.load(open(f"{RAW}/naruto/smw_all.json")); JU = json.load(open(f"{RAW}/naruto/jutsu_users.json"))
TAG = re.compile(r"\s*\((?:game|anime|movie|jutsu|novel|manga|spectator|Genin|missing-nin|Watari)\)$", re.I)
canon = lambda n: n not in NI or ("Manga" in (NI[n].get("media") or "") or "Anime" in (NI[n].get("media") or ""))
def vals(x):
    o = []
    for it in x or []:
        if isinstance(it, str): o.append(it)
        elif isinstance(it, dict):
            for sub in it.values():
                if isinstance(sub, dict): o += [i["fulltext"] for i in sub.get("item", []) if isinstance(i, dict) and i.get("fulltext")]
    return o
J = {t: {k: vals(v) for k, v in e.items()} for t, e in S["jutsu"].items()}
C = {t: {k: vals(v) for k, v in e.items()} for t, e in S["chars"].items()}
USES = collections.defaultdict(set)
for j, us in JU.items():
    for u in us: USES[u].add(j)
kind = lambda k: {j for j, e in J.items() if k in e.get("Jutsu classification", [])}
for k, p, note, ex in [("Fūinjutsu", "Name a Naruto character who uses sealing jutsu", "Anyone shown using a sealing technique: Minato, Kushina, Jiraiya, the Uzumaki and more.", "Minato Namikaze"),
                       ("Space–Time Ninjutsu", "Name a Naruto character who uses space-time ninjutsu", "Teleporting, summoning and portal users: Minato, Obito, Tobirama, Kaguya and more.", "Minato Namikaze"),
                       ("Barrier Ninjutsu", "Name a Naruto character who uses barrier ninjutsu", "Anyone shown putting up a barrier: the Sound Four, the Konoha Barrier Team and more.", "Hiruzen Sarutobi"),
                       ("Senjutsu", "Name a Naruto character who uses Sage jutsu (senjutsu)", "Anyone shown using natural energy: Jiraiya, Naruto, Hashirama, Kabuto, the toads and more.", "Jiraiya"),
                       ("Medical Ninjutsu", "Name a Naruto character who uses medical ninjutsu", "Anyone shown healing with chakra: Tsunade, Sakura, Shizune, Kabuto and more.", "Tsunade")]:
    ks = kind(k)
    add("Characters by jutsu", p, note, [TAG.sub("", u) for u, js in USES.items() if canon(u) and js & ks], f"Narutopedia {k} users", ex=ex)
senju = [t for t, e in C.items() if "Senju Clan" in e.get("Clan", []) and canon(t)]
add("Jutsu used by a group", "Name a jutsu used by a member of the Senju clan", "Any jutsu the wiki lists for a Senju: Hashirama, Tobirama, Tsunade, Nawaki and the rest.", sorted({j for p in senju for j in USES.get(p, ())}), "Narutopedia jutsu users + clan", ex="Wood Release: Deep Forest Emergence")
json.dump(OUT, open("/tmp/r8_naruto.json", "w"), ensure_ascii=False)
print("naruto", len(OUT)); [print(f"  {o['n']:4} {o['p']} | {o['all'][:4]}") for o in OUT]

# ---------------- round 8b
# League: Q, W, E abilities (R and passive are already asked), from the champion data module
t = open(f"{RAW}/lol/champdata.lua").read()
blocks = re.split(r'\n  \["([^"]+)"\]\s*=\s*\{', t)
SK = {"q": [], "w": [], "e": []}
for i in range(1, len(blocks), 2):
    body = blocks[i + 1]
    for k in SK:
        m = re.search(r'\["skill_' + k + r'"\]\s*=\s*\{([^}]*)\}', body)
        if m:
            first = re.findall(r'"([^"]+)"', m.group(1))
            if first: SK[k].append(re.sub(r"\s+\d$", "", first[0]))
b, add, OUT = mk("lol")
for k, ex in [("q", "Orb of Deception"), ("w", "Fox-Fire"), ("e", "Charm")]:
    add("Champion abilities", f"Name a champion's {k.upper()} ability", f"The ability on each champion's {k.upper()} key.", SK[k], "LoL wiki champion data (skill slots)", ex=ex)
prev = json.load(open("/tmp/r8_lol.json")); json.dump(prev + OUT, open("/tmp/r8_lol.json", "w"), ensure_ascii=False)
print("lol 8b"); [print(f"  {o['n']:4} {o['p']} | {o['all'][:4]}") for o in OUT]
# Naruto: died in the Fourth Great Ninja War (both lists the game already has)
b, add, OUT = mk("naruto")
L = {r["p"]: set(unpack(r["e"])) for _, r in b.live() if r.get("e")}
ids = L["Name a Naruto character who died"] & L["Name a Naruto character who fought in the Fourth Great Ninja War"]
add("Characters", "Name a Naruto character who died in or before the Fourth Great Ninja War and fought in it", "x", [b.ENT[i].split("/")[0] for i in ids], "game lists", ex="Neji Hyūga")
print("naruto died+war", len(ids))
# One Piece: any Emperor's crew (Whitebeard, Big Mom, Beasts, Red Hair, Blackbeard, Cross Guild, Straw Hats excluded)
b, add, OUT = mk("onepiece")
L = {r["p"]: set(unpack(r["e"])) for _, r in b.live() if r.get("e")}
crew = set()
for p in ["Name a member of the Whitebeard Pirates", "Name a member of the Big Mom Pirates", "Name a member of the Beasts Pirates"]: crew |= L[p]
extra = [t for t, v in I.items() if re.search(r"\[\[(Red Hair Pirates|Blackbeard Pirates)", v.get("affiliation") or "")]
add("Crews", "Name a member of a Yonko (Emperor) crew", "Whitebeard, Big Mom, Kaidou's Beasts, Shanks' Red Hair Pirates or Blackbeard's crew, past or present.", [b.ENT[i].split("/")[0] for i in crew] + extra, "One Piece Wiki affiliations + the game's crew lists", ex="Marco")
json.dump(OUT, open("/tmp/r8b_onepiece.json", "w"), ensure_ascii=False)
[print(f"  {o['n']:4} {o['p']} | {o['all'][:4]}") for o in OUT]
