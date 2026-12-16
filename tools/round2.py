"""Round-two question types (from the owner's ratings), applied to a Bank just before it is curated and written.
Everything here comes from files in raw/ (wiki categories, infoboxes, PokeAPI); nothing is typed in from memory except short ranking hints."""
import re, json, os
from common import *

def load(rel, default=None):
    fp = os.path.join(RAW, rel)
    return json.load(open(fp)) if os.path.exists(fp) else default

def drop(B, rx, why="round two"):
    keep = []
    for c in B.cands:
        if re.search(rx, c["p"]): B.dropped.append((c["p"], why))
        else: keep.append(c)
    B.cands = keep

def note(B, rx, text):
    n = 0
    for c in B.cands:
        if re.search(rx, c["p"]): c["n"] = text; n += 1
    return n

def find(B, kinds, name):
    k = norm(name)
    for kind in kinds:
        e = B.ents.get((kind, k))
        if e: return e
    return None

def clean_title(t):
    t = re.sub(r"\s*\([^)]*\)\s*$", "", t).strip()
    return t

def prompt_ents(B, kind, names, score_kinds=("wk:char",)):
    """Entities for a list of wiki titles: reuses an existing entity (and its popularity) when there is one."""
    out = {}
    for t in names:
        nm = clean_title(t)
        if not nm or norm(nm) in out: continue
        e = find(B, score_kinds, nm) or find(B, (kind,), nm) or B.entity(kind, nm, score=0.001)
        if e: out[norm(nm)] = e
    return list(out.values())

# ---------------------------------------------------------------- Pokémon
LEARN_OK = {"Surf", "Fly", "Cut", "Strength", "Flamethrower", "Thunderbolt", "Ice Beam", "Earthquake", "Psychic", "Hyper Beam", "Quick Attack", "Fire Blast", "Thunder", "Blizzard", "Solar Beam",
            "Dig", "Rock Smash", "Waterfall", "Flash", "Teleport", "Hydro Pump", "Swords Dance", "Protect", "Substitute", "Rest", "Double Team", "Toxic", "Body Slam", "Dragon Claw", "Shadow Ball",
            "Bite", "Scratch", "Ember", "Vine Whip", "Water Gun", "Confusion", "Tackle", "Thunder Wave", "Splash", "Growl", "Sleep Powder", "Mega Punch", "Fire Punch", "Thunder Punch", "Ice Punch"}
ABIL_OK = {"Levitate": "Gastly or Koffing", "Intimidate": "Gyarados or Arcanine", "Static": "Pikachu or Voltorb", "Overgrow": "Bulbasaur or Chikorita", "Blaze": "Charmander or Cyndaquil",
           "Torrent": "Squirtle or Totodile", "Swift Swim": "Goldeen or Horsea", "Sturdy": "Geodude or Onix", "Chlorophyll": "Oddish or Bellsprout", "Synchronize": "Abra or Espeon"}
EVIL = ["Team Rocket", "Team Aqua", "Team Magma", "Team Galactic", "Team Plasma"]
GAME_SKIP = re.compile(r"Announcer|Pokémon Green|Demo|Special|\(series\)|TCG Online|Camp |Breeder|^Games$|Play! Pok|Record mixing|^P PKMN|Pocket Monsters|Trading Card Game Pocket|Tretta|Pokémon mini|Minigame", re.I)
GAME_FIRST = ["Pokémon Red", "Pokémon Blue", "Pokémon Yellow", "Pokémon Gold", "Pokémon Silver", "Pokémon Crystal", "Pokémon Ruby", "Pokémon Sapphire", "Pokémon Emerald", "Pokémon FireRed",
              "Pokémon LeafGreen", "Pokémon Diamond", "Pokémon Pearl", "Pokémon Platinum", "Pokémon HeartGold", "Pokémon SoulSilver", "Pokémon Black", "Pokémon White", "Pokémon X", "Pokémon Y",
              "Pokémon Sun", "Pokémon Moon", "Pokémon Sword", "Pokémon Shield", "Pokémon Scarlet", "Pokémon Violet", "Pokémon GO", "Pokémon Snap", "Pokémon Stadium", "Pokémon Mystery Dungeon"]
