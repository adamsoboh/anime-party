"""League of Legends bank: Data Dragon + wiki categories + skins/abilities tables -> 1,000+ prompts (min 30 answers)."""
from wikigen import *
from wikidata import Wiki
from facets import emit, art
from topics import champ_alias_ok
CATP = {"Mana champion": ("suf", "that uses Mana"), "Slow champion": ("suf", "with a slow"), "Haste champion": ("suf", "with a move speed boost"), "Dash champion": ("suf", "with a dash"),
        "Stun champion": ("suf", "with a stun"), "Knockup champion": ("suf", "with a knock up"), "Knockback champion": ("suf", "with a knockback"), "Immune champion": ("suf", "with a form of immunity"),
        "Untargetable champion": ("suf", "with a way to become untargetable"), "Execution champion": ("suf", "with an execute"), "Self Heal champion": ("suf", "with a self-heal"), "Shield champion": ("suf", "with a shield"),
        "Melee champion": ("pre", "melee"), "Ranged champion": ("pre", "ranged"), "Top champion": ("suf", "who is played Top"), "Middle champion": ("suf", "who is played Mid"), "Jungle champion": ("suf", "who is played in the Jungle"),
        "Support champion": ("suf", "who is played as a Support"), "Bottom champion": ("suf", "who is played Bottom")}
