"""Naruto 'characters who use a kind of jutsu' (Adam liked these). Combination jutsu don't count: the wiki credits every
participant, which put Rock Lee among sealing users. Usage: naruto_kinds.py START_DATE"""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
R = os.path.join(os.path.dirname(__file__), "..", "raw", "naruto")
I = json.load(open(f"{R}/infobox.json")); S = json.load(open(f"{R}/smw_all.json")); JU = json.load(open(f"{R}/jutsu_users.json"))
TAG = re.compile(r"\s*\((?:game|anime|movie|jutsu|novel|manga|spectator|Genin|missing-nin|Watari)\)$", re.I)
canon = lambda n: n not in I or ("Manga" in (I[n].get("media") or "") or "Anime" in (I[n].get("media") or ""))
def vals(x):
    o = []
    for it in x or []:
        if isinstance(it, str): o.append(it)
        elif isinstance(it, dict):
            for sub in it.values():
                if isinstance(sub, dict): o += [i["fulltext"] for i in sub.get("item", []) if isinstance(i, dict) and i.get("fulltext")]
    return o
J = {t: {k: vals(v) for k, v in e.items()} for t, e in S["jutsu"].items()}
COOP = {j for j, e in J.items() if "Cooperation Ninjutsu" in e.get("Jutsu classification", [])}
USES = collections.defaultdict(set)
for j, us in JU.items():
    if j not in COOP:
        for u in us: USES[u].add(j)
def users(kind): ks = {j for j, e in J.items() if kind in e.get("Jutsu classification", [])}; return [TAG.sub("", u) for u, js in USES.items() if canon(u) and js & ks]
b = Bank("naruto", sys.argv[1] if len(sys.argv) > 1 else "2026-12-25")
seal = set(users("Fūinjutsu"))
b.keep_answers("Name a Naruto character who uses sealing jutsu", lambda n: n in seal, "combination jutsu only (Rock Lee and others)")
rank = lambda ns: sorted(dict.fromkeys(ns), key=lambda n: (b.by.get(n.lower(), 10**6), n))
for kind, p, note, ex in [("Clone Techniques", "Name a Naruto character who uses a clone technique", "Shadow clones, water clones, sand clones, wood clones: anyone shown making clones.", "Naruto Uzumaki"),
                          ("Taijutsu", "Name a Naruto character who uses taijutsu", "Anyone shown using a named hand-to-hand technique: Rock Lee, Guy, Hinata, Tsunade and more.", "Rock Lee"),
                          ("Shurikenjutsu", "Name a Naruto character who uses shuriken or other thrown weapons", "Anyone shown using a shuriken or kunai technique: Tenten, Sasuke, Kakashi and more.", "Tenten"),
                          ("Bukijutsu", "Name a Naruto character who fights with ninja tools or weapons", "Weapon techniques other than swords: chains, fans, puppets, staffs and more.", "Tenten"),
                          ("Kinjutsu", "Name a Naruto character who has used a forbidden jutsu", "Forbidden techniques: the Eight Gates, Izanagi, Reaper Death Seal, Impure World Reincarnation and more.", "Might Guy")]:
    ns = rank(users(kind)); b.add(p, note, "naruto r8 jutsu users", ns, ex if ex in ns else ns[0]); print(len(ns), p)
b.save(); print([l for l in b.log if l[0] != "add"])
