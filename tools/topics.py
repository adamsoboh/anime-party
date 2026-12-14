from build_banks import *
import re
META = ["Plot of Naruto","Power","Geography","Music","Moon","Weapon","Weapons","Explosive","Ancient Weapons","Sea Beast Weapons","Fleet","Noah",
        "Legendary Pokémon","Mythical Pokémon","Signature move","Item","Key item","Held item","Berry","Ingredient","Gym Leader","Trainer class","Orange Islands",
        "Kanto","Johto","Hoenn","Sinnoh","Unova","Kalos","Alola","Galar","Paldea","Pokémon Center","Gymnasium","Poké Mart","Summoner spell","Champion","Champion ability",
        "Named item effect","Loading Screen","Team Rocket","Team Rocket trio","Team Rocket Grunt","Team Rocket Hideout","Team Plasma","Team Galactic","Team Aqua","Team Magma","Team Flare","Team Skull",
        "Straw Hat Pirates","Mark","Elite Four","Explorers","N's Castle","P2 Laboratory","Plasma Frigate","Poké Transfer Lab","Recall","Zombies","Homies","SMILE","Sevii Islands","Hall of Fame"]
def IF(W, keys, flt=None, **kw):
    kw.setdefault('excl', META); return items_from(W, keys, flt, **kw)
def champ_alias_ok(name, a):
    n, x = norm(name), norm(a)
    return len(x) >= 2 and x in n   # nicknames are shortenings of the name (Mord, Kat, Yi)
HAND_ALIASES = {}   # topic -> {title: [aliases]}  (players' reports go here, see tests/regressions.json)
def has(s, *w): return any(x in (s or "") for x in w)

def naruto():
    W = Wiki("naruto"); B = Bank("naruto"); I = W.info
    ch = lambda f: (lambda t: f(I.get(t, {})))
    G = lambda k: (lambda t, i=None: None)
    B.add("Name a Naruto or Boruto character", "Hundreds of named shinobi across Naruto, Shippuden and Boruto. Deep cuts score big.", IF(W, ["characters"]), c=1)
    B.add("Name a female Naruto character", "Kunoichi, villagers, queens and more.", IF(W, ["characters"], ch(lambda f: f.get("gender") == "Female")), c=1)
    B.add("Name a Naruto character who died", "Rest in peace, shinobi.", IF(W, ["characters"], ch(lambda f: has(f.get("deceased state"), "Deceased"))), c=1)
    B.add("Name a ninja from the Hidden Leaf", "Konohagakure has the biggest cast of all.", IF(W, ["characters"], ch(lambda f: "Konohagakure" in f.get("affiliations", ""))), c=1)
    B.add("Name a ninja who isn't from the Hidden Leaf", "Sand, Mist, Cloud, Stone and beyond.", IF(W, ["characters"], ch(lambda f: f.get("affiliations") and "Konohagakure" not in f["affiliations"])), c=1)
    B.add("Name a character from Boruto", "The next generation and its new threats.", IF(W, ["characters"], ch(lambda f: f.get("boruto") == "Yes" or f.get("boruto anime") == "Yes")), c=1)
    B.add("Name an Akatsuki member or associate", "Red clouds on black cloaks.", IF(W, ["characters"], ch(lambda f: "Akatsuki" in f.get("affiliations", ""))), c=1)
    B.add("Name a member of a Naruto clan", "Uchiha, Hyuga, Nara, Akimichi and the lesser-known clans.", IF(W, ["characters"], ch(lambda f: f.get("clan"))), c=1)
    B.add("Name a non-human Naruto character", "Summons, ninken, tailed beasts, celestial beings and other creatures.", IF(W, ["characters"], ch(lambda f: f.get("species") not in ("Human", "", None))), c=1)
    B.add("Name a missing-nin", "Shinobi who abandoned their village.", IF(W, ["characters"], ch(lambda f: has(f.get("classification"), "Missing-nin"))), c=1)
    B.add("Name a Naruto jutsu or ninja technique", "Thousands of named techniques exist.", IF(W, ["jutsu"]))
    B.add("Name a ninja tool, weapon or item", "Kunai are too easy. Think deeper.", IF(W, ["tools"]))
    B.add("Name a place in the Naruto world", "Villages, countries, landmarks and battlefields.", IF(W, ["places"]))
    B.add("Name a Naruto clan", "Famous bloodlines and forgotten families.", IF(W, ["clans"]))
    B.add("Name a team or organization in Naruto", "Squads, task forces and secret groups.", IF(W, ["teams"]))
    B.add("Name a Naruto story arc or big event", "Manga, anime and filler arcs.", IF(W, ["arcs"]))
    B.add("Name a Naruto term", "Ranks, concepts and world terminology.", IF(W, ["terms"]))
    B.add("Name a Naruto song", "Openings, endings and soundtrack themes.", IF(W, ["songs"]))
    B.add("Name a Naruto video game", "Ultimate Ninja, Storm and every other game.", IF(W, ["games"], keep_paren=True))
    if not B.add("Name a creature or animal in Naruto", "Summons, ninken, tailed beasts and wild animals.", IF(W, ["creatures"])): B.add_hand("Name a creature or animal in Naruto")
    B.add_hand("Name a Naruto villain or antagonist", c=1)
    B.add_hand("Name a rank, title, team or group in Naruto")
    return B

