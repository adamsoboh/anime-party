/* Anime Party game engine, shared by every topic page.
   Modes: Daily Party, Endless and Party Mode.
   A page loads games.js, then data-<topic>.js (window.GAME, window.OPEN), then this file. */
(function () {
  "use strict";
  const G = window.GAME, D = window.DOJO;
  const ROOT = document.body.dataset.root || "../";
  const ROUND = 7, DAILY_SECS = 60, PARTY_SECS = 30, STRIKES = 3, LIVES = 3, MAX_CHAR = 2;
  // One colour ladder for every game (grey, blue, purple, orange, gold, in the style of Krillion's tiers); each game gets its own names and symbols.
  const TIER_COLORS = ["#8a97a6", "#4dd2e8", "#ff6b6b", "#b388ff", "#ffd54a"], TIER_PTS = [10, 30, 60, 85, 100];
  const TIER_BLURBS = ["the answer everyone gives", "well known", "a solid pick", "a deep cut", "the rarest answers"];
  const TIER_THEMES = {
    anime:    [["Background Extra", "👤"], ["Side Character", "🎎"], ["Rival", "⚔️"], ["Final Boss", "😈"], ["Plot Twist", "✨"]],
    naruto:   [["Academy Student", "🌱"], ["Genin", "🗡️"], ["Chunin", "🍜"], ["Jonin", "🥷"], ["Hokage", "👑"]],
    onepiece: [["Deckhand", "🧹"], ["Rookie Pirate", "⛵"], ["Devil Fruit User", "🍈"], ["Yonko", "☠️"], ["Pirate King", "👒"]],
    lol:      [["Iron", "🪨"], ["Diamond", "💎"], ["Master", "🔮"], ["Grandmaster", "🔥"], ["Challenger", "🌟"]],
    pokemon:  [["Rookie Trainer", "🧢"], ["Ace Trainer", "🥈"], ["Gym Leader", "🏅"], ["Elite Four", "⚔️"], ["Champion", "🏆"]]
  };
  const TIERS = [null, ...(TIER_THEMES[G.id] || TIER_THEMES.anime).map(([name, emoji], i) => ({ name, emoji, pts: TIER_PTS[i], color: TIER_COLORS[i], blurb: TIER_BLURBS[i] }))];
  const MODES = [["daily", "📅", "Daily Party"], ["endless", "♾️", "Endless"], ["party", "🎉", "Party Mode"]];
  const AVATARS = ["🦊", "🐸", "🍜", "⚡", "🌸", "🐉"];
  // Character art per game (files in images/<game>/<name>.webp). Only Naruto has art so far; missing pictures just disappear.
  const ART = { naruto: { left: "sasuke", right: "naruto", sideL: ["minato", "sakura", "hashirama", "jiraiya", "kakashi", "tobirama"], sideR: ["tsunade", "pain", "bee", "sasuke", "naruto", "toads"], daily: "kakashi", endless: "jiraiya", party: "team", win: ["minato", "tsunade", "hashirama", "sakura", "bee", "tobirama", "pain", "toads"] },
    onepiece: { left: "zoro", right: "luffy", sideL: ["ace", "sanji", "law", "crocodile", "doflamingo", "smoker", "jinbe", "kuro"], sideR: ["shanks", "teach", "katakuri", "fujitora", "wyper", "zeff", "krieg", "noland"],
      daily: "strawhats", endless: "shanks", party: "cp9", win: ["kaidou", "zunesha", "chopper", "robin", "hiriluk", "crocus", "gaimon", "galdino", "ganfall-pierre", "dragon", "kalgara", "noland", "law"] },
    anime: { framed: true, sideL: ["deku", "guts", "itachi", "jojo", "kaneki", "killua"], sideR: ["luffy", "pain", "roger", "sanji", "sasuke-lee", "spike"],
      daily: "spike", endless: "jojo", party: "luffy", win: ["roger", "sanji", "itachi", "killua", "deku", "kaneki", "sasuke-lee", "pain", "guts"] },
    pokemon: { left: "charizard", right: "pikachu", wall: true, daily: "pikachu", endless: "charizard", party: "trainers",
      win: ["mew", "mewtwo", "snorlax", "eevee", "dragonite", "lapras", "jigglypuff", "psyduck", "gyarados", "haunter", "persian", "bulbasaur", "squirtle", "charmander"] } };
  const artImg = (slot, cls = "") => { const a = ART[G.id] && ART[G.id][slot]; if (!a) return ""; const n = Array.isArray(a) ? a[dayNum() % a.length] : a;
    if (ART[G.id].framed) cls += " framed"; if (n === "trainers") cls += " pixel";
    return `<img class="char ${cls}" src="${ROOT}images/${G.id}/${n}.webp" alt="" loading="lazy" onerror="this.remove()">`; };
  const artImg1 = n => `<div class="tile"><img class="char" src="${ROOT}images/${G.id}/${n}.webp" alt="" loading="lazy" onerror="this.parentNode.remove()"></div>`;
  const COLLAGE = ["deku", "guts", "itachi", "jojo", "kaneki", "killua", "luffy", "pain", "roger", "sanji", "sasuke-lee", "spike"];
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  const K = s => `ap:${G.id}:${s}`;

  /* ---------- parsing & matching ---------- */
  const norm = s => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/∕/g, "/")
    .replace(/&/g, " and ").replace(/\b(the|an|a)\s+/g, "").replace(/[^a-z0-9]/g, "");
  // Looser form for typo matching: ou/oo/uu → u, doubled letters → one, ph → f.
  const loose = s => s.replace(/ou|oo|uu/g, "u").replace(/ph/g, "f").replace(/(.)\1+/g, "$1");
  const show = s => s.replace(/∕/g, "/");
  const GENERIC = new Set(["team", "professor", "sailor", "hidden", "village", "pirates", "ball", "drake", "dragon", "studio", "king", "great",
    "fruit", "island", "kingdom", "club", "sage", "town", "city", "berry", "stone", "type", "style", "release", "breathing", "anime", "movie"]);
  function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  // Words that are too common in one topic to identify an answer by themselves (used by the key-word match).
  const STOP = new Set(["ninja", "jutsu", "style", "technique", "fruit", "pokemon", "anime", "series", "movie", "champion", "league", "legends", "user", "clan", "village",
    "release", "attack", "skill", "item", "stone", "city", "town", "island", "pirate", "pirates", "world", "this", "that", "with", "from", "name"]);
  const stem = t => t.length > 4 && t.endsWith("s") && !t.endsWith("ss") ? t.slice(0, -1) : t;
  const words = s => String(s).split(/[^A-Za-z0-9À-ɏ]+/).map(w => stem(norm(w))).filter(Boolean);
  // Builds a prompt's lookup tables the first time it is needed (a topic can hold 100+ prompts and 30,000+ answers).
  const ENT = window.ENT || [];
  const unpack = str => { const out = []; if (!str) return out; let v = 0; for (const t of str.split(",")) { v += parseInt(t, 36); out.push(v); } return out; };
  const ADULT = new Set(unpack(window.ADULT || ""));
  // Tiers by rank inside the prompt (answers are stored most common first). Share of the list in each tier, 10/30/60/85/100 pts:
  // up to 173 answers 5% / 17% / 43% / 30% / 5%; 600 or more 2% / 6% / 17% / 73% / 2%; in between it blends gradually.
  // Every tier keeps at least one answer.
  const SHARE_MID = [.05, .17, .43, .30, .05], SHARE_BIG = [.02, .06, .17, .73, .02];
  const tierCut = {};
  function cuts(n) {
    if (tierCut[n]) return tierCut[n];
    const t = Math.max(0, Math.min(1, (n - 173) / (600 - 173)));
    const sh = SHARE_MID.map((m, k) => m + (SHARE_BIG[k] - m) * t);
    const c = []; let acc = 0;
    for (let k = 0; k < 4; k++) { acc += sh[k]; c.push(Math.round(acc * n)); }
    c[0] = Math.max(1, c[0]); for (let k = 1; k < 4; k++) c[k] = Math.max(c[k], c[k - 1] + 1);
    c[3] = Math.min(c[3], n - 1);
    return (tierCut[n] = c);
  }
  function tierOf(r, n) {
    const c = cuts(n);
    return r < c[0] ? 1 : r < c[1] ? 2 : r < c[2] ? 3 : r < c[3] ? 4 : 5;
  }

  function parts(o) {
    if (o.e != null) { const ids = unpack(o.e), n = ids.length; return ids.map((id, r) => ({ names: ENT[id].split("/").map(s => s.trim()).filter(Boolean), tier: tierOf(r, n), adult: ADULT.has(id) })); }
    // hand-written prompts carry a rough tier per answer; order by it, then apply the same rank-based tiers as everything else
    const arr = o.a.split("|").map((part, i) => {
      const cut = part.lastIndexOf(":"), ts = part.slice(cut + 1);
      return { names: part.slice(0, cut).split("/").map(s => s.trim()).filter(Boolean), t0: parseInt(ts, 10), adult: ts.includes("!"), i };
    }).sort((x, y) => x.t0 - y.t0 || x.i - y.i);
    return arr.map((a, r) => ({ names: a.names, tier: tierOf(r, arr.length), adult: a.adult }));
  }
  // Builds a prompt's lookup tables the first time it is needed (a topic can hold 1,000 prompts and 30,000+ answers).
  function build(o) {
    const answers = parts(o).map(({ names, tier, adult }) => {
      const keys = new Map();
      names.forEach((n, j) => { const k = norm(n); if (k && !keys.has(k)) keys.set(k, j ? show(n) : null); });
      return { name: show(names[0]), tier, adult, keys };
    });
    // Unique first or last names work on their own ("Kakashi" for Kakashi Hatake).
    const count = {}, cands = answers.map(a => {
      const w = a.name.split(/[\s\-]+/).map(norm).filter(t => t.length >= 4 && !GENERIC.has(t));
      const c = w.length > 1 ? [...new Set([w[0], w[w.length - 1]])] : [];
      c.forEach(t => count[t] = (count[t] || 0) + 1); return c;
    });
    const all = new Set(answers.flatMap(a => [...a.keys.keys()]));
    answers.forEach((a, j) => cands[j].forEach(t => { if (count[t] === 1 && !all.has(t)) a.keys.set(t, null); }));
    const exact = new Map(), buckets = new Map(), tok = new Map();
    answers.forEach(a => {
      for (const [k, alias] of a.keys) {
        const e = exact.get(k); if (e) { if (!e.includes(a)) e.push(a); } else exact.set(k, [a]);
        const ent = { k, l: loose(k), alias, it: a };
        for (const c of new Set([k[0], k[1]])) { if (!c) continue; if (!buckets.has(c)) buckets.set(c, []); buckets.get(c).push(ent); }
      }
      const seen = new Set();
      for (const nm of [a.name, ...[...a.keys.values()].filter(Boolean)]) for (const w of words(nm)) {
        if (w.length < 3 || seen.has(w)) continue; seen.add(w);
        if (!tok.has(w)) tok.set(w, []); tok.get(w).push(a);
      }
    });
    return { answers, exact, buckets, tok };
  }
  const OPEN = (window.OPEN || []).map((o, i) => {
    const p = { id: i, q: o.p, k: o.k || o.p, off: !!o.r, rf: o.rf || 0, af: o.af || 0, note: o.n || "", char: !!o.c, g: o.g || ("q" + i), _o: o, _b: null };   // k: schedule key (a reworded prompt keeps its old one); off: retired
    p.thin = (o.e ? o.e.split(",").length : (o.a || "").split("|").length) < 20;   // thin prompts (10 to 19 answers) stay out of the Daily
    Object.defineProperty(p, "idx", { get() { return p._b || (p._b = build(o)); } });
    Object.defineProperty(p, "answers", { get() { return p.idx.answers; } });
    return p;
  });
  // Damerau–Levenshtein (optimal string alignment), so swapped letters count as one typo.
  function dist(a, b, cap) {
    if (Math.abs(a.length - b.length) > cap) return cap + 1;
    let p2 = null, p1 = Array.from({ length: b.length + 1 }, (_, j) => j);
    for (let i = 1; i <= a.length; i++) {
      const cur = [i]; let rowMin = i;
      for (let j = 1; j <= b.length; j++) {
        const cost = a[i - 1] === b[j - 1] ? 0 : 1;
        let v = Math.min(p1[j] + 1, cur[j - 1] + 1, p1[j - 1] + cost);
        if (p2 && i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) v = Math.min(v, p2[j - 2] + 1);
        cur[j] = v; if (v < rowMin) rowMin = v;
      }
      if (rowMin > cap) return cap + 1;
      p2 = p1; p1 = cur;
    }
    return p1[b.length];
  }
  const allowFor = len => len < 4 ? 0 : len <= 5 ? 1 : len <= 8 ? 2 : len <= 12 ? 3 : 4;
  const label = (it, alias) => alias && norm(alias) !== norm(it.name) ? `${it.name} (${alias})` : it.name;
  const MAX_DID_YOU_MEAN = 6;
  // Suggest only the lowest-point version of a title: "Sakamoto Days" but never "Sakamoto Days Season 2" next to it.
  const collapse = items => { const keep = []; for (const it of items.slice().sort((a, b) => a.tier - b.tier)) if (!keep.some(k => k !== it && norm(it.name).startsWith(norm(k.name)))) keep.push(it); return keep; };
  // Returns {kind:"ok", item, label} | {kind:"ambig", options} | {kind:"close"} | {kind:"no"} | {kind:"empty"}
  function match(p, raw) {
    const n = norm(raw);
    if (!n) return { kind: "empty" };
    const X = p.idx, exact = X.exact.get(n);
    if (exact && exact.length === 1) return { kind: "ok", item: exact[0], label: label(exact[0], exact[0].keys.get(n)) };
    if (exact && exact.length > 1) return { kind: "ambig", options: exact.slice(0, 3).map(it => it.name) };
    // 1. typos: closest spelling wins; on a tie, the more common answer
    const ln = loose(n), best = new Map();
    let near = false;
    const pool = new Set([...(X.buckets.get(n[0]) || []), ...(n.length >= 5 ? X.buckets.get(n[1]) || [] : [])]);
    for (const e of pool) {
      const len = Math.min(n.length, e.k.length), allow = allowFor(len), cap = Math.max(allow, 3);
      if (Math.abs(n.length - e.k.length) > cap) continue;
      const d = e.l === ln ? 0 : Math.min(dist(n, e.k, cap), dist(ln, e.l, cap));
      if (d <= allow && d / Math.max(len, 1) <= 0.34 && (d <= 1 || n[0] === e.k[0])) { const b = best.get(e.it); if (!b || d < b.d) best.set(e.it, { d, alias: e.alias }); }
      else if (d <= 3 && n.length >= 4) near = true;
    }
    // character prompts: a single typed word also matches any one word of a name ("Eren" finds Eren Yeager); the more popular answer wins ties
    if (p.char && n.length >= 3 && !/\s/.test(raw.trim())) {
      const ns = stem(n);
      for (const [w, list] of X.tok) {
        if (w[0] !== ns[0]) continue;
        const len = Math.min(ns.length, w.length), allow = allowFor(len), cap = Math.max(allow, 3);
        if (Math.abs(ns.length - w.length) > cap) continue;
        const d = dist(ns, w, cap);
        if (d <= allow && d / Math.max(len, 1) <= 0.34) for (const it of list.slice(0, 60)) { const b = best.get(it); if (!b || d < b.d) best.set(it, { d, alias: null }); }
      }
    }
    if (best.size) {
      const hits = [...best].map(([it, v]) => ({ it, ...v })).sort((x, y) => x.d - y.d || x.it.tier - y.it.tier);
      let top = hits[0];
      const base = hits.find(h => h !== top && h.it.tier <= top.it.tier && norm(top.it.name).startsWith(norm(h.it.name)));   // prefer the plain title over its sequels
      if (base) top = base;
      return { kind: top.d > 0 ? "confirm" : "ok", item: top.it, label: label(top.it, top.alias) };
    }
    // 2. key words: "claws" finds the one answer with "claws" in its name; if it fits several, ask which one
    const typed = [...new Set(words(raw).filter(w => w.length >= 4 && !STOP.has(w) && !GENERIC.has(w)))];
    if (typed.length) {
      let set = null;
      for (const w of typed) {
        const l = X.tok.get(w) || [];
        set = set ? set.filter(a => l.includes(a)) : l.slice();
        if (!set.length) break;
      }
      if (set && set.length > 1) set = collapse(set);
      if (set && set.length === 1) return { kind: "confirm", item: set[0], label: set[0].name };
      if (set && set.length > 1 && set.length <= MAX_DID_YOU_MEAN) return { kind: "ambig", options: set.slice(0, 4).map(it => it.name) };
    }
    return near ? { kind: "close" } : { kind: "no" };
  }
  const checkOpen = (p, raw) => match(p, raw);

  /* ---------- days (reset at midnight US Eastern time) ---------- */
  const DAY_MS = 864e5;
  const dayKey = (off = 0) => window.AP_DAY(off);
  const dayNum = () => Math.round((Date.parse(dayKey() + "T00:00:00Z") - Date.UTC(2026, 0, 1)) / DAY_MS) + 1;
  const DKEY = () => K("dp5:" + dayKey());          // today's Daily Party save
  function shuffle(arr, seed) {
    const a = arr.slice(); let s = (seed >>> 0) || 1;
    const r = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; };
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  // Prompts are grouped into question families ("Pokémon that learn a move", "anime of a year"...). Rotation takes one
  // prompt per family before any family repeats, so a big family can't swamp the rotation.
  const byHash = arr => arr.slice().sort((x, y) => hash(x.k) - hash(y.k) || (x.k < y.k ? -1 : 1));   // stable whatever the build order
  function fairOrder(list, seed) {
    const groups = new Map();
    for (const p of byHash(list)) { if (!groups.has(p.g)) groups.set(p.g, []); groups.get(p.g).push(p); }
    const keyed = [];
    for (const [g, ps] of groups) shuffle(ps.map(p => p.id), seed ^ hash(g)).forEach((id, j) => keyed.push([(j + ((hash(g + id) ^ seed) >>> 0) / 4294967296 * 0.999) / Math.sqrt(ps.length), id]));
    return keyed.sort((x, y) => x[0] - y[0]).map(k => k[1]);
  }
  const fairPool = seed => fairOrder(OPEN.filter(p => !p.off), seed >>> 0 || 1);
  // Daily: a fixed schedule. Every day takes 7 prompts from 7 different question families (1–2 of them character prompts when
  // the game has enough), each family handing out its prompts in a shuffled order, so nothing repeats until a pass through all
  // prompts is done (1,000 prompts ≈ 140+ days). Computed from day 0 each time, so every player sees the same days.
  const RETIRED_FROM = Math.round((Date.UTC(2026, 11, 21) - Date.UTC(2026, 0, 1)) / DAY_MS) + 1;   // Dec 21, 2026
  const mkRng = seed => { let s = (seed >>> 0) || 1; return () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; }; };
  const SHAPE = /letters|words|name parts|title shape|name length|name shape/;   // first letter, sounds, word counts: filler types, one per Daily at most
  function famPool(list, seed) { return { list, seed, cyc: 0, fams: null }; }
  function refill(pool) {
    const groups = new Map();
    for (const p of byHash(pool.list)) { if (!groups.has(p.g)) groups.set(p.g, []); groups.get(p.g).push(p.id); }
    pool.fams = new Map();
    for (const [g, ids] of groups) pool.fams.set(g, shuffle(ids, (pool.seed ^ hash(g) ^ Math.imul(pool.cyc + 1, 0x9e3779b1)) >>> 0));
    pool.cyc++;
  }
  function takeDay(pool, k, rng, used) {
    const out = [];
    while (out.length < k) {
      // a pass never repeats a prompt; the next pass starts only when every prompt has been used
      if (!pool.fams) refill(pool);
      // one prompt per family per day; a family holding over 20% of what is left may give two, so big families still drain
      let rem = 0; for (const a of pool.fams.values()) rem += a.length;
      let cands = [...pool.fams].filter(([g, a]) => a.length && (used.get(g) || 0) < (a.length / rem > 0.2 ? 2 : 1) && !(SHAPE.test(g) && (used.get("#shape") || 0) >= 1));   // at most one name-shape prompt a day
      if (!cands.length) cands = [...pool.fams].filter(([g, a]) => a.length);
      if (!cands.length) { refill(pool); continue; }
      const w = cands.map(([, a]) => a.length), tot = w.reduce((x, y) => x + y, 0); let r = rng() * tot, i = 0;
      while (i < cands.length - 1 && (r -= w[i]) > 0) i++;
      const g = cands[i][0];
      out.push(pool.fams.get(g).shift()); used.set(g, (used.get(g) || 0) + 1);
      if (SHAPE.test(g)) used.set("#shape", (used.get("#shape") || 0) + 1);
    }
    return out;
  }
  // From Dec 26, 2026 the Daily is a fixed schedule (window.SCHED, tools/schedule.py): 5 prompts a day, and a prompt that has
  // been in a Daily never comes back. Past the scheduled days it keeps taking never-used prompts in a fixed order.
  const SCHED = window.SCHED && window.SCHED.days ? window.SCHED : null;
  const dailyLen = dn => (SCHED && (dn == null ? dayNum() : dn) >= SCHED.start ? 5 : ROUND);
  function dailyPlan(dn) {
    const dnum0 = dn == null ? dayNum() : dn;
    if (SCHED && dnum0 >= SCHED.start) {
      const k = dnum0 - SCHED.start;
      if (k < SCHED.days.length && SCHED.days[k].length) return { order: SCHED.days[k].slice(), double: SCHED.dbl[k] % SCHED.days[k].length };
      const usedSet = new Set((SCHED.used || []).concat(...SCHED.days));
      const pool = OPEN.filter(p => !p.thin && !p.off && !(p.af && dnum0 < p.af) && !usedSet.has(p.id)).sort((a, b) => hash(G.id + ":f:" + a.id) - hash(G.id + ":f:" + b.id));
      if (pool.length) {
        const n = 5, from = ((k - SCHED.days.length) * n) % pool.length, order = [];
        for (let j = 0; j < Math.min(n, pool.length); j++) order.push(pool[(from + j) % pool.length].id);
        return { order, double: hash(G.id + ":dbl:" + dnum0) % order.length };
      }
    }
    const dnum = dnum0, day = Math.max(0, dnum - 1), sd = hash(G.id + ":v4");
    // retired prompts leave the Daily from their day (rf, or RETIRED_FROM) and added ones join on theirs (af), so a Daily already
    // under way keeps the same prompts for everyone; Endless and Party use the current set at once
    const DAILY = OPEN.filter(p => !p.thin && !(p.off && dnum >= (p.rf || RETIRED_FROM)) && !(p.af && dnum < p.af));   // rf/af: day a change starts
    let chars = DAILY.filter(p => p.char), other = DAILY.filter(p => !p.char);
    if (chars.length < 150 || other.length < 500 || chars.length / DAILY.length > 0.35) { other = DAILY.slice(); chars = []; }   // too few character prompts for a 1–2 a day quota
    const qc = chars.length ? famPool(chars, sd ^ 0xc) : null, qo = famPool(other, sd);
    let pick = [], seedDay = 0;
    for (let d = 0; d <= day; d++) {
      const used = new Map(), r = hash(G.id + ":n:" + d), rng = mkRng(r);
      const nc = qc ? Math.min(MAX_CHAR, 1 + (r % 2)) : 0;
      pick = [...new Set((qc ? takeDay(qc, nc, rng, used) : []).concat(takeDay(qo, ROUND - nc, rng, used)))]; seedDay = r;
    }
    const order = shuffle(pick, seedDay ^ 0x5bd1e995);
    return { order, double: (seedDay >>> 8) % order.length };
  }

  /* ---------- shell ---------- */
  const app = $("#app");
  // Side art: as many whole tiles as fit the column (each about 4:5), stretched to fill it exactly, so no picture is cut off.
  function fitSides() {
    document.querySelectorAll(".side[data-names]").forEach(side => {
      const W = side.clientWidth, H = side.clientHeight; if (!W || !H) return;
      const names = side.dataset.names.split(","), want = Math.max(1, Math.round(H / (W * 1.25)));
      if (side.children.length === want) return;
      side.innerHTML = Array.from({ length: want }, (_, i) => artImg1(names[i % names.length])).join("");
    });
  }
  if (window.ResizeObserver) new ResizeObserver(() => requestAnimationFrame(fitSides)).observe(document.body);
  window.addEventListener("resize", fitSides);
  if (ART[G.id]) document.body.classList.add("hasart");
  let mode = "daily", timer = null, keyHandler = null;
  function shell() {
    document.title = `${G.name} · ${D.name}: the daily anime guessing game`;
    app.innerHTML = `
    <header class="topbar">
      <a class="brand" href="${ROOT}"><span class="mark">⛩️</span>${D.name}</a>
      <nav class="topnav">${D.games.map(g => `<a href="${ROOT}${g.path}" class="${g.id === G.id ? "active" : ""}">${g.icon} ${g.name}</a>`).join("")}</nav>
      <div style="display:flex;gap:6px"><button class="iconbtn" id="btnAcct" title="Your stats and friends">👤</button><button class="iconbtn" id="btnHelp" title="How to play">❔</button></div>
    </header>
    ${ART[G.id] ? (ART[G.id].wall ? ["l", "r"].map(k => `<aside class="side wall ${k}" aria-hidden="true" style="background-image:url('${ROOT}images/${G.id}/wall-${k}.webp')"></aside>`).join("")
      : `<aside class="side l" aria-hidden="true" data-names="${ART[G.id].sideL.join(",")}"></aside><aside class="side r" aria-hidden="true" data-names="${ART[G.id].sideR.join(",")}"></aside>`) : ""}
    <main class="wrap">
      <div class="banner" style="--banner-img:url('${ROOT}images/${G.id}/banner.jpg')">${G.id === "anime" ? `<div class="collage" aria-hidden="true">${COLLAGE.map(s => `<img src="${ROOT}images/anime/${s}.webp" alt="" loading="lazy" onerror="this.remove()">`).join("")}</div>` : ""}${ART[G.id] && ART[G.id].left ? `<div class="flank l">${artImg("left")}</div><div class="flank r">${artImg("right")}</div>` : ""}<div class="gamehead"><div class="kicker">${D.name}</div><h1 class="logo">${esc(G.name)}</h1><p class="sub">${esc(G.tagline)}</p></div></div>
      <nav class="tabs" id="tabs">${MODES.map(([id, ic, label]) => `<a href="#${id}" data-tab="${id}">${ic} <span>${label}</span><b class="badge" data-badge="${id}"></b></a>`).join("")}</nav>
      <section id="board"></section>
    </main>
    <div class="pagefoot"><div class="others"><h4>More on ${D.name}</h4><div class="minis">${D.games.filter(g => g.id !== G.id).map(g => `<a class="mini" href="${ROOT}${g.path}">${g.icon} ${g.name}</a>`).join("")}</div><div class="alsoplay"><span class="also-lab">Also try</span><div class="also-links"><a href="https://www.petriparty.xyz/" target="_blank" rel="noopener"><b>🧫 Petri Party</b><small>another party game</small></a><a href="https://dolledanddone.xyz/" target="_blank" rel="noopener"><b>🎀 Dolled &amp; Done</b><small>the to-do list you can dress up</small></a><a href="https://hungryjido.xyz/" target="_blank" rel="noopener"><b>🫒 Hungry Jido</b><small>a live cookbook</small></a></div><a class="coffee" href="https://buymeacoffee.com/animeparty.top" target="_blank" rel="noopener">☕ Buy me a coffee</a></div></div>
    <footer>${D.name} is a free, unofficial fan project. ${esc(G.topic)} and all related names belong to their respective owners.<br>Rarity comes from wiki and database popularity, not live player data. Your scores are saved in this browser.</footer></div>
    <div class="modal" id="mHelp"><div class="card"><button class="iconbtn x" data-close>✕</button>${helpHTML()}</div></div>
    <div class="modal" id="mReport"><div class="card report"><button class="iconbtn x" data-close>✕</button><h3>🚩 Report a missing answer</h3>
      <p class="rq" id="rQ"></p><label>Answer you think should count<input id="rA" maxlength="80" autocomplete="off" placeholder="Type the answer"></label>
      <div class="rtier"><span class="rlab">How rare should it be? <span class="opt">(optional)</span></span><div class="rtiers" id="rT" role="radiogroup" aria-label="Your suggested score">${TIERS.slice(1).map(t => `<button type="button" role="radio" aria-checked="false" data-rt="${t.pts}" title="${esc(t.name)}">${t.emoji}<b>${t.pts}</b><small>${esc(t.name)}</small></button>`).join("")}</div></div>
      <label>Note <span class="opt">(optional)</span><input id="rN" maxlength="300" autocomplete="off" placeholder="Where it's from, another name for it…"></label>
      <p class="rmsg" id="rMsg"></p><button class="btn big" id="rSend">Send report</button></div></div>
    <div class="toast" id="toast" role="status" aria-live="polite"></div>`;
    app.addEventListener("click", e => {
      const chip = e.target.closest("[data-chip]");
      if (chip) { const box = chip.closest(".abox"); box.dataset.k = chip.dataset.chip; box.querySelectorAll(".chip").forEach(c => c.classList.toggle("on", c === chip)); paintList(box, false); return; }
      const more = e.target.closest("[data-more]");
      if (more) { paintList(more.closest(".abox"), true); return; }
      const rep = e.target.closest("[data-report]");
      if (rep) { openReport(+rep.dataset.report, rep.dataset.mode); return; }
      const rt = e.target.closest("[data-rt]");
      if (rt) { const on = rt.getAttribute("aria-checked") !== "true"; $("#rT").querySelectorAll("[data-rt]").forEach(b => b.setAttribute("aria-checked", String(on && b === rt))); return; }
      if (e.target.closest("[data-close]") || e.target.classList.contains("modal")) e.target.closest(".modal").classList.remove("open");
    });
    $("#rSend").onclick = sendReport; $("#rA").onkeydown = e => { if (e.key === "Enter") sendReport(); };
    app.addEventListener("input", e => { if (e.target.classList.contains("asearch")) paintList(e.target.closest(".abox"), false); });
    $("#btnHelp").onclick = () => $("#mHelp").classList.add("open");
    if (!store.get("ap:seenHelp", false)) { $("#mHelp").classList.add("open"); store.set("ap:seenHelp", true); }
    window.addEventListener("hashchange", route);
    document.addEventListener("keydown", e => { if (keyHandler) keyHandler(e); });
  }
  function helpHTML() {
    return `<h3>How to play</h3>
      <p><b>📅 Daily Party:</b> ${dailyLen()} “Name a ___” prompts, one minute each, the same for everyone today. Any correct answer counts, but <b>rarer answers score more</b>:</p>
      <div class="tierlist">${TIERS.slice(1).map(t => `<div><span class="tsym" style="--c:${t.color}">${t.emoji}</span><b style="color:${t.color}">${t.name}</b><span>${t.pts} pts</span><small>${t.blurb}</small></div>`).join("")}</div>
      <p>✨ One prompt each day is worth <b>double points</b>.</p>
      <p><b>♾️ Endless:</b> nonstop prompts. Wrong guesses are free; passing or timing out costs one of your three hearts.</p>
      <p><b>🎉 Party Mode:</b> pass one device around. Take turns naming answers, with no repeats. Three strikes and you're knocked out.</p>
      <p style="color:var(--muted);font-size:13px">Spelling doesn't have to be perfect, and nicknames work too. A new Daily Party starts every night at midnight Eastern time.</p>`;
  }
  function route() {
    const h = (location.hash || "").slice(1);
    const [m, arg] = h.split(":");
    mode = MODES.some(x => x[0] === m) ? m : "daily";
    clearInterval(timer); keyHandler = null;
    document.querySelectorAll("#tabs a").forEach(a => a.classList.toggle("active", a.dataset.tab === mode));
    const d = store.get(DKEY(), null);
    $('[data-badge="daily"]').textContent = d && d.done ? "✓" : "";
    ({ daily: Daily, endless: Endless, party: Party })[mode](arg);
  }
  const board = html => { $("#board").innerHTML = html; };
  let tt;
  function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("show"); clearTimeout(tt); tt = setTimeout(() => t.classList.remove("show"), 2000); }
  function burst(color) {
    const b = document.createElement("div"); b.className = "burst";
    b.innerHTML = Array.from({ length: 18 }, (_, i) => `<i style="--a:${i * 20}deg;--c:${i % 2 ? color : "var(--accent)"}"></i>`).join("");
    document.body.appendChild(b); setTimeout(() => b.remove(), 900);
  }
  function startTimer(secs, startedAt, onTick, onEnd) {
    clearInterval(timer);
    const tick = () => {
      const left = Math.max(0, secs - (Date.now() - startedAt) / 1000);
      onTick(left);
      if (left <= 0) { clearInterval(timer); onEnd(); }
    };
    tick(); timer = setInterval(tick, 100);
  }
  const timerHTML = secs => secs ? `<div class="timer"><i id="tbar"></i></div><div class="secs" id="secs">${secs}s</div>` : "";
  function paintTimer(left, secs) {
    const bar = $("#tbar"), s = $("#secs"); if (!bar) return;
    bar.style.width = (left / secs * 100) + "%"; bar.classList.toggle("low", left <= 5); s.textContent = Math.ceil(left) + "s";
  }
  function shake(el) { el.classList.remove("shake"); void el.offsetWidth; el.classList.add("shake"); el.select(); }
  const answerForm = (placeholder = "Type your answer…") => (pending = null, "") + `<form id="f" class="answer" autocomplete="off"><input id="q" placeholder="${esc(placeholder)}" aria-label="Your answer" autocapitalize="off" spellcheck="false"><button class="go">Submit</button></form><div class="fb" id="fb" role="status" aria-live="polite"></div>`;
  // Close-but-inexact answers are never submitted straight away: ask "Did you mean X?" and wait for a yes.
  let pending = null;
  function handle(r, raw, accept) {
    if (r.kind === "ok") return accept(r);
    if (r.kind === "empty") return;
    if (r.kind === "confirm") {
      const fb = $("#fb"), q = $("#q"), shownFor = q.value;
      fb.className = "fb warn";
      fb.innerHTML = `Did you mean <b>${esc(r.item.name)}</b>? <button type="button" class="dym" id="dymY">Yes</button> <button type="button" class="dym no" id="dymN">No</button>`;
      $("#dymY").onclick = () => accept({ ...r, kind: "ok" });
      $("#dymN").onclick = () => { fb.innerHTML = ""; fb.className = "fb"; q.focus(); q.select(); };
      pending = { value: shownFor, accept: () => accept({ ...r, kind: "ok" }) };
      return;
    }
    feedback(r, raw);
  }
  const viaPending = raw => { if (pending && pending.value === raw) { const f = pending.accept; pending = null; f(); return true; } pending = null; return false; };
  function feedback(r, raw) {
    const fb = $("#fb"), kind = typeof r === "string" ? r : r.kind;
    fb.innerHTML = kind === "close" ? "So close! Check your spelling." : kind === "taken" ? esc(raw)
      : kind === "ambig" ? `Did you mean ${r.options.map(o => `<b>${esc(o)}</b>`).join(", ").replace(/, ([^,]*)$/, " or $1")}? Type the full name.`
      : `“${esc(raw.trim())}” isn't on the list. Try another!`;
    fb.className = "fb " + (kind === "close" || kind === "ambig" ? "warn" : "bad");
    shake($("#q"));
  }
  const ALIST_FIRST = 50, ALIST_STEP = 150;
  // Krillion-style answer list: tier filter chips with counts, a search box, one row per answer (rarest first) with its tier icon and points.
  const aRow = a => `<li style="--c:${TIERS[a.tier].color}"><i class="tsym">${TIERS[a.tier].emoji}</i><span>${esc(a.name)}</span><b>+${TIERS[a.tier].pts}</b></li>`;
  // The tier-filtered, searchable answer list for one prompt (used after each prompt and under every question on the final screen).
  function answerBox(p) {
    const shown = p.answers.filter(a => !a.adult);
    const groups = [5, 4, 3, 2, 1].map(k => ({ k, list: shown.filter(a => a.tier === k) })).filter(g => g.list.length);
    return `<div class="abox" data-pid="${p.id}" data-k="0" data-n="${ALIST_FIRST}">
        <div class="chips"><button type="button" class="chip on" data-chip="0">All <b>${shown.length}</b></button>${groups.map(g => `<button type="button" class="chip" style="--c:${TIERS[g.k].color}" data-chip="${g.k}"><span class="tsym">${TIERS[g.k].emoji}</span> ${TIERS[g.k].name} <b>${g.list.length}</b></button>`).join("")}</div>
        <input class="asearch" type="search" placeholder="Search ${shown.length} answers…" autocomplete="off" aria-label="Search answers">
        <ul class="alist">${shown.slice().sort((x, y) => y.tier - x.tier).slice(0, ALIST_FIRST).map(aRow).join("")}</ul>
        <button type="button" class="more" data-more ${shown.length > ALIST_FIRST ? "" : 'style="display:none"'}>Show more (${shown.length - ALIST_FIRST} left)</button>
        <div class="acount">${Math.min(ALIST_FIRST, shown.length)} of ${shown.length} answers</div></div>`;
  }
  // "Report a missing answer": players send an answer they think should count; it lands in the owner's review sheet
  const reportBtn = (p, mode, cls = "") => `<button type="button" class="reportbtn ${cls}" data-report="${p.id}" data-mode="${mode}">🚩 Missing an answer? Report it</button>`;
  let REP = null;
  function openReport(pid, mode) {
    REP = { p: OPEN[pid], mode }; $("#rQ").textContent = REP.p.q; $("#rA").value = ""; $("#rN").value = ""; $("#rT").querySelectorAll("[data-rt]").forEach(b => b.setAttribute("aria-checked", "false")); $("#rMsg").textContent = ""; $("#rMsg").className = "rmsg";
    $("#rSend").disabled = false; $("#mReport").classList.add("open"); setTimeout(() => $("#rA").focus(), 50);
  }
  // Suggested score for a reported answer: if the game knows that name from another list, put it where its popularity
  // would rank it in this prompt; if it's a name the game has never seen, it would be the rarest answer (100).
  let NAMEIDX = null;
  function suggestScore(p, ans) {
    if (!p._o.e) return { pts: "", basis: "hand-made list: set the score yourself" };
    if (!NAMEIDX) { NAMEIDX = new Map(); ENT.forEach((e, i) => e.split("/").forEach(n => { const k = norm(n); if (k && !NAMEIDX.has(k)) NAMEIDX.set(k, i); })); }
    const ids = unpack(p._o.e), id = NAMEIDX.get(norm(ans));
    if (id === undefined) return { pts: TIERS[5].pts, basis: "name not in our data yet: rarest tier" };
    const r = ids.filter(x => x < id).length, t = tierOf(r, ids.length + 1);
    return { pts: TIERS[t].pts, basis: `${ENT[id].split("/")[0]} would rank ${r + 1} of ${ids.length + 1} (${TIERS[t].name})` };
  }
  async function sendReport() {
    if (!REP) return;
    const ans = $("#rA").value.trim(), msg = $("#rMsg"), btn = $("#rSend");
    if (!ans) { msg.textContent = "Type the answer first."; return; }
    const m = match(REP.p, ans);
    if (m.kind === "ok") { msg.textContent = `Good news: “${ans}” already counts, as ${m.label || m.item.name}.`; msg.className = "rmsg ok"; return; }
    btn.disabled = true; msg.textContent = "Sending…"; msg.className = "rmsg";
    const closest = m.item ? m.item.name : (m.options ? m.options.join(" / ") : "");
    const ok = window.AP_ACCOUNT && window.AP_ACCOUNT.report ? await window.AP_ACCOUNT.report({ game: G.id, mode: REP.mode, prompt: REP.p.q, prompt_index: REP.p.id, answer: ans, note: $("#rN").value.trim() || null, closest: closest || null, player_pts: +($("#rT [aria-checked=true]")?.dataset.rt || 0) || null, ...(s => ({ suggested_pts: s.pts === "" ? null : s.pts, suggested_basis: s.basis }))(suggestScore(REP.p, ans)) }) : false;
    if (ok) { msg.textContent = "Thanks! It's on the review list."; msg.className = "rmsg ok"; setTimeout(() => $("#mReport").classList.remove("open"), 1400); }
    else { msg.textContent = "Couldn't send it right now. Please try again in a bit."; btn.disabled = false; }
  }
  function paintList(box, more) {
    const p = OPEN[+box.dataset.pid], k = +box.dataset.k, q = norm(box.querySelector(".asearch").value);
    let list = p.answers.filter(a => !a.adult && (!k || a.tier === k)).sort((x, y) => y.tier - x.tier);
    if (q) list = list.filter(a => norm(a.name).includes(q));
    const n = more ? +box.dataset.n + ALIST_STEP : ALIST_FIRST; box.dataset.n = n;
    box.querySelector(".alist").innerHTML = list.slice(0, n).map(aRow).join("") || `<li class="none">No answers match.</li>`;
    const m = box.querySelector(".more"); m.style.display = list.length > n ? "" : "none"; m.textContent = `Show more (${list.length - n} left)`;
    box.querySelector(".acount").textContent = `${Math.min(n, list.length)} of ${list.length} answers`;
  }
  function hintBlock(p) {
    // the build picks the example ("x"); older data falls back to the first 10-point answer
    const x = /^May spoil/i.test(p.note || "") ? "" : ("x" in p._o ? p._o.x : ((p.answers.find(a => a.tier === 1 && !a.adult) || {}).name || ""));
    return `<div class="hint">${p.note ? `<p>💡 ${esc(p.note)}</p>` : ""}${x ? `<p class="ex">Example (10 pts): <b>${esc(x)}</b></p>` : ""}</div>`;
  }
  // Rarity animation (Naruto first): a chakra gauge climbs a carved rock face, one ledge per tier; the rarer the answer,
  // the higher it climbs. Pure CSS from --lvl; reduced-motion users see the end state.
  // One frame for every game; each has its own scene (SVG ground), climber and burst.
  const CLIMB = {
    naruto:   { m: "🍃", d: "M0 150 L0 34 Q14 18 30 30 Q44 10 62 26 Q78 6 98 24 Q116 4 136 24 Q154 8 170 28 Q186 16 200 30 L200 150 Z", c: "M40 60 l10 18 M120 50 l-8 22 M80 96 l14 10 M150 92 l-6 20 M24 110 l12 6" },
    onepiece: { m: "⛵", d: "M0 150 L0 112 Q12 104 25 112 T50 112 T75 112 T100 112 T125 112 T150 112 T175 112 T200 112 L200 150 Z", c: "M0 128 Q12 120 25 128 T50 128 T75 128 T100 128 T125 128 T150 128 T175 128 T200 128" },
    pokemon:  { m: "⭐", d: "M0 150 L0 96 Q30 70 62 92 Q96 62 132 90 Q166 70 200 88 L200 150 Z", c: "M20 120 l4 -8 l4 8 M70 112 l4 -8 l4 8 M150 118 l4 -8 l4 8 M110 132 l4 -8 l4 8" },
    lol:      { m: "⚔️", d: "M0 150 L0 70 L16 40 L30 76 L48 22 L64 80 L84 30 L100 84 L118 14 L136 78 L154 36 L170 82 L186 46 L200 74 L200 150 Z", c: "M48 22 L52 44 M118 14 L121 40 M84 30 L87 52 M154 36 L157 56" },
    anime:    { m: "💫", d: "M0 150 L0 92 L18 92 L18 70 L34 70 L34 100 L52 100 L52 54 L70 54 L70 84 L88 84 L88 40 L108 40 L108 76 L126 76 L126 60 L146 60 L146 96 L164 96 L164 66 L182 66 L182 88 L200 88 L200 150 Z", c: "M58 64 h6 M58 76 h6 M94 50 h6 M94 62 h6 M132 70 h6 M170 76 h6" },
  };
  function climb(tier) {
    const cf = CLIMB[G.id];
    if (!cf || !tier) return "";
    const rungs = [1, 2, 3, 4, 5].map(k => `<li class="${k <= tier ? "on" : ""} ${k === tier ? "here" : ""}" style="--k:${k}"><span>${TIERS[k].emoji}</span><em>${esc(TIERS[k].name)}</em></li>`).join("");
    const leaves = tier >= 4 ? Array.from({ length: tier === 5 ? 18 : 9 }, (_, i) => `<i style="--a:${Math.round(i * 360 / (tier === 5 ? 18 : 9))}deg;--d:${(i % 3) * 40}ms"></i>`).join("") : "";
    return `<div class="climb g-${G.id} t${tier}" style="--lvl:${tier};--tc:${TIERS[tier].color}" aria-hidden="true">
      <svg class="cliff" viewBox="0 0 200 150" preserveAspectRatio="none"><path d="${cf.d}"/><path class="cr" d="${cf.c}"/></svg>
      <div class="gauge"><b></b></div><div class="mark">${cf.m}</div><ol>${rungs}</ol><div class="lvs">${leaves}</div></div>`;
  }
  window.AP_CLIMB = climb;   // lets the test page draw each tier
  function revealOpen(p, tier, answerName, mult) {
    const t = tier ? TIERS[tier] : null;
    const shown = p.answers.filter(a => !a.adult);   // adult titles are accepted but never listed
    const groups = [5, 4, 3, 2, 1].map(k => ({ k, list: shown.filter(a => a.tier === k) })).filter(g => g.list.length);
    return `${t ? `${climb(tier)}<div class="tierbadge" style="--tc:${t.color}">${t.emoji} ${t.name}</div><div class="got">“${esc(answerName)}” <b style="color:${t.color}">+${t.pts * (mult || 1)}</b>${mult > 1 ? ` <span class="x2">✨ 2×</span>` : ""}</div>`
                : `<div class="tierbadge miss">${esc(answerName)}</div>`}
      `;
  }
  const enterNext = fn => { keyHandler = e => { if (e.key === "Enter" && !["SUMMARY", "BUTTON", "A", "INPUT", "SELECT"].includes(document.activeElement.tagName)) { e.preventDefault(); fn(); } }; };

  /* ================= DAILY PARTY ================= */
  function Daily() {
    const key = DKEY();
    let S = store.get(key, null);
    if (!S || !S.order) { const plan = dailyPlan(); S = { order: plan.order, double: plan.double, idx: 0, results: [], phase: "intro" }; }
    const save = () => store.set(key, S);
    const total = () => S.results.reduce((t, r) => t + (r.pts || 0), 0);
    const cur = () => OPEN[S.order[S.idx]];
    const dots = () => `<div class="progress"><div class="pdots">${S.order.map((_, i) => { const r = S.results[i]; return `<span class="pdot ${i === S.idx && S.phase === "ask" ? "now" : ""}" style="${r ? `background:${r.tier ? TIERS[r.tier].color : "#3a3a3a"}` : ""}"></span>`; }).join("")}</div><div class="pscore">${total()} pts</div></div>`;
    function render() {
      clearInterval(timer); keyHandler = null;
      if (S.phase === "intro") {
        board(`<div class="card intro">${artImg("daily", "intro-art")}<h2>Today's ${esc(G.name)} Party</h2>
          <p>${S.order.length} prompts · one minute each · the same for everyone today</p><p class="x2line">✨ Prompt ${S.double + 1} is worth <b>double points</b> today</p>
          <div class="tierlist mini">${TIERS.slice(1).map(t => `<div><span class="tsym" style="--c:${t.color}">${t.emoji}</span><b style="color:${t.color}">${t.name}</b><span>${t.pts}</span></div>`).join("")}</div>
          <p class="hintline">Name something that fits. The rarer it is, the more points you get.</p>
          <button class="btn big" id="start">Start today's party ▶</button><p class="yesterday">Daily #${dayNum()}</p></div>`);
        $("#start").onclick = () => { S.phase = "ask"; S.askedAt = Date.now(); save(); render(); };
        return;
      }
      if (S.phase === "ask") {
        const p = cur();
        board(dots() + `<div class="card ask"><div class="ptag">Prompt ${S.idx + 1} of ${S.order.length}${S.idx === S.double ? ` <span class="x2">✨ Double points</span>` : ""}</div><h2 class="q">${esc(p.q)}</h2>${hintBlock(p)}
          ${timerHTML(DAILY_SECS)}${answerForm()}<button class="pass" id="pass">Pass (0 pts)</button></div>`);
        const q = $("#q"); q.focus({ preventScroll: true });
        $("#f").onsubmit = e => { e.preventDefault(); if (viaPending(q.value)) return; const r = checkOpen(p, q.value);
          handle(r, q.value, r => finish({ pid: p.id, answer: r.label, tier: r.item.tier, pts: TIERS[r.item.tier].pts * (S.idx === S.double ? 2 : 1) })); };
        $("#pass").onclick = () => finish({ pid: p.id, pts: 0, passed: true });
        startTimer(DAILY_SECS, S.askedAt, left => paintTimer(left, DAILY_SECS), () => finish({ pid: p.id, pts: 0, timeout: true }));
        return;
      }
      if (S.phase === "reveal") {
        const r = S.results[S.results.length - 1], p = OPEN[r.pid], last = S.idx + 1 >= S.order.length, mult = S.idx === S.double ? 2 : 1;
        board(dots() + `<div class="card reveal"><div class="ptag">${esc(p.q)}</div>${revealOpen(p, r.tier, r.tier ? r.answer : r.passed ? "Passed" : "⏰ Time's up", mult)}
          <button class="btn big" id="next">${last ? "See results ▶" : "Next prompt ▶"}</button></div>`);
        $("#next").onclick = next; $("#next").focus({ preventScroll: true }); enterNext(next);
        return;
      }
      const tot = total();
      board(`<div class="card summary">${artImg("win", "intro-art")}<div class="ptag">Daily #${dayNum()} · ${esc(G.name)}</div>
        <div class="bigscore">${tot}</div>
        <div class="emrow">${S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("")}</div><p class="x2line">✨ Prompt ${S.double + 1} counted double</p>
        <p class="verdict">${verdict(tot / (S.order.length + 1))}</p>
        <div class="srows">${S.results.map((r, i) => { const t = r.tier ? TIERS[r.tier] : null; const p = OPEN[r.pid]; return `<div class="srow-w"><button type="button" class="reptab" data-report="${p.id}" data-mode="daily" title="Report a missing answer" aria-label="Report a missing answer for: ${esc(p.q)}">🚩<span>Report</span></button><details class="srow-d"><summary class="srow"><span class="tdot" style="background:${t ? t.color : "#3a3a3a"}"></span><span class="sq">${esc(p.q)}</span><span class="sa">${t ? esc(r.answer) : "—"}</span><b>${r.pts || 0}${i === S.double ? " ✨" : ""}</b></summary>
          ${p.note ? `<p class="note">💡 ${esc(p.note)}</p>` : ""}<p class="mine">${t ? `You said “${esc(r.answer)}” · ${t.emoji} ${t.name}` : "You didn't get this one. Here is everything that counted:"}</p>${answerBox(p)}${reportBtn(p, "daily", "phone-only")}</details></div>`; }).join("")}</div>
        <div id="friendsToday"></div>
        <div class="btnrow"><button class="btn" id="share">📋 Share result</button><a class="btn ghost" href="#endless">♾️ Play Endless</a><a class="btn ghost" href="#party">🎉 Party Mode</a></div>
        <p style="margin:16px 0 0;color:var(--muted)">Next party in</p><div class="countdown" id="cd">--:--:--</div></div>`);
      $("#share").onclick = () => share(`🎉 ${D.name} · ${G.name} #${dayNum()}\n${S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("")} ${tot} pts (✨2× on #${S.double + 1})`);
      countdown(); window.dispatchEvent(new Event("ap:summary"));
    }
    function finish(r) {
      if (S.phase !== "ask") return;
      clearInterval(timer); S.results.push(r); S.phase = "reveal"; save(); render();
      if (r.tier >= 4) burst(TIERS[r.tier].color);
    }
    function next() {
      S.idx++;
      if (S.idx >= S.order.length) { S.phase = "summary"; S.done = true; save(); recordDaily(S, total()); route(); return; }
      S.phase = "ask"; S.askedAt = Date.now(); save(); render();
    }
    render();
  }
  const verdict = avg => avg >= 80 ? "Lost-episode legend. Nobody parties like you." : avg >= 55 ? "Certified deep-cut otaku." : avg >= 30 ? "Solid run. You know your side characters." : avg >= 15 ? "Main-cast energy. Dig deeper tomorrow!" : "Rough party. Tomorrow's a new episode.";
  function recordDaily(S, tot) {
    const st = store.get(K("stats"), { played: 0, totalPts: 0, best: 0, streak: 0, maxStreak: 0, last: null, tiers: [0, 0, 0, 0, 0, 0] });
    if (st.last === dayKey()) return;
    st.played++; st.totalPts += tot; st.best = Math.max(st.best, tot);
    st.streak = st.last === dayKey(-1) ? st.streak + 1 : 1; st.maxStreak = Math.max(st.maxStreak, st.streak); st.last = dayKey();
    S.results.forEach(r => st.tiers[r.tier || 0]++);
    store.set(K("stats"), st);
    window.dispatchEvent(new CustomEvent("ap:daily", { detail: { game: G.id, day: dayKey(), score: tot, save: S } }));
  }
  let cdT;
  function countdown() {
    clearInterval(cdT); const el = $("#cd"); if (!el) return;
    const t = () => { if (!document.body.contains(el)) return clearInterval(cdT);
      const s = window.AP_LEFT();
      el.textContent = [s / 3600, (s % 3600) / 60, s % 60].map(x => String(Math.floor(x)).padStart(2, "0")).join(":"); };
    t(); cdT = setInterval(t, 1000);
  }
  function share(text) {
    const txt = `${text}\n${location.origin + location.pathname}`;
    (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast("Copied to clipboard!"), () => {
      const ta = document.createElement("textarea"); ta.value = txt; ta.className = "copybox"; $("#board .card").appendChild(ta); ta.select(); toast("Copy the text below");
    });
  }

  /* ================= ENDLESS (nonstop prompts, 3 lives) ================= */
  function Endless() {
    const set = store.get(K("endlessSettings2"), { secs: 45 });
    let pool = [], score = 0, lives = LIVES, count = 0, cur = null, askedAt = 0;
    const best = () => store.get(K("endlessBest"), 0);
    const hearts = () => "❤️".repeat(lives) + "🖤".repeat(LIVES - lives);
    function frame(inner) {
      board(`<div class="settings"><label>Timer <select id="tsel">${[[30, "30 s"], [45, "45 s"], [60, "1 min"], [0, "Untimed"]].map(([v, l]) => `<option value="${v}" ${v === set.secs ? "selected" : ""}>${l}</option>`).join("")}</select></label>
        <span class="sstat">${hearts()} · ${score} pts · best ${best()}</span></div>${inner}`);
      $("#tsel").onchange = e => { set.secs = +e.target.value; store.set(K("endlessSettings2"), set); if (cur && lives > 0) ask(true); };
    }
    function intro() {
      frame(`<div class="card intro">${artImg("endless", "intro-art")}<h2>♾️ Endless</h2><p>Nonstop “Name a ___” prompts. Get one answer per prompt. The rarer the answer, the more points.
        Wrong guesses are free, but passing or running out of time costs a heart. You have ${LIVES}.</p>
        <button class="btn big" id="go">Start ▶</button></div>`);
      $("#go").onclick = () => ask(); enterNext(() => ask());
    }
    function ask(same) {
      clearInterval(timer); keyHandler = null;
      if (!same || !cur) { if (!pool.length) pool = fairPool(Date.now()).reverse(); cur = OPEN[pool.pop()]; }
      askedAt = Date.now();
      frame(`<div class="card ask"><div class="ptag">Prompt ${count + 1}</div><h2 class="q">${esc(cur.q)}</h2>${hintBlock(cur)}
        ${timerHTML(set.secs)}${answerForm()}<button class="pass" id="skip">Pass (lose a heart)</button></div>`);
      const q = $("#q"); q.focus({ preventScroll: true });
      $("#f").onsubmit = e => { e.preventDefault(); if (viaPending(q.value)) return; const r = checkOpen(cur, q.value);
        handle(r, q.value, done); };
      $("#skip").onclick = () => done(null);
      if (set.secs) startTimer(set.secs, askedAt, left => paintTimer(left, set.secs), () => done(null, true));
    }
    function done(r, timeout) {
      clearInterval(timer); count++;
      if (r) { score += TIERS[r.item.tier].pts; if (r.item.tier >= 4) burst(TIERS[r.item.tier].color); }
      else lives--;
      if (score > best()) { store.set(K("endlessBest"), score); window.dispatchEvent(new CustomEvent("ap:endless", { detail: { game: G.id, score } })); }
      const over = lives <= 0;
      frame(`<div class="card reveal"><div class="ptag">${esc(cur.q)}</div>${revealOpen(cur, r ? r.item.tier : 0, r ? r.label : timeout ? "⏰ Time's up · −1 ❤️" : "Passed · −1 ❤️")}${reportBtn(cur, "endless")}
        ${over ? `${artImg("win", "intro-art")}<div class="bigscore">${score}<small> pts</small></div><p class="verdict">Out of hearts after ${count} prompts.${score >= best() && score ? " New best! 🎉" : ""}</p>` : ""}
        <button class="btn big" id="next">${over ? "Play again ▶" : "Next prompt ▶"}</button></div>`);
      const go = over ? () => { score = 0; lives = LIVES; count = 0; ask(); } : () => ask();
      $("#next").onclick = go; $("#next").focus({ preventScroll: true }); enterNext(go);
    }
    intro();
  }

  /* ================= PARTY MODE ================= */
  let PARTY = null;
  function Party() { if (!PARTY) return partySetup(); partyRender(); }
  function partySetup() {
    let names = store.get("ap:partyNames", ["Player 1", "Player 2", "Player 3"]).slice(0, 6);
    function render() {
      board(`<div class="card intro">${artImg("party", "intro-art")}<h2>🎉 Party Mode</h2><p>Pass one device around. Everyone answers the same prompt in turn, and <b>no repeats</b>. Rarer answers score more. A timeout or a pass is a strike, and three strikes knocks you out. Last one standing, or the top score after 8 rounds, wins!</p>
        <div class="players">${names.map((n, i) => `<div class="pl"><span class="av">${AVATARS[i]}</span><input data-i="${i}" value="${esc(n)}" maxlength="16" aria-label="Player ${i + 1} name">${names.length > 2 ? `<button class="iconbtn" data-rm="${i}" aria-label="Remove player">✕</button>` : ""}</div>`).join("")}</div>
        ${names.length < 6 ? `<button class="btn ghost" id="add">+ Add player</button>` : ""}
        <button class="btn big" id="go">Start the party ▶</button></div>`);
      document.querySelectorAll(".pl input").forEach(inp => inp.oninput = () => { names[+inp.dataset.i] = inp.value; });
      document.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { names.splice(+b.dataset.rm, 1); render(); });
      const add = $("#add"); if (add) add.onclick = () => { names.push(`Player ${names.length + 1}`); render(); };
      $("#go").onclick = () => {
        names = names.map((n, i) => n.trim() || `Player ${i + 1}`); store.set("ap:partyNames", names);
        PARTY = { phase: "turn", players: names.map((n, i) => ({ name: n, av: AVATARS[i], pts: 0, strikes: 0 })), order: fairPool(Date.now()), round: 0, turn: 0, used: {}, log: [], askedAt: Date.now() };
        partyRender();
      };
    }
    render();
  }
  function partyRender() {
    clearInterval(timer); keyHandler = null;
    const P = PARTY, alive = P.players.filter(p => p.strikes < STRIKES), p = OPEN[P.order[P.round % P.order.length]];
    const sb = `<div class="scoreboard">${P.players.map((pl, i) => `<div class="sb ${pl.strikes >= STRIKES ? "out" : ""} ${i === P.turn && P.phase === "turn" ? "now" : ""}"><span class="av">${pl.strikes >= STRIKES ? "😵" : pl.strikes ? "😰" : pl.av}</span><b>${esc(pl.name)}</b><span>${pl.pts} pts</span><span class="strikes">${"💥".repeat(Math.min(pl.strikes, STRIKES))}${"·".repeat(Math.max(0, STRIKES - pl.strikes))}</span></div>`).join("")}</div>`;
    if (P.phase === "over") {
      const win = alive.length === 1 ? alive[0] : P.players.slice().sort((a, b) => b.pts - a.pts)[0];
      board(sb + `<div class="card summary"><div class="ptag">Party over</div><div class="bigscore">${win.av}</div><h2>${esc(win.name)} wins!</h2><p class="verdict">${win.pts} pts${alive.length === 1 ? " · last one standing" : ""}</p>
        <div class="btnrow"><button class="btn" id="again">🎉 Play again</button><button class="btn ghost" id="setup">Change players</button></div></div>`);
      $("#again").onclick = () => { P.players.forEach(pl => { pl.pts = 0; pl.strikes = 0; }); Object.assign(P, { phase: "turn", round: 0, turn: 0, used: {}, log: [], order: fairPool(Date.now()), askedAt: Date.now() }); partyRender(); };
      $("#setup").onclick = () => { PARTY = null; partySetup(); };
      return;
    }
    const pl = P.players[P.turn], used = P.used[P.round] || [];
    if (P.phase === "reveal") {
      const last = P.log[P.log.length - 1];
      board(sb + `<div class="card reveal"><div class="ptag">Round ${P.round + 1} · ${esc(p.q)}</div>
        ${last.tier ? `<div class="tierbadge" style="--tc:${TIERS[last.tier].color}">${TIERS[last.tier].emoji} ${esc(last.who)}: ${esc(last.answer)} +${TIERS[last.tier].pts}</div>`
                    : `<div class="tierbadge miss">💥 Strike for ${esc(last.who)}${last.out ? ". Knocked out!" : ""}</div>`}
        <p class="note">${alive.length > 1 ? `Pass the device to <b>${esc(P.players[nextTurn(P)].name)}</b>.` : "We have a winner!"}</p><button class="btn big" id="next">Ready ▶</button></div>`);
      const go = () => partyAdvance(); $("#next").onclick = go; $("#next").focus({ preventScroll: true }); enterNext(go);
      return;
    }
    board(sb + `<div class="card ask"><div class="ptag">Round ${P.round + 1} of 8 · ${pl.av} ${esc(pl.name)}'s turn</div><h2 class="q">${esc(p.q)}</h2>${hintBlock(p)}
      ${used.length ? `<div class="used">Already said: ${used.map(u => `<em>${esc(u)}</em>`).join("")}</div>` : ""}
      ${timerHTML(PARTY_SECS)}${answerForm(`${pl.name}, your answer…`)}<button class="pass" id="pass">Pass (take a strike)</button></div>`);
    const q = $("#q"); q.focus({ preventScroll: true });
    $("#f").onsubmit = e => { e.preventDefault(); if (viaPending(q.value)) return; const r = checkOpen(p, q.value);
      handle(r, q.value, r => { if (used.includes(r.item.name)) return feedback("taken", `“${r.item.name}” was already said this round!`); return partyAnswer(r.item, r.label); }); };
    $("#pass").onclick = () => partyAnswer(null);
    startTimer(PARTY_SECS, P.askedAt, left => paintTimer(left, PARTY_SECS), () => partyAnswer(null));
  }
  function partyAnswer(item, lab) {
    const P = PARTY, pl = P.players[P.turn];
    if (P.phase !== "turn") return;
    clearInterval(timer);
    if (item) { pl.pts += TIERS[item.tier].pts; (P.used[P.round] = P.used[P.round] || []).push(item.name); P.log.push({ who: pl.name, answer: lab || item.name, tier: item.tier }); if (item.tier >= 4) burst(TIERS[item.tier].color); }
    else { pl.strikes++; P.log.push({ who: pl.name, out: pl.strikes >= STRIKES }); }
    P.phase = "reveal"; partyRender();
  }
  function nextTurn(P) {
    let t = P.turn;
    for (let k = 0; k < P.players.length; k++) { t = (t + 1) % P.players.length; if (P.players[t].strikes < STRIKES) return t; }
    return P.turn;
  }
  function partyAdvance() {
    const P = PARTY, alive = P.players.filter(p => p.strikes < STRIKES);
    if (alive.length <= 1) { P.phase = "over"; return partyRender(); }
    const nt = nextTurn(P);
    if (nt <= P.turn) { P.round++; if (P.round >= 8) { P.phase = "over"; return partyRender(); } }
    P.turn = nt; P.phase = "turn"; P.askedAt = Date.now(); partyRender();
  }

  window.__ap = { checkOpen, OPEN, dailyPlan, dayKey, dayNum, SCHED };   // used by tests
  // the account script (account.js) restores a Daily finished on another device and asks for a redraw
  window.AP_DKEY = day => K("dp5:" + day);
  window.addEventListener("ap:sync", () => route());
  shell(); route();
})();
