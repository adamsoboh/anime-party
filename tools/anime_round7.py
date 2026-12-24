"""All Anime round 7 trial types (RULES.md). Franchise wiki categories + ACDB traits. New answers are ranked by how big
their wiki page is (famous techniques and characters have long pages), after answers the bank already ranks.
Writes /tmp/an7.json; changes nothing in the game."""
import json, re, os, sys, unicodedata
sys.path.insert(0, os.path.dirname(__file__))
import mw
from batch import Bank
W = {"dragonball": "https://dragonball.fandom.com/api.php", "kny": "https://kimetsu-no-yaiba.fandom.com/api.php", "bleach": "https://bleach.fandom.com/api.php",
     "fairytail": "https://fairytail.fandom.com/api.php", "blackclover": "https://blackclover.fandom.com/api.php", "digimon": "https://digimon.fandom.com/api.php",
     "gundam": "https://gundam.fandom.com/api.php", "fma": "https://fma.fandom.com/api.php"}
mw.WIKIS.update(W)
b = Bank("anime", "2026-12-26"); ASKED = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
def members(w, cat):
    out, cont = [], {}
    while True:
        d = mw.get(w, action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit="500", cmnamespace="0", **cont)
        out += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d: return out
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
def sizes(w, titles):
    s = {}
    for i in range(0, len(titles), 50):
        d = mw.get(w, action="query", prop="info", titles="|".join(titles[i:i + 50]))
        for p in d["query"]["pages"]: s[p["title"]] = p.get("length", 0)
    return s
def clean(t): return re.sub(r"\s*\((?:Dragon Ball|character|Digimon|Demon Slayer|Bleach|anime|manga|technique|Gundam|MS|mobile suit)[^)]*\)$", "", t, flags=re.I).strip()
OUT = []
from batch import unpack
FR = {}   # franchise -> the bank's own character ids for it (so a name is only reused when it's the same character)
for r in b.rows:
    m = re.match(r"Name a character from (.+)$", r["p"])
    if m and r.get("e") and not r.get("r"): FR[m.group(1)] = set(unpack(r["e"]))
def add(fam, p, note, names, src, ex=None, order=None, franchise=None, keep_rank=True):
    if p in ASKED: print("  asked:", p); return
    ns = list(dict.fromkeys(n for n in names if n))
    pos = {n: i for i, n in enumerate(order or ns)}
    own = FR.get(franchise, set())
    def k(n):
        j = b.by.get(n.lower())
        if keep_rank and j is not None and (franchise is None or j in own): return (0, j)
        if not keep_rank: return (0, pos.get(n, 10**6))
        return (1, pos.get(n, 10**6))
    ns.sort(key=k)
    if len(ns) <= 30: print(f"  too few ({len(ns)}):", p); return
    reuse = [n for n in ns if k(n)[0] == 0] if franchise or keep_rank else []
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex if ex in ns else ns[0], "aliases": {}, "owners": {}, "reuse": reuse, "force_new": not keep_rank or bool(franchise)})
def wiki_q(fam, w, cats, p, note, ex, franchise=None, drop=r"^(List of|Template:)"):
    ts = [t for c in cats for t in members(w, c) if not re.search(drop, t) and t not in cats]
    sz = sizes(w, ts); ts.sort(key=lambda t: -sz.get(t, 0))
    names = [clean(t) for t in ts if not re.search(r" (war|candidates|Commander)$", t)]
    # every answer gets its own entry in wiki page-size order (the bank's global order doesn't fit inside one franchise);
    # a character the bank already has for this franchise brings its other names along, so nicknames still count
    al = {}
    if franchise:   # characters: ranked by how many wiki pages link to them (fame), capped at 500
        bl = {}
        for t in ts:
            try:
                d = mw.get(w, action="query", list="backlinks", bltitle=t, bllimit="500", blnamespace="0", blfilterredir="nonredirects"); n = len(d["query"]["backlinks"])
                while "continue" in d and n < 5000:
                    d = mw.get(w, action="query", list="backlinks", bltitle=t, bllimit="500", blnamespace="0", blfilterredir="nonredirects", blcontinue=d["continue"]["blcontinue"]); n += len(d["query"]["backlinks"])
                bl[clean(t)] = n
            except RuntimeError: bl[clean(t)] = 0
        names = sorted(names, key=lambda n: -bl.get(n, 0))
        own = FR.get(franchise, set())
        for n in names:   # nicknames from the bank's own entry for this franchise's character, when it has one
            js = [j for j in b._multi().get(n.lower(), []) if j in own]
            if js: al[n] = [x for x in b.ENT[js[0]].split("/") if x.lower() != n.lower()]
    names = [n for n in names if n.lower() not in {c.lower().rstrip("s") for c in cats} | {"saiyan", "android", "demon", "state military", "aston martins", "spider family"}]
    add(fam, p, note, names, f"{w} wiki: " + ", ".join(cats), ex, order=names, keep_rank=False)
    if OUT and OUT[-1]["p"] == p: OUT[-1]["aliases"] = al

