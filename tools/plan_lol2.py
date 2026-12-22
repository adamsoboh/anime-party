"""League round 2: legacy answers in every prompt that can have them, and new rarity (pick rate + time in game + wiki links).
Usage: python3 tools/plan_lol2.py START_DATE [--report]"""
import sys, json, re, os, collections, math
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
RAW = os.path.join(os.path.dirname(__file__), "..", "raw", "lol")
START = sys.argv[1]; B = Bank("lol", START)
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
ID = json.load(open(os.path.join(RAW, "itemdata_wiki.json"))); CUR, REM = ID["current"], ID["removed"]
OLD = json.load(open(os.path.join(RAW, "old_abilities.json")))
CM = json.load(open(os.path.join(RAW, "catmembers.json")))
P = lambda text: B.find(text)
before = {i: set(B.names(i)) for i, _ in B.live()}

# ---------- items: every current and removed item, judged from the wiki's own item data ----------
def clean(n): return re.sub(r"\s*\((Item|item)\)$", "", n).strip()
SKIP_TYPES = {"Turret", "Special"}
items = {}
for src, d in (("cur", CUR), ("rem", REM)):
    for n, v in d.items():
        if not isinstance(v, dict) or set(v.get("type") or []) & SKIP_TYPES: continue
        if n.startswith(("Augment:",)) : pass
        if re.search(r"\((\d+|Quick Charge|Ornn|Arena|Swarm)\)$", n): continue   # duplicate versions of an item (wiki ids, quick-charge copies)
        items.setdefault(clean(n), dict(v, _src=src))
def st(v): return v.get("stats") or {}
def eff_text(v):
    e = v.get("effects") or {}
    return " ".join((x.get("description", "") if isinstance(x, dict) else str(x)) for x in e.values())
def has(v, *keys): return any(k in st(v) and st(v)[k] for k in keys)
def menu(v):
    m = v.get("menu") or {}
    if isinstance(m, str): return {m.lower()}
    if isinstance(m, list): return {str(x).lower() for x in m}
    return {str(k).lower() for k, x in m.items() if x is True} | {str(x).lower() for x in m.values() if isinstance(x, str)}
is_boots = lambda v: "Boots" in (v.get("type") or [])
RULES = {
    "Name a League of Legends item that gives ability haste": lambda v: has(v, "ah", "cdr", "cdrunique"),
    "Name a League of Legends item that gives ability power": lambda v: has(v, "ap", "apunique"),
    "Name a League of Legends item that gives attack damage": lambda v: has(v, "ad"),
    "Name a League of Legends item that gives attack speed": lambda v: has(v, "as"),
    "Name a League of Legends item that gives health": lambda v: has(v, "hp"),
    "Name a League of Legends item that gives movement speed (not boots)": lambda v: has(v, "ms", "msflat") and not is_boots(v),
    "Name a League of Legends item that gives armor": lambda v: has(v, "armor", "armorunique"),
    "Name a League of Legends item that gives magic resist": lambda v: has(v, "mr"),
    "Name a League of Legends item that gives critical strike chance": lambda v: has(v, "crit"),
    "Name a League of Legends item that gives life steal": lambda v: has(v, "lifesteal"),
    "Name a League of Legends item that gives mana": lambda v: has(v, "mana"),
    "Name a League of Legends item that gives lethality or armor penetration": lambda v: has(v, "lethality", "lethalityunique", "armpen"),
    "Name a League of Legends item that gives an on-hit effect": lambda v: any(re.search(r"on-hit", x, re.I) and not re.search(r"when struck|struck by", x, re.I) for x in re.split(r"(?<=[.!])\s+", eff_text(v))),
    "Name a pair of League of Legends boots": is_boots,
    "Name a Legendary item": lambda v: "Legendary" in (v.get("type") or []),
    "Name a consumable (potion, ward, elixir and more)": lambda v: bool({"Consumable", "Advanced Consumable"} & set(v.get("type") or [])),
    "Name an item with an active ability": lambda v: any(k.startswith("act") for k in (v.get("effects") or {})),
    # role groups: current items use the shop's role tabs; removed items (older shop) are judged from their stats
    "Name a support item": lambda v: ("support" in menu(v)) if v["_src"] == "cur" else (has(v, "gp10") or "gold income" in menu(v)),
    "Name a tank item": lambda v: ("tank" in menu(v)) if v["_src"] == "cur" else (has(v, "hp") and has(v, "armor", "mr") and not has(v, "ad", "ap", "crit")),
    "Name an assassin item": lambda v: ("assassin" in menu(v)) if v["_src"] == "cur" else has(v, "lethality", "lethalityunique"),
    "Name a mage item": lambda v: ("mage" in menu(v)) if v["_src"] == "cur" else has(v, "ap", "apunique"),
    "Name a marksman item": lambda v: ("marksman" in menu(v)) if v["_src"] == "cur" else (has(v, "crit") or (has(v, "as") and has(v, "ad"))),
    "Name a fighter item": lambda v: ("fighter" in menu(v)) if v["_src"] == "cur" else (has(v, "ad") and has(v, "hp")),
}
added = collections.Counter()
ITEM_POOL = set(unpack(B.rows[P("Name a League of Legends item (current or past)")]["e"])) | set(unpack(B.rows[P("Name a League item that was removed from the game")]["e"]))
for q, rule in RULES.items():
    i = P(q); got = [n for n, v in items.items() if rule(v)]
    # legacy only: removed items, plus current items the old (Data Dragon) list missed
    added[q] = B.add_answers(i, got, "current and removed items that fit (wiki item data)", unthin_ok=True, pool=ITEM_POOL)
