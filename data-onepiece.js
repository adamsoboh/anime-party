// Anime Party · One Piece question bank (same layout as Petri Party's bank.js).
// OPEN = "Name a ___" prompts for the Daily Party and Party Mode.
//   a: answers separated by |, each written as  Answer/other spelling:tier
//   tier 1 = the obvious answer (10 pts) ... tier 5 = the rarest (100 pts). n = a short note shown after answering.
// RECALL = single-answer questions for Endless, Flashcards and Review, grouped by subject.
//   Each line is  difficulty(1-3)|question|answer/other accepted answers
window.GAME = {"id": "onepiece", "name": "One Piece", "icon": "🏴‍☠️", "topic": "One Piece", "tagline": "Name the rarest pirates, fruits and islands you can"};
window.OPEN = [
{p:"Name a Straw Hat Pirate",n:"Jinbe was the tenth to join, at Wano. Vivi sailed with them but stayed in Alabasta.",a:"Monkey D. Luffy/Luffy:1|Roronoa Zoro/Zoro/Zolo:1|Nami:2|Sanji/Vinsmoke Sanji:2|Usopp:3|Tony Tony Chopper/Chopper:3|Nico Robin/Robin:3|Franky/Cutty Flam:4|Brook:4|Jinbe/Jinbei:4"},
{p:"Name a Warlord of the Sea (Shichibukai)",n:"The Seven Warlords system was abolished after the Reverie.",a:"Dracule Mihawk/Mihawk:1|Crocodile/Sir Crocodile:1|Donquixote Doflamingo/Doflamingo:2|Boa Hancock/Hancock:2|Bartholomew Kuma/Kuma:3|Gecko Moria/Moria:3|Jinbe/Jinbei:3|Trafalgar Law/Law/Trafalgar D. Water Law:4|Buggy:4|Marshall D. Teach/Blackbeard/Teach:4|Edward Weevil/Weevil:4"},
{p:"Name a Devil Fruit",n:"There are three types: Paramecia, Zoan and Logia. Luffy's fruit is really the Hito Hito no Mi, Model: Nika.",a:"Gomu Gomu no Mi/Gum-Gum Fruit/Gomu Gomu:1|Mera Mera no Mi/Flame-Flame Fruit/Mera Mera:2|Hito Hito no Mi/Human-Human Fruit/Hito Hito:3|Yami Yami no Mi/Dark-Dark Fruit/Yami Yami:3|Gura Gura no Mi/Tremor-Tremor Fruit/Gura Gura:3|Ope Ope no Mi/Op-Op Fruit/Ope Ope:3|Hana Hana no Mi/Flower-Flower Fruit/Hana Hana:3|Bara Bara no Mi/Chop-Chop Fruit/Bara Bara:4|Ito Ito no Mi/String-String Fruit/Ito Ito:4|Suna Suna no Mi/Sand-Sand Fruit/Suna Suna:4|Goro Goro no Mi/Rumble-Rumble Fruit/Goro Goro:4|Hie Hie no Mi/Ice-Ice Fruit/Hie Hie:4|Magu Magu no Mi/Magma-Magma Fruit/Magu Magu:4|Pika Pika no Mi/Glint-Glint Fruit/Pika Pika:4|Yomi Yomi no Mi/Revive-Revive Fruit/Yomi Yomi:4|Mero Mero no Mi/Love-Love Fruit/Mero Mero:4|Nikyu Nikyu no Mi/Paw-Paw Fruit/Nikyu Nikyu:4|Kage Kage no Mi/Shadow-Shadow Fruit/Kage Kage:4|Moku Moku no Mi/Smoke-Smoke Fruit/Moku Moku:4|Mochi Mochi no Mi/Mochi-Mochi Fruit/Mochi Mochi:4|Soru Soru no Mi/Soul-Soul Fruit/Soru Soru:4|Horo Horo no Mi/Hollow-Hollow Fruit/Horo Horo:4|Bari Bari no Mi/Barrier-Barrier Fruit/Bari Bari:5|Doru Doru no Mi/Wax-Wax Fruit/Doru Doru:5|Supa Supa no Mi/Dice-Dice Fruit/Supa Supa:5|Hobi Hobi no Mi/Hobby-Hobby Fruit/Hobi Hobi:5|Gasu Gasu no Mi/Gas-Gas Fruit/Gasu Gasu:5|Bomu Bomu no Mi/Bomb-Bomb Fruit/Bomu Bomu:5|Sube Sube no Mi/Slip-Slip Fruit/Sube Sube:5|Toki Toki no Mi/Time-Time Fruit/Toki Toki:5"},
{p:"Name a Marine admiral or fleet admiral",n:"Sengoku and Kong both served as fleet admiral. Aokiji left the Marines after losing that post to Akainu.",a:"Akainu/Sakazuki:1|Kizaru/Borsalino:1|Aokiji/Kuzan:1|Fujitora/Issho:2|Ryokugyu/Aramaki:3|Sengoku:3|Kong:4|Zephyr:4"},
{p:"Name an island or place in One Piece",n:"Laugh Tale, often called Raftel, is the final island, where Roger left the One Piece.",a:"Wano/Wano Country:1|Alabasta/Arabasta:1|Skypiea:2|Water 7/Water Seven:2|Dressrosa:2|Marineford:2|Fish-Man Island/Fishman Island:2|Enies Lobby:3|Impel Down:3|Sabaody Archipelago/Sabaody:3|Thriller Bark:3|Whole Cake Island:3|Egghead:3|Drum Island/Drum Kingdom:3|Amazon Lily:3|Laugh Tale/Raftel:3|Punk Hazard:4|Zou:4|Little Garden:4|Jaya:4|Mary Geoise/Mariejois:4|Elbaf:4|Loguetown:4|Ohara:4|Syrup Village:4|Cocoyasi Village:4|Foosha Village/Fuschia Village:4|Shells Town:4|Orange Town:4|Whisky Peak:4|Long Ring Long Land:4|God Valley:4|Kuraigana Island:4|Goa Kingdom:4|Lulusia:5|Baltigo:5|Hachinosu:5|Rusukaina:5|Momoiro Island:5|Karakuri Island:5|Weatheria:5|Kamabakka Kingdom:5|Banaro Island:5|Tequila Wolf:5"},
{p:"Name a ship from One Piece",n:"The Going Merry was a gift from Kaya. Franky built the Thousand Sunny from Adam wood.",a:"Going Merry/Merry:1|Thousand Sunny/Sunny:1|Moby Dick:3|Oro Jackson:3|Red Force:4|Baratie:4|Polar Tang:4|Mini Merry:4|Shark Submerge:4|Queen Mama Chanter:5|Saber of Xebec:5|Victoria Punk:5"},
{p:"Name a member of the Whitebeard Pirates",n:"Teach killing Thatch set off the chain of events that led to Marineford.",a:"Edward Newgate/Whitebeard:1|Portgas D. Ace/Ace:1|Marco:2|Jozu:3|Thatch:3|Marshall D. Teach/Blackbeard:3|Vista:4|Izo:4|Namur:4|Fossa:4|Blenheim:5|Rakuyo:5|Curiel:5|Kingdew:5|Haruta:5|Atmos:5|Speed Jiru:5"},
{p:"Name a member of the Worst Generation",n:"The eleven Supernovas at Sabaody plus Blackbeard make up the Worst Generation.",a:"Monkey D. Luffy/Luffy:1|Trafalgar Law/Law:1|Eustass Kid/Kid/Eustass Kidd:1|Roronoa Zoro/Zoro:2|Killer:3|Basil Hawkins/Hawkins:3|Jewelry Bonney/Bonney:3|X Drake/Drake:4|Scratchmen Apoo/Apoo:4|Capone Bege/Bege:4|Marshall D. Teach/Blackbeard:4|Urouge:4"},
{p:"Name a member of the Roger Pirates",n:"Shanks and Buggy were apprentices on Roger's ship, the Oro Jackson.",a:"Gol D. Roger/Gold Roger/Roger:1|Silvers Rayleigh/Rayleigh:1|Shanks:2|Buggy:2|Kozuki Oden/Oden:3|Crocus:4|Scopper Gaban/Gaban:4|Inuarashi:4|Nekomamushi:4"},
{p:"Name a member of the Beasts Pirates",n:"King, Queen and Jack were Kaido's three All-Stars.",a:"Kaido/Kaidou:1|King:2|Queen:2|Jack:2|Ulti:3|Who's-Who/Who's Who:4|Page One:4|Black Maria:4|Sasaki:4|X Drake/Drake:4|Basil Hawkins/Hawkins:4|Holdem:4|Speed:5|Babanuki:5"},
{p:"Name a member of CP9 or CP0",n:"CP9 is the World Government's secret assassination unit; Lucci and Kaku later joined CP0.",a:"Rob Lucci/Lucci:1|Kaku:2|Kalifa:3|Blueno:3|Spandam:3|Jabra:4|Kumadori:4|Fukurou:4|Stussy:4|Joseph:5|Guernica:5|Who's-Who/Who's Who:5"},
{p:"Name a pirate crew",n:"The Rocks Pirates once had Whitebeard, Big Mom and Kaido on the same crew.",a:"Straw Hat Pirates/Straw Hats:1|Red Hair Pirates/Red-Haired Pirates:2|Whitebeard Pirates:2|Blackbeard Pirates:2|Heart Pirates:3|Beasts Pirates:3|Big Mom Pirates:3|Roger Pirates:3|Kid Pirates:4|Buggy Pirates:4|Arlong Pirates:4|Donquixote Pirates:4|Rocks Pirates:4|Kuja Pirates:4|Sun Pirates:4|Black Cat Pirates:4|Krieg Pirates:4|Bonney Pirates:5|Foxy Pirates:5|Rumbar Pirates:5|Fire Tank Pirates:5|Barto Club:5|Thriller Bark Pirates:5|Bellamy Pirates:5|Hawkins Pirates:5|Drake Pirates:5|On Air Pirates:5|Fallen Monk Pirates:5|Spade Pirates:5|Flying Pirates:5|New Fish-Man Pirates:5|Golden Lion Pirates:5"},
{p:"Name a Yonko (Emperor) from any era",n:"Luffy became an Emperor after Wano, and Buggy after founding Cross Guild.",a:"Shanks:1|Marshall D. Teach/Blackbeard:1|Edward Newgate/Whitebeard:2|Charlotte Linlin/Big Mom:2|Kaido/Kaidou:2|Monkey D. Luffy/Luffy:3|Buggy:3"},
];
window.RECALL = `
Straw Hats
1|What is the name of the Straw Hats' first ship?|Going Merry/Merry
1|What does Luffy want to become?|King of the Pirates/Pirate King
1|How many swords does Zoro fight with?|Three/3
1|Who gave Luffy his straw hat?|Shanks/Red-Haired Shanks
2|What sea is Sanji searching for?|All Blue
2|What is Chopper's job on the crew?|Doctor/ship's doctor
2|What is Nami's job on the crew?|Navigator
2|What is Usopp's job on the crew?|Sniper
2|What instrument does Brook play most?|Violin
2|Who built the Thousand Sunny?|Franky
3|What is Franky's real name?|Cutty Flam
3|What was Robin called as a wanted child?|Devil Child
Devil Fruits & Haki
1|What Devil Fruit did Luffy eat?|Gomu Gomu no Mi/Gum-Gum Fruit/Hito Hito no Mi Model Nika/Gomu Gomu
1|What mineral cancels Devil Fruit powers?|Seastone/Sea Prism Stone/Kairoseki
2|What happens to Devil Fruit users in the sea?|They sink/sink/can't swim/they can't swim/drown
2|Which fruit gave Ace his fire powers?|Mera Mera no Mi/Flame-Flame Fruit/Mera Mera
2|Which fruit did Chopper eat?|Hito Hito no Mi/Human-Human Fruit/Hito Hito
2|What is the rare Haki that overpowers other people's will called?|Conqueror's Haki/Haoshoku Haki/Conqueror's
3|What is the true name of Luffy's Devil Fruit?|Hito Hito no Mi Model Nika/Model Nika/Nika
3|What was Blackbeard's first Devil Fruit?|Yami Yami no Mi/Dark-Dark Fruit/Yami Yami
3|Which fruit does Trafalgar Law have?|Ope Ope no Mi/Op-Op Fruit/Ope Ope
3|Which fruit brought Brook back to life?|Yomi Yomi no Mi/Revive-Revive Fruit/Yomi Yomi
World
1|What is the name of Gol D. Roger's treasure?|One Piece
2|Which sea is Luffy from?|East Blue
2|What is the name of the final island?|Laugh Tale/Raftel
2|What is the underwater prison called?|Impel Down
2|What are the four most powerful pirates called?|Yonko/Four Emperors/Emperors
2|What is the continent that circles the world called?|Red Line
3|Which island was Robin from?|Ohara
3|What are the world nobles called?|Celestial Dragons/World Nobles/Tenryubito
3|What are the World Government's five elders called?|Gorosei/Five Elders
Story
1|Who is Luffy's grandfather?|Monkey D. Garp/Garp
1|Who was the first crewmate Luffy recruited?|Roronoa Zoro/Zoro
2|Who is Luffy's father?|Monkey D. Dragon/Dragon
2|Which of Luffy's brothers died at Marineford?|Portgas D. Ace/Ace
2|Who killed Ace?|Akainu/Sakazuki
2|Who ruled Dressrosa as king?|Donquixote Doflamingo/Doflamingo
2|Which Emperor did Luffy defeat in Wano?|Kaido/Kaidou
2|Which fish-man ruled over Nami's village?|Arlong
3|Who is the king of Alabasta?|Nefertari Cobra/Cobra
`;
