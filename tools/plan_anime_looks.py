"""All Anime: fill hair and eye color prompts from Anime Characters Database (ACDB) traits.
Usage: python3 tools/plan_anime_looks.py START_DATE path/to/acdb_characters.json
An answer counts if any source lists that color (existing answers are kept)."""
import sys, json, re, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
START, SRC = sys.argv[1], sys.argv[2]
B = Bank("anime", START)
A = json.load(open(SRC))
norm = lambda s: re.sub(r"[^a-z0-9]", "", (s or "").lower())
HAIR = {"Name an anime character with blue hair": {"Blue", "Blue / Green"},
        "Name an anime character with pink hair": {"Pink"},
        "Name an anime character with red hair": {"Red", "Maroon"},
        "Name an anime character with purple hair": {"Purple"},
        "Name an anime character with green hair": {"Green", "Blue / Green"},
        "Name an anime character with white or silver hair": {"White", "Gray"},
        "Name an anime character with orange hair": {"Orange"}}
EYES = {"Name an anime character with red eyes": {"Red", "Maroon"},
        "Name an anime character with green eyes": {"Green", "Blue / Green"},
        "Name an anime character with purple eyes": {"Purple"},
        "Name an anime character with blue eyes": {"Blue", "Blue / Green"},
        "Name an anime character with golden or yellow eyes": {"Yellow"},
        "Name an anime character with pink eyes": {"Pink"}}
# the All Anime character pool: match ACDB names to it (full name either order); single-word names only when unambiguous
pool = unpack(B.rows[B.find("Name an anime character")]["e"])
keymap = collections.defaultdict(set)
for i in pool:
    for n in B.ENT[i].split("/"):
        k = norm(n)
        if k: keymap[k].add(i)
        w = n.split()
        if len(w) == 2: keymap[norm(w[1] + w[0])].add(i)
def match(name):
    k = norm(name); w = name.split()
    c = keymap.get(k) or (keymap.get(norm(w[1] + w[0])) if len(w) == 2 else None) or set()
    return next(iter(c)) if len(c) == 1 else None
matched = unmatched = 0; byprompt = collections.defaultdict(list); new_chars = collections.Counter()
for c in A:
    i = match(c["name"])
    if i is None: unmatched += 1; continue
    matched += 1
    nm = B.ENT[i].split("/")[0]
    hs = {c.get("hair", ""), c.get("hair2", "")}
    for q, cols in HAIR.items():
        if hs & cols: byprompt[q].append(nm)
    for q, cols in EYES.items():
        if c.get("eye", "") in cols: byprompt[q].append(nm)
# shades fans see differently from ACDB's single color (an answer counts if any source lists the color)
EXTRA = {"Name an anime character with purple hair": ["Hitoshi Shinsou", "Kyoka Jiro", "Hinata Hyuuga", "Shinobu Kocho", "Sakura Matou"]}
# hand-picked 10-point examples: the best-known correct answer (the bank's own order put odd names first)
EXAMPLES = {"Name an anime character with red hair": "Shanks", "Name an anime character with orange hair": "Ichigo Kurosaki",
            "Name an anime character with purple hair": "Yoruichi Shihouin", "Name an anime character with green hair": "Zoro Roronoa",
            "Name an anime character with white or silver hair": "Satoru Gojou", "Name an anime character with pink hair": "Zero Two"}
for q in list(HAIR) + list(EYES):
    B.add_answers(B.find(q), byprompt[q] + EXTRA.get(q, []), "characters ACDB lists with that color", pool=set(pool))
    i = B.find(q); ex = EXAMPLES.get(q)
    if ex:
        hit = next((n for n in B.names(i) if norm(n) == norm(ex) or norm(ex) in {norm(a) for a in B.ENT[B.by[n.lower()]].split("/")}), None)
        if hit: B.example(i, hit, "best-known answer")
        else: print("example not in answers:", q, ex)
B.save()
for x in B.log: print(*x, sep=" | ")
print("ACDB characters matched to the answer bank:", matched, "| not in the bank:", unmatched)
