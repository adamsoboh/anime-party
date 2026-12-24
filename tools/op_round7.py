"""One Piece round 7: trial question types for review (follows tools/decisions/RULES.md). Lists come from One Piece Wiki
categories and the Epithet / technique pages. Writes /tmp/op7.json; changes nothing in the game."""
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
import mw
from batch import Bank
b = Bank("onepiece", "2026-12-26")
ASKED = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}

def members(cat):
    out, cont = [], {}
    while True:
        d = mw.get("onepiece", action="query", list="categorymembers", cmtitle="Category:" + cat, cmlimit="500", cmnamespace="0", **cont)
        out += [m["title"] for m in d["query"]["categorymembers"]]
        if "continue" not in d: return out
        cont = {"cmcontinue": d["continue"]["cmcontinue"]}
def page(t):
    d = mw.get("onepiece", action="query", prop="revisions", rvprop="content", rvslots="main", titles=t, redirects="1")
    return d["query"]["pages"][0].get("revisions", [{}])[0].get("slots", {}).get("main", {}).get("content", "")
from batch import unpack
CANON_IDS = set(unpack(b.rows[b.find("Name a One Piece character")]["e"]))
NONCANON = set(members("Non-Canon Male Characters") + members("Non-Canon Female Characters") + members("Non-Canon Humans") + members("Non-Canon Animals"))
canon = lambda n: n not in NONCANON
NC_PEOPLE = set(members("Non-Canon Male Characters") + members("Non-Canon Female Characters"))
def rank(names):   # best-known first: the bank's popularity order, then the source's own order for new names
    seen = list(dict.fromkeys(re.sub(r"\s*\((?:Non-Canon|Character|Location|Animal)\)$", "", n).strip() for n in names if n))
    return sorted(seen, key=lambda n: (b.by.get(n.lower(), 10**6), seen.index(n)))
OUT = []
def add(fam, p, note, names, src, ex=None, aliases=None, min_n=23, owners=None):
    if p in ASKED: print("  already asked:", p); return
    ns = rank(names)
    if len(ns) < min_n: print(f"  too few ({len(ns)}):", p); return
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex if ex in ns else ns[0], "aliases": aliases or {}, "owners": owners or {}})

# 1. epithets (each its own answer, like the Naruto titles)
ep, EAL, EOWN = [], {}, {}
txt = page("Epithet"); txt = txt[txt.index("==People=="):txt.index("===Non-Canon===")]   # canon epithets; aliases and code names come later on the page
owner_line = None
for line in txt.split("\n")[1:]:
    if re.match(r"==[^=]", line): break   # stop at the next top-level section (places, ships...)
    m = re.match(r"\*\s*\[\[([^\]|]+)", line)
    if m: owner_line = m.group(1)
    for x in re.findall(r"\{\{Nihongo\|\"([^\"|]+)\"", line):
        x = x.strip(); x = x[0].upper() + x[1:]
        if len(x) > 2 and not re.match(r"(Of|The) (the )?\w+$", x) and x not in ep: ep.append(x); EOWN[x] = owner_line or ""
for x in ep:
    al = [x[4:]] if x.startswith("The ") else []
    EAL[x] = al
add("Epithets", "Name a One Piece epithet", "Reputational titles like Straw Hat, Pirate Hunter, Fire Fist or Red-Haired.", ep, "One Piece Wiki “Epithet” page", ex="Pirate Hunter", aliases=EAL, owners=EOWN)

# 2. anime-only characters
add("Characters", "Name an anime-only (filler) One Piece character", "Characters who only appear in the anime: filler arcs, specials and movies.",
    [n for n in NC_PEOPLE if not re.search(r"\(.*\)$", n) and b.by.get(n.lower()) not in CANON_IDS], "One Piece Wiki non-canon character categories", ex="Apis")

# 3. attacks by Straw Hat (technique pages)
def techs(*pages):
    names, al = [], {}
    for pg in pages:
        for m in re.finditer(r"^\*+\s*\{\{Nihongo\|'''([^'|]+)'''\|[^\n]*", page(pg), re.M):
            x = m.group(1).strip(); line = m.group(0)
            if x in names: continue
            names.append(x)
            alts = [a for a in re.findall(r"'''([^']{3,60})'''", line) if a != x]
            for pre in ("Gomu Gomu no ", "Gum-Gum "):
                if x.startswith(pre) and len(x) > len(pre) + 3: alts.append(x[len(pre):])
            al[x] = list(dict.fromkeys(alts))
    return names, al