def pokemon(B):
    drop(B, r"can learn (?!(?:%s)$)|^Name an? \w+ Pokémon that can learn" % "|".join(re.escape(m) for m in LEARN_OK))
    keep = []
    for c in B.cands:
        m = re.match(r"^Name a Pokémon that can have the ability (.+)$", c["p"])
        if m:
            if m.group(1) not in ABIL_OK: B.dropped.append((c["p"], "obscure ability")); continue
            c["p"] = f"Name a Pokémon with the ability {m.group(1)}"; c["n"] = f"Including Hidden Abilities, like {ABIL_OK[m.group(1)]}."
        keep.append(c)
    B.cands = keep
    note(B, r"^Name a Pokémon that has wings$", "Anything bird-like or winged, such as Pidgey or Butterfree.")
    # evil teams from any medium
    cats = {}
    for t in EVIL:
        cats[t] = load(f"cat-pokemon-{t}.json", [])
    names = [x for t in EVIL for x in cats[t]]
    notmember = set(norm(clean_title(x)) for c in ("Gym Leaders", "Elite Fours") for x in load(f"cat-pokemon-{c}.json", []))
    ents = prompt_ents(B, "wk:char", [n for n in names if not re.match(r"^(Agent|Grunt|Executive|Boss|Admin|Scientist)s?$", n) and "Team " not in n and "'s " not in n and "’s " not in n and norm(clean_title(n)) not in notmember])
    print("  evil team members", len(ents))
    B.prompt("Name a member of Team Rocket or another evil team", "Villain teams from the games, anime and manga: Rocket, Aqua, Magma, Galactic and Plasma.", ents, "wk:char", g="pk:wiki team", prio=0, nodup=True, min_answers=20, nogate=True)
    # games, spin-offs included
    gc = load("pokemon/game_cats.json", {})
    titles = []
    for cat, mem in gc.items():
        if cat in ("Game characters", "Game locations", "Game mechanics", "Minigames", "Games"): continue
        titles += mem
    seen, items = {}, []
    for t in titles:
        if GAME_SKIP.search(t): continue
        for part in re.split(r" and (?=Pok)", t):
            part = re.sub(r"\s*\((?:video game|game)\)$", "", part.strip())
            if not part.startswith("Pokémon") and not re.match(r"^(Hey You, Pikachu|PokéPark|Detective Pikachu|New Pokémon Snap|Pokkén)", part): continue
            short = part.replace(" Version", "").replace(": ", ": ")
            if norm(short) in seen: continue
            seen[norm(short)] = 1; items.append((short, part))
    ents = []
    for short, part in items:
        al = [part, re.sub(r"^Pokémon ", "", short)] if short.startswith("Pokémon ") else [part]
        rank = next((i for i, g in enumerate(GAME_FIRST) if short == g or short.startswith(g)), 99)
        ents.append(B.entity("pk:game", short, al, score=100 - rank if rank < 99 else 0.001))
    print("  games", len(ents))
    B.prompt("Name a Pokémon video game", "Main series and spin-offs, from Red and Blue to the latest.", ents, "pk:game", g="pk:wiki game", prio=0, nodup=True, min_answers=20, nogate=True)
    drop(B, r"^Name a Team Rocket member$")
    # cap the move-learn family to what survived the allow-list; keep type-matchup prompts first
    return B

