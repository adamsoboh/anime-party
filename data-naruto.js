// Anime Party · Naruto question bank (same layout as Petri Party's bank.js).
// OPEN = "Name a ___" prompts for the Daily Party and Party Mode.
//   a: answers separated by |, each written as  Answer/other spelling:tier
//   tier 1 = the obvious answer (10 pts) ... tier 5 = the rarest (100 pts). n = a short note shown after answering.
// RECALL = single-answer questions for Endless, Flashcards and Review, grouped by subject.
//   Each line is  difficulty(1-3)|question|answer/other accepted answers
window.GAME = {"id": "naruto", "name": "Naruto", "icon": "🍥", "topic": "Naruto", "tagline": "Name the rarest shinobi, jutsu and summons you can"};
window.OPEN = [
{p:"Name a tailed beast",n:"There are nine tailed beasts, plus the Ten-Tails they were split from.",a:"Kurama/Nine-Tails/Nine Tails/Kyuubi/Kyubi:1|Shukaku/One-Tail/One Tail/Ichibi:2|Gyuki/Eight-Tails/Eight Tails/Hachibi:2|Ten-Tails/Ten Tails/Juubi/Jubi:3|Matatabi/Two-Tails/Two Tails/Nibi:4|Isobu/Three-Tails/Three Tails/Sanbi:4|Son Goku/Four-Tails/Four Tails/Yonbi:4|Kokuo/Five-Tails/Five Tails/Gobi:4|Saiken/Six-Tails/Six Tails/Rokubi:4|Chomei/Seven-Tails/Seven Tails/Nanabi:4"},
{p:"Name a member of the Akatsuki",n:"Orochimaru was an early member before he defected; Yahiko founded the original Akatsuki in the Hidden Rain.",a:"Itachi Uchiha:1|Deidara:2|Sasori:2|Kisame Hoshigaki:2|Pain/Nagato/Pein:2|Obito Uchiha/Tobi:2|Hidan:3|Kakuzu:3|Konan:3|Zetsu/Black Zetsu/White Zetsu:4|Orochimaru:4|Yahiko:4"},
{p:"Name a Kage from any village",n:"The five great villages each have a Kage: Hokage, Kazekage, Mizukage, Raikage and Tsuchikage.",a:"Naruto Uzumaki:1|Gaara:1|Tsunade:2|Minato Namikaze:2|Kakashi Hatake:3|Hiruzen Sarutobi/Third Hokage/Sarutobi:3|Hashirama Senju/First Hokage:3|Tobirama Senju/Second Hokage:4|A/Ay/Fourth Raikage/Raikage:4|Mei Terumi/Mizukage:4|Onoki/Ohnoki/Tsuchikage:4|Rasa/Fourth Kazekage:4|Yagura/Fourth Mizukage:4|Mu/Muu/Second Tsuchikage:4|Kurotsuchi/Fourth Tsuchikage:4|Darui/Sixth Raikage:4|Chojuro/Sixth Mizukage:4|Gengetsu Hozuki/Second Mizukage:5|Third Kazekage:5|Third Raikage:5"},
{p:"Name a summon",n:"Summons answer to a contract: toads for Jiraiya and Naruto, slugs for Tsunade, snakes for Orochimaru.",a:"Gamabunta:1|Manda:2|Katsuyu:2|Pakkun:2|Gamakichi:3|Enma/Monkey King Enma:3|Aoda:4|Garuda:4|Gamaken:4|Fukasaku:4|Shima:4|Gamatatsu:4|Kamatari:4|Ninkame:4|Gamahiro:4|Rashomon:5|Gamamaru/Great Toad Sage:5|Ibuse:5|Kyodaigumo:5"},
{p:"Name a rogue ninja",n:"A rogue ninja (missing-nin) abandoned their village, and usually scratched a line through their headband.",a:"Itachi Uchiha:1|Orochimaru:1|Sasuke Uchiha:2|Kisame Hoshigaki:2|Zabuza Momochi:2|Deidara:3|Sasori:3|Kabuto Yakushi:3|Kakuzu:4|Hidan:4|Suigetsu Hozuki:4|Nagato/Pain:4|Obito Uchiha/Tobi:4|Madara Uchiha:4|Konan:4|Mizuki:4|Utakata:5|Jinin Akebino:5|Kushimaru Kuriarare:5|Ameyuri Ringo:5|Jinpachi Munashi:5|Fuguki Suikazan:5|Raiga Kurosuki:5"},
{p:"Name a member of the Uchiha clan",n:"Itachi wiped out almost the whole clan, leaving Sasuke as one of its last survivors.",a:"Sasuke Uchiha:1|Itachi Uchiha:1|Madara Uchiha:2|Obito Uchiha:2|Shisui Uchiha:3|Sarada Uchiha:3|Fugaku Uchiha:4|Mikoto Uchiha:4|Izuna Uchiha:4|Kagami Uchiha:5|Tekka Uchiha:5|Yashiro Uchiha:5|Inabi Uchiha:5|Teyaki Uchiha:5|Uruchi Uchiha:5"},
{p:"Name a Mangekyō Sharingan ability",n:"Kotoamatsukami belonged to Shisui; Kamui was shared by Obito and Kakashi.",a:"Amaterasu:1|Tsukuyomi:1|Susanoo/Susano'o:1|Kamui:2|Izanagi:3|Izanami:4|Kotoamatsukami/Koto Amatsukami:4|Kagutsuchi/Blaze Release/Enton:4"},
{p:"Name a member of the Rookie Nine or Team Guy",n:"The Rookie Nine are Teams 7, 8 and 10. Team Guy graduated a year earlier.",a:"Naruto Uzumaki:1|Sasuke Uchiha:1|Sakura Haruno:1|Rock Lee:2|Hinata Hyuga:2|Shikamaru Nara:2|Neji Hyuga:3|Kiba Inuzuka:3|Ino Yamanaka:3|Choji Akimichi/Chouji:3|Shino Aburame:4|Tenten:4"},
{p:"Name someone who has been a jinchūriki",n:"A jinchūriki has a tailed beast sealed inside them. Naruto and Killer B fully mastered theirs.",a:"Naruto Uzumaki:1|Gaara:1|Killer B/Killer Bee:2|Kushina Uzumaki:3|Obito Uchiha:4|Madara Uchiha:4|Yugito Nii:4|Mito Uzumaki:4|Rin Nohara:4|Roshi:4|Han:4|Utakata:4|Fu:4|Yagura:4|Hagoromo Otsutsuki/Sage of Six Paths:5|Sora:5"},
{p:"Name a hidden village",n:"The five great villages are Leaf, Sand, Mist, Cloud and Stone. Smaller ones include Rain, Sound and Waterfall.",a:"Hidden Leaf/Leaf Village/Konohagakure/Konoha/Leaf:1|Hidden Sand/Sand Village/Sunagakure/Suna/Sand:1|Hidden Mist/Mist Village/Kirigakure/Kiri/Mist:2|Hidden Cloud/Cloud Village/Kumogakure/Kumo/Cloud:2|Hidden Stone/Stone Village/Iwagakure/Iwa/Stone:2|Hidden Rain/Rain Village/Amegakure/Ame/Rain:3|Hidden Sound/Sound Village/Otogakure/Oto/Sound:3|Hidden Waterfall/Waterfall Village/Takigakure/Taki:4|Hidden Grass/Grass Village/Kusagakure/Kusa:4|Hidden Whirlpool/Whirlpool Village/Uzushiogakure/Uzushio:4|Hidden Hot Water/Hot Water Village/Yugakure:4|Hidden Star/Star Village/Hoshigakure:5"},
{p:"Name a member of the Hyūga clan",n:"The Hyūga are split into a main house and a branch house, whose members carry the caged bird seal.",a:"Hinata Hyuga:1|Neji Hyuga:2|Hiashi Hyuga:3|Hanabi Hyuga:3|Hizashi Hyuga:4|Ko Hyuga:4|Natsu Hyuga:5|Tokuma Hyuga:5|Hoheto Hyuga:5"},
{p:"Name one of the Seven Ninja Swordsmen of the Mist",n:"Each swordsman carries a legendary blade, like Zabuza's Kubikiribōchō and Kisame's Samehada.",a:"Zabuza Momochi:1|Kisame Hoshigaki:1|Chojuro:3|Jinin Akebino:4|Kushimaru Kuriarare:4|Jinpachi Munashi:4|Fuguki Suikazan:4|Ameyuri Ringo:4|Mangetsu Hozuki:4|Raiga Kurosuki:5"},
{p:"Name a sensei or teacher",n:"Jiraiya taught Minato, who taught Kakashi, who taught Naruto.",a:"Kakashi Hatake:1|Jiraiya:1|Iruka Umino:2|Might Guy/Guy Sensei/Gai:2|Asuma Sarutobi:3|Kurenai Yuhi:3|Orochimaru:3|Tsunade:3|Yamato:4|Minato Namikaze:4|Hiruzen Sarutobi:4|Ebisu:4|Killer B:4|Baki:4|Fukasaku:4|Mizuki:5|Anko Mitarashi:5"},
{p:"Name one of the Sound Four (or Five)",n:"Kimimaro was the fifth member. Sakon and Ukon are twins who count as one.",a:"Kimimaro:2|Tayuya:3|Kidomaru:3|Jirobo:3|Sakon:3|Ukon:4"},
];
window.RECALL = `
Characters
1|Who is Naruto's father?|Minato Namikaze/Minato/Fourth Hokage
1|Who is Naruto's mother?|Kushina Uzumaki/Kushina
1|Who leads Team 7 as their sensei?|Kakashi Hatake/Kakashi
1|Who is Sasuke's older brother?|Itachi Uchiha/Itachi
2|Which of the Sannin writes the Icha Icha books?|Jiraiya
2|What is the name of Kiba's ninja dog?|Akamaru
2|Who is Rock Lee's sensei?|Might Guy/Guy/Gai
2|Which Academy teacher gave Naruto his headband?|Iruka Umino/Iruka
2|What is the name of Hinata's younger sister?|Hanabi Hyuga/Hanabi
2|What is the name of Naruto and Hinata's son?|Boruto Uzumaki/Boruto
3|What is the name of Tsunade's pet pig?|Tonton
3|What was the name of Tsunade's younger brother?|Nawaki
3|What is the name of Naruto and Hinata's daughter?|Himawari Uzumaki/Himawari
3|Which Hatake was known as the White Fang of the Leaf?|Sakumo Hatake/Sakumo
Jutsu
1|What is Naruto's signature spinning-ball jutsu?|Rasengan
1|Which lightning jutsu did Kakashi teach Sasuke?|Chidori
2|Which clan uses the Shadow Possession Jutsu?|Nara clan/Nara
2|Which dōjutsu does the Hyūga clan have?|Byakugan
2|What is the Sharingan's advanced form, awakened through trauma, called?|Mangekyo Sharingan/Mangekyo
2|Which Hokage created the Flying Thunder God technique?|Tobirama Senju/Tobirama/Second Hokage
2|What is Naruto's chakra nature?|Wind/wind release/futon
3|What jutsu brings back the dead, used by Kabuto in the war?|Edo Tensei/Impure World Reincarnation/reanimation jutsu/reanimation
3|How many Inner Gates are there?|Eight/8
3|Which eyes gave Pain his abilities?|Rinnegan
3|What sealing jutsu cost Minato his life when sealing the Nine-Tails?|Reaper Death Seal/Dead Demon Consuming Seal/Shiki Fujin
Villages & Lore
1|What is the Hidden Leaf Village called in Japanese?|Konohagakure/Konoha
1|What title does the leader of the Hidden Leaf hold?|Hokage
2|What is the leader of the Hidden Sand called?|Kazekage
2|Which village is Gaara from?|Hidden Sand/Sunagakure/Suna/Sand Village
2|What is the rogue organisation in black cloaks with red clouds called?|Akatsuki
2|Which country is the Hidden Leaf in?|Land of Fire/Fire Country
3|What was Danzo's secret branch of the Anbu called?|Root/Foundation/Ne
3|Who is known as the Sage of Six Paths?|Hagoromo Otsutsuki/Hagoromo
3|Which clan is Kushina from?|Uzumaki clan/Uzumaki
Story
1|What exam do genin take to get promoted?|Chunin Exams/Chunin Exam/Chuunin Exams
1|Who becomes the Seventh Hokage?|Naruto Uzumaki/Naruto
2|Who kills Jiraiya?|Pain/Nagato
2|Who kills Asuma?|Hidan
2|Who wipes out the Uchiha clan?|Itachi Uchiha/Itachi
2|Which toad trains Naruto in Sage Mode?|Fukasaku
3|Which bridge builder hires Team 7 for their first big mission?|Tazuna
3|Who becomes the Sixth Hokage?|Kakashi Hatake/Kakashi
3|Who starts the Fourth Great Ninja War from behind a mask?|Obito Uchiha/Obito/Tobi
`;
