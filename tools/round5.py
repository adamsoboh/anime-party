"""Round 5 candidate prompts for the review form (Naruto, One Piece, League). Only structured wiki data or wiki category lists,
never page links or name spelling. Writes /tmp/r5.json: families with prompts, answer counts, best-known and rarest answers."""
import json, re, collections, os
R = os.path.join(os.path.dirname(__file__), "..", "raw")
J = lambda f: json.load(open(os.path.join(R, f)))
def ent_rank(topic):
    """The games' own popularity order: data-<topic>.js lists answers best-known first (per kind)."""
    src = open(os.path.join(R, "..", f"data-{topic}.js")).read()
    ents = json.loads(re.search(r"window\.ENT = (\[.*?\]);", src).group(1)); rk = {}
    for i, e in enumerate(ents):
        for n in e.split("/"): rk.setdefault(n.lower(), i)
    return rk
def pop(links, topic=None):
    rk = ent_rank(topic) if topic else {}
    return lambda t: (100000 - rk[t.lower()]) * 1000 if t.lower() in rk else int(links.get(t, 0) or 0)
def fam(game, name, note, src, prompts, pf):
    ps = []
    for p, ans, *h in prompts:
        ans = sorted(set(a for a in ans if a), key=lambda a: (-pf(a), a))
        if len(ans) < 18: continue
        ps.append({"p": p, "n": len(ans), "ex": ans[:2], "last": ans[-2:][::-1], "h": h[0] if h else "", "all": ans})
    return {"game": game, "fam": name, "note": note, "kind": "new", "src": src, "ps": ps} if ps else None
out = []
# ---------------- Naruto (Narutopedia structured data) ----------------
S = J("naruto/smw_all.json"); NL = pop(J("naruto/links.json"), "naruto"); JU = J("naruto/jutsu_users.json")
def vals(x):
    o = []
    for it in x:
        if isinstance(it, str): o.append(it)
        elif isinstance(it, dict):
            for sub in it.values():
                if isinstance(sub, dict):
                    o += [i["fulltext"] for i in sub.get("item", []) if isinstance(i, dict) and i.get("fulltext")]
    return o
def where(kind, field, value): return [t for t, e in S[kind].items() if value in vals(e.get(field, []))]
users = collections.defaultdict(list)
for j, us in JU.items():
    for u in us: users[u].append(j)
live_users = {"Naruto Uzumaki", "Sasuke Uchiha", "Kakashi Hatake", "Sakura Haruno", "Madara Uchiha", "Orochimaru", "Jiraiya", "Gaara", "Obito Uchiha", "Tsunade", "Rock Lee", "Might Guy", "Itachi Uchiha", "Minato Namikaze"}
out.append(fam("Naruto", "New: Jutsu used by more characters", "Same kind as the 14 live 'jutsu used by' prompts, from each jutsu page's list of users (not page links).", "Narutopedia jutsu pages (users field)",
    [(f"Name a jutsu used by {u}", js) for u, js in sorted(users.items(), key=lambda kv: -len(kv[1])) if len(js) >= 30 and u not in live_users], NL))
CL = [("Hiden", "Name a secret clan technique (hiden)"), ("Bukijutsu", "Name a weapon technique (bukijutsu)"), ("Shurikenjutsu", "Name a shuriken or thrown-weapon technique"),
      ("Chakra Flow", "Name a chakra flow technique"), ("Shinjutsu", "Name a god-level technique (shinjutsu)"),
      ("Chakra Absorption Techniques", "Name a chakra absorption technique"), ("Juinjutsu", "Name a curse seal or curse mark technique"), ("Kekkei Genkai", "Name a Kekkei Genkai (bloodline) jutsu")]
out.append(fam("Naruto", "New: More jutsu types", "Jutsu types the game doesn't ask about yet. Live ones (taijutsu, genjutsu, sealing, Sage, forbidden, medical, space-time, clone, sword, barrier, eye, combination) aren't repeated.", "Narutopedia jutsu classification",
    [(p, where("jutsu", "Jutsu classification", c)) for c, p in CL], NL))
KG = [(["Mangekyō Sharingan"], "Name a Mangekyō Sharingan technique"), (["Rinnegan", "Rinne Sharingan"], "Name a Rinnegan technique"), (["Byakugan"], "Name a Byakugan technique"),
      (["Magnet Release"], "Name a Magnet Release jutsu"), (["Explosion Release"], "Name an Explosion Release jutsu"), (["Lava Release", "Boil Release", "Scorch Release"], "Name a Lava, Boil or Scorch Release jutsu"),
      (["Ice Release", "Crystal Release", "Storm Release"], "Name an Ice, Crystal or Storm Release jutsu")]
