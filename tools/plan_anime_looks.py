"""All Anime: fill hair and eye color prompts from Anime Characters Database (ACDB) traits.
Usage: python3 tools/plan_anime_looks.py START_DATE path/to/acdb_characters.json
An answer counts if any source lists that color (existing answers are kept)."""
import sys, json, re, os, collections
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
START, SRCS = sys.argv[1], sys.argv[2:]
B = Bank("anime", START)
A = [c for f in SRCS for c in json.load(open(f))]
import unicodedata
def norm(s):   # loose key: accents off, long vowels folded (Getou = Geto, Yuuji = Yuji, Kōsei = Kosei)
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^a-z0-9]", "", s)
    return re.sub(r"(ou|oo)", "o", re.sub(r"uu", "u", s))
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
def match(name, strict=True):
    """strict: the one answer with that name (None if several share it). Loose: any answer with that name."""
    k = norm(name); w = name.split()
    c = keymap.get(k) or (keymap.get(norm(w[1] + w[0])) if len(w) == 2 else None) or set()
    if len(c) == 1: return next(iter(c))
    return None if strict or not c else min(c)
# spelling variants (Portgas / Portgaz, Paladinight / Paladiknight): same word in the name and 85%+ alike counts as the same character
import difflib
tok = collections.defaultdict(set)
for i in set(pool):
    for n in B.ENT[i].split("/"):
        for t in n.split():
            if len(t) >= 3: tok[norm(t)].add((i, norm(n)))
def near(name):
    k = norm(name)
    if len(name.split()) == 1 and k in tok: return next(iter(tok[k]))[0]   # "Kimimaro" = "Kimimaro Kaguya"
    for t in name.split():
        for i, alias in tok.get(norm(t), ()):
            if difflib.SequenceMatcher(None, k, alias).ratio() >= .85: return i
    return None
# characters the bank doesn't have yet: add the ones that matter (named roles, not extras) as new answers.
# Names drop ACDB's "(teen)"-style tags; a one-word name is skipped if that word is already an answer's name or alias.
IMPORTANT = {"Main Character", "Protagonist", "Deuteragonist", "Antagonist", "Supporting"}
CHAR_PROMPT = B.find("Name an anime character")
def clean_name(n): return re.sub(r"\s*\(.*?\)\s*", " ", n).strip()
matched = unmatched = 0; byprompt = collections.defaultdict(list); added_new = []; new_ids = {}
for c in A:
    i = match(c["name"])
    if i is None:
        nm = clean_name(c["name"]); w = nm.split()
        if c.get("role") not in IMPORTANT or not nm or match(c["name"], False) is not None or match(nm, False) is not None or (len(w) == 1 and norm(nm) in keymap) or near(nm) is not None:
            unmatched += 1; continue
        alias = [w[1] + " " + w[0]] if len(w) == 2 else []
        B.add_answers(CHAR_PROMPT, [nm], "important ACDB characters missing from the bank", aliases={nm: alias})
        i = B.by[nm.lower()]; pool.append(i)
        for k in [norm(nm)] + [norm(a) for a in alias]: keymap[k].add(i)
        added_new.append(f"{nm} ({c['series']})"); new_ids[i] = c["role"]
    else:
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
# the bank can hold the same character twice (two entries with the same name). Merge any pair the character list
# now shows twice: keep the entry it already had, fold the other's aliases into it, and swap it out of every prompt.
from batch import pack
ids_now = unpack(B.rows[CHAR_PROMPT]["e"]); first = {}; merged = []
orig_pool = set(unpack(B.orig_rows[CHAR_PROMPT]["e"])) if hasattr(B, "orig_rows") else set()
for j in ids_now:
    k = norm(B.ENT[j].split("/")[0])
    if k not in first: first[k] = j; continue
    a, b = first[k], j
    if (a in orig_pool) == (b in orig_pool): continue          # both were already there: leave the bank's own entries alone
    keep, drop = (a, b) if a in orig_pool else (b, a)
    first[k] = keep; new_ids.pop(drop, None)
    same = len(B.ENT[keep].split("/")[0].split()) >= 2           # a full name (Toshinori Yagi) is the same person; a one-word name (Haku) may not be
    if same:
        al = B.ENT[keep].split("/"); al += [x for x in B.ENT[drop].split("/") if x.lower() not in {y.lower() for y in al}]
        B.ENT[keep] = "/".join(al); merged.append(B.ENT[keep].split("/")[0])
    for r in B.rows:
        if r.get("e"):
            e = unpack(r["e"])
            if drop in e: r["e"] = pack(sorted(set((keep if x == drop else x) if same else x for x in e if same or x != drop)))
if merged: B.log.append(("merged", "Name an anime character", ", ".join(merged)))
# new characters get a fair rank instead of landing last (100 points): leads rank with the bank's top 8%,
# other named roles with the middle of the bank. Everything else keeps its order.
if added_new:
    ranked = sorted(set(unpack(B.rows[CHAR_PROMPT]["e"])) - set(new_ids))
    at = lambda q: ranked[min(len(ranked) - 1, int(len(ranked) * q))] + .5
    target = {j: at(.08 if role in {"Main Character", "Protagonist", "Deuteragonist"} else .35) for j, role in new_ids.items()}
    B.reorder(lambda j: target.get(j, j))
B.save()
for x in B.log: print(*x, sep=" | ")
print("ACDB characters matched to the answer bank:", matched, "| added as new answers:", len(added_new), "| skipped:", unmatched)
json.dump(added_new, open("/tmp/anime_new_chars.json", "w"), indent=0)