B.add_answers(P("Name a League of Legends item (current or past)"), list(items), "every item in the wiki's item data", unthin_ok=True, pool=ITEM_POOL)
B.add_answers(P("Name a League item that was removed from the game"), [n for n, v in items.items() if v["_src"] == "rem" and n not in {clean(x) for x in CUR}], "removed items (wiki item data)", pool=ITEM_POOL)

# ---------- abilities from reworked champions ----------
def split_names(n): return [x.strip() for x in re.split(r"\s+/\s+", n) if x.strip()]
old_r, old_p, old_all = [], [], []
for champ, abil in OLD.items():
    for slot, n in abil:
        for x in split_names(n):
            old_all.append(x)
            if slot == "R": old_r.append(x)
            if slot in ("I", "P"): old_p.append(x)
B.add_answers(P("Name a champion's ultimate (R) ability"), old_r, "ultimates from before a champion's rework")
B.add_answers(P("Name a champion's passive ability"), old_p, "passives from before a champion's rework")
B.add_answers(P("Name a League of Legends champion ability"), old_all, "abilities from before a champion's rework")

# ---------- runes, masteries, spells, monsters, modes ----------
REM_RUNES = [r for r in CM.get("Removed runes", []) if not r.startswith("Trait:")] if "Removed runes" in CM else []
if not REM_RUNES:
    REM_RUNES = ["Celestial Body", "Chrysalis", "Eyeball Collection", "Future's Market", "Ghost Poro", "Ingenious Hunter", "Iron Skin", "Kleptomancy", "Legend: Tenacity",
                 "Minion Dematerializer", "Mirror Shell", "Nullifying Orb", "Overheal", "Perfect Timing", "Phase Rush", "Predator", "Prototype: Omnistone", "Ravenous Hunter",
                 "The Ultimate Hat", "Zombie Ward"]
B.add_answers(P("Name a League of Legends rune"), REM_RUNES, "removed runes")
mast = [re.sub(r"\s*\((Season \d+ Mastery|mastery)\)$", "", m) for m in CM["Removed masteries"] if "Mastery Tree" not in m and not m.endswith(" Mastery") and m not in ("Defensive Mastery", "Offensive Mastery", "Utility Mastery")]
B.add_answers(P("Name a mastery from the old mastery pages"), mast, "every mastery the wiki lists")
B.add_answers(P("Name a summoner spell, past or present"), ["Clairvoyance", "Fortify", "Garrison", "Observer", "Promote", "Rally", "Revive", "Stifle", "Surge", "Backtrack", "Resuscitate", "Warp"], "removed summoner spells")
B.add_answers(P("Name a jungle monster or neutral objective"), ["Ancient Golem", "Lizard Elder", "Golem", "Lizard", "Young Lizard", "Wight", "Wraith", "Lesser Wraith", "Ghast", "Rabid Wolf", "Vilemaw", "Chemtech Drake"], "removed monsters (Summoner's Rift and Twisted Treeline)", unthin_ok=True)
MODES = ["All Random Summoner's Rift", "ARAM", "ARAM: Mayhem", "Arena", "Ascension", "Black Market Brawlers", "Co-op vs. AI", "Dark Star: Singularity", "Definitely Not Dominion",
         "Dominion", "Doom Bots", "Hexakill", "Hunt of the Blood Moon", "Invasion", "Legend of the Poro King", "Nemesis Draft", "Nexus Blitz", "Nexus Siege", "Odyssey: Extraction",
         "One for All", "OVERCHARGE", "Showdown", "Snow Battle ARURF", "Snowdown Showdown", "Swarm", "Swiftplay", "Ultimate Spellbook", "Ultra Rapid Fire", "Twisted Treeline", "Clash"]
B.add_answers(P("Name a League of Legends game mode, past or present"), MODES, "every mode the wiki lists, plus Twisted Treeline and Clash")
after_add = {i: set(B.names(i)) for i, _ in B.live()}

# ---------- new rarity ----------
PR = json.load(open(os.path.join(RAW, "pickrates.json"))); SK = json.load(open(os.path.join(RAW, "skins.json")))
champ_ids = unpack(B.rows[P("Name a League of Legends champion")]["e"])
def pct_rank(vals):        # {id: value} -> {id: 0..1}, 1 = biggest
    s = sorted(vals, key=lambda k: vals[k]); n = max(1, len(s) - 1)
    return {k: r / n for r, k in enumerate(s)}
