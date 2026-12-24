"""League round 7 trial types (follows tools/decisions/RULES.md). Sources: LoL wiki champion data module (titles, release
dates, resource, Riot's client ratings), the wiki skin list, and the game's own live prompts for two-part combos.
Writes /tmp/lol7.json; changes nothing in the game."""
import json, re, os, sys, itertools
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
b = Bank("lol", "2026-12-26")
ASKED = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
R = os.path.join(os.path.dirname(__file__), "..", "raw", "lol")
D = json.load(open(f"{R}/champ_basic.json")); SK = json.load(open(f"{R}/skins.json"))
from batch import unpack as _u
CHAMP_IDS = set(_u(b.rows[b.find("Name a League of Legends champion")]["e"]))
CH = [c for c in D if set(b._multi().get(c.lower(), [])) & CHAMP_IDS]   # drops forms like Mega Gnar
def rank(names):
    seen = list(dict.fromkeys(names))
    pos = lambda n: min([j for j in b._multi().get(n.lower(), []) if j in CHAMP_IDS] or [b.by.get(n.lower(), 10**6)])
    return sorted(seen, key=lambda n: (pos(n), seen.index(n)))
OUT = []
def add(fam, p, note, names, src, ex=None, aliases=None, owners=None, min_n=23):
    if p in ASKED: print("  already asked:", p); return
    ns = rank(names)
    if len(ns) < min_n: print(f"  too few ({len(ns)}):", p); return
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex if ex in ns else ns[0], "aliases": aliases or {}, "owners": owners or {}})

# champion titles ("the Nine-Tailed Fox"), each its own answer ranked with its champion
T, TAL, TOWN = [], {}, {}
for c, v in D.items():
    t = (v.get("title") or "").strip()
    if not t: continue
    t = t[0].upper() + t[1:]
    T.append(t); TOWN[t] = c
    TAL[t] = [t[4:]] if t.lower().startswith("the ") else []
add("Champion titles", "Name a champion's title (like “the Nine-Tailed Fox”)", "The title under each champion's name: the Darkin Blade, the Unforgiven, the Rascal and so on.", T, "LoL wiki champion data (official titles)", ex="The Nine-Tailed Fox", aliases=TAL, owners=TOWN)

# release era
yr = lambda c: int((D[c].get("date") or "0000")[:4] or 0)
for p, note, f, ex in [("Name one of the original 2009 champions", "Champions released in 2009, the game's first year.", lambda y: y == 2009, "Annie"),
                       ("Name a champion released in 2010 or 2011", "The second wave: Lee Sin, Ahri, Vayne and more.", lambda y: y in (2010, 2011), "Lee Sin"),
                       ("Name a champion released from 2012 to 2016", "Thresh, Jinx, Yasuo, Kindred and the rest of that era.", lambda y: 2012 <= y <= 2016, "Yasuo"),
                       ("Name a champion released in 2017 or later", "Xayah and Rakan onward: Yone, Viego, Smolder, Aurora…", lambda y: y >= 2017, "Yone")]:
    add("Release era", p, note, [c for c in CH if f(yr(c))], "LoL wiki champion data (release dates)", ex=ex)

# resource and Riot's ratings
add("Champion traits", "Name a manaless champion", "Champions that don't use mana: energy, fury, rage, heat, health or nothing at all.", [c for c in CH if D[c].get("resource") != "Mana"], "LoL wiki champion data (resource)", ex="Zed")
add("Champion traits", "Name a champion Riot rates high in mobility", "Three-bar mobility in the champion select ratings.", [c for c in CH if D[c].get("mobility") == "3"], "Riot's champion ratings (via LoL wiki)", ex="Yasuo")
add("Champion traits", "Name a champion Riot rates high in toughness", "Three-bar toughness in the champion select ratings.", [c for c in CH if D[c].get("toughness") == "3"], "Riot's champion ratings (via LoL wiki)", ex="Malphite")

# skins
skins_of = lambda rx: [s["champ"] for s in SK if re.search(rx, s["name"]) and s["champ"] in CH]
add("Skins", "Name a champion with a Prestige skin", "Any champion with a Prestige Edition skin.", skins_of(r"\bPrestige\b"), "LoL wiki skin list", ex="Ahri")
add("Skins", "Name a champion with a Halloween skin", "Bewitching, Fright Night, Zombie, Haunted, Death Sworn and other spooky lines.", skins_of(r"\b(Bewitching|Fright Night|Zombie|Haunted|Death Sworn|Headless|Underworld)\b"), "LoL wiki skin list", ex="Nunu & Willump")
add("Skins", "Name a champion with a space-themed skin", "Dark Star, Cosmic, Astronaut, Space Groove, Super Galaxy, Odyssey and the like.", skins_of(r"\b(Dark Star|Cosmic|Astronaut|Space Groove|Super Galaxy|Odyssey|Galaxy|Star Nemesis)\b"), "LoL wiki skin list", ex="Thresh")
add("Skins", "Name a Legendary skin", "Skins in the 1820 RP tier.", [f"{s['name']} {s['champ']}" if not s['name'].endswith(s['champ']) else s['name'] for s in SK if s["cost"] == "1820"], "LoL wiki skin list (price tier)")
add("Skins", "Name a Legacy skin", "Skins in the Legacy vault: off sale except for special events.", [f"{s['name']} {s['champ']}" if not s['name'].endswith(s['champ']) else s['name'] for s in SK if s["avail"] == "Legacy"], "LoL wiki skin list (availability)")

# two-part combos from the game's own live lists (class x role/mechanic), the kind already kept in League
live = {r["p"]: set(unpack(r["e"])) for _, r in b.live() if r.get("e")}
CLS = {k: live[f"Name a{'n' if k[0] in 'aeiou' else ''} {k} League of Legends champion"] for k in ["assassin", "fighter", "mage", "marksman", "support", "tank"] if f"Name a{'n' if k[0] in 'aeiou' else ''} {k} League of Legends champion" in live}
OTHER = {"played Top": "Name a League of Legends champion who is played Top", "played Mid": "Name a League of Legends champion who is played Mid", "played in the Jungle": "Name a League of Legends champion who is played in the Jungle",
         "played as a Support": "Name a League of Legends champion who is played as a Support", "with a dash": "Name a League of Legends champion with a dash", "with a stun": "Name a League of Legends champion with a stun",
         "with a shield": "Name a League of Legends champion with a shield", "with a self-heal": "Name a League of Legends champion with a self-heal", "with a knock up": "Name a League of Legends champion with a knock up"}
for (k, cs), (o, op) in itertools.product(CLS.items(), OTHER.items()):
    if op not in live: continue
    if (k, o) in {("support", "played as a Support")}: continue
    ids = cs & live[op]
    if len(ids) < 23: continue
    art = "an" if k[0] in "aeiou" else "a"
    add("Two-part champion questions", f"Name {art} {k} League of Legends champion {o}" if o.startswith(("with", "played")) else f"Name {art} {k} {o}",
        f"{k.title()} champions that are also {o.replace('with ', 'given ').replace('played ', 'played ')}.", [b.ENT[i].split("/")[0] for i in sorted(ids)], "Game's own class + role/mechanic lists")

json.dump(OUT, open("/tmp/lol7.json", "w"), ensure_ascii=False)
print(len(OUT), "candidates")
for o in OUT: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:4]} … {o['all'][-2:]}")
