"""Add kept trial prompts to a game. Usage: apply_round.py GAME CANDIDATES.json START_DATE "prompt 1" "prompt 2" ...
Prompts with "owners" (titles, epithets) get one answer per title, ranked right after its owner so it's worth what
the owner is worth; every other prompt reuses the bank's answers where names match and adds the rest at the end."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, pack
game, fp, start, *keep = sys.argv[1:]
C = {o["p"]: o for o in json.load(open(fp))}
b = Bank(game, start)
owner_of = {}
from collections import Counter
import re
K = lambda s: re.sub(r"\b(the|a|an)\b|[^a-z0-9]", "", s.lower())
BASE = lambda s: K(re.sub(r"\s*\([^)]*\)", "", s))
def tidy(o):
    # "Goku (Dragon Ball Evolution)" next to "Goku": the matcher reads both as Goku, so keep the plain one only
    bases = {BASE(x) for x in o["all"] if "(" not in x}
    o["all"] = [x for x in o["all"] if "(" not in x or BASE(x) not in bases]   # one entry per name; an alias shared by two answers (or equal to another answer) is dropped
    seen, alln = set(), []
    for x in o["all"]:
        if K(x) not in seen: seen.add(K(x)); alln.append(x)
    seen |= {BASE(x) for x in alln}
    cnt = Counter(K(a) for x in alln for a in {K(y) for y in o.get("aliases", {}).get(x, [])})
    o["all"] = alln
    o["aliases"] = {x: [a for a in o.get("aliases", {}).get(x, []) if cnt[K(a)] == 1 and K(a) not in seen] for x in alln}
    return o
for p in keep:
    o = tidy(C[p])
    fam = f"{game} r7 {o['fam'].lower()}"
    if o.get("force_new"):   # every answer its own entry (franchise lists): nicknames carried in aliases
        ids = []
        for x in o["all"]:
            al = [a for a in o.get("aliases", {}).get(x, []) if a.lower() != x.lower()]
            b.ENT.append("/".join(dict.fromkeys([x] + al))); ids.append(len(b.ENT) - 1)
        b.rows.append({"p": p, "n": o["note"], "e": pack(ids), "g": fam, "x": o["ex"], "af": b.day}); b.log.append(("add", p, f"{len(ids)} answers")); continue
    if not o.get("owners"):
        b.add(p, o["note"], fam, o["all"], o["ex"], aliases=o.get("aliases")); continue
    ids = []
    for x in o["all"]:
        al = [a for a in o["aliases"].get(x, []) if a.lower() != x.lower()]
        b.ENT.append("/".join(dict.fromkeys([x] + al))); j = len(b.ENT) - 1; ids.append(j)
        own = o["owners"].get(x, "")
        owner_of[j] = b.by.get(own.lower()) if own else None
    b.rows.append({"p": p, "n": o["note"], "e": pack(ids), "g": fam, "x": o["ex"], "af": b.day}); b.log.append(("add", p, f"{len(ids)} answers"))
if owner_of:
    pos = {j: (owner_of[j] + 0.5 if owner_of.get(j) is not None else j) for j in range(len(b.ENT))}
    b.reorder(lambda j: pos.get(j, j))
b.save()
print(game, "added", len(keep), "| live now", len(b.live()))
