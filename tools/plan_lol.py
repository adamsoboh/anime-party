"""League of Legends batch: audit fixes + approved new prompts (round 5). Usage: plan_lol.py START_DATE"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-23"
R5 = {p["p"]: p["all"] for f in json.load(open("/tmp/r5.json")) if f["game"] == "League of Legends" for p in f["ps"]}
b = Bank("lol", START)
L = "League of Legends"
# ---------------- cuts ----------------
for p, why in [(f"Name a {L} champion with hard difficulty in the champion list", "same list as 'a champion that is hard to play'"),
               (f"Name anything from the {L} universe", "too vague: champions, skins, items and slang all in one"),
               ("Name a place in Runeterra", "list mixes map parts like 'Turret' and 'Brush' with real places"),
               ("Name a neutral monster or objective on Summoner’s Rift", "same idea as 'a jungle monster or neutral objective'")]:
    b.retire(p, why)
# ---------------- fixes ----------------
for w in ["Battle", "Star", "The", "Moon", "Guardian", "Blossom", "Prestige", "Project"]:
    rx = re.compile(r"(?<![A-Za-z])" + w + r"(?![A-Za-z])", re.I)
    i = b.find(f"Name a {L} skin with “{w}” in its name")
    if not b.keep_answers(i, lambda n: bool(rx.search(n)), "letters inside other words, like 'Star' in 'Popstar'") and b.log and b.log[-1][0] == "skipped":
        b.log.pop(); b.retire(i, "matched letters inside other words; too few left after fixing")
b.keep_answers(f"Name a {L} champion ability", lambda n: not re.search(r" \d$", n), "repeats like 'Judgment 2'")
b.reword(f"Name a {L} champion with medium difficulty in the champion list", f"Name a {L} champion rated medium difficulty", "Riot's own difficulty rating in the client.", "clearer wording")
EX = {"Name a champion who is from or has been to Noxus": "Darius", "Name a champion who is from or has been to the Freljord": "Ashe",
      "Name a champion who is from or has been to Shurima": "Azir", "Name a champion who is from or has been to Bilgewater": "Gangplank",
      "Name a champion who is from or has been to the Void": "Cho'Gath", "Name a champion who is from or has been to Zaun": "Jinx",
      f"Name a support {L} champion": "Thresh", f"Name a marksman {L} champion": "Ashe", f"Name a tank {L} champion": "Malphite", f"Name a mage {L} champion": "Lux",
      f"Name an assassin {L} champion": "Zed", f"Name a {L} champion who is played Bottom": "Caitlyn", f"Name a {L} champion who is played in the Jungle": "Master Yi",
      f"Name a {L} champion who is played as a Support": "Thresh", f"Name a {L} item that gives movement speed (not boots)": "Youmuu's Ghostblade",
      f"Name a {L} item that gives health": "Warmog's Armor", f"Name a {L} item that gives ability power": "Rabadon's Deathcap",
      f"Name a {L} item that gives armor": "Thornmail", f"Name a {L} item that gives magic resist": "Spirit Visage"}
for p, x in EX.items():
    try: b.example(p, x)
    except (ValueError, KeyError) as e: print("example skipped:", e)
# ---------------- new prompts ----------------
def cleanname(n): return re.sub(r"\s*\((?:Item|item|mastery|Mastery|ability)\)$", "", re.sub(r" \d$", "", n)).strip()
def rank(names): return sorted(dict.fromkeys(cleanname(n) for n in names), key=lambda n: (b.by.get(n.lower(), 10**6), n))
def add(p, note, fam, names, ex=None, min_n=20, drop=()):
    ns = [n for n in rank(names) if n not in drop and n]
    if len(ns) < min_n: print(f"  not added (only {len(ns)}): {p}"); return
    b.add(p, note, fam, ns, ex if ex in ns else ns[0])
for p, note, x in [("Name a champion who mostly deals magic damage (AP)", "Champions whose damage is mainly magic.", "Lux"),
                   ("Name a champion who mostly deals physical damage (AD)", "Champions whose damage is mainly physical.", "Darius"),
                   ("Name a champion with a root", "Abilities that hold a target in place but let them still attack or cast.", "Morgana"),
                   ("Name a champion with a slow", "Any ability that slows.", "Ashe")]:
    add(p, note, "lol champ cc", R5[p], x)
add("Name a champion's ultimate (R) ability", "Their R, like Final Spark or Requiem.", "lol ability slot", R5["Name a champion's ultimate (R) ability"], "Final Spark")
add("Name a champion's passive ability", "Their innate, like Perseverance (Garen).", "lol ability slot", R5["Name a champion's passive ability"], "Perseverance")
JUNK = {"Multitool"}
for p, note, x in [("Name a Legendary item", "Full items (not components or boots).", "Infinity Edge"),
                   ("Name a League item that was removed from the game", "Gone from Summoner's Rift, like the Mythic items.", "Spellblade"),
                   ("Name a consumable (potion, ward, elixir and more)", "Things you use up: potions, wards, elixirs.", "Health Potion"),
                   ("Name an item with an active ability", "Items you click to use, like Zhonya's Hourglass.", "Zhonya's Hourglass"),
                   ("Name a support item", "Items built mostly by supports.", "Mikael's Blessing"), ("Name a tank item", "Items built mostly by tanks.", "Sunfire Aegis"),
                   ("Name an assassin item", "Items built mostly by assassins.", "Youmuu's Ghostblade"), ("Name a mage item", "Items built mostly by mages.", "Rabadon's Deathcap"),
                   ("Name a marksman item", "Items built mostly by marksmen.", "Infinity Edge"), ("Name a fighter item", "Items built mostly by fighters.", "Black Cleaver"),
                   ("Name a mastery from the old mastery pages", "Before Runes Reforged (2017), like Thunderlord's Decree.", "Thunderlord's Decree")]:
    add(p, note, "lol item group", R5[p], x, drop=JUNK)
for k in ["Star Guardian", "High Noon", "Blood Moon", "Pool Party", "Hextech", "Cosmic", "Victorious", "Lunar"]:
    p = f"Name a champion with a {k} skin"
    add(p, f"Any champion with a {k} skin.", "lol:champ theme", R5[p])
# Piltover: dropped. The wiki lists no champions as from Piltover, only loosely related ones (Akali, Zed, Shen); real natives are under 20.
b.log = [l for l in b.log if not (l[0] == "example" and any(l[1] == a[1] for a in b.log if a[0] == "add"))]
b.save(); json.dump(b.log, open("/tmp/log_lol.json", "w"), ensure_ascii=False)
from collections import Counter
print(Counter(k for k, *_ in b.log)); print("live now:", len(b.live()))
for i, r in b.live():
    if r.get("af"): print(f"  {len(b.names(i)):4} ex={r['x']:<24} {r['p']} | {', '.join(b.names(i)[:5])}")
