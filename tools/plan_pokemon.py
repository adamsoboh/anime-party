"""Pokémon batch: Fairy-type fix for matchups and one/two-type prompts, audit fixes, approved new prompts. Usage: plan_pokemon.py START_DATE"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
import gen_pokemon as G
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-23"
db = G.load()                       # species with modern types (Fairy now included)
TN = G.TYPE_NAMES
types = {s["name"]: [TN[t] for t in s["types"]] for s in db.values()}
colors = {r["id"]: r["identifier"] for r in G.rows("pokemon_colors")}
color = {s["name"]: colors.get(s["color"], "") for s in db.values()}
b = Bank("pokemon", START)
SE = {"Fire": "Grass Ice Bug Steel", "Water": "Fire Ground Rock", "Electric": "Water Flying", "Grass": "Water Ground Rock", "Ice": "Grass Ground Flying Dragon",
      "Fighting": "Normal Ice Rock Dark Steel", "Poison": "Grass Fairy", "Ground": "Fire Electric Poison Rock Steel", "Flying": "Grass Fighting Bug", "Psychic": "Fighting Poison",
      "Bug": "Grass Psychic Dark", "Rock": "Fire Ice Flying Bug", "Ghost": "Psychic Ghost", "Dragon": "Dragon", "Dark": "Psychic Ghost", "Steel": "Ice Rock Fairy", "Fairy": "Fighting Dragon Dark"}
NV = {"Normal": "Rock Steel", "Fire": "Fire Water Rock Dragon", "Water": "Water Grass Dragon", "Electric": "Electric Grass Dragon", "Grass": "Fire Grass Poison Flying Bug Dragon Steel",
      "Ice": "Fire Water Ice Steel", "Fighting": "Poison Flying Psychic Bug Fairy", "Poison": "Poison Ground Rock Ghost", "Ground": "Grass Bug", "Flying": "Electric Rock Steel",
      "Psychic": "Psychic Steel", "Bug": "Fire Fighting Poison Flying Ghost Steel Fairy", "Rock": "Fighting Ground Steel", "Ghost": "Dark", "Dragon": "Steel", "Dark": "Fighting Dark Fairy",
      "Steel": "Fire Water Electric Steel", "Fairy": "Fire Poison Steel"}
NO = {"Normal": "Ghost", "Electric": "Ground", "Fighting": "Ghost", "Poison": "Steel", "Ground": "Flying", "Psychic": "Dark", "Ghost": "Normal", "Dragon": "Fairy"}
def mult(att, defs):
    m = 1.0
    for d in defs:
        if d in NO.get(att, "").split(): return 0.0
        if d in SE.get(att, "").split(): m *= 2
        if d in NV.get(att, "").split(): m *= .5
    return m
def correct(i, ok, why):
    """Make a Pokémon-list prompt match modern typing: drop wrong ones, add missing ones (only species the game already knows)."""
    cur = set(b.names(i))
    b.keep_answers(i, lambda n: n not in types or ok(n), why)
    missing = [n for n in types if ok(n) and n not in cur and n.lower() in b.by]
    if missing: b.add_answers(i, sorted(missing, key=lambda n: b.by[n.lower()]), why)
FAIRY = "the Fairy type was missing, so Pokémon like Clefairy and Jigglypuff had the wrong types"
for i, r in b.live():
    p = r["p"]
    m = re.match(r"Name a Pokémon that is (weak|immune) to (\w+)$", p)
    if m:
        att, kind = m.group(2), m.group(1)
        correct(i, (lambda n, a=att: mult(a, types[n]) > 1) if kind == "weak" else (lambda n, a=att: mult(a, types[n]) == 0), FAIRY); continue
    m = re.match(r"Name an? (?:(\w+)(-type)? )?Pokémon with (only one type|two types)$", p)
    if m:
        want = 1 if m.group(3) == "only one type" else 2
        q, is_type = m.group(1), bool(m.group(2))
        def ok(n, q=q, is_type=is_type, want=want):
            if len(types[n]) != want: return False
            if not q: return True
            return (q in types[n]) if is_type else (color[n] == q.lower())
        correct(i, ok, FAIRY)
# ---------------- cuts and fixes ----------------
b.retire("Name a TM or HM", "answers are mostly numbers like 'TM047'")
b.reword("Name a location from the Kanto through Unova games", "Name a location from the Pokémon games", "Towns, routes, caves and landmarks from any game.", "the list covers every region, not just Kanto to Unova")
EX = {"Name a location from the Pokémon games": "Pallet Town", "Name a location in Johto": "Goldenrod City", "Name a location in Hoenn": "Slateport City",
      "Name a Pokémon introduced in Generation II": "Chikorita", "Name a black Pokémon": "Umbreon", "Name a gray Pokémon": "Onix",
      "Name a Pokémon with the ability Levitate": "Gengar", "Name a move that always goes first (a priority move)": "Quick Attack",
      "Name a move with 120 or more power": "Hyper Beam", "Name a physical Pokémon move": "Tackle", "Name a special Pokémon move": "Flamethrower", "Name a Trainer class": "Youngster",
      "Name a Pokémon that is weak to Fighting": "Snorlax", "Name a Pokémon with the ability Levitate ": "Koffing"}
for p, x in EX.items():
    try: b.example(p.strip(), x)
    except (ValueError, KeyError) as e: print("example skipped:", e)
# ---------------- new: fully evolved by type ----------------
kids = {s["from"] for s in db.values() if s["from"]}
final = [s for s in db.values() if s["id"] not in kids and s["from"] and not s["leg"] and not s["myth"]]
EX4 = {"Bug": "Butterfree", "Dark": "Umbreon", "Dragon": "Dragonite", "Fighting": "Lucario", "Fire": "Charizard", "Flying": "Charizard", "Ghost": "Gengar", "Grass": "Venusaur",
       "Ground": "Nidoqueen", "Normal": "Snorlax", "Poison": "Gengar", "Psychic": "Gardevoir", "Rock": "Tyranitar", "Steel": "Lucario", "Water": "Blastoise"}
for t, x in EX4.items():
    names = sorted({s["name"] for s in final if t in [TN[k] for k in s["types"]]}, key=lambda n: (b.by.get(n.lower(), 10**6), n))
    if len(names) < 20: print(f"  not added (only {len(names)}): {t}"); continue
    b.add(f"Name a fully evolved {t}-type Pokémon", f"Final evolutions (not Legendary or Mythical) with the {t} type.", "pk two-part final type", names, x if x in names else names[0])
b.save(); json.dump(b.log, open("/tmp/log_pokemon.json", "w"), ensure_ascii=False)
from collections import Counter
print(Counter(k for k, *_ in b.log)); print("live now:", len(b.live()))
for k, p, why in b.log:
    if k in ("skipped",): print(" ", k, p, why)
print(sum(1 for k, p, w in b.log if k == "answers"), "answer fixes")