# ---------------------------------------------------------------- other games (filled in below)
SPOIL_SAFE = "May spoil! Easy ones to think of: the First Hokage, Naruto’s parents."
def naruto(B):
    drop(B, r"Boruto", "Boruto is not a focus")
    drop(B, r"connected to (?:Sharingan|Byakugan)$", "replaced by the confirmed lists")
    drop(B, r"^Name a jutsu used by |^Name a Naruto character who uses ", "link-based, replaced by the wiki's user data")
    note(B, r"^Name a Naruto term$", "Words and ideas from the Naruto world, like ranks, abilities and organizations. Not people or places.")
    ju = load("naruto/jutsu_users.json", {})
    byu = {}
    for j, us in ju.items():
        for u in us: byu.setdefault(u, set()).add(j)
    for u in ("Naruto Uzumaki", "Sasuke Uchiha", "Kakashi Hatake", "Sakura Haruno", "Itachi Uchiha", "Madara Uchiha", "Orochimaru", "Jiraiya", "Gaara", "Minato Namikaze", "Obito Uchiha", "Tsunade", "Rock Lee", "Might Guy"):
        ents = [e for e in (find(B, ("jutsu",), j) for j in byu.get(u, ())) if e]
        B.prompt(f"Name a jutsu used by {u}", f"Techniques the wiki lists {u.split()[0] if u not in ('Might Guy', 'Rock Lee') else u} as using, in the anime or manga.", ents, "jutsu", g="jutsu by user", prio=0, nodup=True, min_answers=20, nogate=True)
        print("  jutsu by", u, len(ents))
    drop(B, r"^Name a deceased Naruto character (classified|who can|who is|from|whose|with)", "too narrow")
    for c in B.cands:
        if "whose name has 1 word" in c["p"]:
            c["p"] = "Name a Naruto character known by a single name"; c["n"] = "No family name given, like Akamaru or Kurama."
        m = re.search(r"connected to (.+)$", c["p"])
        if m: c["n"] = f"“Connected” means they fought, worked with, taught, belong to or are related to {m.group(1)} (from the wiki)."
        if re.search(r"(deceased|died)\b", c["p"]): c["n"] = SPOIL_SAFE
    # confirmed lists from the wiki's own structured data (Semantic MediaWiki: Ninja Rank and Kekkei Genkai properties)
    smw = load("naruto/smw.json", {})
    def kgs(v): return {x["Page"]["item"][0]["fulltext"] for x in v["kg"] if isinstance(x, dict) and x.get("Page", {}).get("item")}
    def ch(titles): return [e for e in (find(B, ("char",), t) for t in titles) if e]
    sets = (("Name a Naruto jonin", "Anyone the wiki lists at jōnin or tokubetsu jōnin rank, like Kakashi.", [t for t, v in smw.items() if {"Jōnin", "Tokubetsu Jōnin"} & set(v["rank"])], "naruto rank"),
            ("Name a Naruto character with the Sharingan", "Anyone the wiki lists as having the Sharingan, including its advanced forms.", [t for t, v in smw.items() if kgs(v) & {"Sharingan", "Mangekyō Sharingan", "Eternal Mangekyō Sharingan", "Rinne Sharingan"}], "naruto eyes"),
            ("Name a Naruto character with the Byakugan", "Anyone the wiki lists as having the Byakugan.", [t for t, v in smw.items() if "Byakugan" in kgs(v)], "naruto eyes"))
    for q_, n_, titles, g_ in sets:
        ents = ch(titles); print("  naruto", q_, len(titles), len(ents))
        B.prompt(q_, n_, ents, "char", g=g_, c=1, prio=0, nodup=True, min_answers=10, nogate=True)
    return B
def op_bounty(f):
    t = re.sub(r"<s>.*?</s>", "", f.get("bounty", ""), flags=re.S)
    m = re.search(r"\{\{B(?:\|[^}]*)?\}\}\s*(?:At least\s*)?([\d,]+)", t)
    return int(m.group(1).replace(",", "")) if m else 0
def op_age(f):
    """Age in the current story: the after-timeskip age when there is one, otherwise the last age given."""
    t = re.sub(r"\{\{Qref.*?\}\}", "", (f.get("age2") or "") + " " + f.get("age", ""), flags=re.S)
    m = re.findall(r"(\d+)\s*\((?:after|post)[- ]?timeskip", t, re.I) or re.findall(r"(\d+)\s*\((?:debut|pre[- ]?timeskip)\)", t, re.I)
    return int(m[-1]) if m else 0