wiki_q("Dragon Ball", "dragonball", ["Techniques"], "Name a Dragon Ball technique or attack", "Kamehameha, Final Flash, Spirit Bomb, Special Beam Cannon and every other named move.", "Kamehameha")
wiki_q("Dragon Ball", "dragonball", ["Saiyans"], "Name a Saiyan from Dragon Ball", "Any Saiyan or half-Saiyan, from Goku and Vegeta to Broly, Caulifla and the game Saiyans.", "Vegeta", franchise="Dragon Ball")
wiki_q("Dragon Ball", "dragonball", ["Androids"], "Name a Dragon Ball android", "Androids 16, 17, 18, 19, Cell and every other artificial human or robot android.", "Android 18", franchise="Dragon Ball")
if False: wiki_q("Dragon Ball", "dragonball", ["Villains"], "Name a Dragon Ball villain", "Frieza, Cell, Majin Buu, Jiren and everyone else who fought the Z Fighters.", "Frieza", franchise="Dragon Ball")
wiki_q("Demon Slayer", "kny", ["Demon"], "Name a demon from Demon Slayer", "Muzan, the Twelve Kizuki and every other demon.", "Akaza", franchise="Demon Slayer")
wiki_q("Demon Slayer", "kny", ["Demon Slayers"], "Name a Demon Slayer Corps member", "Tanjiro, the Hashira and every other Demon Slayer.", "Tanjiro Kamado", franchise="Demon Slayer")
# Hollows: the wiki's category also holds Ichigo and other hollowified Soul Reapers, so membership isn't clear-cut
if False: wiki_q("Bleach", "bleach", ["Hollow"], "Name a Hollow from Bleach", "Any Hollow, Menos or Adjuchas: Grand Fisher, Metastacia, the Vasto Lorde and more.", "Grand Fisher", franchise="Bleach")
wiki_q("Bleach", "bleach", ["Zanpakutō techniques"], "Name a Zanpakutō technique from Bleach", "Getsuga Tenshō, Senbonzakura Kageyoshi, Hyōrinmaru's moves and the rest.", "Getsuga Tenshō")
wiki_q("Fairy Tail", "fairytail", ["Caster Magic", "Holder Magic", "Lost Magic"], "Name a type of magic from Fairy Tail", "Fire Dragon Slayer Magic, Celestial Spirit Magic, Ice-Make and every other kind.", "Dragon Slayer Magic")
wiki_q("Black Clover", "blackclover", ["Magic Attributes"], "Name a magic attribute from Black Clover", "Anti Magic, Wind, Fire, Spatial and every other attribute.", "Anti Magic")
wiki_q("Digimon", "digimon", ["Digimon species"], "Name a Digimon", "Any Digimon species: Agumon, Gabumon, Omnimon and the rest of the Digital World.", "Agumon")
wiki_q("Digimon", "digimon", ["Mega level"], "Name a Mega-level Digimon", "Digimon at the Mega (Ultimate in Japan) level: WarGreymon, MetalGarurumon, Omnimon…", "WarGreymon")
wiki_q("Digimon", "digimon", ["Champion level"], "Name a Champion-level Digimon", "Greymon, Garurumon, Angemon and every other Champion.", "Greymon")
wiki_q("Digimon", "digimon", ["Rookie level"], "Name a Rookie-level Digimon", "Agumon, Gabumon, Patamon and every other Rookie.", "Agumon")
wiki_q("Fullmetal Alchemist", "fma", ["Military"], "Name an Amestris military officer from Fullmetal Alchemist", "Roy Mustang, Riza Hawkeye, Armstrong, Bradley and the rest of the army.", "Roy Mustang", franchise="Fullmetal Alchemist")
wiki_q("Fullmetal Alchemist", "fma", ["Alchemist"], "Name an alchemist from Fullmetal Alchemist", "The Elric brothers, Roy Mustang, Izumi Curtis and every other alchemist.", "Edward Elric", franchise="Fullmetal Alchemist")

# ACDB trait types (bald, elderly, antagonist) dropped: an anime-wide list can't be complete (Saitama, Frieza missing)
json.dump(OUT, open("/tmp/an7.json", "w"), ensure_ascii=False)
print(len(OUT), "candidates")
for o in OUT: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:6]} … {o['all'][-3:]}")
