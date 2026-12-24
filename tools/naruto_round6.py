"""Naruto round 6: trial prompts for review. Every answer list comes from Narutopedia data saved in raw/naruto
(infoboxes, semantic properties, jutsu users, tool and arc pages). Nothing here changes the game: it writes
/tmp/n6.json for the review page. Lists are ranked best-known first using the bank's own popularity order."""
import json, re, os, sys, collections
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
R = os.path.join(os.path.dirname(__file__), "..", "raw", "naruto")
I = json.load(open(f"{R}/infobox.json")); S = json.load(open(f"{R}/smw_all.json")); JU = json.load(open(f"{R}/jutsu_users.json"))
P = json.load(open(f"{R}/other_pages.json"))
b = Bank("naruto", "2026-12-26")
LIVE = {r["p"] for _, r in b.live()} | {r["p"] for r in b.rows}   # skip anything already asked (live or retired)

TAG = re.compile(r"\s*\((?:game|anime|movie|jutsu|novel|manga|spectator|Genin|missing-nin|Watari)\)$", re.I)
def media(n): return (I.get(n) or {}).get("media") or ""
def canon(n):   # a character seen in the manga or the anime (anime-only filler counts); game/novel/movie-only left out
    if n not in I: return True
    m = media(n); return "Manga" in m or "Anime" in m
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
def chars(**f): return [t for t, e in C.items() if all(v in e.get(k, []) for k, v in f.items()) and canon(t)]
def jutsu(**f): return [t for t, e in J.items() if all(v in e.get(k, []) for k, v in f.items())]
USES = collections.defaultdict(set)
for j, us in JU.items():
    for u in us: USES[u].add(j)
def used_by(*people): return sorted({j for p in people for j in USES.get(p, ())})
def rank(names):
    seen = dict.fromkeys(TAG.sub("", n).strip() for n in names if n)
    return sorted(seen, key=lambda n: (b.by.get(n.lower(), 10**6), n))
def fields(t, k):
    out = []
    for p in re.split(r",|\n|<br\s*/?>", (I.get(t) or {}).get(k) or ""):
        p = re.sub(r"\{\{.*?\}\}|<.*?>", "", p); p = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", p).split("~")[0].strip()
        if p: out.append(p)
    return out

OUT = []
NJU = {j: len(us) for j, us in JU.items()}
GENERIC = {"Summoning Technique", "Shadow Clone Technique", "Sensing Technique", "Tailed Beast Ball", "Chakra Transfer Technique", "Transformation Technique"}
def pick(ns, jutsu_list):
    if not jutsu_list: return next((n for n in ns[:12] if n != "Naruto Uzumaki"), ns[0])
    top = [n for n in ns[:15] if n not in GENERIC] or ns
    return min(top, key=lambda n: (NJU.get(n, 1) > 3, top.index(n)))
def add(fam, p, note, names, src, ex=None, min_n=20, jutsu_list=False, aliases=None):
    if p in LIVE: return
    ns = rank(names)
    if len(ns) < min_n: return
    new = [n for n in ns if n.lower() not in b.by]
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex or pick(ns, jutsu_list), "new": len(new), "aliases": {k: v for k, v in (aliases or {}).items() if v}})

# ---- 1. jutsu used by one character (everyone with 20+ jutsu who isn't already asked about)
SKIP = {"Lars Alexandersson", "Mecha-Naruto"}
for u, js in sorted(USES.items(), key=lambda x: -len(x[1])):
    if u in SKIP or not canon(u) or len(js) < 20: continue
    nm = TAG.sub("", u)
    add("Jutsu used by a character", f"Name a jutsu used by {nm}", f"Anything the wiki lists {nm} as using, including anime-only fights.", js, "Narutopedia jutsu pages (users field)", jutsu_list=True)