out.append(fam("Naruto", "New: Jutsu by bloodline (Kekkei Genkai)", "Wood Release is already live. The small releases are grouped so each prompt has 30+ answers.", "Narutopedia jutsu Kekkei Genkai field",
    [(p, sorted({t for k in ks for t in where("jutsu", "Kekkei Genkai", k)})) for ks, p in KG], NL))
out.append(fam("Naruto", "New: Yin and Yang jutsu", "The other natures are live already.", "Narutopedia jutsu nature field",
    [("Name a Yin Release jutsu", where("jutsu", "Chakra Nature", "Yin Release")), ("Name a Yang or Yin–Yang Release jutsu", sorted(set(where("jutsu", "Chakra Nature", "Yang Release") + where("jutsu", "Chakra Nature", "Yin–Yang Release"))))], NL))
noble = ["Hyūga Clan", "Nara Clan", "Akimichi Clan", "Yamanaka Clan", "Aburame Clan", "Inuzuka Clan", "Sarutobi Clan", "Senju Clan", "Uzumaki Clan"]
out.append(fam("Naruto", "New: Characters (clans, eyes)", "No single clan besides the Uchiha has 30 members, so these combine them.", "Narutopedia character data",
    [("Name a member of the Hyūga, Nara, Akimichi, Yamanaka, Aburame or Inuzuka clan", sorted({t for c in noble[:6] for t in where("chars", "Clan", c)})),
     ("Name a member of the Senju, Uzumaki or Sarutobi clan", sorted({t for c in noble[6:] for t in where("chars", "Clan", c)})),
     ("Name a character with the Mangekyō Sharingan or Rinnegan", sorted(set(where("chars", "Kekkei Genkai", "Mangekyō Sharingan") + where("chars", "Kekkei Genkai", "Rinnegan") + where("chars", "Kekkei Genkai", "Rinne Sharingan")))),
     ("Name a special jōnin (tokubetsu jōnin)", where("chars", "Ninja Rank", "Tokubetsu Jōnin"))], NL))
# ---------------- One Piece (wiki categories and infoboxes) ----------------
C = J("onepiece/catmembers.json"); OI = J("onepiece/infobox.json"); OL = pop(J("onepiece/links.json"), "onepiece")
cat = lambda k: [t for t in C.get(k, []) if "Non-Canon" not in t]
def ib(field, value):
    return [t for t, v in OI.items() if re.search(r"\b" + re.escape(value) + r"\b", re.sub(r"\(.*?\)", "", v.get(field, "") or ""))]
out.append(fam("One Piece", "New: Villains by saga", "Summit War and Wano are live already. From the wiki's antagonist lists for each saga.", "One Piece Wiki categories",
    [(f"Name a villain from the {s} Saga", cat(f"{s} Saga Antagonists")) for s in ["Arabasta", "Water 7", "Fish-Man Island", "Dressrosa", "Whole Cake Island", "Final"]], OL))
out.append(fam("One Piece", "New: Fighters and powers", "Swords, pistols and clubs are live already.", "One Piece Wiki categories",
    [("Name a One Piece character who can use Conqueror's Haki", cat("Supreme King Haki Users")), ("Name a martial artist in One Piece", cat("Martial Artists")),
     ("Name a One Piece character who fights with an axe", cat("Axemen")), ("Name a fighting style in One Piece", cat("Fighting Styles")),
     ("Name a Gifter (artificial Zoan user)", cat("Gifters")), ("Name a Paramecia Devil Fruit user", cat("Paramecia Devil Fruit Users"))], OL))