def onepiece(B):
    ib = load("onepiece/infobox.json", {})
    def ch(titles): return [e for e in (find(B, ("char",), t) for t in titles) if e]
    st = ch([t for t, f in ib.items() if op_bounty(f) >= 10**9])
    B.prompt("Name a One Piece character with a bounty of 1 billion or more", "Current bounties, as of the Elbaph arc.", st, "char", g="op char bounty", c=1, prio=0, nodup=True, min_answers=15, nogate=True)
    st2 = ch([t for t, f in ib.items() if op_bounty(f) >= 5 * 10**8])
    B.prompt("Name a One Piece character with a bounty of 500 million or more", "Current bounties, as of the Elbaph arc.", st2, "char", g="op char bounty", c=1, prio=0, nodup=True, min_answers=15, nogate=True)
    teens = ch([t for t, f in ib.items() if 13 <= op_age(f) <= 19])
    B.prompt("Name a One Piece character who is a teenager after the timeskip", "Aged 13 to 19 in the current story (Elbaph).", teens, "char", g="op char age", c=1, prio=0, nodup=True, min_answers=15, nogate=True)
    print("  bounty>=1B", len(st), ">=500M", len(st2), "teens", len(teens))
    # Devil Fruit families
    for cat, label, hint in (("Logia", "a Logia-type", "Elemental fruits. Japanese or English names both work."), ("Zoan", "a Zoan-type", "Animal fruits. Japanese or English names both work."), ("Paramecia", "a Paramecia-type", "Special-ability fruits. Japanese or English names both work.")):
        names = {re.sub(r",.*$", "", t) for t in load(f"cat-onepiece-{cat}.json", [])}
        ents = [e for e in (find(B, ("fruit",), n) for n in names) if e]
        print("  fruit", cat, len(names), len(ents))
        B.prompt(f"Name {label} Devil Fruit", hint, ents, "fruit", g="op fruit type", prio=0, nodup=True, min_answers=10, nogate=True)
    # crew membership (infobox affiliations)
    members = {}
    for t, f in ib.items():
        for l in re.findall(r"\[\[([^\]|#]+)", f.get("affiliation", "")): members.setdefault(l.strip(), set()).add(t)
    for crew, label in (("Whitebeard Pirates", "the Whitebeard Pirates"), ("Roger Pirates", "the Roger Pirates"), ("Big Mom Pirates", "the Big Mom Pirates"), ("Beasts Pirates", "the Beasts Pirates"),
                        ("Baroque Works", "Baroque Works"), ("Donquixote Pirates", "the Donquixote Pirates"), ("Marines", "the Marines")):
        ents = ch(members.get(crew, []))
        B.prompt(f"Name a member of {label}", f"Current or former members of {label}.", ents, "char", g="op char crew", c=1, prio=1, nodup=True, min_answers=15, nogate=True); print("  crew", crew, len(ents))
    old_gen = ch(members.get("Roger Pirates", set()) | members.get("Whitebeard Pirates", set()) | members.get("Rocks Pirates", set()))
    B.prompt("Name a member of the Roger, Whitebeard or Rocks Pirates", "Gol D. Roger’s generation of pirates.", old_gen, "char", g="op char crew", c=1, prio=0, nodup=True, min_answers=15, nogate=True)
    for c in B.cands:
        m = re.search(r"connected to (.+)$", c["p"])
        if m: c["n"] = f"“Connected” means they fought, worked with, belong to or are related to {m.group(1)} (from the wiki)."
        if re.search(r"One Piece character who died$", c["p"]): c["n"] = SPOIL_SAFE.replace("the First Hokage, Naruto’s parents", "Gol D. Roger, Portgas D. Ace")
    note(B, r"^Name an animal or beast in One Piece$", "Sea Kings, pets and wild animals, on land or in the sea.")
    return B
SLANG_FIRST = ["gank", "feed", "kite", "cs", "farm", "carry", "ult", "ping", "afk", "cc", "aoe", "burst", "poke", "roam", "smurf", "snowball", "jungler", "adc", "support", "tank", "oom", "gg", "ez", "nerf", "buff", "meta", "op", "fog of war",
               "wave", "freeze", "dive", "peel", "split push", "backdoor", "invade", "proc", "kiting", "outplay", "int", "inting", "troll", "flame", "report", "ks", "ff", "tilt", "elo", "lp", "mmr", "hard stuck"]