LUFFY = ["Gomu Gomu no Mi/Techniques", "Gomu Gomu no Mi/Gear 2 Techniques", "Gomu Gomu no Mi/Gear 3 Techniques", "Gomu Gomu no Mi/Gear 4 Techniques", "Gomu Gomu no Mi/Gear 5 Techniques"]
for who, pages, ex in [("Luffy", LUFFY, "Gomu Gomu no Pistol"), ("Zoro", ["Santoryu", "Ittoryu", "Nitoryu", "Kyutoryu"], "Oni Giri"), ("Sanji", ["Black Leg Style"], "Diable Jambe: Collier Shoot")]:
    ns, al = techs(*pages)
    add("Attacks by a Straw Hat", f"Name an attack used by {who}", f"Any named attack {who} has used, from the wiki's technique pages.", ns, "One Piece Wiki technique pages", ex=ex, aliases=al)

# 4-9. categories
CATS = [
 ("Jobs", "Name a cook or chef in One Piece", "Sanji, Zeff, Streusen and every other cook.", "Cooks", "Sanji"),
 ("Jobs", "Name a sniper or marksman in One Piece", "Usopp, Yasopp, Van Augur and the rest.", "Snipers", "Usopp"),
 ("Races and groups", "Name a member of the Mink Tribe", "Carrot, Pedro, Inuarashi, Nekomamushi and every other Mink.", "Mink Tribe", "Carrot"),
 ("Races and groups", "Name a dwarf in One Piece", "The Tontatta dwarves of Green Bit and beyond.", "Dwarves", "Leo"),
 ("Races and groups", "Name a race or tribe in One Piece", "Fish-Men, Minks, Giants, Lunarians, the Long-Arm Tribe and more.", "Races and Tribes", "Fish-Men"),
 ("Races and groups", "Name a Gifter (SMILE user) in the Beasts Pirates", "Beasts Pirates who ate an artificial SMILE fruit.", "Gifters", "Holdem"),
 ("Races and groups", "Name a spy or undercover agent in One Piece", "Anyone who worked undercover: Robin, Lucci, Drake, Kaku, Kanjuro and more.", "Undercover Operators", "Rob Lucci"),
 ("Lives there", "Name a One Piece character who lives in Dressrosa", "Residents of Dressrosa (not just people who fought there).", "Dressrosa Residents", "Rebecca"),
 ("Lives there", "Name a One Piece character who lives on the Sabaody Archipelago", "Residents of Sabaody.", "Sabaody Archipelago Residents", "Shakky"),
 ("Lives there", "Name a One Piece character who lives on Whole Cake Island", "Residents of Big Mom's home island.", "Whole Cake Island Residents", "Charlotte Linlin"),
 ("Places", "Name an island in the New World", "Islands in the second half of the Grand Line: Wano, Dressrosa, Egghead and more.", "New World Islands", "Wano Country"),
 ("Places", "Name an island in Paradise (the first half of the Grand Line)", "Whisky Peak, Little Garden, Drum, Water 7 and the rest.", "Paradise Islands", "Water 7"),
 ("Places", "Name a town or city in One Piece", "Loguetown, Alubarna, Mock Town and every other named town.", "Towns and Cities", "Loguetown"),
 ("Places", "Name a landmark in One Piece", "Reverse Mountain, the Red Line, Laboon's cape and other famous sights.", "Landmarks", "Red Line"),
 ("Things", "Name one of Vegapunk's creations", "Pacifista, Seraphim, Den Den Mushi upgrades and his other inventions.", "Vegapunk's Creations", "Pacifista"),
 ("Things", "Name a piece of technology in One Piece", "Den Den Mushi, Eternal Pose, Sea-Prism Stone tools and more.", "Technology", "Den Den Mushi"),
 ("Saga villains", "Name a villain from the East Blue Saga", "Buggy, Kuro, Don Krieg, Arlong and everyone they brought.", "East Blue Saga Antagonists", "Arlong"),
]
for fam, p, note, cat, ex in CATS:
    cats = cat if isinstance(cat, list) else [cat]
    names = [n for c in cats for n in members(c)]
    people = fam not in ("Places", "Things") and cat != "Races and Tribes"
    add(fam, p, note, [n for n in names if canon(n)] if people else names, "One Piece Wiki category: " + ", ".join(cats), ex=ex)