def onepiece():
    W = Wiki("onepiece"); B = Bank("onepiece")
    B.add("Name a One Piece character", "Pirates, Marines, civilians and monsters. Deep cuts score big.", IF(W, ["characters"]), c=1)
    B.add("Name a female One Piece character", "From Nami to the deepest cuts.", IF(W, ["female"]), c=1)
    B.add("Name a One Piece character who died", "Gone but not forgotten.", IF(W, ["deceased"]), c=1)
    B.add("Name a swordsman in One Piece", "Anyone who fights with a blade.", IF(W, ["swordsmen"]), c=1)
    B.add("Name an Observation Haki user", "Those who can sense what is coming.", IF(W, ["observation"]), c=1)
    B.add("Name an Armament Haki user", "Black-armored fists and blades.", IF(W, ["armament"]), c=1)
    B.add("Name a pirate captain", "Captains of every crew, great and small.", IF(W, ["captains"]), c=1)
    B.add("Name a pirate", "Crew members from every sea.", IF(W, ["pirates"], lambda t: not t.endswith("Pirates") and not t.endswith("Crew")), c=1)
    B.add("Name a Devil Fruit user", "Anyone who ate a Devil Fruit.", IF(W, ["dfusers"]), c=1)
    B.add("Name a Devil Fruit", "Paramecia, Zoan and Logia.", IF(W, ["fruits"], lambda t: t.endswith("Mi")))
    B.add("Name an island or place in One Piece", "Islands, kingdoms, towns and landmarks.", IF(W, ["places"]))
    B.add("Name a sword, weapon or item in One Piece", "Famous blades and wacky gadgets.", IF(W, ["weapons"]))
    B.add("Name a ship in One Piece", "Pirate ships and Marine vessels.", IF(W, ["ships"]))
    B.add("Name a pirate crew or organization in One Piece", "Crews great and small.", IF(W, ["crews"]))
    B.add("Name a Giant in One Piece", "Elbaf and beyond.", IF(W, ["giants"]), c=1)
    B.add("Name an animal in One Piece", "Sea Kings, lions and the strange.", IF(W, ["animals"]))
    B.add("Name a One Piece term", "Concepts and world terminology.", IF(W, ["terms"]))
    B.add_hand("Name a One Piece villain or antagonist", c=1)
    B.add_hand("Name a Marine or World Government member", c=1)
    B.add_hand("Name a Straw Hat attack or technique")
    B.add_hand("Name a One Piece arc")
    return B