MODE_FIRST = ["Classic", "ARAM", "Arena", "Ultra Rapid Fire", "One for All", "Nexus Blitz", "Dominion", "Ascension", "Doom Bots", "Hexakill", "Swarm", "Swiftplay", "Quickplay", "Ultimate Spellbook", "Snowdown Showdown", "Showdown", "Odyssey: Extraction", "Nemesis Draft"]
MODE_SKIP = re.compile(r"/|Featured|Rotating|Custom|Practice|Normal game|Ranked|Tutorial|Teamfight|Draft Pick|Team Builder|League Classic", re.I)
SPELL_FIRST = ["Flash", "Ignite", "Teleport", "Heal", "Smite", "Barrier", "Exhaust", "Cleanse", "Ghost", "Clarity", "Mark", "Clairvoyance", "Revive", "Garrison", "Surge"]
def lol(B):
    drop(B, r"^Name a League of Legends term", "replaced by the glossary")
    def rank(name, order, base=0.001): 
        k = norm(name)
        return 1000 - order.index(next(o for o in order if norm(o) == k)) if any(norm(o) == k for o in order) else base
    # slang from the wiki glossary
    terms = load("lol/glossary.json", [])
    ents = []
    B.legacy = [l for l in B.legacy if "term or slang" not in l["p"]]
    for names, nd in terms:
        names = [re.sub(r"^link\d*=", "", n) for n in names]; names = [n for n in names if "=" not in n]
        if not names: continue
        main = names[0]
        if re.search(r"[{}\[\]]|^\(|^[+\-\d]", main) or len(main) > 30: continue
        al = [a for a in names[1:] if len(a) < 30 and not re.search(r"[{}\[\]]", a)]
        sc = max([rank(n, SLANG_FIRST, 0) for n in names] + [0]) or (nd + len(names) * 0.1)
        e = B.entity("lol:term", main, al, score=sc)
        if e: ents.append(e)
    print("  slang", len(ents))
    B.prompt("Name a League of Legends slang term", "Words and abbreviations players use, like “gank”.", ents, "lol:term", g="lol:slang", prio=0, nodup=True, min_answers=20, nogate=True)
    # game modes, past and present
    modes = [m for m in load("cat-lol-Game modes.json", []) if not MODE_SKIP.search(m)]
    al = {"Ultra Rapid Fire": ["URF"], "ARAM": ["All Random All Mid"], "One for All": ["OFA"], "Nexus Blitz": ["Blitz"], "Doom Bots": ["Doom Bots of Doom"], "Classic": ["Summoner's Rift", "Normal"], "Ultimate Spellbook": ["USB"]}
    ents = [B.entity("lol:mode", clean_title(m), al.get(m, []), score=rank(m, MODE_FIRST)) for m in modes]
    print("  modes", len(ents))
    B.prompt("Name a League of Legends game mode, past or present", "Retired and returning modes count too, like Dominion.", ents, "lol:mode", g="lol:mode", prio=0, nodup=True, min_answers=10, nogate=True)
    # summoner spells, past and present
    sp = [s for c in ("Summoner spells", "Removed summoner spells") for s in load(f"cat-lol-{c}.json", []) if "(" not in s and "/" not in s and s not in ("Summoner spell", "Recall", "Spellcraft")]
    ents = [B.entity("lol:spell", s, [], score=rank(s, SPELL_FIRST)) for s in dict.fromkeys(sp)]
    print("  summoner spells", len(ents))
    B.prompt("Name a summoner spell, past or present", "Retired spells count too, like Clairvoyance.", ents, "lol:spell", g="lol:spell", prio=0, nodup=True, min_answers=10, nogate=True)
    # neutral monsters and objectives
    mons = [m for c in ("Summoner's Rift monsters", "Removed monsters") for m in load(f"cat-lol-{c}.json", []) if "/" not in m and "camp" not in m.lower()]
    ents = [B.entity("lol:monster", clean_title(m), [], score=rank(m, ["Baron Nashor", "Elder Dragon", "Rift Herald", "Blue Sentinel", "Red Brambleback", "Gromp", "Krugs", "Murk Wolves", "Raptors", "Scuttle Crab", "Infernal Drake", "Ocean Drake", "Mountain Drake", "Cloud Drake", "Hextech Drake", "Chemtech Drake"])) for m in dict.fromkeys(mons)]
    print("  monsters", len(ents))
    B.prompt("Name a neutral monster or objective on Summoner’s Rift", "Jungle camps, dragons, Baron and more, past or present.", ents, "lol:monster", g="lol:monster", prio=0, nodup=True, min_answers=10, nogate=True)
    note(B, r"champion that is hard to play", "Champions Riot rates as High difficulty, like Yasuo or Azir.")
    note(B, r"champion that is easy to play", "Champions Riot rates as Low difficulty, like Garen.")
    return B