# ---- 2. jutsu used by a group
GROUPS = {
    "an Akatsuki member": chars(Affiliation="Akatsuki"),
    "a Hokage": ["Hashirama Senju", "Tobirama Senju", "Hiruzen Sarutobi", "Minato Namikaze", "Tsunade", "Kakashi Hatake", "Naruto Uzumaki"],
    "one of the Legendary Sannin": ["Jiraiya", "Tsunade", "Orochimaru"],
    "a member of the Hyūga clan": chars(Clan="Hyūga Clan"),
    "an Ōtsutsuki": chars(Clan="Ōtsutsuki Clan"),
    "the Sound Four": ["Jirōbō", "Kidōmaru", "Sakon and Ukon", "Tayuya", "Kimimaro"],
    "one of the Seven Ninja Swordsmen of the Mist": chars(Team="Seven Ninja Swordsmen of the Mist"),
    "a member of Kara": chars(Affiliation="Kara"),
    "a Hidden Sand ninja": chars(Affiliation="Sunagakure"),
    "a Hidden Cloud ninja": chars(Affiliation="Kumogakure"),
    "a Hidden Mist ninja": chars(Affiliation="Kirigakure"),
    "a Hidden Stone ninja": chars(Affiliation="Iwagakure"),
    "a tailed beast": ["Shukaku", "Matatabi", "Isobu", "Son Gokū", "Kokuō", "Saiken", "Chōmei", "Gyūki", "Kurama", "Ten-Tails"],
}
OUTSIDERS = {"Obito Uchiha", "Madara Uchiha", "Kabuto Yakushi", "Black Zetsu", "White Zetsu", "Tobi (Zetsu)", "Orochimaru", "Naruto Uzumaki", "Sasuke Uchiha"}
for g, people in GROUPS.items():
    if "ninja" in g: people = [x for x in people if x not in OUTSIDERS]
    add("Jutsu used by a group", f"Name a jutsu used by {g}", f"Any jutsu the wiki lists for at least one of them.", used_by(*people), "Narutopedia jutsu users + character affiliations", jutsu_list=True)

# ---- 3. jutsu by kind
KINDS = [("Bukijutsu", "Name a weapon technique (bukijutsu)", "Techniques built around a weapon other than a sword or shuriken: puppets, chains, staffs, fans and more."),
         ("Chakra Flow", "Name a chakra flow technique", "Running nature chakra through a blade or the body, like the Chidori Sharpened Spear or Lightning Release Chakra Mode."),
         ("Shinjutsu", "Name a divine technique (shinjutsu)", "The Ōtsutsuki's god-level techniques: Infinite Tsukuyomi, Amenominaka, Karma and more."),
         ("Fighting Style", "Name a fighting style in Naruto", "Named styles like the Strong Fist, Gentle Fist and Drunken Fist."),
         ("Chakra Absorption Techniques", "Name a chakra-absorbing technique", "Anything that drains or absorbs chakra: Samehada, Preta Path, Chakra Absorption and more."),
         ("Juinjutsu", "Name a cursed seal technique", "Cursed seals and the techniques that use them, like the Cursed Seal of Heaven."),
         ("Scientific Ninja Tool Techniques", "Name a scientific ninja tool technique", "Boruto-era gadget jutsu built on ninja tools and cartridges.")]
for k, p, note in KINDS:
    add("Jutsu by kind", p, note, jutsu(**{"Jutsu classification": k}), "Narutopedia jutsu classification", jutsu_list=True)
for rk, p in [("S", "Name an S-rank jutsu"), ("A", "Name an A-rank jutsu"), ("B", "Name a B-rank jutsu"), ("C", "Name a C-rank jutsu")]:
    add("Jutsu by rank", p, f"Jutsu the databooks rate {rk}-rank.", jutsu(**{"Jutsu rank": rk}), "Narutopedia jutsu rank (from the official databooks)", jutsu_list=True)
add("Jutsu by rank", "Name a D-rank or E-rank jutsu", "The simplest techniques the databooks rate D or E.", jutsu(**{"Jutsu rank": "D"}) + jutsu(**{"Jutsu rank": "E"}), "Narutopedia jutsu rank (from the official databooks)", jutsu_list=True)
add("Jutsu by kind", "Name a defensive jutsu", "Jutsu the wiki classes as defensive: walls, shields, barriers and more.", jutsu(**{"Jutsu class type": "Defensive"}), "Narutopedia jutsu class type", jutsu_list=True)
add("Jutsu by kind", "Name a long-range jutsu", "Jutsu the wiki lists as long range.", jutsu(**{"Jutsu range": "Long"}), "Narutopedia jutsu range", jutsu_list=True)
for kg, p in [("Magnet Release", "Name a Magnet Release jutsu"), ("Explosion Release", "Name an Explosion Release jutsu"), ("Lava Release", "Name a Lava Release jutsu"),
              ("Crystal Release", "Name a Crystal Release jutsu"), ("Ice Release", "Name an Ice Release jutsu"), ("Shikotsumyaku", "Name a Shikotsumyaku (bone) jutsu"),
              ("Kokugan", "Name a Kokugan (Momoshiki/Kinshiki eye) technique")]:
    add("Bloodline jutsu", p, f"Techniques of the {kg}.", jutsu(**{"Kekkei Genkai": kg}), "Narutopedia jutsu Kekkei Genkai field", jutsu_list=True)
