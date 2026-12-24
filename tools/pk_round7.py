"""Pokémon round 7 trial types (follows tools/decisions/RULES.md). Sources: PokéAPI lists saved in raw/pokemon/api
(forms, moves, item categories). Writes /tmp/pk7.json; changes nothing in the game."""
import json, re, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank, unpack
b = Bank("pokemon", "2026-12-26")
ASKED = {r["p"] for r in b.rows} | {r.get("k") for r in b.rows if r.get("k")}
A = os.path.join(os.path.dirname(__file__), "..", "raw", "pokemon", "api")
J = lambda f: json.load(open(f"{A}/{f}.json"))
POKE_IDS = set(unpack(b.rows[b.find("Name a Pokémon")]["e"]))
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower().replace("♀", "f").replace("♂", "m"))
BYN = {}
for j in POKE_IDS:
    for n in b.ENT[j].split("/"): BYN.setdefault(norm(n), b.ENT[j].split("/")[0])
def species(slug):
    for cut in range(slug.count("-") + 1, 0, -1):
        k = norm("-".join(slug.split("-")[:cut]))
        if k in BYN: return BYN[k]
    return None
def title(slug): return " ".join(w.upper() if w in ("g", "z") else w.capitalize() for w in slug.replace("--", "-").split("-")).replace("G Max", "G-Max")
FIX = {"10 000 000 Volt Thunderbolt": "10,000,000 Volt Thunderbolt", "Lets Snuggle Forever": "Let's Snuggle Forever", "Soul Stealing 7 Star Strike": "Soul-Stealing 7-Star Strike",
       "Up Grade": "Up-Grade", "Kings Rock": "King's Rock", "Light That Burns The Sky": "Light That Burns the Sky", "Guardian Of Alola": "Guardian of Alola"}
def tidy(n): n = re.sub(r" (Held|Bag)$", "", n); return FIX.get(n, n)
def stone_rank(n):   # a Mega Stone is as well known as its Pokémon: Charizardite X ranks with Charizard
    k = norm(n); best = None
    for sp_k, sp in BYN.items():
        if len(sp_k) >= 4 and k.startswith(sp_k[:max(4, len(sp_k) - 3)]) and (best is None or len(sp_k) > len(best[0])): best = (sp_k, sp)
    return b.by.get(best[1].lower(), 10**6) if best else 10**6
def rank(names):
    seen = list(dict.fromkeys(names))
    return sorted(seen, key=lambda n: (b.by.get(n.lower(), 10**6), seen.index(n)))
OUT = []
def add(fam, p, note, names, src, ex=None, min_n=23):
    if p in ASKED: print("  already asked:", p); return
    ns = rank([tidy(n) for n in names if n])
    if "Mega Stone" in p: ns = sorted(ns, key=stone_rank)
    if len(ns) < min_n: print(f"  too few ({len(ns)}):", p); return
    OUT.append({"fam": fam, "p": p, "note": note, "src": src, "n": len(ns), "all": ns, "ex": ex if ex in ns else ns[0], "aliases": {}, "owners": {}})

forms = [r["name"] for r in J("pokemon_limit_2000")["results"]]
add("Special forms", "Name a Pokémon that can Mega Evolve", "Any Pokémon with a Mega Evolution, from X and Y onward (Legends: Z-A included).", [species(f) for f in forms if re.search(r"-mega(-[xyz])?$", f)], "PokéAPI forms", ex="Charizard")
add("Special forms", "Name a Pokémon with a Gigantamax form", "Pokémon that can Gigantamax in Sword and Shield.", [species(f) for f in forms if f.endswith("-gmax")], "PokéAPI forms", ex="Charizard")
add("Special forms", "Name a Pokémon with a regional form (Alolan, Galarian, Hisuian or Paldean)", "Any Pokémon with a regional variant.", [species(f) for f in forms if re.search(r"-(alola|galar|hisui|paldea)(-|$)", f)], "PokéAPI forms", ex="Vulpix")
STARTERS = ["Bulbasaur", "Charmander", "Squirtle", "Chikorita", "Cyndaquil", "Totodile", "Treecko", "Torchic", "Mudkip", "Turtwig", "Chimchar", "Piplup", "Snivy", "Tepig", "Oshawott",
            "Chespin", "Fennekin", "Froakie", "Rowlet", "Litten", "Popplio", "Grookey", "Scorbunny", "Sobble", "Sprigatito", "Fuecoco", "Quaxly", "Pikachu", "Eevee"]
