from mw import *
import json
W={
"naruto":["Jutsu","Tools","Locations","Clans","Teams","Arcs","Species","Villages","Countries","Kekkei Genkai","Chakra Natures","Characters","Naruto Terms","Ninja Ranks","Video games","Songs"],
"onepiece":["Swordsmen","Swords","Ships","Pirate Ships","Terms","Animals","Pirate Captains","Marine Vice Admirals","Paradise Islands","New World Islands","New World Locations","East Blue Locations","Towns and Cities","Shown Devil Fruits","Paramecia","Zoan","Logia","Female Characters","Male Characters","Deceased Characters","Observation Haki Users","Armament Haki Users","Whole Cake Island Saga Antagonists","Marine Groups","World Government Kingdoms","Living Weapons","Arcs","Sagas","Foods","Dishes","Techniques","Attacks","Weapons","Organizations","Pirate Crews","Pirates","Marines","Mink","Fish-Men","Giants","Bounties"],
"lol":["Champions","Removed items","Places","Species","Legendary items","Epic items","Basic items","Boots items","Starter items","Consumable items","Summoner spells","Removed summoner spells","Removed runes","Removed masteries","Removed monsters","Summoner's Rift monsters","Skins","Skin lines","Riot Games staff","Chibi Champion","Melee champion","Ranged champion","Top champion","Jungle champion","Support champion","Middle champion","Bottom champion","Items","Runes","Keystone runes","Game modes","Gameplay elements","Terms","Glossary","Lore of Demacia","Lore of Noxus","Lore of Ionia","Lore of Piltover","Lore of Zaun","Lore of Freljord","Lore of Shurima","Lore of Targon","Lore of Bilgewater","Lore of the Shadow Isles","Lore of the Void","Lore of Bandle City","Lore of Ixtal"],
"pokemon":["Gym Leaders","Elite Fours","Trainer classes","Key items","Held items","Items","Foods and drinks","Towns","Cities","Routes","Kanto locations","Johto locations","Hoenn locations","Sinnoh locations","Unova locations","Generation I Pokémon","Generation II Pokémon","Generation III Pokémon","Generation IV Pokémon","Generation V Pokémon","Legendary Pokémon","Mythical Pokémon","Berries","TMs","Abilities","Moves","Pokémon types","Islands","Regions","Pokémon Contest","Villains","Antagonists","Professors","Pokémon professors","Champions","Game characters","Characters in the games","Pokémon games","Team Rocket","Team Aqua","Team Magma","Team Galactic","Team Plasma"],
}
res={}
for w,cs in W.items():
    for c in cs:
        try:
            m=members(w,c,ns=0)
        except Exception as e:
            m=[]
        res[f"{w}:{c}"]=len(m)
        if m: json.dump(m,open(os.path.join(ROOT,f"cat-{w}-{c.replace('/','_')}.json"),"w"))
print({k:v for k,v in res.items() if v})
print("EMPTY:",[k for k,v in res.items() if not v])
