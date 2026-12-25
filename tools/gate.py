"""Quality gate: Adam's criteria (tools/decisions/RULES.md) as code. Every candidate question goes through check()
before anyone sees it; anything that fails is dropped with a reason.

candidate = {"p": prompt, "all": [answers, best known first], "aliases": {answer: [other names]}, ...}
check(game, cand, bank) -> list of failure reasons ([] = passes)"""
import json, os, re
from collections import Counter
from batch import unpack
D = os.path.join(os.path.dirname(__file__), "decisions")
MIN_ANSWERS = 31
BANNED = [   # (pattern on the prompt, reason)
    (r"in (its|their|his|her) name|starts? with|ends? with|letters?\b|first letter|syllable|name length|words? in", "name pattern"),
    (r"connected to", "'connected to' question"),
    (r"\b[SABCDE]-rank\b|blood type|birthday|born in (spring|summer|autumn|fall|winter|january|february|march|april|may|june|july|august|september|october|november|december)", "databook trivia"),
    (r"\b(living|alive|deceased|still alive)\b", "living/deceased filter"),
    (r"\b(male|female)\b.*\b(who|with|from|that)\b", "male/female + something filter"),
    (r"themed skin|Halloween skin", "fuzzy grouping"),
]
GAME_BANNED = {"naruto": [(r"Boruto|Kawaki|Sarada|Kara\b|Ōtsutsuki|Otsutsuki|Momoshiki|Kaguya|Mitsuki|Himawari", "Boruto-era / Ōtsutsuki")]}
K = lambda s: re.sub(r"\b(the|a|an)\b|[^a-z0-9]", "", s.lower())
BASE = lambda s: K(re.sub(r"\s*\([^)]*\)", "", s))

def cut_prompts(game):
    f = os.path.join(D, f"{game}.json")
    return set(json.load(open(f)).get("cut", [])) if os.path.exists(f) else set()

def check(game, c, b, min_answers=MIN_ANSWERS):
    why = []
    p, ans = c["p"], c["all"]
    if len(ans) < min_answers: why.append(f"only {len(ans)} answers")
    for rx, reason in BANNED + GAME_BANNED.get(game, []):
        if re.search(rx, p, re.I): why.append(reason)
    known = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
    if p in known: why.append("already asked (live or retired)")
    if p in cut_prompts(game): why.append("Adam cut it before")
    # answers: no slashes (the data format's alias separator), no blanks, no duplicates the matcher would merge
    if any("/" in a or not a.strip() for a in ans): why.append("answer with a slash or blank")
    keys = Counter(K(a) for a in ans)
    if any(n > 1 for n in keys.values()): why.append("duplicate answers: " + ", ".join(k for k, n in keys.items() if n > 1)[:80])
    plain = {BASE(a) for a in ans if "(" not in a}
    clash = [a for a in ans if "(" in a and BASE(a) in plain]
    if clash: why.append("answers that read the same as another: " + ", ".join(clash[:4]))
    al = Counter(K(x) for a in ans for x in {*(c.get("aliases") or {}).get(a, [])})
    if any(n > 1 for n in al.values()): why.append("an alias shared by two answers")
    # duplicate question: 85%+ the same answers as a live one (compared by name)
    mine = {a.lower() for a in ans}
    for _, r in b.live():
        if not r.get("e"): continue
        theirs = {b.ENT[j].split("/")[0].lower() for j in unpack(r["e"])}
        if theirs and len(mine & theirs) / len(mine | theirs) >= 0.85: why.append(f"same answers as “{r['p']}”"); break
    return why

def run(game, cands, b, log=print):
    ok = []
    for c in cands:
        w = check(game, c, b)
        if w: log(f"  ✗ {c['p'][:70]} — {'; '.join(w)}")
        else: ok.append(c)
    return ok
