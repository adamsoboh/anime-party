"""Build the combined Round 4 + 5 review form (/home/claude/review45/index.html)."""
import json, re, os, html
ROOT = os.path.join(os.path.dirname(__file__), "..")
GN = {"anime": "All Anime", "naruto": "Naruto", "onepiece": "One Piece", "lol": "League of Legends", "pokemon": "Pokémon"}
LIVE = {}
for t in GN:
    rows = [json.loads(l.rstrip(",")) for l in open(os.path.join(ROOT, f"data-{t}.js")).read().split("\n") if l.startswith('{"p"')]
    LIVE[t] = [(o["p"], len(o["e"].split(",")) if o.get("e") else len((o.get("a") or "").split("|")), o.get("g", "")) for o in rows if not o.get("r")]
def P(p, n, ex=(), last=()): return {"p": p, "n": n, "ex": list(ex), "last": list(last), "h": ""}
F = []
def add(game, fam, note, kind, src, ps, rnd):
    if ps: F.append({"id": len(F) + 1, "game": game, "fam": fam, "note": note, "kind": kind, "src": src, "ps": ps, "round": rnd})
# ---------- Round 4: two-part prompts (from the round 4 form) ----------
R4 = [
 ("Naruto", "Rank + village", "From the wiki's rank and village data. Only combos with 20+ answers.", "Narutopedia structured data", [
  P("Name a Hidden Leaf genin", 69, ["Naruto Uzumaki", "Sasuke Uchiha"], ["Midori (game)", "Yagura (anime)"]), P("Name a Hidden Sand genin", 28, ["Gaara", "Temari"], ["Team Goji Leader", "Arashi Umeya"]),
  P("Name a Hidden Leaf chunin", 53, ["Sakura Haruno", "Shikamaru Nara"], ["Yatogo Ryūgen", "Kabure Tokisuki"]), P("Name a Hidden Leaf jonin", 58, ["Kakashi Hatake", "Sakura Haruno"], ["Uroko Kurama", "Kunugi Mokume"]),
  P("Name a Hidden Sand jonin", 21, ["Temari", "Kankurō"], ["Otokaze", "Ikanago"]), P("Name a Hidden Leaf ANBU member", 60, ["Orochimaru", "Sai"], ["Kagura (game)", "Kō (Anbu)"])]),
 ("Naruto", "Element + village", "Naruto himself counts for most elements (Six Paths), so he'd often be the example. I'd pick a different example.", "Narutopedia structured data", [
  P("Name a Hidden Leaf ninja who uses Fire Release", 47, ["Naruto Uzumaki", "Orochimaru"], ["Gennai", "Futsu"]), P("Name a Hidden Leaf ninja who uses Water Release", 50, ["Naruto Uzumaki", "Orochimaru"], ["Kakoi", "Aoneko"]),
  P("Name a Hidden Mist ninja who uses Water Release", 33, ["Obito Uchiha", "Kisame Hoshigaki"], ["Kiruru", "Gōzu"]), P("Name a Hidden Leaf ninja who uses Wind Release", 37, ["Naruto Uzumaki", "Orochimaru"], ["Bird-Masked Anbu Member", "Hayama Shirakumo"]),
  P("Name a Hidden Leaf ninja who uses Earth Release", 37, ["Naruto Uzumaki", "Orochimaru"], ["Dōshin", "Ankorodō Shop Owner"]), P("Name a Hidden Stone ninja who uses Earth Release", 23, ["Deidara", "Ōnoki"], ["Iwa Kunoichi", "Iwazō"]),
  P("Name a Hidden Leaf ninja who uses Lightning Release", 28, ["Naruto Uzumaki", "Orochimaru"], ["Kande Inabikari", "Hakubi Shin"])]),
 ("One Piece", "Haki + group", "Zoro shows up as a Marine because his wiki infobox lists a Marine connection. I'd hand-check these lists before building.", "One Piece Wiki infoboxes and Haki categories", [
  P("Name a Marine who can use Haki", 26, ["Roronoa Zoro", "X Drake"], ["Doll", "Tosa"]), P("Name a Beasts Pirate who can use Haki", 15, ["X Drake", "Kaidou"], ["Ulti", "Page One"])]),
 ("One Piece", "Devil Fruit + group", "Built from infobox Devil Fruit and affiliation fields.", "One Piece Wiki infoboxes", [
  P("Name a Marine with a Devil Fruit", 22, ["Caesar Clown", "X Drake"], ["Very Good", "Shu"]), P("Name a Big Mom Pirate with a Devil Fruit", 17, ["Charlotte Linlin", "Capone Bege"], ["Charlotte Galette", "Charlotte Opera"]),
  P("Name a Beasts Pirate with a Devil Fruit", 64, ["X Drake", "Kaidou"], ["Chochinman", "Snakeman (Gifter)"])]),
 ("One Piece", "Devil Fruit + home sea", "Built from infobox Devil Fruit and birthplace fields.", "One Piece Wiki infoboxes", [
  P("Name a Devil Fruit user from North Blue", 26, ["Trafalgar D. Water Law", "X Drake"], ["Sugar", "Giolla"]), P("Name a Devil Fruit user from Grand Line", 69, ["Tony Tony Chopper", "Charlotte Linlin"], ["Mansherry", "S-Wani"])]),
 ("Pokémon", "Type + fully evolved", "Final evolutions that aren't Legendary.", "PokeAPI (official game data)", [
  P(f"Name a fully evolved {t}-type Pokémon", n, ex, la) for t, n, ex, la in [
   ("Bug", 38, ["Butterfree", "Beedrill"], ["Lokix", "Rabsca"]), ("Dark", 30, ["Umbreon", "Greninja"], ["Kingambit", "Mabosstiff"]), ("Dragon", 20, ["Dragonite", "Garchomp"], ["Hydrapple", "Naganadel"]),
   ("Fighting", 28, ["Lucario", "Hitmonlee"], ["Quaquaval", "Grapploct"]), ("Fire", 29, ["Charizard", "Flareon"], ["Armarouge", "Ceruledge"]), ("Flying", 40, ["Charizard", "Butterfree"], ["Archeops", "Unfezant"]),
   ("Ghost", 28, ["Gengar", "Skeledirge"], ["Brambleghast", "Sinistcha"]), ("Grass", 49, ["Venusaur", "Meganium"], ["Brambleghast", "Sinistcha"]), ("Ground", 33, ["Nidoqueen", "Sandslash"], ["Toedscruel", "Runerigus"]),
   ("Normal", 44, ["Snorlax", "Pidgeot"], ["Maushold", "Arboliva"]), ("Poison", 34, ["Venusaur", "Gengar"], ["Grafaiai", "Naganadel"]), ("Psychic", 34, ["Gardevoir", "Espeon"], ["Espathra", "Rabsca"]),
   ("Rock", 26, ["Kabutops", "Tyranitar"], ["Glimmora", "Garganacl"]), ("Steel", 24, ["Lucario", "Bronzong"], ["Kingambit", "Archaludon"]), ("Water", 59, ["Blastoise", "Gyarados"], ["Palafin", "Wugtrio"])]]),
 ("Pokémon", "Type + Legendary", "Thin lists (10 to 23). Prompt never names a generation.", "PokeAPI (official game data)", [
  P(f"Name a Legendary or Mythical {t}-type Pokémon", n, ex, la) for t, n, ex, la in [
   ("Dragon", 14, ["Rayquaza", "Latios"], ["Miraidon", "Eternatus"]), ("Fairy", 10, ["Xerneas", "Magearna"], ["Fezandipiti", "Enamorus"]), ("Fighting", 10, ["Keldeo", "Cobalion"], ["Kubfu", "Okidogi"]),
   ("Flying", 11, ["Articuno", "Zapdos"], ["Tornadus", "Enamorus"]), ("Psychic", 23, ["Mewtwo", "Mew"], ["Cosmog", "Munkidori"]), ("Steel", 10, ["Jirachi", "Registeel"], ["Cobalion", "Solgaleo"])]]),
]
for g, fam, note, src, ps in R4: add(g, "Two-part: " + fam, note, "add", src, ps, "Round 4")
# ---------- Round 5: new prompts ----------
for f in json.load(open("/tmp/r5.json")):
    add(f["game"], f["fam"].replace("New: ", ""), f["note"], "add", f["src"], f["ps"], "Round 5")
