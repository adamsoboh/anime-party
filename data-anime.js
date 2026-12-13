// Anime Party · All Anime prompts.
// Each line of an answer list is: <tier 1-6> <answer> / <other accepted spellings>
// Tier 1 = the obvious answer everyone gives (fewest points), tier 6 = the rarest (most points).
window.GAME = {
  id: "anime", name: "All Anime", icon: "🌸", topic: "Anime",
  tagline: "Name the rarest characters, studios and shows you can",
  prompts: [
    { q: "Name a Studio Ghibli film", a: `
1 Spirited Away
1 My Neighbor Totoro / Totoro
1 Princess Mononoke
1 Howl's Moving Castle
2 Kiki's Delivery Service
2 Ponyo
2 Grave of the Fireflies
2 The Boy and the Heron
3 Castle in the Sky / Laputa
3 Nausicaä of the Valley of the Wind / Nausicaa
3 The Wind Rises
3 Porco Rosso
4 Whisper of the Heart
4 The Cat Returns
4 The Secret World of Arrietty / Arrietty
4 The Tale of the Princess Kaguya / Princess Kaguya
5 Pom Poko
5 Only Yesterday
5 Tales from Earthsea
5 From Up on Poppy Hill
5 When Marnie Was There
5 Earwig and the Witch
6 My Neighbors the Yamadas
6 Ocean Waves` },
    { q: "Name a Dragon Ball character", a: `
1 Goku / Son Goku / Kakarot
1 Vegeta
2 Gohan
2 Piccolo
2 Frieza / Freeza
2 Krillin
3 Cell
3 Majin Buu / Buu
3 Trunks
3 Bulma
3 Broly
4 Goten
4 Master Roshi / Roshi
4 Yamcha
4 Tien / Tenshinhan
4 Chi-Chi / Chichi
4 Beerus
4 Whis
4 Android 18
5 Android 17
5 Videl
5 Mr. Satan / Hercule
5 Chiaotzu
5 Raditz
5 Nappa
5 Zamasu
5 Goku Black
5 Jiren
5 King Kai
5 Shenron
5 Zeno
5 Gotenks
5 Vegito
5 Gogeta
5 Pan
5 Bardock
5 Captain Ginyu / Ginyu
6 Hit
6 Cooler
6 Dende
6 Launch
6 Oolong
6 Puar
6 Kefla
6 Caulifla
6 Cabba
6 Dabura
6 Babidi
6 Recoome
6 Burter
6 Jeice
6 Guldo
6 Zarbon
6 Dodoria
6 Yajirobe
6 Korin
6 Kami
6 Android 16
6 Dr. Gero
6 Mr. Popo
6 Uub
6 Granolah` },
    { q: "Name a Death Note character", a: `
1 Light Yagami / Light / Kira
1 L / L Lawliet / Ryuzaki
1 Ryuk
2 Misa Amane / Misa
3 Near
3 Mello
3 Rem
4 Watari
4 Soichiro Yagami
4 Touta Matsuda / Matsuda
4 Teru Mikami / Mikami
5 Kiyomi Takada / Takada
5 Shuichi Aizawa / Aizawa
5 Kanzo Mogi / Mogi
5 Naomi Misora
5 Raye Penber
5 Sayu Yagami / Sayu
5 Kyosuke Higuchi / Higuchi
6 Hideki Ide / Ide
6 Sidoh
6 Halle Lidner / Halle Bullook
6 Stephen Gevanni
6 Anthony Rester
6 Matt
6 Roger Ruvie
6 Gelus` },
    { q: "Name an Attack on Titan character", a: `
1 Eren Yeager / Eren Jaeger / Eren
1 Mikasa Ackerman / Mikasa
1 Levi Ackerman / Levi
1 Armin Arlert / Armin
2 Erwin Smith / Erwin
2 Hange Zoë / Hange / Hanji
2 Reiner Braun / Reiner
3 Annie Leonhart / Annie
3 Bertholdt Hoover / Bertholdt
3 Jean Kirstein / Jean
3 Sasha Braus / Sasha
3 Zeke Yeager / Zeke
4 Connie Springer / Connie
4 Historia Reiss / Historia / Krista Lenz
4 Ymir
4 Gabi Braun / Gabi
4 Falco Grice / Falco
4 Pieck Finger / Pieck
4 Grisha Yeager / Grisha
4 Kenny Ackerman / Kenny
5 Porco Galliard / Porco
5 Marco Bott / Marco
5 Petra Ral / Petra
5 Floch Forster / Floch
5 Hannes
5 Keith Shadis
5 Carla Yeager / Carla
5 Yelena
5 Onyankopon
5 Willy Tybur
5 Ymir Fritz
6 Hitch Dreyse / Hitch
6 Rod Reiss
6 Frieda Reiss / Frieda
6 Mike Zacharias / Mike
6 Nile Dok / Nile
6 Dot Pixis / Pixis
6 Moblit Berner / Moblit
6 Oluo Bozado / Oluo
6 Gunther Schultz / Gunther
6 Eld Jinn / Eld
6 Theo Magath / Magath
6 Colt Grice / Colt
6 Udo
6 Zofia
6 Lara Tybur
6 Dina Fritz
6 Eren Kruger / Kruger
6 Tom Ksaver
6 Rico Brzenska / Rico
6 Kiyomi Azumabito / Kiyomi
6 Ilse Langnar / Ilse` },
    { q: "Name a Jujutsu Kaisen character", a: `
1 Yuji Itadori / Itadori
1 Satoru Gojo / Gojo
1 Ryomen Sukuna / Sukuna
1 Megumi Fushiguro / Megumi
2 Nobara Kugisaki / Nobara
2 Kento Nanami / Nanami
2 Suguru Geto / Geto
2 Yuta Okkotsu / Yuta
3 Toji Fushiguro / Toji
3 Maki Zenin / Maki
3 Panda
3 Toge Inumaki / Inumaki
3 Aoi Todo / Todo
3 Mahito
4 Jogo
4 Hanami
4 Choso
4 Kenjaku
4 Mei Mei
4 Kinji Hakari / Hakari
4 Hiromi Higuruma / Higuruma
5 Masamichi Yaga / Yaga
5 Utahime Iori / Utahime
5 Kirara Hoshi / Kirara
5 Uraume
5 Mai Zenin / Mai
5 Naoya Zenin / Naoya
5 Yuki Tsukumo / Yuki
5 Noritoshi Kamo / Kamo
5 Kasumi Miwa / Miwa
5 Mechamaru
5 Shoko Ieiri / Shoko
5 Rika Orimoto / Rika
5 Hajime Kashimo / Kashimo
6 Kiyotaka Ijichi / Ijichi
6 Junpei Yoshino / Junpei
6 Dagon
6 Riko Amanai / Riko
6 Fumihiko Takaba / Takaba
6 Ui Ui
6 Yorozu
6 Ryu Ishigori / Ishigori
6 Takako Uro / Uro
6 Naobito Zenin / Naobito
6 Ogi Zenin / Ogi
6 Yoshinobu Gakuganji / Gakuganji
6 Momo Nishimiya / Momo` },
    { q: "Name a Demon Slayer Hashira", a: `
1 Kyojuro Rengoku / Rengoku
1 Giyu Tomioka / Giyu / Tomioka
2 Shinobu Kocho / Shinobu
2 Tengen Uzui / Tengen / Uzui
2 Mitsuri Kanroji / Mitsuri
3 Muichiro Tokito / Muichiro
3 Obanai Iguro / Obanai
3 Sanemi Shinazugawa / Sanemi
3 Gyomei Himejima / Gyomei
5 Kanae Kocho / Kanae` },
    { q: "Name a demon from the Twelve Kizuki", a: `
1 Akaza
2 Doma / Douma
2 Kokushibo
2 Gyutaro
2 Daki
3 Rui
3 Enmu
4 Hantengu
4 Gyokko
4 Nakime
4 Kaigaku
5 Kamanue
5 Kyogai
6 Rokuro
6 Wakuraba
6 Mukago` },
    { q: "Name a My Hero Academia hero (by name or hero name)", a: `
1 All Might
1 Izuku Midoriya / Deku
2 Endeavor
2 Hawks
2 Eraser Head / Shota Aizawa / Aizawa
2 Katsuki Bakugo / Bakugo / Bakugou
2 Shoto Todoroki / Todoroki
3 Best Jeanist
3 Lemillion / Mirio Togata / Mirio
3 Mirko
3 Uravity / Ochaco Uraraka / Uraraka
4 Present Mic
4 Froppy / Tsuyu Asui / Tsuyu
4 Red Riot / Eijiro Kirishima / Kirishima
4 Ingenium / Tenya Iida / Iida
4 Gran Torino
4 Midnight
4 Fat Gum
4 Mt. Lady / Mount Lady
4 Sir Nighteye / Nighteye
4 Creati / Momo Yaoyorozu / Momo
4 Chargebolt / Denki Kaminari / Kaminari
4 Tsukuyomi / Fumikage Tokoyami / Tokoyami
5 Edgeshot
5 Crust
5 Ryukyu
5 Star and Stripe
5 Kamui Woods
5 Thirteen
5 Cementoss
5 Gang Orca
5 Nejire Hado / Nejire
5 Suneater / Tamaki Amajiki / Tamaki
5 Earphone Jack / Kyoka Jiro / Jiro
5 Grape Juice / Minoru Mineta / Mineta
6 Death Arms
6 Snipe
6 Ectoplasm
6 Hound Dog
6 Power Loader
6 Vlad King
6 Wash
6 Selkie
6 Rock Lock
6 Yoroi Musha
6 Native
6 Manual` },
    { q: "Name a Hunter x Hunter character", a: `
1 Gon Freecss / Gon
1 Killua Zoldyck / Killua
1 Kurapika
1 Hisoka
2 Leorio
2 Chrollo Lucilfer / Chrollo / Kuroro
3 Isaac Netero / Netero
3 Meruem
3 Ging Freecss / Ging
3 Illumi Zoldyck / Illumi
3 Neferpitou / Pitou
4 Biscuit Krueger / Bisky / Biscuit
4 Kite
4 Komugi
4 Feitan
4 Alluka Zoldyck / Alluka
4 Menthuthuyoupi / Youpi
4 Shaiapouf / Pouf
5 Knuckle Bine / Knuckle
5 Morel Mackernasey / Morel
5 Shoot McMahon / Shoot
5 Nobunaga Hazama / Nobunaga
5 Machi Komacine / Machi
5 Phinks Magcub / Phinks
5 Shizuku Murasaki / Shizuku
5 Shalnark
5 Uvogin
5 Pakunoda
5 Kalluto Zoldyck / Kalluto
5 Silva Zoldyck / Silva
5 Zeno Zoldyck / Zeno
5 Milluki Zoldyck / Milluki
5 Kikyo Zoldyck / Kikyo
5 Wing
5 Zushi
5 Knov
5 Palm Siberia / Palm
5 Genthru
5 Tonpa
5 Pariston Hill / Pariston
5 Hanzo
5 Mito Freecss / Mito
5 Senritsu / Melody
6 Kortopi
6 Franklin Bordeau / Franklin
6 Bonolenov
6 Razor
6 Tsubone
6 Cheadle Yorkshire / Cheadle
6 Beyond Netero
6 Pokkle
6 Gotoh
6 Canary
6 Kastro / Castro
6 Neon Nostrade / Neon
6 Basho
6 Squala` },
    { q: "Name a Sailor Guardian", a: `
1 Sailor Moon
1 Sailor Mars
1 Sailor Mercury
2 Sailor Jupiter
2 Sailor Venus
3 Sailor Chibi Moon / Sailor Mini Moon
3 Sailor Pluto
4 Sailor Neptune
4 Sailor Uranus
4 Sailor Saturn
5 Sailor Star Fighter
6 Sailor Star Maker
6 Sailor Star Healer
6 Sailor Cosmos
6 Sailor Galaxia` },
    { q: "Name an anime studio", a: `
1 Studio Ghibli / Ghibli
1 MAPPA
2 Toei Animation / Toei
2 Kyoto Animation / KyoAni
2 Ufotable
2 Madhouse
2 Bones
3 Studio Pierrot / Pierrot
3 Wit Studio / Wit
3 Sunrise
3 Trigger / Studio Trigger
3 A-1 Pictures
3 Production I.G / Production IG
3 David Production
4 CloverWorks
4 Shaft
4 CoMix Wave Films / CoMix Wave
4 Gainax
4 J.C.Staff / JC Staff
4 Science SARU
4 TMS Entertainment / TMS
4 Studio Deen / Deen
5 P.A. Works / PA Works
5 Doga Kobo
5 Lerche
5 Silver Link
5 OLM
5 Bandai Namco Pictures
5 Shin-Ei Animation
5 Tatsunoko Production / Tatsunoko
5 Studio Bind
5 Orange
5 Polygon Pictures
5 White Fox
5 Brain's Base
5 Kinema Citrus
5 8bit
5 Studio Chizu
5 Studio 4°C / Studio 4C
5 Liden Films / Lidenfilms
5 Nippon Animation
6 Feel
6 Diomedéa / Diomedea
6 Manglobe
6 Studio Ponoc
6 Tezuka Productions
6 Telecom Animation Film
6 Gonzo
6 Satelight
6 Xebec
6 Studio Hibari
6 Seven Arcs
6 Studio Gokumi` },
    { q: "Name an isekai anime", a: `
1 Sword Art Online / SAO
1 Re:Zero / Re Zero
1 That Time I Got Reincarnated as a Slime / Slime / Tensura
2 Overlord
2 KonoSuba / Konosuba
2 The Rising of the Shield Hero / Shield Hero
2 Mushoku Tensei / Jobless Reincarnation
3 No Game No Life
3 The Saga of Tanya the Evil / Tanya the Evil / Youjo Senki
3 The Eminence in Shadow / Eminence in Shadow
4 Log Horizon
4 Inuyasha
4 Ascendance of a Bookworm / Bookworm
4 Uncle from Another World / Isekai Ojisan
4 Gate
4 So I'm a Spider, So What? / So I'm a Spider
5 Digimon Adventure
5 Tsukimichi: Moonlit Fantasy / Tsukimichi
5 Restaurant to Another World
5 Drifters
5 Arifureta
5 In Another World with My Smartphone
5 Isekai Quartet
5 Skeleton Knight in Another World
5 Campfire Cooking in Another World
5 Grimgar of Fantasy and Ash / Grimgar
6 The Twelve Kingdoms
6 Fushigi Yugi
6 The Vision of Escaflowne / Escaflowne
6 Death March to the Parallel World Rhapsody / Death March
6 Wise Man's Grandchild
6 The Faraway Paladin` },
    { q: "Name a mecha anime", a: `
1 Neon Genesis Evangelion / Evangelion / Eva
1 Mobile Suit Gundam / Gundam
2 Code Geass
2 Gurren Lagann / Tengen Toppa Gurren Lagann
2 Darling in the Franxx
3 Macross
3 Mazinger Z
4 Voltron / Beast King GoLion
4 Getter Robo
4 Full Metal Panic!
4 Eureka Seven
4 Aldnoah.Zero / Aldnoah Zero
4 86 / Eighty-Six
4 Zoids
5 The Big O / Big O
5 Patlabor
5 Knights of Sidonia
5 Robotech
5 SSSS.Gridman / Gridman
5 Gunbuster / Top wo Nerae
5 Tetsujin 28 / Gigantor
5 The Vision of Escaflowne / Escaflowne
6 RahXephon
6 Bokurano
6 Space Runaway Ideon / Ideon
6 Diebuster
6 Gasaraki
6 Gargantia on the Verdurous Planet / Gargantia
6 Heroic Age
6 Kuromukuro
6 Dai-Guard
6 Gun X Sword` }
  ]
};
