// One Piece — One Piece data. Bounty is the latest known bounty in Berries (0 = none / not a pirate).
(function () {
  const ARCS = ["Romance Dawn", "Orange Town", "Syrup Village", "Baratie", "Arlong Park", "Loguetown", "Reverse Mountain", "Whisky Peak",
    "Little Garden", "Drum Island", "Alabasta", "Jaya", "Skypiea", "Long Ring Long Land", "Water 7", "Enies Lobby", "Thriller Bark",
    "Sabaody", "Amazon Lily", "Impel Down", "Marineford", "Fish-Man Island", "Punk Hazard", "Dressrosa", "Zou", "Whole Cake Island", "Wano", "Egghead"];
  const C = (name, gender, affiliation, fruit, haki, bounty, arc, status, emoji, aliases) =>
    ({ name, gender, affiliation, fruit, haki, bounty, arc, status, emoji, aliases });
  const ALL = "Observation|Armament|Conqueror's", OA = "Observation|Armament";
  window.GAME = {
    id: "onepiece", name: "One Piece", icon: "🏴‍☠️", topic: "One Piece", noun: "character",
    tagline: "Guess the pirate, Marine or legend of the day",
    hint1Label: "Emoji clue", hint2Label: "First letter",
    attrs: [
      { key: "gender", label: "Gender", type: "exact", help: "Male or female." },
      { key: "affiliation", label: "Affiliation", type: "exact", help: "Current crew or organisation." },
      { key: "fruit", label: "Devil Fruit", type: "multi", help: "Paramecia, Zoan, Logia, or none." },
      { key: "haki", label: "Haki", type: "multi", help: "Types of Haki the character has shown." },
      { key: "bounty", label: "Last Bounty", type: "num", format: "bounty", help: "Most recent bounty." },
      { key: "arc", label: "First Arc", type: "ordered", order: ARCS, help: "Arc of first appearance." },
      { key: "status", label: "Status", type: "exact", help: "Alive or deceased." }
    ],
    items: [
      C("Monkey D. Luffy", "Male", "Straw Hat Pirates", "Zoan", ALL, 3000000000, "Romance Dawn", "Alive", "👒 🍖 🥊 ☀️ 🐒", "Luffy"),
      C("Roronoa Zoro", "Male", "Straw Hat Pirates", "", ALL, 1111000000, "Romance Dawn", "Alive", "🗡️ 🗡️ 🗡️ 🍶 🧭", "Zoro"),
      C("Nami", "Female", "Straw Hat Pirates", "", "", 366000000, "Orange Town", "Alive", "🍊 🗺️ 💰 ⚡ 🌩️"),
      C("Usopp", "Male", "Straw Hat Pirates", "", "Observation", 500000000, "Syrup Village", "Alive", "🤥 🎯 👃 🌱 🛡️"),
      C("Sanji", "Male", "Straw Hat Pirates", "", OA, 1032000000, "Baratie", "Alive", "🚬 🍳 🦵 😍 🔥", "Vinsmoke Sanji"),
      C("Tony Tony Chopper", "Male", "Straw Hat Pirates", "Zoan", "", 1000, "Drum Island", "Alive", "🦌 🍬 🩺 🎩 🌸", "Chopper"),
      C("Nico Robin", "Female", "Straw Hat Pirates", "Paramecia", "", 930000000, "Whisky Peak", "Alive", "🌸 🙌 📚 🏛️ 😌", "Robin"),
      C("Franky", "Male", "Straw Hat Pirates", "", "", 394000000, "Water 7", "Alive", "🤖 🥤 🕶️ ⭐ 🔧"),
      C("Brook", "Male", "Straw Hat Pirates", "Paramecia", "", 383000000, "Thriller Bark", "Alive", "💀 🎻 ☕ 🎩 🩲"),
      C("Jinbe", "Male", "Straw Hat Pirates", "", OA, 1100000000, "Impel Down", "Alive", "🐟 🥋 🌊 🧭 🍵", "Jinbei"),
      C("Portgas D. Ace", "Male", "Whitebeard Pirates", "Logia", "Conqueror's", 550000000, "Alabasta", "Deceased", "🔥 🤠 😴 👊 🍖", "Ace"),
      C("Sabo", "Male", "Revolutionary Army", "Logia", OA, 602000000, "Marineford", "Alive", "🎩 🔥 🐉 🥽 🔵"),
      C("Shanks", "Male", "Red Hair Pirates", "", ALL, 4048900000, "Romance Dawn", "Alive", "👒 🦰 🗡️ 🍺 💪", "Red-Haired Shanks"),
      C("Edward Newgate", "Male", "Whitebeard Pirates", "Paramecia", ALL, 5046000000, "Jaya", "Deceased", "👨‍🦳 🌊 💥 🍶 👨‍👦", "Whitebeard"),
      C("Marshall D. Teach", "Male", "Blackbeard Pirates", "Logia|Paramecia", OA, 3996000000, "Jaya", "Alive", "🧔 🌑 🍒 🥧 🌋", "Blackbeard"),
      C("Kaido", "Male", "Beasts Pirates", "Zoan", ALL, 4611100000, "Dressrosa", "Unknown", "🐉 🍶 🦬 🏯 💪"),
      C("Charlotte Linlin", "Female", "Big Mom Pirates", "Paramecia", ALL, 4388000000, "Fish-Man Island", "Unknown", "🍰 ☀️ ⚡ 👵 🍬", "Big Mom"),
      C("Buggy", "Male", "Cross Guild", "Paramecia", "", 3189000000, "Orange Town", "Alive", "🤡 🔴 ✂️ 💣 👃"),
      C("Dracule Mihawk", "Male", "Cross Guild", "", OA, 3590000000, "Baratie", "Alive", "🗡️ 🦅 👁️ 🍷 ⚔️", "Mihawk|Hawk-Eyes"),
      C("Crocodile", "Male", "Cross Guild", "Logia", "", 1965000000, "Alabasta", "Alive", "🐊 🏜️ 🪝 🚬 🏰", "Sir Crocodile"),
      C("Trafalgar D. Water Law", "Male", "Heart Pirates", "Paramecia", OA, 3000000000, "Sabaody", "Alive", "🩺 🗡️ 🐻 💙 🔵", "Law|Trafalgar Law"),
      C("Eustass Kid", "Male", "Kid Pirates", "Paramecia", ALL, 3000000000, "Sabaody", "Alive", "🧲 🦾 🔴 😡 🔩", "Kid"),
      C("Donquixote Doflamingo", "Male", "Donquixote Pirates", "Paramecia", ALL, 340000000, "Jaya", "Alive", "🦩 🕶️ 🧵 👑 😁", "Doflamingo"),
      C("Boa Hancock", "Female", "Kuja Pirates", "Paramecia", ALL, 1659000000, "Amazon Lily", "Alive", "🐍 💘 👑 🗿 😍", "Hancock"),
      C("Arlong", "Male", "Arlong Pirates", "", "", 20000000, "Arlong Park", "Alive", "🦈 🪚 🦷 🗺️ 😈"),
      C("Rob Lucci", "Male", "CP0", "Zoan", OA, 0, "Water 7", "Alive", "🐆 🕊️ 🎩 👆 🕴️", "Lucci"),
      C("Kaku", "Male", "CP0", "Zoan", "", 0, "Water 7", "Alive", "🦒 🗡️ 👃 🧢 🕴️"),
      C("Charlotte Katakuri", "Male", "Big Mom Pirates", "Paramecia", ALL, 1057000000, "Whole Cake Island", "Alive", "🍡 🧣 🔮 🍩 💪", "Katakuri"),
      C("Marco", "Male", "Whitebeard Pirates", "Zoan", OA, 1374000000, "Jaya", "Alive", "🦅 🔵 🔥 🩺 🍍", "Marco the Phoenix"),
      C("Monkey D. Garp", "Male", "Marines", "", ALL, 0, "Enies Lobby", "Alive", "👊 🍩 🎖️ 👴 💥", "Garp"),
      C("Sakazuki", "Male", "Marines", "Logia", OA, 0, "Enies Lobby", "Alive", "🌋 🔥 🧢 🌹 ⚖️", "Akainu"),
      C("Kuzan", "Male", "Blackbeard Pirates", "Logia", OA, 0, "Long Ring Long Land", "Alive", "❄️ 🚲 😴 🧊 🕶️", "Aokiji"),
      C("Borsalino", "Male", "Marines", "Logia", OA, 0, "Sabaody", "Alive", "💡 ✨ 🐵 🕶️ 🦶", "Kizaru"),
      C("Smoker", "Male", "Marines", "Logia", "Armament", 0, "Loguetown", "Alive", "💨 🚬 🚬 🎖️ 🧔"),
      C("Koby", "Male", "Marines", "", OA, 0, "Romance Dawn", "Alive", "🎖️ 👓 💪 😭 ⚔️", "Coby"),
      C("Tashigi", "Female", "Marines", "", "", 0, "Loguetown", "Alive", "👓 🗡️ 🎖️ 😤 📘"),
      C("Enel", "Male", "Skypiea", "Logia", "Observation", 0, "Skypiea", "Alive", "⚡ 🥁 👂 🌙 😏", "Eneru"),
      C("Nefertari Vivi", "Female", "Alabasta Kingdom", "", "", 0, "Reverse Mountain", "Alive", "👸 🦆 🏜️ 💙 💧", "Vivi|Miss Wednesday"),
      C("Yamato", "Female", "Wano Country", "Zoan", ALL, 0, "Wano", "Alive", "🐺 🏏 📖 ❄️ 👹"),
      C("Bartholomew Kuma", "Male", "Revolutionary Army", "Paramecia", "", 296000000, "Jaya", "Alive", "🐾 📖 🤖 🐻 ✋", "Kuma"),
      C("Bentham", "Male", "Baroque Works", "Paramecia", "", 32000000, "Alabasta", "Alive", "🦢 🩰 💄 🎭 🥹", "Mr. 2|Bon Clay"),
      C("Bartolomeo", "Male", "Barto Club", "Paramecia", "", 200000000, "Dressrosa", "Alive", "🐔 🛡️ 😭 🤩 👅"),
      C("Gol D. Roger", "Male", "Roger Pirates", "", ALL, 5564800000, "Romance Dawn", "Deceased", "👑 🏴‍☠️ 💰 🗺️ 😁", "Roger|Gold Roger"),
      C("Silvers Rayleigh", "Male", "Roger Pirates", "", ALL, 0, "Sabaody", "Alive", "👓 🍺 🎰 🧔 ⚓", "Rayleigh"),
      C("Monkey D. Dragon", "Male", "Revolutionary Army", "", "", 0, "Loguetown", "Alive", "🐉 🌪️ 🧥 🎴 ⚡", "Dragon"),
      C("Perona", "Female", "Thriller Bark Pirates", "Paramecia", "", 0, "Thriller Bark", "Alive", "👻 🧸 🎀 😢 🦇")
    ]
  };
})();