if False: add("Starters", "Name a starter Pokémon (the one you pick at the start)", "Every first-partner Pokémon, Kanto to Paldea, plus Pikachu and Eevee from Yellow and Let's Go.", STARTERS, "Main-series games (first partners)", ex="Charmander")
LINES = ["Bulbasaur", "Ivysaur", "Venusaur", "Charmander", "Charmeleon", "Charizard", "Squirtle", "Wartortle", "Blastoise", "Chikorita", "Bayleef", "Meganium", "Cyndaquil", "Quilava", "Typhlosion",
         "Totodile", "Croconaw", "Feraligatr", "Treecko", "Grovyle", "Sceptile", "Torchic", "Combusken", "Blaziken", "Mudkip", "Marshtomp", "Swampert", "Turtwig", "Grotle", "Torterra",
         "Chimchar", "Monferno", "Infernape", "Piplup", "Prinplup", "Empoleon", "Snivy", "Servine", "Serperior", "Tepig", "Pignite", "Emboar", "Oshawott", "Dewott", "Samurott",
         "Chespin", "Quilladin", "Chesnaught", "Fennekin", "Braixen", "Delphox", "Froakie", "Frogadier", "Greninja", "Rowlet", "Dartrix", "Decidueye", "Litten", "Torracat", "Incineroar",
         "Popplio", "Brionne", "Primarina", "Grookey", "Thwackey", "Rillaboom", "Scorbunny", "Raboot", "Cinderace", "Sobble", "Drizzile", "Inteleon", "Sprigatito", "Floragato", "Meowscarada",
         "Fuecoco", "Crocalor", "Skeledirge", "Quaxly", "Quaxwell", "Quaquaval"]
missing = [n for n in LINES if n.lower() not in b.by]; print("starter names not in bank:", missing)
add("Starters", "Name a starter Pokémon or one of its evolutions", "Any first-partner Pokémon from Kanto to Paldea, or what it evolves into.", LINES, "Main-series games (first partners and their evolution lines)", ex="Charizard")
moves = [r["name"] for r in J("move_limit_2000")["results"]]
ZM = [title(re.sub(r"--(physical|special)$", "", m)) for m in moves if m.endswith(("--physical", "--special"))] + [title(m) for m in moves if m in (
      "catastropika", "10-000-000-volt-thunderbolt", "stoked-sparksurfer", "extreme-evoboost", "pulverizing-pancake", "genesis-supernova", "sinister-arrow-raid", "malicious-moonsault",
      "oceanic-operetta", "guardian-of-alola", "soul-stealing-7-star-strike", "clangorous-soulblaze", "splintered-stormshards", "lets-snuggle-forever", "searing-sunraze-smash",
      "menacing-moonraze-maelstrom", "light-that-burns-the-sky")]
add("Legacy battle mechanics", "Name a Z-Move", "The once-per-battle moves from Sun and Moon, type Z-Moves and signature ones like Catastropika.", ZM, "PokéAPI moves", ex="Inferno Overdrive")
MX = [title(m) for m in moves if m.startswith("max-") or m.startswith("g-max-")]
add("Legacy battle mechanics", "Name a Max Move or G-Max Move", "Dynamax moves from Sword and Shield: Max Flare, Max Airstream, G-Max Wildfire and more.", MX, "PokéAPI moves", ex="Max Flare")
add("Legacy battle mechanics", "Name a Mega Stone", "The held stones that trigger Mega Evolution: Charizardite X, Lucarionite and the rest.", [title(i["name"]) for i in J("item-category_mega-stones")["items"]], "PokéAPI item category", ex="Charizardite X")
add("Items", "Name a Z-Crystal", "The crystals that power Z-Moves: Firium Z, Pikanium Z and more.", [title(i["name"]) for i in J("item-category_z-crystals")["items"]], "PokéAPI item category", ex="Firium Z")
add("Items", "Name an evolution item", "Items that make a Pokémon evolve: stones, King's Rock, Metal Coat, Dragon Scale and more.", [title(i["name"]) for i in J("item-category_evolution")["items"]], "PokéAPI item category", ex="Fire Stone")
json.dump(OUT, open("/tmp/pk7.json", "w"), ensure_ascii=False)
print(len(OUT), "candidates")
for o in OUT: print(f"{o['n']:5}  {o['p']} | ex {o['ex']} | {o['all'][:5]} … {o['all'][-3:]}")