add("Bloodline jutsu", "Name a Boil, Storm, Scorch, Dust, Steel or Mud Release jutsu", "The rarer advanced natures, all in one.",
    [j for k in ["Boil Release", "Storm Release", "Scorch Release", "Dust Release", "Steel Release", "Mud Release"] for j in jutsu(**{"Kekkei Genkai": k})], "Narutopedia jutsu Kekkei Genkai field", jutsu_list=True)

# ---- 4. who can use a given jutsu
add("Who can use it", "Name a sensor ninja", "Anyone the wiki classes as a sensor or shows using the Sensing Technique.",
    [u for u in JU.get("Sensing Technique", []) if canon(u)] + [t for t in I if canon(t) and any(x.startswith("Sensor Type") for x in fields(t, "classification"))], "Narutopedia classification + Sensing Technique users")
for j, p, note in [
                   ("Tailed Beast Ball", "Name a character who can use the Tailed Beast Ball", "Tailed beasts, jinchūriki and anyone else shown firing one."),
                   ("Puppet Technique", "Name a puppeteer in Naruto", "Anyone shown using the Puppet Technique."),
                   ("Water Release: Water Dragon Bullet Technique", "Name a character who can use the Water Dragon Bullet", "Anyone shown using the Water Dragon technique.")]:
    add("Who can use it", p, note, [u for u in JU.get(j, []) if canon(u)], "Narutopedia jutsu users")

# ---- 5. characters
add("Characters", "Name a Naruto character with a Kekkei Genkai", "Anyone the wiki lists with a bloodline: eyes, advanced natures, bone, Wood Release and more.",
    [t for t, e in C.items() if e.get("Kekkei Genkai") and canon(t)], "Narutopedia Kekkei Genkai field")
ADV = ["Wood Release", "Lava Release", "Magnet Release", "Ice Release", "Boil Release", "Storm Release", "Dust Release", "Explosion Release", "Steel Release", "Mud Release", "Crystal Release", "Scorch Release", "Swift Release", "Dark Release", "Typhoon Release"]
add("Characters", "Name a character with an advanced nature (Wood, Lava, Ice, Magnet, Boil…)", "Any of the combined natures: Wood, Lava, Ice, Magnet, Boil, Storm, Dust, Explosion, Steel and more.",
    [t for t, e in C.items() if set(e.get("Chakra Nature", [])) & set(ADV) and canon(t)], "Narutopedia chakra nature field")
add("Characters", "Name a character who can use Wood Release", "Hashirama, Yamato and everyone else the wiki lists.", chars(**{"Chakra Nature": "Wood Release"}), "Narutopedia chakra nature field")
BASIC = ["Fire Release", "Wind Release", "Lightning Release", "Earth Release", "Water Release"]
add("Characters", "Name a character who can use three or more of the five basic natures", "Fire, Wind, Lightning, Earth, Water: three or more of them.",
    [t for t, e in C.items() if len(set(e.get("Chakra Nature", [])) & set(BASIC)) >= 3 and canon(t)], "Narutopedia chakra nature field")
