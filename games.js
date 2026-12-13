// Registry of every game on the site. Used by the hub and by the "Other games" footer.
window.DOJO = {
  name: "Anime Party",
  tagline: "The daily anime guessing game",
  games: [
    { id: "anime",    path: "anime/",    name: "All Anime",   icon: "🌸", topic: "Anime (all series)",  noun: "character", color: "#ff4fa3" },
    { id: "naruto",   path: "naruto/",   name: "Naruto", icon: "🍥", topic: "Naruto",              noun: "character", color: "#ff8a1f" },
    { id: "onepiece", path: "onepiece/", name: "One Piece",  icon: "🏴‍☠️", topic: "One Piece",           noun: "character", color: "#e63946" },
    { id: "lol",      path: "lol/",      name: "League of Legends",    icon: "⚔️", topic: "League of Legends",   noun: "champion",  color: "#c8aa6e" },
    { id: "pokemon",  path: "pokemon/",  name: "Pokémon",     icon: "⚡", topic: "Pokémon",             noun: "Pokémon",   color: "#ffcb05" }
  ],
  modes: ["daily", "endless"]
};
