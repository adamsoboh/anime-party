"""Apply Adam's round 6 keeps (tools/decisions/naruto.json) to data-naruto.js. New prompts join the Daily from START."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-25"
C = {o["p"]: o for o in json.load(open("/tmp/n6.json"))}
keep = json.load(open(os.path.join(os.path.dirname(__file__), "decisions", "naruto.json")))["kept"]
b = Bank("naruto", START)
FAM = {"Jutsu used by a character": "naruto jutsu by", "Jutsu used by a group": "naruto jutsu group", "Jutsu by kind": "naruto jutsu type",
       "Characters": "naruto char r6", "Characters by debut": "naruto debut", "Titles": "naruto titles"}
TITLE = "Name a nickname or title of a Naruto character"
owner_of = {}
for p in keep:
    o = C[p]
    if p != TITLE: b.add(p, o["note"], FAM.get(o["fam"], "naruto r6"), o["all"], o["ex"], aliases=o.get("aliases")); continue
    # titles are already aliases of the characters themselves: give each title its own answer (so typing the
    # character's name doesn't count), ranked right after its owner so it's worth what the character is worth
    from batch import pack
    ids = []
    for x in o["all"]:
        al = [a for a in o["aliases"].get(x, []) if a.lower() != x.lower()]
        b.ENT.append("/".join(dict.fromkeys([x] + al))); j = len(b.ENT) - 1; ids.append(j)
        owner_of[j] = b.by.get(o["owners"].get(x, "").lower())
    b.rows.append({"p": p, "n": o["note"], "e": pack(ids), "g": FAM["Titles"], "x": o["ex"], "af": b.day}); b.log.append(("add", p, f"{len(ids)} answers"))
pos = {j: (owner_of[j] + 0.5 if owner_of.get(j) is not None else j) for j in range(len(b.ENT))}
b.reorder(lambda j: pos.get(j, j))
b.save()
print(len(keep), "added; live now", len(b.live()))
