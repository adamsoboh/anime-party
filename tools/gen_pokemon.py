"""Pokémon bank: PokeAPI CSVs (raw/pokeapi) -> species facets -> 1,000+ prompts.
Prompts only ever mention Generations 1-5; the answers accept every generation."""
import csv, itertools, random
from build_banks import *
from wikidata import Wiki
from topics import META
P = os.path.join(RAW, "pokeapi")
EN = "9"
def rows(n): return list(csv.DictReader(open(f"{P}/{n}.csv", encoding="utf-8")))
def title(s): return s.replace("-", " ").title()
def art(w): return "an" if (w[0].lower() in "aeiou" or (len(w) == 1 and w.lower() in "fhlmnrsx")) else "a"
ROMAN = {1: "I", 2: "II", 3: "III", 4: "IV", 5: "V"}
STATS = {"1": "HP", "2": "Attack", "3": "Defense", "4": "Special Attack", "5": "Special Defense", "6": "Speed"}
TYPES = {r["id"]: r["identifier"] for r in rows("types") if int(r["id"]) <= 18}   # 18 = Fairy (was left out, which gave Clefairy no type)
TYPE_NAMES = {k: title(v) for k, v in TYPES.items()}
STOP = set("""this that with from they their them have has had will which when what where while into onto over under than then also only very much more most many some such these those there been being were was are and for the its it's not but can could would should about after before again against between during each other out off own same both just once here how why who whom whose any all few nor too then because until""".split())

DEXWORDS = set("""tail tails forest forests water sea ocean lake river rain snow ice cold heat fire flame flames lava volcano mountain mountains cave caves desert grass flower flowers petals leaves leaf tree trees seed seeds berry berries fruit mushroom spores poison venom
sleep sleeps night moon sun sunlight light dark darkness shadow shadows ghost ghosts spirit curse dream dreams psychic mind energy electricity electric lightning thunder storm wind wings flies flying sky clouds cloud air stone rock rocks steel metal iron gold silver crystal gem
shell shells claws claw fangs teeth tooth horn horns fur feathers scales skin body bodies tongue eyes eye ears nose mouth head heads back neck legs arms hands feet wings stomach bones bone blood heart voice cry cries sound song sing music dance dancing
egg eggs baby babies children friend friends trainer trainers human humans people village town city sword blade ball balls drink food hunt hunts prey attack attacks enemy enemies fight fights battle battles strong power powerful fast speed slow tiny huge giant large small
tough hard soft sticky slippery heavy float floats swim swims dig digs burrow underground ground garden fields field plains swamp swamps mud sand beach island islands bridge ancient legend legendary myth prayer treasure gift wish wishes luck happiness anger fear
smell scent odor sweet sour spicy bitter insect insects bug bugs spider web silk thread cocoon evolves evolve evolution trade protect protects guard guards gather gathers herd herds pack packs group groups leader nest nests den warm warmth glow glows glowing shine shines
shining color colors colorful pattern patterns spots stripes round long short thin thick sharp pointed pointy mask crown ribbon scarf cape hat umbrella pot cup bell bells flute drum fan ring rings tube cannon missile magnet magnets coil gear gears machine robot toy doll dolls
cotton wool ember pearl ruby jewel diamond coral rose bud bulb vine vines bamboo cactus pine acorn nut nuts""".split())