add("Characters", "Name a daimyō (feudal lord) in Naruto", "Rulers of the lands, like the Fire Daimyō.", [t for t in I if "Daimyō" in fields(t, "classification") and canon(t)], "Narutopedia classification field")
add("Characters", "Name a member of Kara", "Boruto's Kara: Isshiki, Jigen, Kashin Koji, Delta, Code, the Inners and Outers.", chars(Affiliation="Kara"), "Narutopedia affiliation field")
add("Characters", "Name a toad from Mount Myōboku", "Gamabunta, Fukasaku and the rest of the toads.", [t for t, e in C.items() if canon(t) and ("Toad" in e.get("Species", []) or ("Mount Myōboku" in e.get("Affiliation", []) and "Human" not in e.get("Species", [])))], "Narutopedia affiliation + species")
for v, el, vil in [("Hidden Cloud", "Lightning", "Kumogakure"), ("Hidden Sand", "Wind", "Sunagakure"), ("Hidden Stone", "Earth", "Iwagakure")]:
    add("Characters", f"Name a {v} ninja who uses {el} Release", f"{v} ninja with {el} Release as one of their natures.", chars(**{"Chakra Nature": f"{el} Release", "Affiliation": vil}), "Narutopedia structured data")
MINOR = {"Amegakure", "Kusagakure", "Takigakure", "Otogakure", "Hoshigakure", "Yugakure", "Yukigakure", "Yumegakure", "Ishigakure", "Uzushiogakure", "Getsugakure", "Shimogakure", "Kagerōgakure", "Tanigakure", "Nadeshiko Village", "Takumi Village"}
add("Characters", "Name a ninja from a smaller village (not one of the big five)", "Rain, Grass, Waterfall, Sound, Star, Hot Water, Snow and the other small villages.",
    [t for t, e in C.items() if canon(t) and set(e.get("Affiliation", [])) & MINOR], "Narutopedia affiliation field")
add("Characters", "Name a ninja from the Hidden Grass or Hidden Waterfall Village", "Kusagakure and Takigakure ninja (Fū, Karin, Kakuzu…).",
    [t for t, e in C.items() if canon(t) and set(e.get("Affiliation", [])) & {"Kusagakure", "Takigakure"}], "Narutopedia affiliation field")
def yes(t, k): return ((I.get(t) or {}).get(k) or "").lower() == "yes"
part1 = [t for t in I if canon(t) and not yes(t, "shippuden") and not yes(t, "boruto") and not yes(t, "boruto anime") and (I[t].get("anime debut") or I[t].get("manga debut"))]
add("Characters by debut", "Name a character who first appeared in Shippūden", "Characters whose debut was in Part II (Shippūden), not the original series or Boruto.",
    [t for t in I if canon(t) and yes(t, "shippuden")], "Narutopedia debut fields")
add("Characters by debut", "Name a character who first appeared in Boruto", "Characters whose debut was in Boruto (manga or anime).",
    [t for t in I if canon(t) and (yes(t, "boruto") or yes(t, "boruto anime")) and not yes(t, "shippuden")], "Narutopedia debut fields")
add("Characters by debut", "Name a character who first appeared in the original Naruto (Part I)", "Debuted before the time skip.", part1, "Narutopedia debut fields")
add("Characters by debut", "Name an anime-only (filler) character", "Characters who appear in the anime but never in the manga.",
    [t for t in I if "Anime" in media(t) and "Manga" not in media(t)], "Narutopedia media field")
add("Characters by debut", "Name a character who only appears in a Naruto movie", "Movie-original characters, like the villains of each film.", [t for t in I if media(t) == "Movie"], "Narutopedia media field", min_n=20)
SEASON = {"spring": ["March", "April", "May"], "summer": ["June", "July", "August"], "autumn (fall)": ["September", "October", "November"], "winter": ["December", "January", "February"]}
for s, ms in SEASON.items():
    add("Birthdays", f"Name a Naruto character born in {s}", f"Birthdays in {', '.join(ms)} (from the databooks).",
        [t for t in I if canon(t) and ((I[t].get("birthdate") or "").split(" ")[0] in ms)], "Narutopedia birthdate field (databooks)")