def run():
    W = Wiki("lol"); B = Bank("lol", min_answers=30)
    CM = json.load(open(os.path.join(RAW, "lol", "catmembers.json")))
    DD = json.load(open(os.path.join(RAW, "ddragon", "champion.json")))["data"]; IT = json.load(open(os.path.join(RAW, "ddragon", "item.json")))["data"]
    SK = json.load(open(os.path.join(RAW, "lol", "skins.json"))); AB = json.load(open(os.path.join(RAW, "lol", "abilities.json")))
    CH = wiki_entities(B, W, ["champions"], "champ", alias_ok=champ_alias_ok); print("champions", len(CH))
    cn = {norm(strip_paren(t)): t for t in CH}; dd = {}
    for k, v in DD.items():
        t = cn.get(norm(v["name"])) or cn.get(norm(k))
        if t: dd[t] = v
    names = {t: e["name"] for t, e in CH.items()}; atoms = []
    def add(fam, kind, text, st, prio=3): atoms.append((fam, kind, text, st, prio))
    S = lambda f: {t for t, v in dd.items() if f(v)}
    for tag in ("Assassin", "Fighter", "Mage", "Marksman", "Support", "Tank"):
        add("role", "pre", {"Marksman": "marksman", "Support": "support"}.get(tag, tag.lower()), S(lambda v, tag=tag: tag in v["tags"]), 1)
    add("role", "suf", "with two roles", S(lambda v: len(v["tags"]) == 2), 2); add("role", "suf", "with a single role", S(lambda v: len(v["tags"]) == 1), 2)
    res = collections.Counter(v["partype"] for v in dd.values())
    for r, n in res.items():
        if n >= 30 and r: add("resource", "suf", f"that uses {r}" if r != "None" else "with no resource bar", S(lambda v, r=r: v["partype"] == r), 2)
    add("resource", "suf", "with a unique resource (not Mana or Energy)", S(lambda v: v["partype"] not in ("Mana", "Energy", "None", "")), 3)
    for lo, hi, lab in ((1, 3, "easy"), (4, 6, "medium"), (7, 10, "hard")): add("difficulty", "suf", f"with {lab} difficulty in the champion list", S(lambda v, lo=lo, hi=hi: lo <= v["info"]["difficulty"] <= hi), 2)
    for th in (6, 7, 8): add("rating", "suf", f"with an attack rating of {th} or more", S(lambda v, th=th: v["info"]["attack"] >= th), 3); add("rating", "suf", f"with a magic rating of {th} or more", S(lambda v, th=th: v["info"]["magic"] >= th), 3); add("rating", "suf", f"with a defense rating of {th} or more", S(lambda v, th=th: v["info"]["defense"] >= th), 3)
    for th in (325, 330, 335, 340, 345, 350): add("stats", "suf", f"with {th} base movement speed" + (" or more" if th > 325 else " or less"), S(lambda v, th=th: v["stats"]["movespeed"] >= th if th > 325 else v["stats"]["movespeed"] <= th), 3)
    for th in (125, 175, 300, 500, 550, 600): add("stats", "suf", f"with {th} attack range" + (" or more" if th >= 500 else " or less"), S(lambda v, th=th: v["stats"]["attackrange"] >= th if th >= 500 else v["stats"]["attackrange"] <= th), 3)
    for th in (580, 600, 620, 640): add("stats", "suf", f"with {th} base health or more", S(lambda v, th=th: v["stats"]["hp"] >= th), 3)
    for th in (60, 62, 64): add("stats", "suf", f"with {th} base attack damage or more", S(lambda v, th=th: v["stats"]["attackdamage"] >= th), 3)
    for th in (25, 30, 35): add("stats", "suf", f"with {th} base armor or more", S(lambda v, th=th: v["stats"]["armor"] >= th), 3)
    # release year from the first skin's date
    rel = {}
    for s in SK:
        if s["name"] == "Original" and s.get("release"): rel[s["champ"]] = s["release"][:4]
    for y in range(2009, 2027): add("release", "suf", f"released in {y}", {t for t in CH if rel.get(strip_paren(t)) == str(y)}, 2)
    for d in (2009, 2012, 2015, 2018, 2021): add("release", "suf", f"released from {d} to {d + 2}", {t for t in CH if rel.get(strip_paren(t)) and d <= int(rel[strip_paren(t)]) <= d + 2}, 2)
    # wiki categories
    chs = set(CH)
    for cat, (kd, tx) in CATP.items():
        st = chs & set(CM.get(cat, []))
        if len(st) >= 30: add("ability category", kd, tx, st, 1 if kd == "pre" else 2)
    letter_atoms(add, names, "name letters", "whose name starts with")
    for name, st in link_hubs(W, list(CH), 30, maxn=200, skip=["League of Legends", "Champion"]).items(): add("connected to", "suf", f"connected to {name}", st, 3)
    def fmt(pre, suf):
        if pre and suf: return f"Name {art(pre)} {pre} League of Legends champion {suf}"
        if pre: return f"Name {art(pre)} {pre} League of Legends champion"
        return f"Name a League of Legends champion {suf}"
    fam = {k: "lol champ " + k for k in {a[0] for a in atoms}}
    B.prompt("Name a League of Legends champion", "Every champion counts, from Ahri to the newest releases.", list(CH.values()), "champ", g="lol:champ", c=1, prio=0)
    n = emit(B, atoms, CH, "champ", fmt, {"connected to": "Based on links between champion pages on the wiki."}, fam, room=500, seed=2, c=1)
    print("champion prompts", n)
    for q_, n_, st in (("Name a League of Legends champion that is hard to play", "Champions rated 7 to 10 for difficulty.", S(lambda v: v["info"]["difficulty"] >= 7)),
                       ("Name a League of Legends champion that is easy to play", "Champions rated 1 to 3 for difficulty.", S(lambda v: v["info"]["difficulty"] <= 3))):
        print("  lol named", len(st), q_); B.prompt(q_, n_, [CH[t] for t in st if t in CH], "champ", g="lol:champ casual", c=1, prio=1, nogate=True, nodup=True, min_answers=20)
    # skin-theme champion prompts ("a champion with a Christmas skin"): every champion with at least one skin of the theme
    cnrm = {norm(strip_paren(t)): t for t in CH}
    for q_, rx in (("Name a League of Legends champion with a Christmas or winter skin", r"snow|winter|santa|christmas|snowdown|reindeer|gingerbread|frost|yule|krampus|polar"),
                   ("Name a League of Legends champion with a Worlds Championship skin", r"worlds|championship|\bT1\b|SKT|FPX|DRX|EDG|Damwon|DWG|Samsung|Gen\.?G|JD Gaming|JDG"),
                   ("Name a League of Legends champion with a Spirit Blossom skin", r"spirit blossom"), ("Name a League of Legends champion with a Star Guardian skin", r"star guardian"),
                   ("Name a League of Legends champion with a Pool Party skin", r"pool party"), ("Name a League of Legends champion with a Arcade skin", r"arcade"),
                   ("Name a League of Legends champion with a Project skin", r"^project"), ("Name a League of Legends champion with a Dark Star skin", r"dark star"),
                   ("Name a League of Legends champion with a PROJECT or cyber skin", r"^project|cyber|neon")):
        cs = {cnrm[norm(x["champ"])] for x in SK if re.search(rx_ := q_ and rx, x["name"], re.I) and x["name"] != "Original" and norm(x["champ"]) in cnrm}
        B.prompt(q_, "Any champion with at least one skin in the theme counts.", [CH[t] for t in cs if t in CH], "champ", g="lol:champ theme", c=1, prio=1, nogate=True)
    # ---- skins ----
    role_of = {strip_paren(t): [x.lower() for x in v["tags"]] for t, v in dd.items()}
    SE = {}; srow = {}
    for s in SK:
        if s["name"] == "Original" or s["avail"] in ("Canceled", "Upcoming"): continue
        nm = f'{s["name"]} {s["champ"]}'; rare = {"Legacy": 0.5, "Rare": 0.1, "Limited": 0.1, "Removed": 0.1}.get(s["avail"], 1)
        champ_t = cn.get(norm(s["champ"])); csc = CH[champ_t]["score"] if champ_t in CH else 0
        e = B.entity("skin", nm, [f'{s["champ"]} {s["name"]}'], csc * rare + (1 if s["avail"] == "Available" else 0))
        if e: SE[nm] = e; srow[nm] = s
    sat = []
    def sadd(fam_, kind, text, st, prio=3): sat.append((fam_, kind, text, st, prio))
    SS = lambda f: {k for k, s in srow.items() if f(s)}
    lines = collections.Counter(s["name"] for s in srow.values())
    for ln, n in lines.items():
        if n >= 30: sadd("skin line", "suf", f"from the {ln} line", SS(lambda s, ln=ln: s["name"] == ln), 1)
    for av in ("Available", "Legacy", "Limited", "Rare", "Removed"): sadd("skin availability", "suf", f"that is {av.lower()}" if av != "Available" else "that is currently available", SS(lambda s, av=av: s["avail"] == av), 2)
    for y in range(2010, 2027): sadd("skin year", "suf", f"released in {y}", SS(lambda s, y=y: (s.get("release") or "")[:4] == str(y)), 2)
    for c_ in sorted({s.get("cost") for s in srow.values() if str(s.get("cost") or "").isdigit()}, key=lambda x: int(x) if str(x).isdigit() else 0):
        sadd("skin price", "suf", f"that costs {c_} RP", SS(lambda s, c_=c_: s.get("cost") == c_), 2)
    for tag in ("Assassin", "Fighter", "Mage", "Marksman", "Support", "Tank"): sadd("skin role", "pre", f"{tag.lower()}", SS(lambda s, tag=tag: tag.lower() in role_of.get(s["champ"], [])), 2)
    SN = {k: k for k in srow}
    wc = collections.Counter(w for s in srow.values() for w in set(re.findall(r"[a-z]{3,}", s["name"].lower())))
    for w, n in wc.most_common(120):
        if n >= 30: sadd("skin words", "suf", f"with “{w.title()}” in its name", SS(lambda s, w=w: w in s["name"].lower()), 3)
    letter_atoms(sadd, {k: k for k in srow}, "skin letters", "whose name starts with", ends=True, lens=False, extra=False)
    B.prompt("Name a League of Legends skin", "Skins are named as the skin line plus the champion.", list(SE.values()), "skin", g="lol:skin", prio=0)
    sfmt = lambda pre, suf: (f"Name {art(pre)} {pre}-champion League of Legends skin {suf}" if pre and suf else f"Name {art(pre)} {pre}-champion League of Legends skin" if pre else f"Name a League of Legends skin {suf}")
    n = emit(B, sat, SE, "skin", sfmt, {}, {k: k for k in {a[0] for a in sat}}, room=250, seed=5)
    print("skin prompts", n)
    # ---- abilities ----
    AE = {}; arole = {}
    for champ, d in AB.items():
        for a in d["abilities"]:
            e = B.entity("ability", a, [], CH[cn[norm(champ)]]["score"] if norm(champ) in cn and cn[norm(champ)] in CH else 0)
            if e: AE[(champ, a)] = e; arole[(champ, a)] = role_of.get(champ, [])
    AEu = list({id(e): e for e in AE.values()}.values())
    aat = []
    def aadd(fam_, kind, text, st, prio=3): aat.append((fam_, kind, text, st, prio))
    for tag in ("Assassin", "Fighter", "Mage", "Marksman", "Support", "Tank"): aadd("ability role", "pre", f"{tag.lower()}-champion", {k for k, r in arole.items() if tag.lower() in r}, 2)
    wc = collections.Counter(w for (c_, a) in AE for w in set(re.findall(r"[a-z]{3,}", a.lower())))
    for w, n in wc.most_common(100):
        if n >= 30 and w not in ("the", "and"): aadd("ability words", "suf", f"with “{w.title()}” in its name", {k for k in AE if w in k[1].lower()}, 3)
    letter_atoms(aadd, {k: k[1] for k in AE}, "ability letters", "whose name starts with", ends=True, lens=False, extra=False)
    B.prompt("Name a League of Legends champion ability", "Passives, Q, W, E and R, plus the transformed versions.", AEu, "ability", g="lol:ability", prio=0)
    afmt = lambda pre, suf: f"Name a {pre} ability {suf}".replace("Name a -champion", "") if False else (f"Name an ability of {art(pre)} {pre} {suf}" if False else (f"Name {art(pre)} {pre} League of Legends ability" if pre and not suf else f"Name a League of Legends ability {suf}" if suf and not pre else f"Name {art(pre)} {pre} League of Legends ability {suf}"))
    n = emit(B, aat, AE, "ability", afmt, {}, {k: k for k in {a[0] for a in aat}}, room=80, seed=8)
    print("ability prompts", n)
    # ---- items (wiki names; Data Dragon facets where the item still exists) ----
    IE = wiki_entities(B, W, ["items"], "item"); dn = {}
    for iid, v in IT.items():
        if v.get("gold", {}).get("purchasable") and v.get("maps", {}).get("11"): dn.setdefault(norm(v["name"]), v)
    iat = []
    def iadd(fam_, kind, text, st, prio=3): iat.append((fam_, kind, text, st, prio))
    D = {t: dn.get(norm(strip_paren(t))) for t in IE}; have = {t for t, v in D.items() if v}
    IS = lambda f: {t for t in have if f(D[t])}
    TAGP = {"Damage": "that gives attack damage", "SpellDamage": "that gives ability power", "Armor": "that gives armor", "SpellBlock": "that gives magic resistance", "Health": "that gives health", "Mana": "that gives mana",
            "CriticalStrike": "that gives critical strike chance", "AttackSpeed": "that gives attack speed", "LifeSteal": "that gives life steal", "SpellVamp": "that gives omnivamp or spell vamp", "Boots": "that is boots",
            "Consumable": "that is a consumable", "Lane": "that is for the laning phase", "Jungle": "that is for jungling", "CooldownReduction": "that gives ability haste", "AbilityHaste": "that gives ability haste", "NonbootsMovement": "that gives movement speed (not boots)",
            "ArmorPenetration": "that gives armor penetration", "MagicPenetration": "that gives magic penetration", "HealthRegen": "that gives health regeneration", "ManaRegen": "that gives mana regeneration", "OnHit": "with on-hit effects", "Active": "with an active effect",
            "Tenacity": "that gives tenacity", "SpellBlock ": "", "GoldPer": "that gives gold", "Vision": "that helps with vision", "Stealth": "that gives stealth", "Slow": "that slows enemies", "Aura": "with an aura", "Trinket": "that is a trinket"}
    for tg, tx in TAGP.items():
        if tx: iadd("item stat", "suf", tx, IS(lambda v, tg=tg: tg in v.get("tags", [])), 2)
    for lo, hi in ((0, 500), (300, 800), (800, 1300), (1300, 2000), (2000, 2600), (2600, 3200), (3000, 9999), (500, 1100)): iadd("item cost", "suf", f"that costs {lo} to {hi} gold" if hi < 9999 else f"that costs {lo} gold or more", IS(lambda v, lo=lo, hi=hi: lo <= v["gold"]["total"] <= hi), 2)
    iadd("item tier", "suf", "that is a starter or basic item", IS(lambda v: not v.get("from") and bool(v.get("into"))), 2); iadd("item tier", "suf", "that is a completed item (builds into nothing)", IS(lambda v: not v.get("into") and bool(v.get("from"))), 2)
    iadd("item tier", "suf", "that builds from other items", IS(lambda v: bool(v.get("from"))), 2); iadd("item tier", "suf", "that builds into other items", IS(lambda v: bool(v.get("into"))), 2)
    iadd("item tier", "suf", "that is sold for 1000 gold or less", IS(lambda v: v["gold"]["total"] <= 1000), 3)
    INn = {t: e["name"] for t, e in IE.items()}
    letter_atoms(iadd, INn, "item letters", "whose name starts with", ends=True, lens=False, extra=False)
    wc = collections.Counter(w for n_ in INn.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
    for w, n in wc.most_common(80):
        if n >= 30 and w not in ("the", "and", "of"): iadd("item words", "suf", f"with “{w.title()}” in its name", {t for t, n_ in INn.items() if w in n_.lower()}, 3)
    for name, st in link_hubs(W, list(IE), 30, maxn=80).items(): iadd("item connected", "suf", f"connected to {name}", st, 3)
    B.prompt("Name a League of Legends item (current or past)", "Items from every era of the game.", list(IE.values()), "item", g="lol:item", prio=0)
    n = emit(B, iat, IE, "item", lambda pre, suf: f"Name a League of Legends item {suf}", {}, {k: k for k in {a[0] for a in iat}}, room=0)
    print("item prompts", n)

    # ---- TFT / LoR (separate wiki namespaces) and pro players ----
    NS = json.load(open(os.path.join(RAW, "lol", "nscats.json")))
    strip_ns = lambda t: t.split(":", 1)[1] if ":" in t else t
    def ns_kind(label, noun, base_cats, kind, facets, room, letters_on=True, fam="lol:" + "x"):
        base = []
        for c in base_cats: base += NS.get(c, [])
        base = [t for t in dict.fromkeys(base) if not re.search(r"/|Emblem$|^TFT:Set |Patch", t)]
        if len(base) < 40: print("skip", label, len(base)); return
        cnt = collections.Counter(t for v in NS.values() for t in set(v))
        ents = {}
        for t in base:
            e = B.entity(kind, strip_ns(t), [], cnt[t] + len(strip_ns(t)) * 1e-4)
            if e: ents[t] = e
        names = {t: strip_ns(t) for t in ents}; at = []
        ad = lambda f_, k_, tx, st, pr=3: at.append((f_, k_, tx, st & set(ents), pr))
        for cat, (kd, tx) in facets.items():
            ad(kind + " category", kd, tx, set(NS.get(cat, [])), 2)
        if letters_on: letter_atoms(ad, names, kind + " letters", "whose name starts with", ends=True, lens=True, extra=True)
        wc = collections.Counter(w for n_ in names.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
        for w, n in wc.most_common(60):
            if n >= 30 and w not in ("the", "and", "of"): ad(kind + " words", "suf", f"with “{w.title()}” in its name", {t for t, n_ in names.items() if w in n_.lower()}, 3)
        B.prompt(f"Name {noun}", label, list(ents.values()), kind, g="lol:" + kind, prio=0)
        fm = {a[0]: "lol:" + a[0] for a in at}
        n = emit(B, at, ents, kind, lambda pre, suf, noun=noun: f"Name {noun} {suf}", {}, fm, room=room, seed=11)
        print(kind, "prompts", n)
    sets_ = {f"TFT Set {i}": ("suf", f"that appeared in TFT Set {i}") for i in range(1, 20)}
    ns_kind("Units across every set of Teamfight Tactics.", "a Teamfight Tactics champion", ["TFT champions"], "tftchamp", {**sets_, "TFT champion with starting mana": ("suf", "that has starting mana")}, 120)
    ns_kind("Traits across every TFT set.", "a Teamfight Tactics trait", ["TFT traits"], "tfttrait", {**sets_}, 60)
    ns_kind("Items, components, emblems and artifacts from TFT.", "a Teamfight Tactics item", ["TFT items"], "tftitem", {**sets_, "TFT craftable emblem": ("suf", "that is a craftable emblem")}, 80)
    ns_kind("Augments from every TFT set.", "a Teamfight Tactics augment", ["TFT augments"], "tftaug", {**sets_, **{f"TFT Set {i} augments": ("suf", f"from TFT Set {i}") for i in range(1, 20)}}, 80)
    lor = {c: ("suf", f"from {c[4:]}") for c in ("LoR Demacia", "LoR Noxus", "LoR Ionia", "LoR Freljord", "LoR Shurima", "LoR Targon", "LoR Bandle City", "LoR Bilgewater", "LoR Shadow Isles", "LoR Piltover and Zaun")}
    lor.update({f"LoR Set {i}": ("suf", f"from Legends of Runeterra Set {i}") for i in range(1, 10)})
    lor.update({"LoR Common": ("suf", "with Common rarity"), "LoR Rare": ("suf", "with Rare rarity"), "LoR Epic": ("suf", "with Epic rarity"), "LoR Champions": ("suf", "that is a champion card"),
                "LoR Units": ("suf", "that is a unit"), "LoR Followers": ("suf", "that is a follower"), "LoR Spells": ("suf", "that is a spell"), "LoR Landmarks": ("suf", "that is a landmark")})
    ns_kind("Cards from Legends of Runeterra.", "a Legends of Runeterra card", ["LoR Units", "LoR Spells", "LoR Landmarks", "LoR Equipments"], "lorcard", lor, 150)
    PR = json.load(open(os.path.join(RAW, "lol", "pros.json")))
    P = {k: v for k, v in PR.items() if v["games"] >= 1}
    PE = {}
    for k, v in P.items():
        e = B.entity("pro", v["ID"] if v.get("ID") else k, [k] if k != v.get("ID") else [], v["games"])
        if e: PE[k] = e
    pat = []
    padd = lambda f_, k_, tx, st, pr=3: pat.append((f_, k_, tx, st, pr))
    for fld, fam_, lab in (("country", "pro country", "from {}"), ("role", "pro role", "who plays {}"), ("res", "pro region", "from the {} region"), ("team", "pro team", "who played for {}")):
        for val, n in collections.Counter(v[fld] for v in P.values() if v[fld]).items():
            if n >= 30: padd(fam_, "suf", lab.format(val), {k for k, v in P.items() if v[fld] == val}, 2)
    padd("pro status", "pre", "retired", {k for k, v in P.items() if v["retired"]}, 2); padd("pro status", "pre", "active", {k for k, v in P.items() if not v["retired"]}, 2)
    for th in (50, 200, 500): padd("pro games", "suf", f"with {th} or more tracked pro games", {k for k, v in P.items() if v["games"] >= th} , 3)
    letter_atoms(padd, {k: (v.get("ID") or k) for k, v in P.items()}, "pro letters", "whose name starts with", ends=True, lens=True, extra=True)
    B.prompt("Name a professional League of Legends player", "Pros from every region, past and present (from Leaguepedia's tournament data).", list(PE.values()), "pro", g="lol:pro", prio=0)
    pf = lambda pre, suf: f"Name {art(pre)} {pre} professional League of Legends player {suf}" if pre and suf else f"Name {art(pre)} {pre} professional League of Legends player" if pre else f"Name a professional League of Legends player {suf}"
    n = emit(B, pat, PE, "pro", pf, {}, {k: k for k in {a[0] for a in pat}}, room=120, seed=13)
    print("pro prompts", n)
    # ---- the other wiki sets ----
    for p_, n_, keys, kind in (("Name a League of Legends rune", "Keystones, runes and old rune pages.", ["runes"], "rune"), ("Name a summoner spell, rune or mastery", "Everything you can pick before a game.", ["summoners", "runes"], "rune"),
            ("Name a place in Runeterra", "Regions, cities and landmarks.", ["places"], "place"), ("Name a species or race in Runeterra", "Yordles, Vastayans and more.", ["species"], "species"), ("Name a League of Legends term", "Gameplay terms and slang.", ["terms"], "term"),
            ("Name a Riot Games employee", "Developers, writers and artists.", ["staff"], "staff"), ("Name a jungle monster or neutral objective", "Camps, dragons and objectives.", ["monsters"], "monster")):
        ents = wiki_entities(B, W, keys, "wk:" + kind)
        B.prompt(p_, n_, list(ents.values()), "wk:" + kind, g="lol:" + kind, prio=0)
        if len(ents) >= 60:
            nm = {t: e["name"] for t, e in ents.items()}; la = []
            letter_atoms(lambda f_, k_, tx, st, pr=3: la.append((f_, k_, tx, st, pr)), nm, "wk letters", "whose name starts with", ends=False, lens=False, extra=False)
            emit(B, la, ents, "wk:" + kind, lambda pre, suf, p_=p_: f"{p_} {suf}", {}, {"wk letters": "lol:" + kind}, room=0)

    # ---- mixed pool: anything from the League universe, by name shape ----
    W8 = {"champ": 1.0, "item": .6, "skin": .5, "ability": .5, "tftchamp": .7, "lorcard": .35, "pro": .5, "tfttrait": .4, "tftitem": .3, "tftaug": .3, "wk:place": .6, "wk:species": .5, "wk:term": .5, "wk:monster": .5, "rune": .5}
    bykind = collections.defaultdict(list)
    for (kd, _), e in list(B.ents.items()):
        if kd in W8: bykind[kd].append(e)
    MX, mnames = {}, {}
    GRP = {"champ": 0, "skin": 0, "ability": 0, "item": 1, "rune": 1, "tftitem": 1, "tftaug": 1, "tftchamp": 2, "tfttrait": 2, "lorcard": 2, "pro": 3, "wk:place": 4, "wk:species": 4, "wk:term": 4, "wk:monster": 4}
    GN = ["League of Legends champion, skin or ability", "League of Legends item, rune or augment", "TFT or Legends of Runeterra unit, trait or card", "League of Legends pro player or champion", "Runeterra place, species, monster or term"]
    gset = collections.defaultdict(set)
    for kd, es in bykind.items():
        es.sort(key=lambda e: -e["score"])
        for i, e in enumerate(es):
            me = B.entity("mix", e["name"], e["al"][:3], W8[kd] * (1 - i / len(es)) + 1e-6 * len(es))
            if me and me["name"] not in mnames: MX[me["name"]] = me; mnames[me["name"]] = me["name"]
            if me: gset[GRP[kd]].add(me["name"])
            if kd == "champ" and me: gset[3].add(me["name"])
    print("mixed pool", len(MX))
    mat = []
    madd = lambda f_, k_, tx, st, pr=3: mat.append((f_, k_, tx, st, pr))
    letter_atoms(madd, mnames, "mix letters", "whose name starts with", ends=True, lens=True, extra=True)
    wc = collections.Counter(w for n_ in mnames.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
    for w, n in wc.most_common(300):
        if n >= 30 and w not in ("the", "and", "of"): madd("mix words", "suf", f"with “{w.title()}” in its name", {k for k, n_ in mnames.items() if w in n_.lower()}, 3)
    for k_ in ("King", "Dark", "Blood", "Star", "Shadow", "Dragon", "Soul", "Storm", "Fire"): pass
    for gi, gs in gset.items():
        if len(gs) >= 30: madd("mix group", "pre", GN[gi], gs, 1)
    B.prompt("Name anything from the League of Legends universe", "A champion, skin, item, ability, card, pro player, place or term.", list(MX.values()), "mix", g="lol:mix", prio=0)
    mf = lambda pre, suf: (f"Name a {pre} {suf}" if pre and suf else f"Name a {pre}" if pre else f"Name something from the League of Legends universe {suf}")
    n = emit(B, mat, MX, "mix", mf, {"mix letters": "Champions, skins, abilities, items, cards, places, pro players and more all count."}, {k: k for k in {a[0] for a in mat}}, room=400, seed=21)
    print("mix prompts", n)
    for p_ in ("Name a League of Legends pro player", "Name a League of Legends term or slang", "Name a League of Legends skin line", "Name a male champion", "Name a female champion"):
        if p_ in B.hand: B.add_hand(p_, c=1 if "pro" in p_ or "male" in p_ else 0)
    return B
if __name__ == "__main__":
    B = run(); B.write(max_prompts=1500)