def load():
    db = {}
    names = {r["pokemon_species_id"]: r["name"] for r in rows("pokemon_species_names") if r["local_language_id"] == EN}
    for r in rows("pokemon_species"):
        i = r["id"]; nm = names.get(i, title(r["identifier"]))
        if i == "29": nm = "Nidoran (female)"
        if i == "32": nm = "Nidoran (male)"
        db[i] = {"id": i, "name": nm, "ident": r["identifier"], "gen": int(r["generation_id"]), "from": r["evolves_from_species_id"], "color": r["color_id"], "shape": r["shape_id"],
                 "hab": r["habitat_id"], "gr": int(r["gender_rate"]), "cap": int(r["capture_rate"] or 0), "hap": int(r["base_happiness"] or 0), "baby": r["is_baby"] == "1",
                 "leg": r["is_legendary"] == "1", "myth": r["is_mythical"] == "1", "hatch": int(r["hatch_counter"] or 0), "dim": r["has_gender_differences"] == "1",
                 "types": [], "stats": {}, "abil": set(), "moves": set(), "egg": set(), "dex": set(), "words": set()}
    pk = {r["id"]: r for r in rows("pokemon")}
    default = {r["species_id"]: r["id"] for r in pk.values() if r["is_default"] == "1"}
    form_sp = {r["id"]: r["species_id"] for r in pk.values()}
    for i, s in db.items():
        d = pk[default[i]]; s["pid"] = default[i]; s["h"] = int(d["height"]); s["w"] = int(d["weight"])
    rev = {v: k for k, v in default.items()}
    for r in sorted(rows("pokemon_types"), key=lambda r: int(r["slot"])):
        sp = rev.get(r["pokemon_id"])
        if sp and r["type_id"] in TYPES: db[sp]["types"].append(r["type_id"])
    for r in rows("pokemon_stats"):
        sp = rev.get(r["pokemon_id"])
        if sp: db[sp]["stats"][r["stat_id"]] = int(r["base_stat"])
    for r in rows("pokemon_abilities"):
        sp = form_sp.get(r["pokemon_id"])
        if sp: db[sp]["abil"].add(r["ability_id"])
    for r in rows("pokemon_moves"):
        sp = form_sp.get(r["pokemon_id"])
        if sp: db[sp]["moves"].add(r["move_id"])
    for r in rows("pokemon_egg_groups"):
        if r["species_id"] in db: db[r["species_id"]]["egg"].add(r["egg_group_id"])
    dexes = {r["id"]: r["identifier"] for r in rows("pokedexes")}
    for r in rows("pokemon_dex_numbers"):
        if r["species_id"] in db: db[r["species_id"]]["dex"].add(dexes[r["pokedex_id"]])
    # evolution
    kids = collections.defaultdict(list)
    for i, s in db.items():
        if s["from"]: kids[s["from"]].append(i)
    for i, s in db.items():
        s["kids"] = kids.get(i, []); d = 0; x = s
        while x["from"]: x = db[x["from"]]; d += 1
        s["stage"] = d
        top = s;
        while top["from"]: top = db[top["from"]]
    ev = collections.defaultdict(list)
    for r in rows("pokemon_evolution"): ev[r["evolved_species_id"]].append(r)
    for i, s in db.items():
        s["trade"] = any(r["evolution_trigger_id"] == "2" for r in ev[i]); s["item"] = any(r["evolution_trigger_id"] == "3" for r in ev[i])
        s["happy"] = any(r["minimum_happiness"] for r in ev[i]); s["lvl"] = any(r["minimum_level"] for r in ev[i])
    # Pokédex words (entries written for Generations 1-5)
    cnt = collections.defaultdict(set)
    for r in csv.DictReader(open(f"{P}/pokemon_species_flavor_text.csv", encoding="utf-8")):
        if r["language_id"] != EN or int(r["version_id"]) > 22: continue
        for w in set(re.findall(r"[a-z]{4,}", r["flavor_text"].lower().replace("\xad", ""))):
            if w not in STOP: cnt[w].add(r["species_id"])
    for w, sp in cnt.items():
        for i in sp:
            if i in db: db[i]["words"].add(w)
    return db

