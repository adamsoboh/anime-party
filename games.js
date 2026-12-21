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
  modes: ["daily", "endless", "party"]
};

// Days roll over at midnight US Eastern time (America/New_York, so daylight saving is handled).
(function () {
  const fmt = new Intl.DateTimeFormat("en-CA", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit" });
  const etDate = t => { const p = {}; fmt.formatToParts(new Date(t)).forEach(x => p[x.type] = x.value); return `${p.year}-${p.month}-${p.day}`; };
  // Today's date in Eastern time as YYYY-MM-DD; off = -1 for yesterday.
  window.AP_DAY = (off = 0) => {
    const d = new Date(etDate(Date.now()) + "T12:00:00Z"); d.setUTCDate(d.getUTCDate() + off);
    return d.toISOString().slice(0, 10);
  };
  // Seconds until the next midnight Eastern time.
  window.AP_LEFT = () => {
    const now = Date.now(), today = etDate(now);
    let lo = now, hi = now + 26 * 3600e3;
    while (hi - lo > 1000) { const mid = (lo + hi) / 2; etDate(mid) === today ? lo = mid : hi = mid; }
    return Math.max(0, Math.ceil((hi - now) / 1000));
  };
})();

/* One-time reset of the Dec 21 2026 Daily: its prompts were replaced mid-day, so old saves for that day are cleared
   on every device and everyone replays it. (Server rows for that day were cleared too.) */
(function () {
  try {
    if (localStorage.getItem("ap:reset:2026-12-21")) return;
    const drop = [];
    for (let i = 0; i < localStorage.length; i++) { const k = localStorage.key(i); if (/^ap:\w+:dp\d+:2026-12-21$/.test(k || "")) drop.push(k); }
    drop.forEach(k => localStorage.removeItem(k));
    localStorage.setItem("ap:reset:2026-12-21", "1");
  } catch (e) {}
})();
