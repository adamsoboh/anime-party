// Anime Party · League of Legends question bank (same layout as Petri Party's bank.js).
// OPEN = "Name a ___" prompts for the Daily Party and Party Mode.
//   a: answers separated by |, each written as  Answer/other spelling:tier
//   tier 1 = the obvious answer (10 pts) ... tier 5 = the rarest (100 pts). n = a short note shown after answering.
// RECALL = single-answer questions for Endless, Flashcards and Review, grouped by subject.
//   Each line is  difficulty(1-3)|question|answer/other accepted answers
window.GAME = {"id": "lol", "name": "League of Legends", "icon": "⚔️", "topic": "League of Legends", "tagline": "Name the rarest champions, items and skins you can"};
window.OPEN = [
{p:"Name a yordle champion",n:"Yordles come from Bandle City, a magical realm that overlaps the rest of Runeterra.",a:"Teemo:1|Tristana:2|Veigar:2|Lulu:2|Heimerdinger/Heimer:3|Poppy:3|Rumble:4|Corki:4|Ziggs:4|Kennen:4|Gnar:4|Kled:4|Vex:4|Yuumi:4"},
{p:"Name a champion from Ionia",n:"Ionia is a land of magic and spirits that fought off an invasion from Noxus.",a:"Yasuo:1|Ahri:1|Zed:1|Master Yi/Yi:2|Lee Sin:2|Irelia:2|Akali:2|Jhin:2|Shen:3|Karma:3|Xayah:3|Rakan:3|Yone:3|Sett:3|Syndra:3|Wukong:3|Kayn:3|Kennen:4|Varus:4|Soraka:4|Hwei:4|Lillia:4|Ivern:4"},
{p:"Name a champion from the Shadow Isles",n:"The Ruination, caused by Viego, turned the Blessed Isles into the Shadow Isles.",a:"Thresh:1|Hecarim:2|Karthus:2|Viego:2|Kalista:3|Yorick:3|Elise:3|Maokai:4|Gwen:4|Vex:4"},
{p:"Name a champion from Demacia",n:"Demacia outlaws magic, which is why mages like Sylas were imprisoned.",a:"Garen:1|Lux:1|Jarvan IV/Jarvan/J4:2|Fiora:2|Vayne:2|Xin Zhao:3|Galio:3|Lucian:3|Sona:3|Sylas:3|Quinn:4|Shyvana:4|Poppy:4|Kayle:4|Morgana:4"},
{p:"Name a champion from Noxus",n:"Noxus is an expanding empire that values strength over birth.",a:"Darius:1|Draven:1|Katarina:2|Swain:2|Riven:2|Talon:3|LeBlanc:3|Sion:3|Samira:3|Cassiopeia:4|Vladimir:4|Mordekaiser:4|Kled:4|Ambessa:4|Mel:4|Annie:4|Briar:4|Rell:4"},
{p:"Name a champion from Piltover or Zaun",n:"Piltover is the City of Progress. Zaun is the undercity beneath it.",a:"Jinx:1|Vi:1|Caitlyn:1|Ekko:2|Jayce:2|Viktor:2|Heimerdinger/Heimer:3|Ezreal:3|Blitzcrank:3|Singed:3|Warwick:3|Dr. Mundo/Mundo:3|Camille:4|Orianna:4|Twitch:4|Seraphine:4|Ziggs:4|Mel:4|Zac:4|Zeri:4|Renata Glasc/Renata:4|Urgot:4|Janna:4"},
{p:"Name a champion from the Freljord",n:"The Freljord's three big tribes are led by Ashe, Sejuani and Lissandra.",a:"Ashe:1|Braum:1|Sejuani:2|Lissandra:2|Anivia:2|Tryndamere:2|Olaf:2|Volibear:3|Udyr:3|Nunu & Willump/Nunu/Nunu and Willump:3|Gragas:4|Ornn:4|Trundle:4|Gnar:4"},
{p:"Name a League of Legends item (current or past)",n:"Items are reworked and renamed between seasons, so past versions count too.",a:"Infinity Edge:1|Rabadon's Deathcap/Deathcap/Rabadon:1|Zhonya's Hourglass/Zhonya's/Zhonyas:1|Trinity Force/Triforce:2|Blade of the Ruined King/BotRK:2|Guardian Angel:2|Thornmail:2|Bloodthirster:2|Doran's Blade:2|Health Potion:2|Warmog's Armor/Warmogs:3|Sunfire Aegis/Sunfire Cape/Sunfire:3|Void Staff:3|Black Cleaver:3|Lich Bane:3|Rylai's Crystal Scepter/Rylai's/Rylais:3|Morellonomicon/Morello:3|Mercurial Scimitar:3|Phantom Dancer:3|Statikk Shiv:3|Kraken Slayer:3|Doran's Ring:3|Doran's Shield:3|Control Ward:3|Mercury's Treads/Mercs:3|Plated Steelcaps/Steelcaps/Tabis:3|Sorcerer's Shoes:3|Berserker's Greaves:3|Tear of the Goddess/Tear:3|Liandry's Torment/Liandry's Anguish/Liandry's:3|Runaan's Hurricane:4|Randuin's Omen:4|Spirit Visage:4|Banshee's Veil:4|Boots of Swiftness:4|Rapid Firecannon:4|Nashor's Tooth:4|Titanic Hydra:4|Ravenous Hydra:4|Sterak's Gage:4|Death's Dance:4|Maw of Malmortius:4|Edge of Night:4|Youmuu's Ghostblade:4|Archangel's Staff:4|Manamune:4|Seraph's Embrace:4|Frozen Heart:4|Dead Man's Plate:4|Force of Nature:4|Rod of Ages:4|Mejai's Soulstealer:4|Dark Seal:4|Lord Dominik's Regards:4|Quicksilver Sash:4|Heartsteel:4|Luden's Tempest/Luden's Echo/Luden's Companion:4|Duskblade of Draktharr/Duskblade:4|Muramana:4|Abyssal Mask:4|Hextech Rocketbelt:4|Cull:4|Wit's End:4|Hullbreaker:4|Spear of Shojin:4|Serylda's Grudge:4|Mortal Reminder:4|Executioner's Calling:4|Mikael's Blessing:4|Redemption:4|Locket of the Iron Solari:4|Knight's Vow:4|Shurelya's Battlesong:4|Moonstone Renewer:4|Ardent Censer:4|Staff of Flowing Water:4|Imperial Mandate:4|Riftmaker:4|Cosmic Drive:4|Horizon Focus:4|Shadowflame:4|Stormsurge:4|Essence Reaver:4|Iceborn Gauntlet:4|Gargoyle Stoneplate:4|Navori Quickblades/Navori Flickerblade:4|Eclipse:4|Sundered Sky:4|Profane Hydra:4|Zeke's Convergence:5|Jak'Sho, The Protean/Jak'Sho:5|Kaenic Rookern:5|Malignance:5|Blackfire Torch:5|Terminus:5|Hubris:5|Voltaic Cyclosword:5|Opportunity:5|Axiom Arc:5|Umbral Glaive:5|Experimental Hexplate:5"},
{p:"Name a League of Legends skin line",n:"Some lines are tied to music projects, like K/DA, True Damage, Pentakill and Heartsteel.",a:"Star Guardian:1|K∕DA/KDA:1|PROJECT/Project:2|Arcade:2|Blood Moon:2|Pool Party:2|Spirit Blossom:2|High Noon:3|Battle Academia:3|Cosmic:3|Pulsefire:3|Pentakill:3|True Damage:3|Prestige:3|Victorious:3|Battle Bunny:3|Heartsteel:3|Odyssey:4|Dark Star:4|Elderwood:4|Lunar Revel:4|Snow Day:4|Winterblessed:4|Mecha Kingdoms:4|PsyOps:4|Infernal:4|Coven:4|Bewitching:4|Hextech:4|Championship:4|Worlds:4|Anima Squad:4|Soul Fighter:4|Debonair:4|Arclight:4|Firecracker:4|Crime City:4|Space Groove:4|Sentinel:4|Ruined:4|Faerie Court:4|Porcelain:4|Sugar Rush:4|Café Cuties/Cafe Cuties:4|Empyrean:4|Inkshadow:4|Mythmaker:4|Fright Night:4|Snow Moon:4|Shan Hai Scrolls:5|Primordian:5|Masque of the Black Rose:5"},
{p:"Name a jungle monster or epic objective",n:"Baron Nashor and the Elder Dragon are the late-game objectives that decide most games.",a:"Baron Nashor/Baron:1|Dragon/Drake:1|Rift Herald/Herald:2|Elder Dragon/Elder Drake/Elder:2|Gromp:2|Red Brambleback/Red Buff/Red:3|Blue Sentinel/Blue Buff/Blue:3|Krugs/Ancient Krug:3|Raptors/Crimson Raptor:3|Rift Scuttler/Scuttle Crab/Scuttle:3|Murk Wolves/Greater Murk Wolf/Wolves:4|Voidgrubs/Void Grubs:4|Infernal Drake/Infernal Dragon:4|Ocean Drake/Ocean Dragon:4|Mountain Drake/Mountain Dragon:4|Cloud Drake/Cloud Dragon:4|Hextech Drake/Hextech Dragon:4|Chemtech Drake/Chemtech Dragon:4|Atakhan:4|Vilemaw:5"},
{p:"Name a summoner spell (current or past)",n:"Flash is the most picked by far. Mark (Snowball) only exists in ARAM.",a:"Flash:1|Ignite:1|Teleport:2|Heal:2|Smite:2|Exhaust:2|Barrier:3|Ghost:3|Cleanse:3|Clarity:4|Mark/Snowball:4|Clairvoyance:5|Revive:5|Garrison:5|Promote:5|Fortify:5"},
];
window.RECALL = `
Champions
1|Which champion's ultimate is Last Breath?|Yasuo
1|Which yordle hides invisible mushrooms?|Teemo
2|Who is Jinx's older sister?|Vi
2|Who is Garen's younger sister?|Lux
2|Which champion's ultimate is Final Spark?|Lux
2|Which champion permanently stacks damage with Siphoning Strike?|Nasus
2|Which champion is the Blind Monk?|Lee Sin
2|Which champion is the Nine-Tailed Fox?|Ahri
3|Which champion is the Bounty Hunter?|Miss Fortune/MF
3|Which champion is the Hand of Noxus?|Darius
3|Which champion's passive is Hemorrhage?|Darius
Gameplay
1|Which summoner spell instantly blinks you a short distance?|Flash
1|How many players are on each team on Summoner's Rift?|Five/5
2|Which summoner spell do junglers take?|Smite
2|What is the main 5v5 map called?|Summoner's Rift
2|What is the ARAM map called?|Howling Abyss
2|Which item has the stasis active?|Zhonya's Hourglass/Zhonya's/Zhonyas
2|Which epic monster's buff empowers your minions to push?|Baron Nashor/Baron
3|What is it called when you land the killing blow on a minion for gold?|Last hitting/last hit/CS/farming
3|Which jungle camp gives the buff that boosts mana and cooldowns?|Blue Sentinel/Blue buff/Blue
Lore
2|What is the name of the world League is set in?|Runeterra
2|Which city is the undercity beneath Piltover?|Zaun
2|Which Netflix series is based on League of Legends?|Arcane
2|Which region is Garen from?|Demacia
2|Which icy region is Ashe from?|Freljord
2|Where do yordles come from?|Bandle City
3|Which region is covered by the Black Mist?|Shadow Isles
3|What are fallen god-warriors like Aatrox and Kayn's scythe called?|Darkin
3|In Arcane, who does Vander become?|Warwick
Esports & Culture
1|What is League's yearly world championship called?|Worlds/World Championship
1|Which pro player is called the Unkillable Demon King?|Faker
2|Which team is Faker known for?|T1/SKT/SK Telecom T1
2|What is the spring international event called?|Mid-Season Invitational/MSI
2|What is the Korean pro league called?|LCK
2|What is the Chinese pro league called?|LPL
2|Which virtual pop group features Ahri, Akali, Evelynn and Kai'Sa?|K∕DA/KDA
2|Which company makes League of Legends?|Riot Games/Riot
3|Which virtual metal band features Karthus, Mordekaiser and Yorick?|Pentakill
`;