json.dump(OUT, open("/tmp/op7.json", "w"), ensure_ascii=False)
print(len(OUT), "candidates")
for o in OUT: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:5]} … {o['all'][-3:]}")

# ---- round 7b: bigger lists (more than 30 answers)
I = json.load(open(os.path.join(os.path.dirname(__file__), "..", "raw", "onepiece", "infobox.json")))
CANON_NAMES = {b.ENT[j].split("/")[0] for j in CANON_IDS}
def top_bounty(v):
    m = re.search(r"\{\{B\}\}\s*([\d,]{5,})", v.get("bounty") or "")   # the first, current bounty (old ones are struck out)
    return int(m.group(1).replace(",", "")) if m else 0
add("Bounties", "Name a One Piece character with a bounty of 100 million or more", "Current bounty of at least 100,000,000 berries.",
    [t for t, v in I.items() if top_bounty(v) >= 100_000_000], "One Piece Wiki infobox bounties", ex="Roronoa Zoro")
def debut(v):
    m = re.search(r"Chapter (\d+)", v.get("first") or ""); return int(m.group(1)) if m else None
add("Debut era", "Name a One Piece character who first appeared after the timeskip", "Debuted in chapter 598 or later: Fish-Man Island onward.", [t for t, v in I.items() if (debut(v) or 0) >= 598], "One Piece Wiki debut chapters", ex="Kaidou")
add("Debut era", "Name a One Piece character who first appeared before the timeskip", "Debuted before chapter 598: Romance Dawn through Marineford.", [t for t, v in I.items() if debut(v) and debut(v) < 598], "One Piece Wiki debut chapters", ex="Nami")
def lives(*places):
    out = []
    for t, v in I.items():
        r = v.get("residence") or ""
        if any(re.search(r"\[\[" + re.escape(p) + r"(?:[#|\]])", r) for p in places): out.append(t)
    return out
add("Lives there", "Name a One Piece character who lives on Fish-Man Island", "The Ryugu Kingdom: Fish-Man District, Coral Hill, Mermaid Cove, Ryugu Palace and the rest.",
    lives("Fish-Man Island", "Fish-Man District", "Ryugu Kingdom", "Ryugu Palace", "Coral Hill", "Mermaid Cove", "Gyoverly Hills", "Fishman Island") + [n for n in members("Fish-Man Island Residents") if canon(n)], "One Piece Wiki residence fields + residents category", ex="Shirahoshi")
add("Lives there", "Name a One Piece character who lives in Dressrosa or Green Bit", "Dressrosa's people, its toys and gladiators, and the Tontatta dwarves of Green Bit.",
    lives("Dressrosa", "Green Bit", "Tontatta Kingdom", "Acacia", "Corrida Colosseum", "Toy House", "Primula", "Sebio") + [n for n in members("Dressrosa Residents") if canon(n)], "One Piece Wiki residence fields + residents category", ex="Rebecca")
add("Lives there", "Name a One Piece character who lives in Totto Land", "Big Mom's territory: Whole Cake Island and all the islands around it.",
    lives("Totto Land", "Whole Cake Island", "Cacao Island", "Nuts Island", "Komugi Island", "Biscuits Island", "Jam Island", "Sweet City", "Whole Cake Chateau", "Cheese Island", "Chocolat Town", "Cake Island") + [n for n in members("Whole Cake Island Residents") if canon(n)], "One Piece Wiki residence fields + residents category", ex="Charlotte Linlin")
for who, pg, ex in [("Nico Robin", "Hana Hana no Mi", "Cien Fleur"), ("Portgas D. Ace", "Mera Mera no Mi", "Hiken")]:
    ns, al = techs(pg)
    add("Attacks by a Straw Hat" if who == "Nico Robin" else "Attacks by a famous pirate", f"Name an attack used by {who}", f"Any named attack {who} has used, from the wiki's technique pages.", ns, "One Piece Wiki technique pages", ex=ex, aliases=al)
json.dump(OUT, open("/tmp/op7.json", "w"), ensure_ascii=False)
print("7b:", len(OUT))
for o in OUT[-8:]: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:4]}")