def lol():
    W = Wiki("lol"); B = Bank("lol")
    ab = jload(os.path.join(RAW, "lol", "abilities.json"), {}); sk = jload(os.path.join(RAW, "lol", "skins.json"), [])
    champ_score = {strip_paren(t): W.score.get(t, 0) for t in W.sets["champions"]}
    B.add("Name a League of Legends champion", "More than 170 champions. Deep cuts score big.", IF(W, ["champions"], alias_ok=champ_alias_ok), c=1)
    for k, p in (("melee", "melee"), ("ranged", "ranged"), ("top", "Top lane"), ("jungle", "Jungle"), ("mid", "Mid lane"), ("support", "Support")):
        pass
    B.add("Name a melee champion", "Close-range fighters.", IF(W, ["melee"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a ranged champion", "Keep your distance.", IF(W, ["ranged"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a Top lane champion", "Bruisers, tanks and splitpushers.", IF(W, ["top"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a Jungle champion", "Ganking and camp clearing.", IF(W, ["jungle"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a Mid lane champion", "Mages and assassins.", IF(W, ["mid"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a Support champion", "Enchanters, tanks and mages.", IF(W, ["support"], alias_ok=champ_alias_ok), c=1)
    B.add("Name a League of Legends item (current or past)", "Including items that have been removed.", IF(W, ["items"]))
    B.add("Name a rune, mastery or summoner spell", "Current and removed.", IF(W, ["runes", "summoners"]))
    B.add("Name a place in Runeterra", "Regions, cities and landmarks.", IF(W, ["places"]))
    B.add("Name a species or race in Runeterra", "Yordles, Vastayan, Darkin and more.", IF(W, ["species"]))
    B.add("Name a gameplay term", "Mechanics, concepts and jargon.", IF(W, ["terms"]))
    B.add("Name a jungle or Rift monster", "Camps, epic monsters and removed monsters.", IF(W, ["monsters"]))
    # abilities: one answer per ability name, popularity = the champion's popularity
    items = []
    for c, d in ab.items():
        for a in d["abilities"]:
            if re.search(r"\s\d$", a): continue
            items.append({"name": a, "aliases": [], "score": champ_score.get(c, 0)})
    B.add("Name a champion's ability", "Passives, Qs, Ws, Es and ultimates.", items)
    # skins: the skin name together with the champion ("Pool Party Ahri" style names are kept as the wiki names them)
    items = []
    for s in sk:
        if s["name"] == "Original" or s["avail"] in ("Canceled", "Upcoming"): continue
        nm = f'{s["name"]} {s["champ"]}'
        rare = {"Legacy": 0.5, "Rare": 0.1, "Limited": 0.1, "Removed": 0.1}.get(s["avail"], 1)
        items.append({"name": nm, "aliases": [], "score": champ_score.get(s["champ"], 0) * rare + (1 if s["avail"] == "Available" else 0)})
    B.add("Name a League of Legends skin", "Skins are named as the champion plus the skin line.", items)
    for p in ("Name a League of Legends pro player", "Name a League of Legends term or slang", "Name a League of Legends skin line", "Name a male champion", "Name a female champion"):
        B.add_hand(p, c=1 if "pro" in p or "male" in p else 0)
    return B

def pokemon():
    W = Wiki("pokemon"); B = Bank("pokemon")
    B.add("Name a Pokémon", "Every Pokémon from every generation counts.", IF(W, ["pokemon"]), c=0)
    for g, k, r in (("Kanto", "gen1", "I"), ("Johto", "gen2", "II"), ("Hoenn", "gen3", "III"), ("Sinnoh", "gen4", "IV"), ("Unova", "gen5", "V")):
        titles = [t for t in W.sets["pokemon"]]  # per-generation lists come from the same category order; rebuilt below
    types = ["normal", "fire", "water", "electric", "grass", "ice", "fighting", "poison", "ground", "flying", "psychic", "bug", "rock", "ghost", "dragon", "dark", "steel", "fairy"]
    for t in types:
        B.add(f"Name {'an' if t in ('electric','ice') else 'a'} {t.capitalize()}-type Pokémon", f"A Pokémon with {t.capitalize()} as its main type.", IF(W, [t]))
    B.add("Name a Legendary or Mythical Pokémon", "Boxart stars and event exclusives.", IF(W, ["legendary"]))
    B.add("Name a Pokémon in the Field Egg Group", "Common breeders.", IF(W, ["field"]))
    B.add("Name a Pokémon move", "Every attack from every game.", IF(W, ["moves"]))
    B.add("Name a Pokémon signature move", "Moves tied to one species or a few.", IF(W, ["signature"]))
    B.add("Name a Pokémon item", "Poké Balls, berries, held items and more.", IF(W, ["items"]))
    B.add("Name a Pokémon ability", "Passive abilities from every game.", IF(W, ["abilities"]))
    B.add("Name a food or drink in Pokémon", "Lemonade, Poképuffs, curry and more.", IF(W, ["foods"]))
    B.add("Name a location from the Kanto through Unova games", "Towns, routes, caves and buildings.", IF(W, ["places"]))
    for r in ("Kanto", "Johto", "Hoenn", "Sinnoh", "Unova"):
        B.add(f"Name a location in {r}", f"Places you can visit in {r}.", IF(W, [r.lower()]))
    B.add("Name a Gym Leader or Elite Four member", "Badge givers and top trainers from every region.", IF(W, ["gymleaders", "elite4"]), c=1)
    B.add("Name a Trainer class", "Youngster, Ace Trainer and the rarer classes.", IF(W, ["trainerclasses"]))
    B.add("Name a Pokémon villain", "Team bosses, grunts and loners.", IF(W, ["antagonists"]), c=1)
    B.add("Name a character from the Pokémon anime", "Trainers, rivals, professors and more.", IF(W, ["chars"]), c=1)
    B.add("Name an island in the Pokémon world", "Islands from the games and anime.", IF(W, ["islands"]))
    B.add("Name a town or city from the Pokémon world", "Settlements across the regions.", IF(W, ["towns"]))
    B.add("Name a Team Rocket member", "Grunts, executives and bosses.", IF(W, ["rocket"], lambda t: not t.startswith("Team Rocket")), c=1)
    B.add("Name a Team Plasma member", "Sages, Shadow Triad and grunts.", IF(W, ["plasma"]), c=1)
    B.add_hand("Name a Pokémon trainer or character", c=1)
    return B
