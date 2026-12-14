"""Casual-friendly curation applied when a bank is written: drops whole question types players find hard or boring,
caps families that would flood the rotation, and keeps 'connected to' prompts to the obvious hubs (with plain-language names)."""
import re, random, collections
NARUTO_HUBS = {"Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Kakashi Hatake", "Itachi Uchiha", "Madara Uchiha", "Jiraiya", "Orochimaru", "Minato Namikaze", "Gaara", "Hinata Hyūga", "Tsunade", "Obito Uchiha", "Rock Lee", "Might Guy", "Shikamaru Nara", "Neji Hyūga", "Boruto Uzumaki", "Hashirama Senju", "Deidara", "Kisame Hoshigaki", "Akatsuki", "Hokage", "Konohagakure", "Sunagakure", "Kumogakure", "Kirigakure", "Iwagakure", "Team 7", "Sannin", "Uchiha Clan", "Sharingan", "Rasengan", "Byakugan", "Tailed Beast", "Jinchūriki", "Kurama", "Fire Release", "Water Release", "Wind Release", "Lightning Release", "Earth Release"}
NARUTO_PLAIN = {"Konohagakure": "the Hidden Leaf Village", "Sunagakure": "the Hidden Sand Village", "Kumogakure": "the Hidden Cloud Village", "Kirigakure": "the Hidden Mist Village", "Iwagakure": "the Hidden Stone Village",
                "Amegakure": "the Hidden Rain Village", "Otogakure": "the Hidden Sound Village", "Takigakure": "the Hidden Waterfall Village", "Kusagakure": "the Hidden Grass Village", "Akatsuki": "the Akatsuki", "Hokage": "the Hokage", "Kurama": "Kurama the Nine-Tails",
                "Sannin": "the Legendary Sannin", "Tailed Beast": "the Tailed Beasts", "Jinchūriki": "a Jinchūriki", "Uchiha Clan": "the Uchiha Clan", "Team 7": "Team 7"}
OP_HUBS = {"Nami", "Sanji", "Usopp", "Franky", "Brook", "Tony Tony Chopper", "Nico Robin", "Roronoa Zoro", "Portgas D. Ace", "Sabo", "Shanks", "Trafalgar D. Water Law", "Edward Newgate", "Kaidou", "Charlotte Linlin", "Marshall D. Teach", "Gol D. Roger", "Dracule Mihawk", "Donquixote Doflamingo", "Crocodile", "Boa Hancock", "Monkey D. Garp", "Monkey D. Dragon", "Eustass Kid", "Enel", "Rob Lucci", "Jinbe", "Straw Hat Pirates", "Whitebeard Pirates", "Blackbeard Pirates", "Big Mom Pirates", "Beasts Pirates", "Red Hair Pirates", "Heart Pirates", "Roger Pirates", "Marine Headquarters", "Devil Fruit", "Grand Line", "East Blue", "Wano Country", "Dressrosa", "Arabasta Kingdom", "Marineford", "Impel Down", "Four Emperors", "Seven Warlords of the Sea", "Revolutionary Army", "World Government", "Baroque Works", "Whole Cake Island", "Skypiea", "Thousand Sunny", "Going Merry", "Water 7", "Enies Lobby", "Zou", "Egghead", "Fish-Man Island", "Sabaody Archipelago", "Punk Hazard", "Thriller Bark"}
OP_PLAIN = {"Arabasta Kingdom": "Alabasta", "Wano Country": "Wano", "Marine Headquarters": "the Marines", "Four Emperors": "the Four Emperors", "Seven Warlords of the Sea": "the Seven Warlords", "Revolutionary Army": "the Revolutionary Army", "World Government": "the World Government", "Devil Fruit": "Devil Fruits"}
def hub_rule(hubs, plain, rx):
    def f(c):
        m = re.search(rx, c["p"])
        if not m: return True
        h = m.group(1)
        if h not in hubs: return False
        if h in plain: c["p"] = c["p"][:m.start(1)] + plain[h] + c["p"][m.end(1):]
        return True
    return f
def plain_only(plain, rx):
    def f(c):
        m = re.search(rx, c["p"])
        if m and m.group(1) in plain: c["p"] = c["p"][:m.start(1)] + plain[m.group(1)] + c["p"][m.end(1):]
        return True
    return f
RULES = {
 "naruto": {"drop": r"^(naruto:episode|naruto:chapter|char debut|naruto:song|char voice|char blood|jutsu connected|char boruto|char species|char clan|naruto:game)", "cap": {"char name letters": 20, "char name parts": 8, "jutsu letters": 10, "jutsu words": 18, "char connected to": 90, "char nature": 8, "char uses jutsu": 12, "jutsu by user": 20},
            "fn": [hub_rule(NARUTO_HUBS, NARUTO_PLAIN, r"connected to (.+)$"), plain_only(NARUTO_PLAIN, r"affiliated with (.+)$")]},
 "onepiece": {"drop": r"^(op:chapter|op:episode|op:song|op:cover)", "cap": {"op char name letters": 20, "op char name parts": 8, "op char connected to": 90, "op char category": 14}, "fn": [hub_rule(OP_HUBS, OP_PLAIN, r"connected to (.+)$")]},
 "lol": {"drop": r"^(pro |lol:pro|lol:staff|lol:tft|lol:lorcard|mix |item cost|lol champ stats|lol champ rating|skin price|skin availability|skin year|skin role|ability role|lol champ release|lol champ difficulty|lol:rune|lol:monster|item tier|item stat)", "cap": {"skin letters": 20, "ability letters": 12, "item letters": 10, "lol champ name letters": 8, "skin words": 8, "lol champ ability category": 40}, "fn": []},
 "pokemon": {"drop": r"^(pk:moves learned|pk:pokédex words|pk:base stats|pk:size|pk:name length|pk:dex region|pk:egg group|pk:body shape|pk:habitat|pk:abilities|move power|move pp|move accuracy|move generation|move priority|move name|mv:all|ab:)", "cap": {"pk:name letters": 26, "pk:evolution": 40, "pk:generation": 28, "pk:traits": 70}, "fn": [lambda c: not re.search(r"egg cycles|weigh|tall|body shape|base |habitat|egg group|ability|Pokédex|learn", c["p"])]},
}
def legacy_ok(topic, p):
    r = RULES.get(topic)
    return not (r and (re.search(r["drop"], p.get("g", ""), re.I) or re.search(r"pro player|pro_player", p.get("p", ""), re.I) or p.get("g", "").startswith("lol:mix")))
def curate(topic, cands, dropped):
    r = RULES.get(topic)
    if not r: return cands
    rng = random.Random(17); out = []; byg = collections.defaultdict(list)
    drop = re.compile(r["drop"], re.I)
    for c in cands:
        if drop.search(c["g"]): dropped.append((c["p"], "curated out")); continue
        if not all(f(c) for f in r["fn"]): dropped.append((c["p"], "not an obvious hub")); continue
        byg[c["g"]].append(c)
    keep = []
    for g, lst in byg.items():
        cap = r["cap"].get(g)
        if cap and len(lst) > cap: lst.sort(key=lambda c: (c["prio"], rng.random())); dropped.append((g, "capped")); lst = lst[:cap]
        keep += lst
    return sorted(keep, key=lambda c: c["seq"])
