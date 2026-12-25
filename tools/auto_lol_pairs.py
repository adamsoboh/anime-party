"""Approved type: League two-part champion questions. Every pair of the game's own single-attribute champion lists
(class, range, role, mechanic, damage type, resource) with more than 30 champions in common, through the gate.
Prints candidates; with --apply START_DATE adds the ones that pass."""
import sys, os, re, json, itertools
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
import gate
b = Bank("lol", sys.argv[2] if len(sys.argv) > 2 else "2026-12-26")
L = {r["p"]: set(unpack(r["e"])) for _, r in b.live() if r.get("e")}
name = lambda j: b.ENT[j].split("/")[0]
A = []   # (kind, phrase-or-word, champion names)
def get(p): return {name(j) for j in L[p]} if p in L else None
for c in ["assassin", "fighter", "mage", "marksman", "support", "tank"]:
    s = get(f"Name a{'n' if c[0] in 'aeiou' else ''} {c} League of Legends champion"); s and A.append(("class", c, s))
for r in ["melee", "ranged"]:
    s = get(f"Name a {r} League of Legends champion"); s and A.append(("range", r, s))
for role, ph in [("Top", "played Top"), ("Mid", "played Mid"), ("Bottom", "played Bottom"), ("in the Jungle", "played in the Jungle"), ("as a Support", "played as a Support")]:
    s = get(f"Name a League of Legends champion who is played {role}"); s and A.append(("role", ph, s))
MECH = ["dash", "form of immunity", "knock up", "knockback", "move speed boost", "self-heal", "shield", "stun", "way to become untargetable", "execute"]
for m in MECH:
    s_ = get(f"Name a League of Legends champion with a{'n' if m[0] in 'aeiou' else ''} {m}"); s_ and A.append(("tail", f"with a{'n' if m[0] in 'aeiou' else ''} {m}", s_))
for m in ["root", "slow"]:
    s_ = get(f"Name a champion with a {m}"); s_ and A.append(("tail", f"with a {m}", s_))
A = [("tail", w, s_) if k == "role" else (k, w, s_) for k, w, s_ in A]
for p_, w in [("Name a champion who mostly deals magic damage (AP)", "AP"), ("Name a champion who mostly deals physical damage (AD)", "AD")]:
    s_ = get(p_); s_ and A.append(("dmg", w, s_))
def art(w): return "an" if w[0].lower() in "aeiou" or w in ("AP", "AD") else "a"
def prompt(x, y):
    order = {"range": 0, "dmg": 1, "class": 2, "tail": 3}
    if x[0] == y[0]: return None
    x, y = sorted([x, y], key=lambda t: order[t[0]])
    (k1, w1, _), (k2, w2, _) = x, y
    if k2 == "tail" and k1 == "tail": return None
    if k2 == "tail": return f"Name {art(w1)} {w1} League of Legends champion {w2}"
    return f"Name {art(w1)} {w1} {w2} League of Legends champion"
cands = []
for x, y in itertools.combinations(A, 2):
    p = prompt(x, y)
    if not p: continue
    both = x[2] & y[2]
    if len(both) <= 30 or len(both) >= 0.8 * min(len(x[2]), len(y[2])): continue   # too few, or barely narrows either list
    allc = sorted(both, key=lambda n: b.by.get(n.lower(), 10**6))
    cands.append({"p": p, "all": allc, "ex": allc[0], "note": f"Champions that are both: {x[1]} and {y[1]}.", "fam": "Two-part champion questions"})
print(len(cands), "pairs with more than 30 champions")
ok = gate.run("lol", cands, b)
print(len(ok), "pass the gate")
for c in ok: print(f"  {len(c['all']):3}  {c['p']}")
if "--apply" in sys.argv:
    for c in ok: b.add(c["p"], c["note"], "lol r7 two-part champion questions", c["all"], c["ex"])
    b.save(); print("added", len(ok))
