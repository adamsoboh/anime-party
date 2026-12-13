// Anime Party · Pokémon question bank (same layout as Petri Party's bank.js).
// OPEN = "Name a ___" prompts for the Daily Party and Party Mode.
//   a: answers separated by |, each written as  Answer/other spelling:tier
//   tier 1 = the obvious answer (10 pts) ... tier 5 = the rarest (100 pts). n = a short note shown after answering.
// RECALL = single-answer questions for Endless, Flashcards and Review, grouped by subject.
//   Each line is  difficulty(1-3)|question|answer/other accepted answers
window.GAME = {"id": "pokemon", "name": "Pokémon", "icon": "⚡", "topic": "Pokémon", "tagline": "Name the rarest Pokémon, people and places you can"};
window.OPEN = [
{p:"Name a starter Pokémon",n:"Main-series games offer a Grass, Fire or Water starter. Yellow and the Let's Go games gave Pikachu or Eevee.",a:"Charmander:1|Bulbasaur:1|Squirtle:1|Pikachu:2|Eevee:3|Chikorita:3|Cyndaquil:3|Totodile:3|Treecko:3|Torchic:3|Mudkip:3|Piplup:3|Turtwig:4|Chimchar:4|Snivy:4|Tepig:4|Oshawott:4|Fennekin:4|Froakie:4|Rowlet:4|Litten:4|Chespin:4|Popplio:4|Grookey:4|Scorbunny:4|Sobble:4|Sprigatito:4|Fuecoco:4|Quaxly:4"},
{p:"Name a Legendary Pokémon",n:"Legendaries are usually one of a kind. Mythicals like Mew are counted separately.",a:"Mewtwo:1|Lugia:2|Rayquaza:2|Articuno:2|Zapdos:2|Moltres:2|Ho-Oh/Ho Oh:3|Groudon:3|Kyogre:3|Dialga:3|Palkia:3|Giratina:3|Reshiram:4|Zekrom:4|Kyurem:4|Xerneas:4|Yveltal:4|Solgaleo:4|Lunala:4|Zacian:4|Koraidon:4|Miraidon:4|Raikou:4|Entei:4|Suicune:4|Regirock:4|Regice:4|Registeel:4|Latias:4|Latios:4|Zygarde:4|Necrozma:4|Zamazenta:4|Eternatus:4|Regigigas:4|Uxie:4|Mesprit:4|Azelf:4|Heatran:4|Cresselia:4|Cobalion:4|Terrakion:4|Virizion:4|Tornadus:4|Thundurus:4|Landorus:4|Tapu Koko:4|Urshifu:4|Calyrex:4|Ogerpon:4|Terapagos:4|Tapu Lele:5|Tapu Bulu:5|Tapu Fini:5|Cosmog:5|Type: Null/Type Null:5|Silvally:5|Kubfu:5|Glastrier:5|Spectrier:5|Regieleki:5|Regidrago:5|Enamorus:5|Wo-Chien:5|Chien-Pao:5|Ting-Lu:5|Chi-Yu:5|Okidogi:5|Munkidori:5|Fezandipiti:5"},
{p:"Name a Mythical Pokémon",n:"Mythical Pokémon are usually only available through special events.",a:"Mew:1|Celebi:2|Arceus:2|Darkrai:2|Jirachi:3|Deoxys:3|Shaymin:3|Manaphy:4|Victini:4|Meloetta:4|Genesect:4|Diancie:4|Hoopa:4|Marshadow:4|Zeraora:4|Phione:4|Keldeo:4|Volcanion:4|Magearna:4|Meltan:4|Melmetal:4|Zarude:4|Pecharunt:5"},
{p:"Name an Eeveelution",n:"Eevee has eight evolutions, triggered by stones, friendship, time of day or location.",a:"Vaporeon:1|Jolteon:1|Flareon:1|Espeon:2|Umbreon:2|Sylveon:2|Leafeon:3|Glaceon:3"},
{p:"Name a Ghost-type Pokémon",n:"Gastly, Haunter and Gengar were the only Ghost types in Generation 1.",a:"Gengar:1|Gastly:2|Haunter:2|Mimikyu:2|Misdreavus:3|Sableye:3|Rotom:3|Giratina:3|Chandelure:3|Aegislash:3|Mismagius:4|Duskull:4|Dusclops:4|Dusknoir:4|Shedinja:4|Banette:4|Shuppet:4|Drifloon:4|Drifblim:4|Spiritomb:4|Litwick:4|Yamask:4|Decidueye:4|Dragapult:4|Lunala:4|Lampent:4|Cofagrigus:4|Golett:4|Golurk:4|Phantump:4|Trevenant:4|Pumpkaboo:4|Gourgeist:4|Honedge:4|Doublade:4|Sandygast:4|Palossand:4|Marshadow:4|Dreepy:4|Sinistea:4|Polteageist:4|Froslass:4|Jellicent:4|Ceruledge:4|Gholdengo:4|Gimmighoul:4|Annihilape:4|Skeledirge:4|Flutter Mane:4|Dhelmise:5|Drakloak:5|Runerigus:5|Cursola:5|Spectrier:5|Greavard:5|Houndstone:5|Frillish:5|Basculegion:5|Blacephalon:5|Poltchageist:5|Sinistcha:5"},
{p:"Name a Pokémon professor",n:"Most professors are named after trees, like Oak, Elm, Birch, Rowan and Sycamore.",a:"Professor Oak/Oak/Samuel Oak:1|Professor Elm/Elm:2|Professor Birch/Birch:2|Professor Rowan/Rowan:3|Professor Juniper/Juniper:3|Professor Sycamore/Sycamore:3|Professor Kukui/Kukui:3|Professor Magnolia/Magnolia:4|Professor Sonia/Sonia:4|Professor Sada/Sada:4|Professor Turo/Turo:4|Professor Willow/Willow:4|Professor Burnet/Burnet:4|Professor Laventon/Laventon:4|Professor Cerise/Cerise:4|Professor Ivy/Ivy:4"},
{p:"Name a Gym Leader",n:"Giovanni is both the Viridian City Gym Leader and the boss of Team Rocket.",a:"Brock:1|Misty:1|Lt. Surge/Lieutenant Surge/Surge:2|Erika:2|Sabrina:2|Giovanni:2|Koga:3|Blaine:3|Whitney:3|Blue/Gary:3|Falkner:4|Bugsy:4|Morty:4|Chuck:4|Jasmine:4|Pryce:4|Clair:4|Roxanne:4|Wattson:4|Flannery:4|Norman:4|Wallace:4|Roark:4|Cilan:4|Elesa:4|Iris:4|Clemont:4|Nessa:4|Kabu:4|Raihan:4|Iono:4|Larry:4|Brawly:4|Winona:4|Tate:4|Liza:4|Juan:4|Gardenia:4|Maylene:4|Crasher Wake:4|Fantina:4|Byron:4|Candice:4|Volkner:4|Chili:4|Cress:4|Lenora:4|Burgh:4|Clay:4|Skyla:4|Brycen:4|Drayden:4|Cheren:4|Roxie:4|Marlon:4|Viola:4|Grant:4|Korrina:4|Ramos:4|Valerie:4|Olympia:4|Wulfric:4|Milo:4|Bea:4|Allister:4|Opal:4|Gordie:4|Melony:4|Piers:4|Katy:4|Brassius:4|Kofu:4|Ryme:4|Tulip:4|Grusha:4|Janine:4"},
{p:"Name a Pokémon region",n:"Hisui is the old name for Sinnoh, seen in Pokémon Legends: Arceus.",a:"Kanto:1|Johto:2|Hoenn:2|Sinnoh:2|Unova:3|Kalos:3|Alola:3|Galar:3|Paldea:3|Hisui:4|Orre:4|Orange Islands:4|Sevii Islands:4|Kitakami:4|Fiore:5|Almia:5|Oblivia:5|Ransei:5"},
{p:"Name a Pokémon type",n:"There are 18 types. Fairy was the last one added, in Generation 6.",a:"Fire:1|Water:1|Grass:1|Electric:1|Psychic:2|Dragon:2|Ghost:2|Fairy:3|Normal:3|Fighting:3|Ice:3|Dark:3|Poison:4|Ground:4|Rock:4|Flying:4|Bug:4|Steel:4"},
{p:"Name a villainous team or organization",n:"Almost every region has its own villain team, starting with Team Rocket in Kanto.",a:"Team Rocket:1|Team Aqua:2|Team Magma:2|Team Galactic:2|Team Plasma:3|Team Flare:3|Team Skull:3|Team Yell:4|Team Star:4|Aether Foundation:4|Macro Cosmos:4|Team Rainbow Rocket:4|Team Snagem:5|Cipher:5|Team Dim Sun:5"},
{p:"Name a Pokémon that can Mega Evolve",n:"Mega Evolution debuted in X and Y and returned with new Megas in Legends: Z-A.",a:"Charizard:1|Mewtwo:2|Lucario:2|Gengar:2|Blaziken:3|Gardevoir:3|Rayquaza:3|Venusaur:3|Blastoise:3|Gyarados:3|Tyranitar:3|Garchomp:3|Alakazam:4|Absol:4|Ampharos:4|Scizor:4|Kangaskhan:4|Aggron:4|Metagross:4|Salamence:4|Swampert:4|Sceptile:4|Mawile:4|Sableye:4|Altaria:4|Lopunny:4|Gallade:4|Pidgeot:4|Beedrill:4|Slowbro:4|Steelix:4|Heracross:4|Houndoom:4|Pinsir:4|Aerodactyl:4|Medicham:4|Manectric:4|Banette:4|Glalie:4|Sharpedo:4|Camerupt:4|Latias:4|Latios:4|Dragonite:4|Greninja:4|Abomasnow:5|Audino:5|Diancie:5"},
{p:"Name a type of Poké Ball",n:"The Master Ball never fails. The GS Ball's mystery was never explained in the anime.",a:"Poké Ball/Poke Ball/Pokeball:1|Great Ball:1|Ultra Ball:1|Master Ball:1|Premier Ball:3|Safari Ball:3|Quick Ball:3|Net Ball:4|Dive Ball:4|Nest Ball:4|Repeat Ball:4|Timer Ball:4|Luxury Ball:4|Heal Ball:4|Dusk Ball:4|Cherish Ball:4|Level Ball:4|Lure Ball:4|Moon Ball:4|Friend Ball:4|Love Ball:4|Heavy Ball:4|Fast Ball:4|Sport Ball:4|Dream Ball:4|Beast Ball:4|Park Ball:5|GS Ball:5|Strange Ball:5|Feather Ball:5|Wing Ball:5|Jet Ball:5|Gigaton Ball:5|Leaden Ball:5|Origin Ball:5"},
];
window.RECALL = `
Pokémon
1|What does Pikachu evolve into?|Raichu
1|Which Pokémon is number 001 in the National Pokédex?|Bulbasaur
2|Which Pokémon is number 025?|Pikachu
2|What does Magikarp evolve into?|Gyarados
2|Which stone evolves Eevee into Vaporeon?|Water Stone
2|Which Pokémon can transform into any other?|Ditto
2|Which Legendary is on the cover of Pokémon Ruby?|Groudon
2|Which Legendary is on the cover of Pokémon Sapphire?|Kyogre
3|Which Pokémon was created as a clone of Mew?|Mewtwo
3|Which sleeping Pokémon blocks the road and needs a Poké Flute?|Snorlax
3|What does Slowpoke evolve into when traded with a King's Rock?|Slowking
Types & Battle
1|What type is Charmander?|Fire
1|Which type was added in Generation 6?|Fairy
2|Which type is immune to Normal-type moves?|Ghost
2|Which type is immune to Electric-type moves?|Ground
2|What status does Thunder Wave cause?|Paralysis/paralyzed/paralyze
2|Name a type that is super effective against Water.|Electric/Grass
2|Name a type that was added in Generation 2.|Dark/Steel
3|What is Pikachu's exclusive signature move?|Volt Tackle
3|What is the highest level a Pokémon can reach?|100/One hundred
3|How many Pokémon can you carry in your party?|Six/6
Games & World
1|Which region are the first Pokémon games set in?|Kanto
1|Who is the Pokémon professor in Kanto?|Professor Oak/Oak
2|Which town do you start in in Pokémon Red and Blue?|Pallet Town/Pallet
2|Which villainous team does Giovanni lead?|Team Rocket/Rocket
2|Which region is Pokémon Sword and Shield set in?|Galar
2|Which region is Pokémon Scarlet and Violet set in?|Paldea
3|Who is the Champion in Pokémon Diamond and Pearl?|Cynthia
3|Who is the Ghost-type Gym Leader of Ecruteak City?|Morty
3|Who is your rival and the Champion in Pokémon Red and Blue?|Blue/Gary
Anime
1|What is Ash's first Pokémon?|Pikachu
1|Name one of the two Team Rocket members who chase Ash.|Jessie/James
2|Which talking Pokémon travels with Jessie and James?|Meowth
2|Which Pewter City Gym Leader travels with Ash in the original series?|Brock
2|Which Cerulean City Gym Leader travels with Ash in the original series?|Misty
2|Which region's League did Ash win first?|Alola
2|What Pokémon was Ash's Charizard when he caught it?|Charmander
3|What is Ash's name in the Japanese version?|Satoshi
3|Name one of the two heroes who replaced Ash in Pokémon Horizons.|Liko/Roy
`;