def run():
    SL = json.load(open(os.path.join(RAW, "wikidata", "pokemon_sitelinks.json")))
    db = load(); W = Wiki("pokemon"); B = Bank("pokemon", min_answers=30)
    sc = W.scorer(W.sets["pokemon"]); wk = {}
    for t in W.sets["pokemon"]: wk.setdefault(norm(strip_paren(t).replace("♀", "f").replace("♂", "m")), t)
    miss = 0; E = {}; zero = []
    SLN = {norm(k): v for k, v in SL.items()}
    for i, s in db.items():
        k = norm(s["name"].replace("(female)", "f").replace("(male)", "m")); t = wk.get(k)
        if not t: miss += 1
        al = []
        if i == "29": al = ["Nidoran F", "Nidoran♀", "Nidoran Female"]
        if i == "32": al = ["Nidoran M", "Nidoran♂", "Nidoran Male"]
        sc_ = (sc(t, 0) if t else 0) or 0
        nm0 = {"29": "Nidoran♀", "32": "Nidoran♂"}.get(i, s["name"])
        slk = SL.get(nm0) or SL.get(s["name"]) or SLN.get(norm(s["name"])) or 0
        if not slk: zero.append(s["name"])
        E[i] = B.entity("pokemon", s["name"], al + (W.aliases(t) if t else []), slk * 1e5 + sc_ / 100 - int(i) * 1e-9)
    print("species", len(db), "without wiki score", miss, "| without sitelinks", len(zero), zero[:12])
    ALL = set(db)
    shape_id = lambda name: next((r["id"] for r in rows("pokemon_shapes") if r["identifier"] == name), None)
    def S(f): return {i for i, s in db.items() if f(s)}
    atoms = []   # (family, kind 'pre'|'suf', text, set, prio)
    def add(fam, kind, text, st, prio=3): atoms.append((fam, kind, text, st, prio))
    # --- prefix atoms (adjective before "Pokémon") ---
    for tid, tn in TYPE_NAMES.items(): add("type", "pre", f"{tn}-type", S(lambda s, tid=tid: tid in s["types"]), 1)
    colors = {r["id"]: r["identifier"] for r in rows("pokemon_colors")}
    for cid, cn in colors.items(): add("color", "pre", cn, S(lambda s, cid=cid: s["color"] == cid), 1)
    # --- suffix atoms ---
    for g in range(1, 6): add("gen", "suf", f"introduced in Generation {ROMAN[g]}", S(lambda s, g=g: s["gen"] == g), 1)
    add("gen", "suf", "introduced in Generations I to III", S(lambda s: s["gen"] <= 3), 4)
    add("gen", "suf", "introduced in Generations IV or V", S(lambda s: s["gen"] in (4, 5)), 4)
    DEX = {"kanto": "Kanto", "original-johto": "original Johto", "updated-johto": "HeartGold and SoulSilver Johto", "hoenn": "Hoenn", "original-sinnoh": "Sinnoh",
           "extended-sinnoh": "Platinum Sinnoh", "original-unova": "Black and White Unova", "updated-unova": "Black 2 and White 2 Unova", "national": "National"}
    for k, v in DEX.items():
        if k != "national": add("dex", "suf", f"in the {v} Pokédex", S(lambda s, k=k: k in s["dex"]), 1)
    eg = {r["id"]: r["identifier"] for r in rows("egg_groups")}
    EGN = {"monster": "Monster", "water1": "Water 1", "bug": "Bug", "flying": "Flying", "ground": "Field", "fairy": "Fairy", "plant": "Grass", "humanshape": "Human-Like", "water3": "Water 3",
           "mineral": "Mineral", "indeterminate": "Amorphous", "water2": "Water 2", "ditto": "Ditto", "dragon": "Dragon", "no-eggs": "Undiscovered"}
    for k, v in eg.items(): add("egg", "suf", f"in the {EGN.get(v, title(v))} Egg Group", S(lambda s, k=k: k in s["egg"]), 1)
    shapes = {r["id"]: r["identifier"] for r in rows("pokemon_shapes")}
    SHP = {"ball": "Ball", "squiggle": "Squiggle", "fish": "Fish", "arms": "Arms", "blob": "Blob", "upright": "Upright", "legs": "Legs", "quadruped": "Quadruped", "wings": "Wings",
           "tentacles": "Tentacles", "heads": "Heads", "humanoid": "Humanoid", "bug-wings": "Insectoid", "armor": "Armor"}
    for k, v in shapes.items(): add("shape", "suf", f"with the {SHP.get(v, title(v))} body shape in the Pokédex", S(lambda s, k=k: s["shape"] == k), 1)
    habs = {r["id"]: r["identifier"] for r in rows("pokemon_habitats")}
    HAB = {"cave": "caves", "forest": "forests", "grassland": "grasslands", "mountain": "mountains", "rare": "rare places", "rough-terrain": "rough terrain", "sea": "the sea", "urban": "urban areas", "waters-edge": "the water's edge"}
    for k, v in habs.items(): add("habitat", "suf", f"whose Pokédex habitat is {HAB.get(v, title(v))}", S(lambda s, k=k: s["hab"] == k), 1)
    # stats
    for sid, sn in STATS.items():
        for th in (40, 50, 60, 70, 80, 90, 100, 110, 120):
            add("stat", "suf", f"with a base {sn} of {th} or more", S(lambda s, sid=sid, th=th: s["stats"].get(sid, 0) >= th), 2)
        for th in (30, 40, 50, 60, 70, 80):
            add("stat", "suf", f"with a base {sn} of {th} or less", S(lambda s, sid=sid, th=th: 0 < s["stats"].get(sid, 0) <= th), 3)
    bst = lambda s: sum(s["stats"].values())
    for th in (300, 350, 400, 450, 500, 550, 600): add("stat", "suf", f"with a base stat total of {th} or more", S(lambda s, th=th: bst(s) >= th), 2)
    for th in (250, 300, 350, 400, 450): add("stat", "suf", f"with a base stat total of {th} or less", S(lambda s, th=th: 0 < bst(s) <= th), 3)
    add("stat", "suf", "whose highest base stat is Speed", S(lambda s: s["stats"] and max(s["stats"], key=lambda k: s["stats"][k]) == "6"), 2)
    add("stat", "suf", "whose highest base stat is Attack", S(lambda s: s["stats"] and max(s["stats"], key=lambda k: s["stats"][k]) == "2"), 2)
    add("stat", "suf", "whose highest base stat is HP", S(lambda s: s["stats"] and max(s["stats"], key=lambda k: s["stats"][k]) == "1"), 2)
    add("stat", "suf", "whose highest base stat is Defense", S(lambda s: s["stats"] and max(s["stats"], key=lambda k: s["stats"][k]) == "3"), 2)
    add("stat", "suf", "whose highest base stat is Special Attack", S(lambda s: s["stats"] and max(s["stats"], key=lambda k: s["stats"][k]) == "4"), 2)
    # size
    for m in (0.3, 0.5, 0.8, 1, 1.5, 2, 3): add("size", "suf", f"that is taller than {m} m", S(lambda s, m=m: s["h"] > m * 10), 2)
    for m in (0.5, 1, 1.5): add("size", "suf", f"that is {m} m tall or shorter", S(lambda s, m=m: s["h"] <= m * 10), 3)
    for kg in (5, 10, 25, 50, 100, 200): add("size", "suf", f"that weighs more than {kg} kg", S(lambda s, kg=kg: s["w"] > kg * 10), 2)
    for kg in (5, 10, 25, 50): add("size", "suf", f"that weighs {kg} kg or less", S(lambda s, kg=kg: s["w"] <= kg * 10), 3)
    # evolution / status
    add("evo", "suf", "that is fully evolved", S(lambda s: not s["kids"] and (s["from"] or False)), 1)
    add("evo", "suf", "that doesn't evolve and has no pre-evolution", S(lambda s: not s["kids"] and not s["from"]), 1)
    add("evo", "suf", "that can still evolve", S(lambda s: bool(s["kids"])), 1)
    add("evo", "suf", "that is the final form of a three-stage line", S(lambda s: s["stage"] == 2), 1)
    add("evo", "suf", "that is the middle form of a three-stage line", S(lambda s: s["stage"] == 1 and bool(s["kids"])), 2)
    add("evo", "suf", "that evolves from another Pokémon", S(lambda s: bool(s["from"])), 2)
    add("evo", "suf", "that evolves by trading", S(lambda s: s["trade"]), 3)
    add("evo", "suf", "that evolves using an item", S(lambda s: s["item"]), 3)
    add("evo", "suf", "that evolves through happiness", S(lambda s: s["happy"]), 3)
    add("evo", "suf", "that evolves by leveling up", S(lambda s: s["lvl"]), 2)
    add("status", "suf", "that is a Legendary or Mythical Pokémon", S(lambda s: s["leg"] or s["myth"]), 1)
    add("status", "suf", "that is a baby Pokémon", S(lambda s: s["baby"]), 1)
    add("status", "suf", "with visible differences between males and females", S(lambda s: s["dim"]), 2)
    add("status", "suf", "that is genderless", S(lambda s: s["gr"] == -1), 2)
    add("status", "suf", "that is female-heavy (more than half female)", S(lambda s: s["gr"] > 4), 3)
    add("status", "suf", "that is male-heavy (more than half male)", S(lambda s: 0 <= s["gr"] < 4), 3)
    add("status", "suf", "with two types", S(lambda s: len(s["types"]) == 2), 2)
    add("status", "suf", "with only one type", S(lambda s: len(s["types"]) == 1), 2)
    add("status", "suf", "with a catch rate of 45 or lower", S(lambda s: s["cap"] <= 45), 2)
    add("status", "suf", "with a catch rate of 190 or higher", S(lambda s: s["cap"] >= 190), 2)
    add("status", "suf", "with a catch rate of 255", S(lambda s: s["cap"] == 255), 2)
    add("status", "suf", "that has high base happiness (100 or more)", S(lambda s: s["hap"] >= 100), 3)
    add("status", "suf", "that has low base happiness (35 or less)", S(lambda s: s["hap"] <= 35), 3)
    add("status", "suf", "that takes 20 egg cycles or fewer to hatch", S(lambda s: 0 < s["hatch"] <= 20), 3)
    add("status", "suf", "that takes 30 egg cycles or more to hatch", S(lambda s: s["hatch"] >= 30), 3)
    # names
    L = lambda s: re.sub(r"[^a-z]", "", s["name"].lower())
    for c in "abcdefghijklmnopqrstuvwxyz":
        add("letters", "suf", f"whose name starts with {c.upper()}", S(lambda s, c=c: L(s).startswith(c)), 2)
        add("letters", "suf", f"whose name ends with {c.upper()}", S(lambda s, c=c: L(s).endswith(c)), 3)
        add("letters", "suf", f"with {art(c)} {c.upper()} in its name", S(lambda s, c=c: c in L(s)), 3)
    for a in ("ar", "er", "or", "an", "en", "in", "on", "ra", "ri", "ro", "ta", "to", "ka", "ko", "ma", "mo", "la", "lo", "ba", "bo", "sa", "so", "ch", "sh", "th", "ph", "ou", "oo", "ee", "ie", "ng", "ck", "ll", "ss", "tt", "rr", "pi", "mi", "ni", "li", "ti", "ki", "chu", "dra", "eon", "ite", "ine", "ose", "ish", "ion", "tor", "ing", "all", "ell", "ill", "oll"):
        add("letters2", "suf", f"with “{a}” in its name", S(lambda s, a=a: a in L(s)), 3)
    for n in range(3, 13): add("length", "suf", f"whose name has exactly {n} letters", S(lambda s, n=n: len(L(s)) == n), 2)
    for n in range(5, 12): add("length", "suf", f"whose name has {n} or more letters", S(lambda s, n=n: len(L(s)) >= n), 3)
    for n in (4, 5, 6, 7, 8): add("length", "suf", f"whose name has {n} letters or fewer", S(lambda s, n=n: len(L(s)) <= n), 3)
    add("length", "suf", "with a double letter in its name", S(lambda s: re.search(r"(.)\1", L(s)) is not None), 2)
    add("length", "suf", "whose name has a J, Q, X or Z", S(lambda s: re.search(r"[jqxz]", L(s)) is not None), 2)
    add("length", "suf", "whose name has a K, V or W", S(lambda s: re.search(r"[kvw]", L(s)) is not None), 3)
    add("length", "suf", "whose name starts and ends with the same letter", S(lambda s: len(L(s)) > 1 and L(s)[0] == L(s)[-1]), 3)
    add("length", "suf", "whose name starts with a vowel", S(lambda s: L(s)[0] in "aeiou"), 3)
    add("length", "suf", "whose name ends with a vowel", S(lambda s: L(s)[-1] in "aeiou"), 3)
    add("length", "suf", "whose name has only one vowel", S(lambda s: len(re.findall(r"[aeiou]", L(s))) == 1), 3)
    add("length", "suf", "whose name has 4 or more vowels", S(lambda s: len(re.findall(r"[aeiou]", L(s))) >= 4), 3)
    add("length", "suf", "whose name has a repeated syllable (like Pichu or Kakuna)", S(lambda s: re.search(r"(..+)\1", L(s)) is not None), 3)
    # Pokédex words, abilities, moves
    wc = collections.Counter({w: sum(1 for s in db.values() if w in s["words"]) for w in {w for s in db.values() for w in s["words"]}})
    for w, n in wc.items():
        if 30 <= n <= 650 and w in DEXWORDS: add("dexword", "suf", f"whose Pokédex entry mentions “{w}”", S(lambda s, w=w: w in s["words"]), 3)
    an = {r["ability_id"]: r["name"] for r in rows("ability_names") if r["local_language_id"] == EN}
    ab = {r["id"]: int(r["generation_id"]) for r in rows("abilities")}
    for aid, g in ab.items():
        if g <= 5 and aid in an: add("ability", "suf", f"that can have the ability {an[aid]}", S(lambda s, aid=aid: aid in s["abil"]), 1)
    mrows = {r["id"]: r for r in rows("moves")}
    mn = {r["move_id"]: r["name"] for r in rows("move_names") if r["local_language_id"] == EN}
    for mid, r in mrows.items():
        if int(r["generation_id"]) <= 5 and mid in mn: add("learns", "suf", f"that can learn {mn[mid]}", S(lambda s, mid=mid: mid in s["moves"]), 1)
    # ---------- emit: singles first, then prefix x suffix pairs ----------
    def ents(st): return [E[i] for i in st]
    FAMG = {"type": "type", "color": "color", "gen": "generation", "dex": "dex region", "egg": "egg group", "shape": "body shape", "habitat": "habitat", "stat": "base stats", "size": "size",
            "evo": "evolution", "status": "traits", "letters": "name letters", "letters2": "name letters", "length": "name length", "dexword": "pokédex words", "ability": "abilities", "learns": "moves learned"}
    NOTE = {"stat": "Base stats from the games.", "dexword": "Pokédex entries from Generations I to V.", "learns": "Any generation, any way of learning it.", "ability": "Including Hidden Abilities.",
            "habitat": "Using the Pokédex habitat lists.", "color": "Using the Pokédex color categories.", "shape": "Using the Pokédex body shape categories.", "size": "Pokédex height and weight.",
            "letters": "Every Pokémon from every generation counts.", "letters2": "Every Pokémon from every generation counts.", "length": "Every Pokémon from every generation counts."}
    def q(pre, suf):
        if pre and suf: return f"Name {art(pre[2])} {pre[2]} Pokémon {suf[2]}"
        if pre: return f"Name {art(pre[2])} {pre[2]} Pokémon"
        return f"Name a Pokémon {suf[2]}"
    B.prompt("Name a Pokémon", "Every Pokémon from every generation counts.", ents(ALL), "pokemon", g="all", prio=0)
    # casual prompts requested by name
    for q_, n_, st in (("Name a legendary Pokémon", "Legendary and Mythical Pokémon both count.", S(lambda s: s["leg"] or s["myth"])),
                       ("Name a Pokémon that evolves using an item (like a stone)", "Fire Stone, Water Stone, Thunder Stone and friends.", S(lambda s: s["item"])),
                       ("Name a Pokémon from Kanto", "The original 151 count.", S(lambda s: "kanto" in s["dex"])),
                       ("Name a Pokémon that evolves by trading", "Trade evolutions like Alakazam and Gengar.", S(lambda s: s["trade"])),
                       ("Name a fully evolved Pokémon", "Final forms like Charizard and Blastoise.", S(lambda s: not s["kids"] and bool(s["from"]))),
                       ("Name a Pokémon that has wings", "Birds, bugs and dragons with wings.", S(lambda s: s["shape"] in (shape_id("wings"), shape_id("bug-wings")))),
                       ("Name a Dragon-type Pokémon", "Any Pokémon with the Dragon type.", S(lambda s: any(TYPE_NAMES.get(t) == "Dragon" for t in s["types"]))),
                       ("Name a Ghost-type Pokémon", "Any Pokémon with the Ghost type.", S(lambda s: any(TYPE_NAMES.get(t) == "Ghost" for t in s["types"]))),
                       ("Name a Pokémon with two types", "Dual-type Pokémon.", S(lambda s: len(s["types"]) == 2))):
        print("  pokemon named", len(st), q_); B.prompt(q_, n_, ents(st), "pokemon", g="pk:casual", prio=1, nodup=True, min_answers=20)
    # type matchups from the standard type chart (modern rules); Fairy is left out of the prompts because it arrived after Generation V
    TN = {v: k for k, v in TYPE_NAMES.items()}
    SE = {"Fire": "Grass Ice Bug Steel", "Water": "Fire Ground Rock", "Electric": "Water Flying", "Grass": "Water Ground Rock", "Ice": "Grass Ground Flying Dragon",
          "Fighting": "Normal Ice Rock Dark Steel", "Poison": "Grass Fairy", "Ground": "Fire Electric Poison Rock Steel", "Flying": "Grass Fighting Bug", "Psychic": "Fighting Poison",
          "Bug": "Grass Psychic Dark", "Rock": "Fire Ice Flying Bug", "Ghost": "Psychic Ghost", "Dragon": "Dragon", "Dark": "Psychic Ghost", "Steel": "Ice Rock Fairy", "Fairy": "Fighting Dragon Dark"}
    NV = {"Normal": "Rock Steel", "Fire": "Fire Water Rock Dragon", "Water": "Water Grass Dragon", "Electric": "Electric Grass Dragon", "Grass": "Fire Grass Poison Flying Bug Dragon Steel",
          "Ice": "Fire Water Ice Steel", "Fighting": "Poison Flying Psychic Bug Fairy", "Poison": "Poison Ground Rock Ghost", "Ground": "Grass Bug", "Flying": "Electric Rock Steel",
          "Psychic": "Psychic Steel", "Bug": "Fire Fighting Poison Flying Ghost Steel Fairy", "Rock": "Fighting Ground Steel", "Ghost": "Dark", "Dragon": "Steel", "Dark": "Fighting Dark Fairy", "Steel": "Fire Water Electric Steel", "Fairy": "Fire Poison Steel"}
    NO = {"Normal": "Ghost", "Electric": "Ground", "Fighting": "Ghost", "Poison": "Steel", "Ground": "Flying", "Psychic": "Dark", "Ghost": "Normal", "Dragon": "Fairy"}
    def mult(att, defs):
        m = 1.0
        for d in defs:
            if d in NO.get(att, "").split(): return 0.0
            if d in SE.get(att, "").split(): m *= 2
            if d in NV.get(att, "").split(): m *= .5
        return m
    for att in TYPE_NAMES.values():
        if att == "Fairy": continue
        wk = S(lambda s, att=att: s["types"] and mult(att, [TYPE_NAMES[t] for t in s["types"]]) > 1)
        im = S(lambda s, att=att: s["types"] and mult(att, [TYPE_NAMES[t] for t in s["types"]]) == 0)
        print("  weak", att, len(wk), "immune", len(im))
        B.prompt(f"Name a Pokémon that is weak to {att}", f"Takes extra damage from {att}-type moves, double-weaknesses included.", ents(wk), "pokemon", g="pk:matchup weak", prio=1, nodup=True, min_answers=20)
        B.prompt(f"Name a Pokémon that is immune to {att}", f"Takes no damage from {att}-type moves because of its type.", ents(im), "pokemon", g="pk:matchup immune", prio=2, nodup=True, min_answers=10)
    singles = [a for a in atoms]
    for a in sorted(singles, key=lambda a: (a[4], a[0])):
        pre = a if a[1] == "pre" else None; suf = a if a[1] == "suf" else None
        B.prompt(q(pre, suf), NOTE.get(a[0], "Every Pokémon from every generation counts."), ents(a[3]), "pokemon", g="pk:" + FAMG[a[0]], prio=a[4])
    pres = [a for a in atoms if a[1] == "pre"]; sufs = [a for a in atoms if a[1] == "suf"]
    pairs = [(p, s) for p in pres for s in sufs if len(p[3] & s[3]) >= 30]
    random.Random(7).shuffle(pairs)
    by = collections.defaultdict(list)
    for p, s in pairs: by[s[0]].append((p, s))
    n0 = len(B.cands); room = 700
    for rnd_ in range(10000):
        added = False
        for fam in sorted(by):
            if by[fam]:
                p, s = by[fam].pop(); added = True
                B.prompt(q(p, s), NOTE.get(s[0], "Every Pokémon from every generation counts."), ents(p[3] & s[3]), "pokemon", g="pk:" + FAMG[s[0]], prio=6)
        if not added or len(B.cands) - n0 >= room: break
    # ---------- moves ----------
    learners = collections.Counter(m for s in db.values() for m in s["moves"])
    ME = {mid: B.entity("move", mn[mid], [], learners[mid] + 1e-6 * (1000 - int(mid))) for mid in mrows if mid in mn}
    def MS(f): return {m for m, r in mrows.items() if m in ME and f(r)}
    matoms = []
    def madd(fam, kind, text, st, prio=3): matoms.append((fam, kind, text, st, prio))
    for tid, tn in TYPE_NAMES.items(): madd("mtype", "pre", f"{tn}-type", MS(lambda r, tid=tid: r["type_id"] == tid), 1)
    madd("mclass", "pre", "physical", MS(lambda r: r["damage_class_id"] == "2"), 1); madd("mclass", "pre", "special", MS(lambda r: r["damage_class_id"] == "3"), 1)
    madd("mclass", "pre", "status", MS(lambda r: r["damage_class_id"] == "1"), 1)
    for th in (40, 60, 80, 90, 100, 120): madd("mpower", "suf", f"with a base power of {th} or more", MS(lambda r, th=th: r["power"] and int(r["power"]) >= th), 2)
    for th in (20, 40, 60): madd("mpower", "suf", f"with a base power of {th} or less", MS(lambda r, th=th: r["power"] and 0 < int(r["power"]) <= th), 3)
    for th in (5, 10, 15, 20, 30): madd("mpp", "suf", f"with {th} PP or {'fewer' if th <= 10 else 'more'}", MS(lambda r, th=th: r["pp"] and (int(r["pp"]) <= th if th <= 10 else int(r["pp"]) >= th)), 3)
    madd("macc", "suf", "that never misses (no accuracy check)", MS(lambda r: not r["accuracy"] and r["damage_class_id"] != "1"), 3)
    madd("macc", "suf", "with 100% accuracy", MS(lambda r: r["accuracy"] == "100"), 2); madd("macc", "suf", "with accuracy below 100%", MS(lambda r: r["accuracy"] and int(r["accuracy"]) < 100), 2)
    madd("mprio", "suf", "with increased priority", MS(lambda r: int(r["priority"] or 0) > 0), 3); madd("mprio", "suf", "with reduced priority", MS(lambda r: int(r["priority"] or 0) < 0), 3)
    for g in range(1, 6): madd("mgen", "suf", f"introduced in Generation {ROMAN[g]}", MS(lambda r, g=g: int(r["generation_id"]) == g), 1)
    ML = lambda m: re.sub(r"[^a-z]", "", mn[m].lower())
    for c in "abcdefghijklmnopqrstuvwxyz": madd("mletter", "suf", f"whose name starts with {c.upper()}", MS(lambda r, c=c: ML(r["id"]).startswith(c)), 2)
    for n in range(4, 13): madd("mletter", "suf", f"whose name has {n} letters", MS(lambda r, n=n: len(ML(r["id"])) == n), 3)
    madd("mletter", "suf", "whose name is a single word", MS(lambda r: " " not in mn[r["id"]] and "-" not in mn[r["id"]]), 3)
    madd("mletter", "suf", "whose name has two words", MS(lambda r: mn[r["id"]].count(" ") == 1), 3)
    for w in ("Beam", "Punch", "Kick", "Blast", "Storm", "Wave", "Fang", "Tail", "Dance", "Slash", "Strike", "Ball", "Pulse", "Rush", "Claw", "Bite", "Slam", "Shot", "Power", "Wing", "Bolt", "Burn", "Cannon", "Charge", "Heal", "Hammer"):
        madd("mword", "suf", f"with “{w}” in its name", MS(lambda r, w=w: w.lower() in mn[r["id"]].lower()), 3)
    B.prompt("Name a Pokémon move", "Every attack from every generation counts.", [ME[m] for m in ME], "move", g="mv:all", prio=0)
    MG = {"mtype": "move type", "mclass": "move class", "mpower": "move power", "mpp": "move pp", "macc": "move accuracy", "mprio": "move priority", "mgen": "move generation", "mletter": "move name", "mword": "move name"}
    def mq(pre, suf):
        if pre and suf: return f"Name {art(pre[2])} {pre[2]} Pokémon move {suf[2]}"
        if pre: return f"Name {art(pre[2])} {pre[2]} Pokémon move"
        return f"Name a Pokémon move {suf[2]}"
    for a_ in sorted(matoms, key=lambda a: a[4]):
        B.prompt(mq(a_ if a_[1] == "pre" else None, a_ if a_[1] == "suf" else None), "Every attack from every generation counts.", [ME[m] for m in a_[3]], "move", g=MG[a_[0]], prio=a_[4])
    mp = [(p, s) for p in matoms if p[1] == "pre" for s in matoms if s[1] == "suf" and len(p[3] & s[3]) >= 30]
    random.Random(11).shuffle(mp)
    for p, s in mp[:140]: B.prompt(mq(p, s), "Every attack from every generation counts.", [ME[m] for m in p[3] & s[3]], "move", g=MG[s[0]], prio=6)
    # ---------- abilities ----------
    holders = collections.Counter(a for s in db.values() for a in s["abil"])
    AE = {aid: B.entity("ability", an[aid], [], holders[aid] + 1e-6 * (1000 - int(aid))) for aid in an if aid in ab and holders[aid]}
    B.prompt("Name a Pokémon ability", "Passive abilities from every generation.", list(AE.values()), "ability", g="ab:all", prio=0)
    for c in "abcdefghijklmnopqrstuvwxyz":
        B.prompt(f"Name a Pokémon ability that starts with {c.upper()}", "Passive abilities from every generation.", [AE[a] for a in AE if an[a].lower().startswith(c)], "ability", g="ab:letter", prio=3)
    # ---------- wiki lists (items, places, characters...) ----------
    IFW = lambda keys, flt=None, **kw: items_from(W, keys, flt, **{"excl": META, **kw}) if False else None
    from topics import IF
    wiki = [("Name a Pokémon item", "Poké Balls, berries, held items and more.", ["items"], 0, "item"), ("Name a berry", "Berries from every generation.", ["berries"], 0, "item"),
            ("Name a TM or HM", "Technical and hidden machines.", ["tms"], 0, "item"), ("Name a food or drink in Pokémon", "Lemonade, Poképuffs, curry and more.", ["foods"], 0, "food"),
            ("Name a location from the Kanto through Unova games", "Towns, routes, caves and buildings.", ["places"], 0, "place"), ("Name a location in Kanto", "Places you can visit in Kanto.", ["kanto"], 0, "place"),
            ("Name a location in Johto", "Places you can visit in Johto.", ["johto"], 0, "place"), ("Name a location in Hoenn", "Places you can visit in Hoenn.", ["hoenn"], 0, "place"),
            ("Name a location in Sinnoh", "Places you can visit in Sinnoh.", ["sinnoh"], 0, "place"), ("Name a location in Unova", "Places you can visit in Unova.", ["unova"], 0, "place"),
            ("Name a Gym Leader or Elite Four member", "Badge givers and top trainers from every region.", ["gymleaders", "elite4"], 1, "char"), ("Name a Trainer class", "Youngster, Ace Trainer and the rarer classes.", ["trainerclasses"], 0, "class"),
            ("Name a Pokémon villain", "Team bosses, grunts and loners.", ["antagonists"], 1, "char"), ("Name a character from the Pokémon anime", "Trainers, rivals, professors and more.", ["chars"], 1, "char"),
            ("Name an island in the Pokémon world", "Islands from the games and anime.", ["islands"], 0, "place"), ("Name a town or city from the Pokémon world", "Settlements across the regions.", ["towns"], 0, "place"),
            ("Name a Team Rocket member", "Grunts, executives and bosses.", ["rocket"], 1, "char")]
    for p_, n_, keys, c_, kind in wiki:
        its = items_from(W, keys, None, excl=META) if p_ != "Name a Team Rocket member" else items_from(W, keys, lambda t: not t.startswith("Team Rocket"), excl=META)
        B.add(p_, n_, its, c=c_, kind="wk:" + kind, g="wiki:" + kind, prio=0)
    B.add_hand("Name a Pokémon trainer or character", c=1)
    return B, db, E, atoms

if __name__ == "__main__":
    B, db, E, atoms = run()
    c = collections.Counter(x["g"] for x in B.cands)
    print(len(B.cands), "prompts so far;", len(B.dropped), "dropped"); print(c.most_common())