orig = {i: -i for i in range(len(B.ENT))}           # old order = wiki-link popularity (smaller id = more links)
cname = {i: B.ENT[i].split("/")[0] for i in champ_ids}
prn = {norm(k): v for k, v in PR["champions"].items()}; prn.setdefault("nunu", prn.get("nunuwillump"))
rel = {}
for s in SK:
    if s["name"] == "Original" and s.get("release"): rel[norm(s["champ"])] = s["release"]
import datetime
def age(i):
    r = rel.get(norm(cname[i])) or rel.get(norm(cname[i].split("&")[0]))
    return (datetime.date(2026, 12, 22) - datetime.date.fromisoformat(r[:10])).days if r else 0
pick = {i: (prn.get(norm(cname[i])) or {}).get("pick", 0) for i in champ_ids}
missing_pick = [cname[i] for i in champ_ids if not pick[i]]
# time in the game counts up to 3 years (after that, every champion is equally "known")
P_pick, P_link = pct_rank(pick), pct_rank({i: orig[i] for i in champ_ids})
A_sat = {i: min(1.0, age(i) / (3 * 365)) for i in champ_ids}
champ_pop = {i: .65 * P_pick[i] + .20 * A_sat[i] + .15 * P_link[i] for i in champ_ids}
# items: pick rate where the item is in today's ranked games, wiki links for everything
item_ids = unpack(B.rows[P("Name a League of Legends item (current or past)")]["e"])
ipr = {norm(k): v["pick"] for k, v in PR["items"].items()}
I_link = pct_rank({i: orig[i] for i in item_ids})
cur_norm = {norm(clean(n)) for n in CUR}
def ipick(i):
    n = norm(B.ENT[i].split("/")[0])
    if n in ipr: return .5 + .5 * pct_rank({k: v for k, v in ipr.items()})[n]
    return .35 if n in cur_norm else 0.0   # current item not in the ranked list (components, starters) / removed item
item_pop = {i: .55 * I_link[i] + .45 * ipick(i) for i in item_ids}
# abilities: their champion's new popularity and their own wiki links
abil_ids = unpack(B.rows[P("Name a League of Legends champion ability")]["e"])
owner = {}
AB = json.load(open(os.path.join(RAW, "abilities.json")))
cn_by_norm = {norm(cname[i]): i for i in champ_ids}
for champ, d in list(AB.items()) + [(c, {"abilities": [x for _, n in a for x in split_names(n)]}) for c, a in OLD.items()]:
    ci = cn_by_norm.get(norm(champ)) or cn_by_norm.get(norm(champ.split("&")[0]))
    if ci is None: continue
    for a in d["abilities"]:
        j = B.by.get(re.sub(r" \d$", "", a).lower())
        if j is not None: owner.setdefault(j, ci)
A_link = pct_rank({i: orig[i] for i in abil_ids})
old_set = {x.lower() for x in old_all}
abil_pop = {i: .6 * champ_pop.get(owner.get(i), 0) * (.6 if B.ENT[i].split("/")[0].lower() in old_set else 1) + .4 * A_link[i] for i in abil_ids}
# everything else keeps its old order inside its own group; groups never mix in one prompt, so only the order inside matters
pop = {}
for d in (champ_pop, item_pop, abil_pop): pop.update(d)
def key(i):
    if i in pop: return -pop[i]
    return -(1 - i / len(B.ENT))           # untouched: same relative order as before
before_rank = {i: {n: r for r, n in enumerate(B.names(i))} for i, _ in B.live()}
B.reorder(key)

# ---------- report ----------
def tier(r, n):
    c1 = max(3, min(10, round(n / 100))); c2 = min(max(10, min(30, round(n / 30))), round(n * .2)); c3 = min(max(30, min(50, round(n / 20))), round(n * .3)); top = 3 if n >= 50 else 2
    return 5 if r >= n - top else 1 if r < c1 else 2 if r < c1 + c2 else 3 if r < c1 + c2 + c3 else 4
PTS = [0, 10, 30, 60, 85, 100]
rep = {"missing_pick": missing_pick, "prompts": []}
for i, r in B.live():
    names = B.names(i); n = len(names)
    newt = {nm: tier(k, n) for k, nm in enumerate(names)}
    old_names = [x for x in sorted(before_rank[i], key=before_rank[i].get)] if i in before_rank else []
    oldt = {nm: tier(k, len(old_names)) for k, nm in enumerate(old_names)}
    rep["prompts"].append({"i": i, "p": r["p"], "n_before": len(before.get(i, [])), "n_after": n, "added": sorted(after_add.get(i, set()) - before.get(i, set())),
                           "tiers": {nm: [oldt.get(nm), newt[nm]] for nm in names}, "daily": not B.thin(r), "joins": i in B.unthinned})
json.dump(rep, open("/tmp/lol2_report.json", "w"), ensure_ascii=False)
B.save()
for x in B.log: print(*x, sep=" | ")
print("champions with no pick rate:", missing_pick)