# ---- 6. titles and nicknames (answer is the title)
BAD = re.compile(r"^(Boss|Fukai|Naruto Uzumaki|Boruto|Grass|Ken|Hiro|Bunta|Lord|Big Brother|Old Man|Granny|Sir|Demon|Tomato)$", re.I)
titles, TAL, TOWN = [], {}, {}
def clean_t(x): return re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", x).replace(chr(39) * 3, "").strip()
for t, v in I.items():
    if not canon(t): continue
    own = set(re.findall(r"\w+", TAG.sub("", t)))
    for m in re.finditer(r"\{\{translation\|([^{}]+?)(?:\}\}|$)", v.get("other") or "", re.I):
        parts = m.group(1).split("|"); x = clean_t(parts[0])
        words = x.split()
        if "<nowiki>" in x:
            x, extra = "Number One Unpredictable Ninja", ["The Show-Off", "Noisy Ninja", "Knucklehead Ninja", "Number One Hyperactive Knucklehead Ninja", "Number One Hyperactive, Knucklehead Ninja"]
            titles.append(x); TAL[x] = extra; TOWN[x] = "Naruto Uzumaki"; continue
        if len(x) <= 3 or BAD.match(x) or len(words) < 2 or x.startswith('"'): continue
        if len(words) <= 2 and set(words) & own and not re.search(r"\b[a-z]", x) and not re.search(r"kage|Sage|Hokage", x): continue   # another personal name (Sakura Uchiha), not a title
        alts = [clean_t(q.split("=", 1)[1]) for q in parts[1:] if re.match(r"\s*(engtv|viz)\s*=", q)]
        short = " ".join(w for w in words if w not in own)          # "Copy Ninja Kakashi" also accepts "Copy Ninja"
        if short != x and len(short.split()) >= 2 and short[0].isupper(): alts.append(short)
        if x.startswith("The "): alts.append(x[4:])
        for pre in ("Konoha's ", "Leaf's ", "Hidden Leaf's "):
            if x.startswith(pre): alts.append(x[len(pre):]); alts.append(" ".join(w for w in x[len(pre):].split() if w not in own))
        titles.append(x); TAL.setdefault(x, []); TOWN.setdefault(x, TAG.sub("", t))
        TAL[x] += [a for a in alts if a and a != x and a not in TAL[x]]
for x, al in [("Legendary Sannin", ["Sannin", "The Legendary Sannin", "Three Legendary Ninja"])]:
    titles.append(x); TAL[x] = al; TOWN[x] = "Jiraiya"
add("Titles", "Name a nickname or title of a Naruto character", "Like the Yellow Flash, the Copy Ninja, the God of Shinobi or Fifth Kazekage.", titles, "Narutopedia infobox 'other names'", aliases=TAL)
OUT[-1]["owners"] = TOWN

# ---- 7. Boruto arcs, swords
bor_arcs = [t for t in P["Arcs"] if re.search(r" Arc$", t) and t not in ("Ao Arc",)] + ["Ao Arc"]
add("Story", "Name a Boruto story arc", "Arcs from the Boruto anime and manga.", [re.sub(r" \(Arc\)$", "", t) for t in bor_arcs], "Narutopedia arcs category", min_n=20)
def first_para(x): return re.sub(r"\{\{.*?\}\}", "", x, flags=re.S)[:900]
swords = [t for t, x in P["Tools"].items() if re.search(r"\bis (?:a|an|one of the)\b[^.]{0,90}\b(sword|blade|katana|tantō|greatsword|swords)\b", first_para(x), re.I)]
add("Tools", "Name a sword or blade in Naruto", "Kusanagi, Samehada, Kubikiribōchō and every other named sword.", swords, "Narutopedia tool pages")

ALLJ = list(J)
LIVEW = {m.group(1) for p_ in LIVE for m in [re.search(r"with “(\w+)” in its name", p_)] if m}
for w in ["Dragon", "Fist", "Palm", "Lion", "Wall", "Seal", "Rasengan", "Chidori", "Lotus", "Thunder", "Wave", "Snake", "Toad", "Spiral", "Heaven", "Sword", "Gate", "Bomb", "Spear",
          "Storm", "Tree", "Mist", "Fang", "Flower", "Bird", "Insect", "Puppet", "Summoning", "Wolf", "Moon", "Sun", "Star", "Thousand", "Hundred", "Demon", "God", "Sage", "Tailed"]:
    if w in LIVEW: continue
    rx = re.compile(r"(?<![A-Za-z])" + w + r"(?![a-z])")
    add("Jutsu with a word in its name", f"Name a jutsu with “{w}” in its name", f"Any jutsu whose English name has the word “{w}”.", [j for j in ALLJ if rx.search(j)], "Narutopedia jutsu list", jutsu_list=True)
for bt in ["A", "B", "O", "AB"]:
    add("Blood type", f"Name a Naruto character with blood type {bt}", f"Blood types come from the official databooks.", [t for t in I if canon(t) and (I[t].get("blood type") or "").strip() == bt], "Narutopedia blood type field (databooks)")