HAIR = {"blue": {"blue hair", "light blue hair", "dark blue hair", "cyan hair"}, "pink": {"pink hair"}, "red": {"red hair"}, "purple": {"purple hair", "lavender hair", "dark purple hair", "light purple hair"},
        "green": {"green hair", "dark green hair"}, "white or silver": {"white hair", "silver hair"}, "orange": {"orange hair"}}
def anime(B):
    # no prompts about one show that has its own game (Naruto, One Piece, Pokémon)
    drop(B, r"(?:from|in) (?:Naruto|ONE PIECE|One Piece|Pokémon)\b", "has its own game")
    rows = load("wikidata/hair.json", [])
    seen = {}
    for color, hs in HAIR.items():
        ents = {}
        for r_ in rows:
            if r_["hair"] in hs:
                e = B.ents.get(("char", norm(r_["name"])))
                if e and not e["adult"]: ents[id(e)] = e
        article = "an" if color[0] in "aeiou" else "a"
        ok = B.prompt(f"Name an anime character with {color} hair", "Hair as drawn in the show. Light and dark shades count.", list(ents.values()), "char", g="char hair", c=1, prio=0, nodup=True, min_answers=20)
        print("  hair", color, len(ents), ok)
    # roles, jobs, species and eye colors from Wikidata (characters of anime, matched to the characters we already rank)
    rows = load("wikidata/attrs.json", [])
    def chars(kind, vals):
        out = {}
        for r_ in rows:
            if r_["kind"] == kind and r_["val"] in vals:
                e = B.ents.get(("char", norm(r_["name"])))
                if e and not e["adult"]: out[id(e)] = e
        return list(out.values())
    SPECS = (
        ("Name an anime character who is a ninja", "Ninjas and kunoichi from any series.", "occupation", {"fictional ninja", "kunoichi"}, 20),
        ("Name an anime character who is a magician or mage", "Anyone who casts spells or does magic as their trade.", "occupation", {"magician"}, 20),
        ("Name an anime character who is a swordfighter or samurai", "Anyone who fights with a sword.", "occupation", {"swordfighter", "samurai"}, 20),
        ("Name an anime character who is a high school student", "Students in high school.", "occupation", {"high school student"}, 20),
        ("Name an anime character who is an adventurer", "Explorers, treasure hunters and dungeon-divers.", "occupation", {"adventurer"}, 20),
        ("Name an anime character who is a soldier or mercenary", "People who fight for an army or for pay.", "occupation", {"soldier", "mercenary"}, 20),
        ("Name an anime character who is a mech pilot", "People who pilot giant robots.", "occupation", {"mech pilot"}, 10),
        ("Name an anime character who is a demon hunter", "People who hunt demons or monsters for a living.", "occupation", {"demon hunter"}, 10),
        ("Name an anime character who is a demon", "Demons and devils.", "instance", {"fictional demon", "devil in a work of fiction"}, 20),
        ("Name an anime character who is an elf", "Elves of any kind.", "instance", {"elf in a work of fiction"}, 20),
        ("Name an anime character who is a vampire", "Vampires of any kind.", "instance", {"vampire in a work of fiction"}, 10),
        ("Name an anime character with red eyes", "Eyes as drawn in the show.", "eyes", {"red"}, 20),
        ("Name an anime character with green eyes", "Eyes as drawn in the show.", "eyes", {"green"}, 20),
        ("Name an anime character with purple eyes", "Eyes as drawn in the show.", "eyes", {"purple"}, 20),
        ("Name an anime character with blue eyes", "Eyes as drawn in the show.", "eyes", {"blue", "light blue", "dark blue"}, 20),
        ("Name an anime character with golden or yellow eyes", "Eyes as drawn in the show.", "eyes", {"yellow", "gold", "amber"}, 20),
        ("Name an anime character with pink eyes", "Eyes as drawn in the show.", "eyes", {"pink"}, 20))
    for q_, n_, kind, vals, mn in SPECS:
        ents = chars(kind, vals)
        ok = B.prompt(q_, n_, ents, "char", g="char " + kind + " " + sorted(vals)[0], c=1, prio=0, nodup=True, min_answers=mn, nogate=True)
        print("  attr", q_, len(ents), ok)
    return B

def extend(B):
    fn = {"pokemon": pokemon, "naruto": naruto, "onepiece": onepiece, "lol": lol, "anime": anime}.get(B.topic)
    if fn: fn(B)