out.append(fam("One Piece", "New: Groups and roles", "From character infoboxes and wiki lists.", "One Piece Wiki categories and infoboxes",
    [("Name a king or queen in One Piece", sorted(set(cat("Kings") + ib("occupation", "King") + ib("occupation", "Queen")))), ("Name a bounty hunter in One Piece", ib("occupation", "Bounty Hunter")),
     ("Name a doctor in One Piece", ib("occupation", "Doctor")), ("Name a pet or animal companion in One Piece", cat("Pets")),
     ("Name a Beasts Pirates Headliner or Tobiroppo", sorted(set(ib("occupation", "Shinuchi") + ib("occupation", "Headliner") + ib("occupation", "Tobiroppo")))),
     ("Name a member of the Ninja-Pirate-Mink-Samurai Alliance", cat("Ninja-Pirate-Mink-Samurai Alliance")),
     ("Name a Big Mom Pirates officer (Sweet Commander, minister and more)", cat("Big Mom Pirates Officers")),
     ("Name a member of the Kid Pirates, Heart Pirates or Hawkins Pirates", sorted(set(ib("affiliation", "Kid Pirates") + ib("affiliation", "Heart Pirates") + ib("affiliation", "Hawkins Pirates")))),
     ("Name a Celestial Dragon or someone who lives in Mary Geoise", ib("residence", "Mary Geoise")), ("Name a One Piece character who lives on Hachinosu (Blackbeard's island)", ib("residence", "Hachinosu")),
     ("Name a One Piece character who lives in Water 7", ib("residence", "Water 7")), ("Name a One Piece character who lives on Amazon Lily", ib("residence", "Amazon Lily")),
     ("Name an Impel Down guard or prisoner", ib("affiliation", "Impel Down"))], OL))
# ---------------- League of Legends ----------------
LC = J("lol/catmembers.json"); LL = pop(J("lol/links.json"), "lol"); SK = J("lol/skins.json"); AB = J("lol/abilities.json"); R2 = J("lol/regions2.json")
lcat = lambda k: LC.get(k, [])
out.append(fam("League of Legends", "New: Damage and crowd control", "Stun, knock up, dash and others are live already.", "League of Legends Wiki categories",
    [("Name a champion who mostly deals magic damage (AP)", lcat("Adaptive magic champion")), ("Name a champion who mostly deals physical damage (AD)", lcat("Adaptive physical champion")),
     ("Name a champion with a root", lcat("Root champion")), ("Name a champion with a slow", lcat("Slow champion"))], LL))
ab = {c: v["abilities"] for c, v in AB.items() if v.get("abilities")}
ult = [a[-1] for a in ab.values() if len(a) >= 5]; pas = [a[0] for a in ab.values() if len(a) >= 5]
out.append(fam("League of Legends", "New: Ultimates and passives", "Ultimate = the champion's R. Passive = their innate. From each champion's ability list.", "League of Legends Wiki ability lists",
    [("Name a champion's ultimate (R) ability", ult), ("Name a champion's passive ability", pas)], LL))
out.append(fam("League of Legends", "New: Item groups", "Stat items (AP, AD, armor and so on) are live already.", "League of Legends Wiki item categories",
    [("Name a Legendary item", lcat("Legendary items")), ("Name a League item that was removed from the game", lcat("Removed items")),
     ("Name a consumable (potion, ward, elixir and more)", lcat("Consumable items")), ("Name an item with an active ability", lcat("Items with active abilities")),
     ("Name a support item", lcat("Support items")), ("Name a tank item", lcat("Tank items")), ("Name an assassin item", lcat("Assassin items")), ("Name a mage item", lcat("Mage items")),
     ("Name a marksman item", lcat("Marksman items")), ("Name a fighter item", lcat("Fighter items")), ("Name a mastery from the old mastery pages", [m for m in lcat("Removed masteries") if not re.search(r"Tree|\(\d{4}\)|Mastery|Masteries", m)])], LL))
def line(kw, word=True):
    rx = re.compile((r"\b" + re.escape(kw) + r"\b") if word else re.escape(kw), re.I)
    return sorted({s["champ"] for s in SK if s["name"] != "Original" and rx.search(s["name"]) and not re.search("Covenant", s["name"])})
out.append(fam("League of Legends", "New: Champions with a skin line", "Same kind as the live Spirit Blossom, PROJECT, winter and Worlds prompts.", "League of Legends Wiki skin lists",
    [(f"Name a champion with a {k} skin", line(k)) for k in ["Star Guardian", "High Noon", "Blood Moon", "Pool Party", "Hextech", "Cosmic", "Victorious", "Lunar"]], LL))
out.append(fam("League of Legends", "New: Piltover", "Same 'from or has been to' wording as the other regions. Targon, Ixtal and Bandle City are still under 20.", "League of Legends Wiki region pages",
    [("Name a champion who is from or has been to Piltover", R2["Piltover"]["home"] + R2["Piltover"]["related"])], LL))
out = [f for f in out if f]
json.dump(out, open("/tmp/r5.json", "w"), ensure_ascii=False, indent=0)
for f in out:
    print(f"== {f['game']} | {f['fam']}")
    for p in f["ps"]: print(f"   {p['n']:4}  {p['p']}  | top: {', '.join(p['ex'])} | rare: {', '.join(p['last'])}")