add("Characters", "Name a Naruto character who isn't human", "Summons, tailed beasts, Zetsu, puppets, creatures: anything the wiki doesn't list as human.",
    [t for t, e in C.items() if canon(t) and e.get("Species") and not any("Human" in x or "human" in x for x in e.get("Species"))], "Narutopedia species field")
add("Tools", "Name a ninja tool or weapon from Boruto", "Tools that first show up in Boruto: Kote, scientific ninja tools, Kāma-era gear and more.",
    [t for t, x in P["Tools"].items() if re.search(r"\|boruto(?: anime)?=Yes", x)], "Narutopedia tool pages (debut fields)")
add("Story", "Name a team or organization from Boruto", "Groups that first show up in Boruto: Kara, Team 7 (Konohamaru), Byakuya Gang and more.",
    [t for t, x in P["Teams"].items() if re.search(r"\|boruto(?: anime)?=Yes", x)], "Narutopedia team pages (debut fields)")
teams = [t for t in P["Teams"] if re.match(r"Team \d+", t)]
add("Story", "Name a numbered team in Naruto (Team 7, Team 8…)", "Any numbered squad, from Team 7 to Team 25 and beyond.", teams, "Narutopedia teams category")
EXO = {"Name a jutsu used by Hinata Hyūga": "Gentle Step Twin Lion Fists", "Name a jutsu used by Neji Hyūga": "Eight Trigrams Palms Revolving Heaven", "Name a jutsu used by Shikamaru Nara": "Shadow Imitation Technique",
       "Name a puppeteer in Naruto": "Kankurō", "Name a character who can use the Tailed Beast Ball": "Kurama",
       "Name a Naruto character with a Kekkei Genkai": "Haku", "Name a character with an advanced nature (Wood, Lava, Ice, Magnet, Boil…)": "Haku",
       "Name a character who can use three or more of the five basic natures": "Kakashi Hatake", "Name a sensor ninja": "Karin", "Name a character who first appeared in Shippūden": "Sai",
       "Name a character who first appeared in the original Naruto (Part I)": "Rock Lee", "Name a Naruto character born in autumn (fall)": "Naruto Uzumaki",
       "Name a fighting style in Naruto": "Strong Fist", "Name a jutsu used by a Hokage": "Flying Thunder God Technique", "Name a jutsu used by one of the Legendary Sannin": "Summoning Technique",
       "Name a jutsu used by an Akatsuki member": "Amaterasu", "Name a defensive jutsu": "Eight Trigrams Palms Revolving Heaven",
       "Name a toad from Mount Myōboku": "Gamabunta", "Name a sword or blade in Naruto": "Samehada",
       "Name a Magnet Release jutsu": "Iron Sand Drizzle", "Name a Lava Release jutsu": "Lava Release: Melting Apparition Technique", "Name a Boil, Storm, Scorch, Dust, Steel or Mud Release jutsu": "Dust Release: Detachment of the Primitive World Technique",
       "Name a Naruto character born in summer": "Sasuke Uchiha", "Name a jutsu with “Rasengan” in its name": "Big Ball Rasengan", "Name a Naruto character who isn't human": "Gamabunta",
       "Name a jutsu with “Tailed” in its name": "Tailed Beast Ball", "Name a jutsu with “Sage” in its name": "Sage Mode", "Name a jutsu with “Seal” in its name": "Dead Demon Consuming Seal",
       "Name a jutsu with “Dragon” in its name": "Water Release: Water Dragon Bullet Technique", "Name a jutsu with “Fang” in its name": "Fang Passing Fang", "Name a jutsu with “Snake” in its name": "Hidden Shadow Snake Hands", "Name a jutsu used by a member of the Hyūga clan": "Eight Trigrams Sixty-Four Palms"}
for o in OUT:
    x = EXO.get(o["p"])
    if x and x in o["all"]: o["ex"] = x
    elif x: print("  example not in list:", o["p"], "->", x)
json.dump(OUT, open("/tmp/n6.json", "w"), ensure_ascii=False)
print(len(OUT), "candidates")
for o in OUT: print(f"{o['n']:5} new:{o['new']:4}  {o['p']}  | ex {o['ex']} | last {o['all'][-1]}")