# ---------- cut candidates from what's live now ----------
def live(t, rx, flags=0, exclude=None):
    return [P(p, n) for p, n, g in LIVE[t] if re.search(rx, p, flags) and not (exclude and re.search(exclude, p))]
VAGUE = ["Name an action anime", "Name an action comedy anime", "Name an adventure anime", "Name a comedy anime", "Name a dark comedy anime", "Name a dark fantasy anime", "Name a drama anime",
 "Name a family anime", "Name a fantasy anime", "Name a friendship anime", "Name a romantic comedy anime", "Name a seinen anime", "Name a shōjo anime", "Name a shōnen anime", "Name a tragedy anime",
 "Name an urban fantasy anime", "Name an anime about following your dream", "Name an anime about rivalry", "Name an anime about teamwork", "Name an anime with a female protagonist",
 "Name an anime with a male protagonist", "Name an anime with a time skip", "Name an anime with a tsundere", "Name an anime with child protagonists", "Name a family anime that is a stand-alone movie"]
CUTS = [
 ("All Anime", "Male/female character from a kind of anime", "Like 'Name a male anime character from an anime about teamwork'. I'd cut all of these.", live("anime", r"^Name an? (male|female) anime character from ")),
 ("All Anime", "Character from a kind of anime", "Like 'Name an anime character from a detective anime'. Keep the clear kinds, cut the vague ones?", live("anime", r"^Name an anime character from ")),
 ("All Anime", "Vague anime kinds", "Kinds too broad or fuzzy to know what counts, like 'about teamwork'.", [P(p, n) for p, n, g in LIVE["anime"] if p in VAGUE]),
 ("All Anime", "Kind + a second filter", "Like 'Name a psychological anime that is a stand-alone movie' or 'a parody anime with a MyAnimeList score of 7.0 or higher'.",
  live("anime", r"^Name an? \S.* anime (with a MyAnimeList score|that is a stand-alone movie|that was in Weekly Shōnen Jump|that is an original work)", exclude=r"^Name an anime ")),
 ("All Anime", "Single years", "Like 'Name an anime that first aired in 2005'. Decades would stay.", live("anime", r"first aired in (19|20)\d\d$")),
 ("All Anime", "Whole words in a title", "Letter prompts are gone. These whole-word ones stayed: 'Name an anime with “Dragon” in its title'. Keep or cut?", live("anime", r"in its title$")),
 ("Naruto", "'Connected to' prompts", "Built from links between wiki pages, the same source behind the wrong Shadow Imitation answers. Answers include anyone whose page mentions the subject.", live("naruto", r" connected to ")),
 ("Naruto", "Whole words in a jutsu name", "Letter prompts are gone. These stayed: 'Name a jutsu with “Shadow” in its name', plus 'known by a single name'. Keep or cut?", live("naruto", r"in its name$|known by a single name")),
 ("One Piece", "'Connected to' prompts", "Built from links between wiki pages, like the Naruto ones. Answers include anyone whose page mentions the subject.", live("onepiece", r" connected to ")),
 ("Pokémon", "Game-stat traits", "You said the catch-rate one is fine. Note which others to cut (or rate low to cut most).",
  live("pokemon", r"catch rate|genderless|differences between males and females|only one type|two types|female-heavy|male-heavy")),
 ("League of Legends", "Ability-type and class combos", "Like 'Name a melee champion that uses Mana'.",
  live("lol", r"^Name an? (\w+ )?League of Legends champion (that uses Mana|who is played|with an? (dash|form of immunity|knock up|knockback|move speed boost|self-heal|shield|stun|way to become untargetable|execute|slow))|^Name an? (melee|ranged) League of Legends champion$")),
 ("League of Legends", "Whole words in a skin name", "Letter prompts are gone. These stayed: 'Name a skin with “Star” in its name'. Keep or cut?", live("lol", r"skin with “.*” in its name")),
]
for g, fam, note, ps in CUTS: add(g, "Cut? " + fam, note, "cut", "Live in the game now", ps, "Round 4" if "connected" not in fam.lower() and "Whole words" not in fam else "New check")
order = ["Naruto", "One Piece", "League of Legends", "Pokémon", "All Anime"]
F.sort(key=lambda f: (order.index(f["game"]), f["kind"] != "add", f["round"], f["id"]))
for i, f in enumerate(F): f["id"] = i + 1
SUM = [{"g": g, "now": len(LIVE[t]), "add": sum(len(f["ps"]) for f in F if f["game"] == g and f["kind"] == "add")} for t, g in GN.items()]
SUM.sort(key=lambda s: order.index(s["g"]))
DATA = json.dumps({"F": F, "S": SUM}, ensure_ascii=False).replace("</", "<\\/")
page = open(os.path.join(os.path.dirname(__file__), "review45.html")).read().replace("__DATA__", DATA)
open("/home/claude/review45/index.html", "w").write(page)
print(len(F), "cards,", sum(len(f["ps"]) for f in F), "prompts")
for s in SUM: print(s)
for f in F: print(f["id"], f["game"], f["kind"], f["round"], f["fam"], len(f["ps"]))
