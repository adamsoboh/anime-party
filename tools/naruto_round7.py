"""Naruto round 7 trial types (RULES.md: big, recognisable groups; more than 30 answers). Writes /tmp/n7.json."""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
R = os.path.join(os.path.dirname(__file__), "..", "raw", "naruto")
I = json.load(open(f"{R}/infobox.json")); S = json.load(open(f"{R}/smw_all.json")); JU = json.load(open(f"{R}/jutsu_users.json"))
b = Bank("naruto", "2026-12-26"); ASKED = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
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
C = {t: {k: vals(v) for k, v in e.items()} for t, e in S["chars"].items()}
J = {t: {k: vals(v) for k, v in e.items()} for t, e in S["jutsu"].items()}
USES = collections.defaultdict(set)
for j, us in JU.items():
    for u in us: USES[u].add(j)
rank = lambda ns: sorted(dict.fromkeys(TAG.sub("", n) for n in ns), key=lambda n: (b.by.get(n.lower(), 10**6), n))
OUT = []
def add(fam, p, note, names, src, ex):
    if p in ASKED: print("asked:", p); return
    ns = rank(names)
    if len(ns) <= 30: print(f"too few ({len(ns)}):", p); return
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex if ex in ns else ns[0], "aliases": {}, "owners": {}})
used_by = lambda people: sorted({j for p in people for j in USES.get(p, ())})
chars = lambda **f: [t for t, e in C.items() if canon(t) and all(v in e.get(k, []) for k, v in f.items())]
add("Jutsu used by a group", "Name a jutsu used by a member of the Uchiha clan", "Any jutsu the wiki lists for an Uchiha: Sasuke, Itachi, Madara, Obito, Shisui and the rest.", used_by(chars(Clan="Uchiha Clan")), "Narutopedia jutsu users + clan", "Amaterasu")
K11 = ["Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Shikamaru Nara", "Ino Yamanaka", "Chōji Akimichi", "Kiba Inuzuka", "Hinata Hyūga", "Shino Aburame", "Rock Lee", "Neji Hyūga", "Tenten"]
add("Jutsu used by a group", "Name a jutsu used by one of the Konoha 11", "Naruto's generation: Team 7, Team 8, Team 10 and Team Guy's genin.", used_by(K11), "Narutopedia jutsu users", "Shadow Imitation Technique")
KAGE = [t for t in chars(**{"Ninja Rank": "Kage"}) if t not in ("Hashirama Senju", "Tobirama Senju", "Hiruzen Sarutobi", "Minato Namikaze", "Tsunade", "Kakashi Hatake", "Naruto Uzumaki", "Danzō Shimura")]
add("Jutsu used by a group", "Name a jutsu used by a Kazekage, Mizukage, Raikage or Tsuchikage", "The other four villages' leaders: Gaara, Mei, A, Ōnoki and their predecessors.", used_by(KAGE), "Narutopedia jutsu users + ninja rank", "Sand Binding Coffin")
kinds = lambda k: {j for j, e in J.items() if k in e.get("Jutsu classification", [])}
KEN, GEN = kinds("Kenjutsu"), kinds("Genjutsu")
add("Characters", "Name a Naruto character who fights with a sword", "Anyone shown using a sword technique: Zabuza, Kisame, Sasuke, Killer B, the Seven Swordsmen and more.", [u for u, js in USES.items() if canon(u) and js & KEN], "Narutopedia kenjutsu users", "Zabuza Momochi")
add("Characters", "Name a Naruto character who uses genjutsu", "Anyone shown casting an illusion: Itachi, Kurenai, Shisui, Madara and more.", [u for u, js in USES.items() if canon(u) and js & GEN], "Narutopedia genjutsu users", "Itachi Uchiha")
json.dump(OUT, open("/tmp/n7.json", "w"), ensure_ascii=False)
for o in OUT: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:5]}")
