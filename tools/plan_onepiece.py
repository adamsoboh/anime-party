"""One Piece batch: audit fixes + approved new prompts (rounds 4-5). Usage: plan_onepiece.py START_DATE"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-23"
R = os.path.join(os.path.dirname(__file__), "..", "raw")
O = json.load(open(f"{R}/onepiece/infobox.json")); C = json.load(open(f"{R}/onepiece/catmembers.json"))
R5 = {p["p"]: p["all"] for f in json.load(open("/tmp/r5.json")) if f["game"] == "One Piece" for p in f["ps"]}
b = Bank("onepiece", START)
def clean(v):   # infobox text without footnotes or templates (a footnote put Zoro in the Marines)
    v = v or ""
    for _ in range(4): v = re.sub(r"\{\{[^{}]*\}\}", "", v)
    return re.sub(r"\(.*?\)", "", re.sub(r"<ref.*?</ref>|<ref[^>]*/>", "", v, flags=re.S))
def has(t, f, v): return re.search(r"\b" + re.escape(v) + r"\b", clean(O.get(t, {}).get(f, ""))) is not None
def who(f, v, df=False): return [t for t in O if has(t, f, v) and (not df or O[t].get("dftype"))]

# ---------------- cuts ----------------
for i, r in b.live():
    if " connected to " in r["p"]: b.retire(i, "built from page links; you asked to remove all 'connected to'")
for p, why in [("Name a One Piece villain", "list counts anyone who was ever an antagonist, so Sanji is the example; the hand-checked villain prompt stays"),
               ("Name a Marine in One Piece", "same idea as 'a member of the Marines', which has the fuller list"),
               ("Name a One Piece character who is aged 20 to 29", "ages aren't something fans recognize"), ("Name a One Piece character who is aged 50 to 59", "ages aren't something fans recognize"),
               ("Name a One Piece character who is a teenager after the timeskip", "ages aren't something fans recognize"),
               ("Name a One Piece character who is a resident of East Blue", "near-copy of 'from East Blue', and confusing next to it"),
               ("Name a One Piece character who is a resident of North Blue", "near-copy of 'from North Blue', and confusing next to it"),
               ("Name a One Piece term", "too vague (same as the Naruto one)"),
               ("Name a sword, weapon or item in One Piece", "same idea as the hand-checked 'weapon, item or treasure' prompt"),
               ("Name an animal or beast in One Piece", "replaced by the new 'pet or animal companion' prompt")]:
    b.retire(p, why)
# ---------------- fixes ----------------
b.keep_answers("Name a member of the Marines", lambda n: n not in O or has(n, "affiliation", "Marines"), "Zoro: a footnote mentioned the Marines")
b.reword("Name a One Piece character in the “Club Users” category", "Name a One Piece character who fights with a club", "Kanabō, clubs and bats count.", "clearer wording")
EX = {"Name a member of the Marines": "Monkey D. Garp", "Name a member of the Big Mom Pirates": "Charlotte Katakuri", "Name a member of the Beasts Pirates": "Kaidou",
      "Name a member of Baroque Works": "Crocodile", "Name a member of the Donquixote Pirates": "Donquixote Doflamingo", "Name a Zoan-type Devil Fruit": "Hito Hito no Mi",
      "Name a One Piece character who is a child": "Kouzuki Momonosuke", "Name a named sword in One Piece": "Enma", "Name a One Piece character who lives in Elbaph": "Dorry",
      "Name a One Piece character who uses a pistol": "Benn Beckman", "Name a One Piece character who is a former pirate": "Silvers Rayleigh"}
for p, x in EX.items():
    try: b.example(p, x)
    except (ValueError, KeyError) as e: print("example skipped:", e)
# ---------------- new prompts ----------------
def rank(names): return sorted(dict.fromkeys(names), key=lambda n: (b.by.get(n.lower(), 10**6), n))
def add(p, note, fam, names, ex=None, min_n=20):
    ns = rank([n for n in names if "Non-Canon" not in n])
    if len(ns) < min_n: print(f"  not added (only {len(ns)}): {p}"); return
    b.add(p, note, fam, ns, ex if ex in ns else ns[0])
haki = set(C.get("Armament Haki Users", [])) | set(C.get("Observation Haki Users", [])) | set(C.get("Supreme King Haki Users", []))
add("Name a Marine who can use Haki", "Marines shown using any kind of Haki.", "op two-part", [t for t in who("affiliation", "Marines") if t in haki], "Monkey D. Garp")
add("Name a Marine with a Devil Fruit", "Marines (past or present) who ate a Devil Fruit.", "op two-part", who("affiliation", "Marines", df=True), "Borsalino")
add("Name a Beasts Pirate with a Devil Fruit", "Includes the SMILE users.", "op two-part", who("affiliation", "Beasts Pirates", df=True), "Kaidou")
add("Name a Devil Fruit user from North Blue", "Born or raised in North Blue.", "op two-part", who("origin", "North Blue", df=True), "Trafalgar D. Water Law")
add("Name a Devil Fruit user from the Grand Line", "Born or raised on the Grand Line.", "op two-part", who("origin", "Grand Line", df=True), "Tony Tony Chopper")
SAGA_EX = {"Arabasta": "Crocodile", "Water 7": "Rob Lucci", "Fish-Man Island": "Hody Jones", "Dressrosa": "Donquixote Doflamingo", "Whole Cake Island": "Charlotte Linlin", "Final": "Marshall D. Teach"}
for s, x in SAGA_EX.items():
    add(f"Name a villain from the {s} Saga", "From the wiki's antagonist list for the saga (some, like Robin, were enemies for a while).", "op saga villain", R5[f"Name a villain from the {s} Saga"], x)
for p, note, x in [("Name a One Piece character who can use Conqueror's Haki", "Also called Supreme King Haki.", "Monkey D. Luffy"),
                   ("Name a martial artist in One Piece", "Fighters known for unarmed styles.", "Sabo"), ("Name a One Piece character who fights with an axe", "Axes of any size.", "Charlotte Perospero"),
                   ("Name a fighting style in One Piece", "Like Black Leg Style, Fish-Man Karate or the Six Powers.", "Black Leg Style"),
                   ("Name a Paramecia Devil Fruit user", "People, not fruits: anyone who ate a Paramecia.", "Monkey D. Luffy")]:
    add(p, note, "op fighters", R5[p], x)
for p, note, x in [("Name a king or queen in One Piece", "Rulers of a country or island, past or present.", "Nefertari Cobra"),
                   ("Name a bounty hunter in One Piece", "Past or present, like Zoro before he joined Luffy.", "Roronoa Zoro"), ("Name a doctor in One Piece", "Anyone who works as a doctor.", "Tony Tony Chopper"),
                   ("Name a pet or animal companion in One Piece", "Like Karoo, Lassoo or the Going Merry's seagull friends.", "Karoo"),
                   ("Name a Beasts Pirates Headliner or Tobiroppo", "Kaido's officers below the All-Stars.", "X Drake"),
                   ("Name a member of the Ninja-Pirate-Mink-Samurai Alliance", "The alliance that raided Onigashima.", "Monkey D. Luffy"),
                   ("Name a Big Mom Pirates officer (Sweet Commander, minister and more)", "Big Mom's commanders and Totto Land ministers.", "Charlotte Katakuri"),
                   ("Name a member of the Kid Pirates, Heart Pirates or Hawkins Pirates", "The crews of three Supernova captains.", "Trafalgar D. Water Law"),
                   ("Name a Celestial Dragon or someone who lives in Mary Geoise", "World nobles and others living in the holy land.", "Saint Charlos"),
                   ("Name a One Piece character who lives on Hachinosu (Blackbeard's island)", "Blackbeard's base, once a pirate island.", "Marshall D. Teach"),
                   ("Name a One Piece character who lives in Water 7", "The city of shipwrights.", "Franky")]:
    add(p, note, "op groups", R5[p], x)
b.log = [l for l in b.log if not (l[0] == "example" and any(l[1] == a[1] for a in b.log if a[0] == "add"))]
b.save(); json.dump(b.log, open("/tmp/log_onepiece.json", "w"), ensure_ascii=False)
from collections import Counter
print(Counter(k for k, *_ in b.log)); print("live now:", len(b.live()))
for i, r in b.live():
    if r.get("af"): print(f"  {len(b.names(i)):4} ex={r['x']:<26} {r['p']}")
