/* Anime Party game engine: rare-answer trivia ("Name a ___") shared by every topic page.
   A page sets window.GAME (data-<topic>.js) and includes games.js + this file. */
(function () {
  "use strict";
  const G = window.GAME, D = window.DOJO;
  const ROOT = document.body.dataset.root || "../";
  const ROUND = 7, SECS = 25, LIVES = 3;
  const TIERS = [null,
    { name: "Protagonist",      pts: 10,  color: "#9ca3af", emoji: "⚪", blurb: "the answer everyone gives" },
    { name: "Main Cast",        pts: 25,  color: "#22c55e", emoji: "🟢", blurb: "well known" },
    { name: "Side Character",   pts: 40,  color: "#3b82f6", emoji: "🔵", blurb: "a solid pick" },
    { name: "Background Extra", pts: 60,  color: "#a855f7", emoji: "🟣", blurb: "most people miss it" },
    { name: "Filler Arc",       pts: 80,  color: "#f97316", emoji: "🟠", blurb: "deep cut" },
    { name: "Lost Episode",     pts: 100, color: "#facc15", emoji: "🌟", blurb: "the rarest answers" }];
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  /* ---------- answers & matching ---------- */
  const norm = s => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase()
    .replace(/&/g, " and ").replace(/\b(the|a|an)\b\s+/g, m => m.trim() === "a" ? m : "").replace(/[^a-z0-9]/g, "");
  const GENERIC = new Set(["team", "professor", "sailor", "hidden", "village", "pirates", "ball", "drake", "dragon", "studio", "the", "of", "and", "in", "king", "great", "fruit", "no", "mi", "island", "kingdom", "club", "sage"]);
  G.prompts.forEach((p, pi) => {
    p.id = pi;
    p.answers = p.a.trim().split("\n").map(l => l.trim()).filter(Boolean).map(l => {
      const m = l.match(/^(\d)\s+(.+)$/);
      const names = m[2].split(" / ").map(s => s.trim()).filter(Boolean);
      return { tier: +m[1], name: names[0], keys: new Set(names.map(norm).filter(Boolean)) };
    });
    // Also accept a unique first or last word of multi-word names ("Rengoku", "Itachi").
    const count = {};
    const cands = p.answers.map(a => {
      const w = a.name.split(/[\s\-]+/).map(norm).filter(t => t.length >= 4 && !GENERIC.has(t));
      const c = w.length > 1 ? [...new Set([w[0], w[w.length - 1]])] : [];
      c.forEach(t => count[t] = (count[t] || 0) + 1);
      return c;
    });
    const allKeys = new Set(p.answers.flatMap(a => [...a.keys]));
    p.answers.forEach((a, i) => cands[i].forEach(t => { if (count[t] === 1 && !allKeys.has(t)) a.keys.add(t); }));
  });
  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 3) return 9;
    const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
    for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[a.length][b.length];
  }
  function check(prompt, raw) {
    const n = norm(raw);
    if (!n) return { kind: "empty" };
    let best = null, bd = 9;
    for (const a of prompt.answers) for (const k of a.keys) {
      if (k === n) return { kind: "ok", answer: a };
      const d = lev(n, k);
      if (d < bd || (d === bd && best && a.tier > best.tier)) { bd = d; best = a; }
    }
    const allow = n.length >= 8 ? 2 : n.length >= 5 ? 1 : 0;   // small typos only
    if (best && bd <= allow) return { kind: "ok", answer: best };
    if (best && n.length >= 4 && bd <= 3) return { kind: "close" };
    return { kind: "no" };
  }

  /* ---------- days & seeds ---------- */
  const DAY_MS = 864e5;
  const dayKey = (off = 0) => new Date(Date.now() + off * DAY_MS).toISOString().slice(0, 10);
  const dayNum = () => Math.floor((Date.now() - Date.UTC(2026, 0, 1)) / DAY_MS) + 1;
  function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function seededShuffle(arr, seed) {
    const a = arr.slice(); let s = seed || 1;
    const r = () => (s = Math.imul(s ^ (s >>> 15), 2246822507) ^ Math.imul(s ^ (s >>> 13), 3266489909), ((s ^= s >>> 16) >>> 0) / 4294967296);
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  const dailyPrompts = (off = 0) => seededShuffle(G.prompts.map(p => p.id), hash(G.id + ":" + dayKey(off))).slice(0, Math.min(ROUND, G.prompts.length));

  /* ---------- state ---------- */
  const qs = new URLSearchParams(location.search);
  let mode = qs.get("mode") === "endless" ? "endless" : "daily";
  let S, timer;
  const dKey = () => `ap:${G.id}:daily:${dayKey()}`, eKey = `ap:${G.id}:endless`;
  function load() {
    if (mode === "daily") {
      S = store.get(dKey(), null);
      if (!S || !S.order) S = { order: dailyPrompts(), idx: 0, results: [], started: false, phase: "intro", done: false };
    } else {
      S = store.get(eKey, null);
      if (!S || S.over || !S.order) S = { order: seededShuffle(G.prompts.map(p => p.id), Date.now() >>> 0), idx: 0, results: [], lives: LIVES, phase: "intro", over: false };
    }
  }
  const save = () => store.set(mode === "daily" ? dKey() : eKey, S);
  const total = (res = S.results) => res.reduce((t, r) => t + (r.pts || 0), 0);
  const cur = () => G.prompts[S.order[S.idx % S.order.length]];

  /* ---------- shell ---------- */
  const app = $("#app");
  function shell() {
    document.title = `${G.name} · ${D.name}: the daily anime guessing game`;
    app.innerHTML = `
    <header class="topbar">
      <a class="brand" href="${ROOT}"><span class="mark">⛩️</span>${D.name}</a>
      <nav class="topnav">${D.games.map(g => `<a href="${ROOT}${g.path}" class="${g.id === G.id ? "active" : ""}">${g.icon} ${g.name}</a>`).join("")}</nav>
      <div style="display:flex;gap:6px"><button class="iconbtn" id="btnHelp" title="How to play">❔</button><button class="iconbtn" id="btnStats" title="Stats">📊</button></div>
    </header>
    <main class="wrap">
      <div class="banner" style="--banner-img:url('${ROOT}images/${G.id}/banner.jpg')"><div class="gamehead"><div class="kicker">${D.name}</div><h1 class="logo">${esc(G.name)}</h1><p class="sub">${esc(G.tagline)}</p></div></div>
      <div class="modes"><button class="mode" data-mode="daily">📅 Daily Party <span class="done"></span></button><button class="mode" data-mode="endless">♾️ Endless</button></div>
      <section id="board"></section>
      <div class="others"><h4>More on ${D.name}</h4><div class="minis">${D.games.filter(g => g.id !== G.id).map(g => `<a class="mini" href="${ROOT}${g.path}">${g.icon} ${g.name}</a>`).join("")}</div></div>
    </main>
    <footer>${D.name} is a free, unofficial fan project. ${esc(G.topic)} and all related names belong to their respective owners.<br>Rarity tiers are curated, not live player data. New Daily Party every day at 00:00 UTC.</footer>
    <div class="modal" id="mHelp"><div class="card"><button class="iconbtn x" data-close>✕</button>${helpHTML()}</div></div>
    <div class="modal" id="mStats"><div class="card"><button class="iconbtn x" data-close>✕</button><div id="statsBody"></div></div></div>
    <div class="toast" id="toast"></div>`;
    app.addEventListener("click", e => {
      const m = e.target.closest("[data-mode]"); if (m) { mode = m.dataset.mode; go(); }
      if (e.target.closest("[data-close]") || e.target.classList.contains("modal")) e.target.closest(".modal").classList.remove("open");
    });
    $("#btnHelp").onclick = () => $("#mHelp").classList.add("open");
    $("#btnStats").onclick = () => { renderStats(); $("#mStats").classList.add("open"); };
    if (!store.get("ap:seenHelp", false)) { $("#mHelp").classList.add("open"); store.set("ap:seenHelp", true); }
  }
  function helpHTML() {
    return `<h3>How to play</h3>
      <p>Each prompt asks you to <b>name something</b>, like “${esc(G.prompts[0].q)}”. Any correct answer counts, but <b>the rarer your answer, the more points</b> it scores.</p>
      <div class="tierlist">${TIERS.slice(1).map(t => `<div><span class="tdot" style="background:${t.color}"></span><b>${t.name}</b><span>${t.pts} pts</span><small>${t.blurb}</small></div>`).join("")}</div>
      <p><b>📅 Daily Party:</b> ${ROUND} prompts, ${SECS} seconds each. Everyone gets the same ones, and they reset at 00:00 UTC.</p>
      <p><b>♾️ Endless:</b> keep going until you run out of time ${LIVES} times. Passing also costs a life.</p>
      <p style="color:var(--muted);font-size:13px">You can keep guessing until the timer runs out. Small typos are fine. After each prompt you'll see the rarer answers you could have given.</p>`;
  }

  /* ---------- render ---------- */
  function go() {
    clearInterval(timer);
    const u = new URL(location.href);
    mode === "endless" ? u.searchParams.set("mode", "endless") : u.searchParams.delete("mode");
    try { history.replaceState(null, "", u); } catch (e) {}
    load(); render();
  }
  function render() {
    clearInterval(timer);
    document.querySelectorAll(".mode").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
    const d = store.get(dKey(), null);
    $(".mode[data-mode=daily] .done").textContent = d && d.done ? `✓ ${total(d.results)}` : "";
    const board = $("#board");
    if (S.phase === "intro") board.innerHTML = introHTML();
    else if (S.phase === "summary") board.innerHTML = summaryHTML();
    else if (S.phase === "reveal") board.innerHTML = progressHTML() + revealHTML(S.results[S.results.length - 1]);
    else board.innerHTML = progressHTML() + askHTML();
    bind();
  }
  function progressHTML() {
    if (mode === "daily") {
      const dots = S.order.map((_, i) => { const r = S.results[i]; return `<span class="pdot ${i === S.idx && S.phase === "ask" ? "now" : ""}" style="${r ? `background:${r.tier ? TIERS[r.tier].color : "#3a3a3a"}` : ""}"></span>`; }).join("");
      return `<div class="progress"><div class="pdots">${dots}</div><div class="pscore">${total()} pts</div></div>`;
    }
    return `<div class="progress"><div class="lives">${"❤️".repeat(S.lives)}${"🖤".repeat(LIVES - S.lives)}</div><div class="pscore">${total()} pts · ${S.results.length} answered</div></div>`;
  }
  function introHTML() {
    const best = store.get(`ap:${G.id}:endlessBest`, 0);
    return `<div class="card intro">
      <h2>${mode === "daily" ? `Today's ${esc(G.name)} Party` : `${esc(G.name)} Endless`}</h2>
      <p>${mode === "daily" ? `${S.order.length} prompts · ${SECS} seconds each · same for everyone today` : `Answer as many prompts as you can · ${LIVES} lives · best so far: <b>${best} pts</b>`}</p>
      <div class="tierlist mini">${TIERS.slice(1).map(t => `<div><span class="tdot" style="background:${t.color}"></span><b>${t.name}</b><span>${t.pts}</span></div>`).join("")}</div>
      <p class="hintline">Name something that fits. The rarer it is, the more points you get.</p>
      <button class="btn big" id="start">${mode === "daily" ? "Start today's party ▶" : "Start Endless ▶"}</button>
      ${mode === "daily" ? `<p class="yesterday">Daily #${dayNum()}</p>` : ""}</div>`;
  }
  function askHTML() {
    const p = cur(), left = remaining();
    return `<div class="card ask">
      <div class="ptag">${mode === "daily" ? `Prompt ${S.idx + 1} of ${S.order.length}` : `Prompt ${S.results.length + 1}`}</div>
      <h2 class="q">${esc(p.q)}</h2>
      <div class="timer"><i id="tbar" style="width:${left / SECS * 100}%"></i></div>
      <div class="secs" id="secs">${Math.ceil(left)}s</div>
      <form id="f" class="answer" autocomplete="off"><input id="q" placeholder="Type your answer…" aria-label="Your answer" autocapitalize="off" spellcheck="false"><button class="go">Submit</button></form>
      <div class="fb" id="fb" role="status" aria-live="polite"></div>
      <button class="pass" id="pass">${mode === "daily" ? "Pass (0 pts)" : "Pass (lose a life)"}</button>
    </div>`;
  }
  function revealHTML(r) {
    const p = G.prompts[r.pid], t = r.tier ? TIERS[r.tier] : null;
    const rarer = p.answers.filter(a => a.tier > (r.tier || 0)).sort((a, b) => b.tier - a.tier).slice(0, 4);
    const groups = [6, 5, 4, 3, 2, 1].map(k => ({ k, list: p.answers.filter(a => a.tier === k) })).filter(g => g.list.length);
    const last = mode === "daily" ? S.idx + 1 >= S.order.length : S.lives <= 0;
    return `<div class="card reveal" style="--tc:${t ? t.color : "#555"}">
      <div class="ptag">${esc(p.q)}</div>
      ${t ? `<div class="tierbadge">${t.emoji} ${t.name}</div><div class="got">“${esc(r.answer)}” <b>+${t.pts}</b></div>`
          : `<div class="tierbadge miss">${r.passed ? "Passed" : "⏰ Time's up"}</div><div class="got">No points this time${mode === "endless" ? " · lost a life" : ""}</div>`}
      ${rarer.length ? `<div class="rarer"><span>${t ? "Rarer answers you could have given:" : "Some answers that would have worked:"}</span>${rarer.map(a => `<em style="--c:${TIERS[a.tier].color}">${esc(a.name)} <small>${TIERS[a.tier].pts}</small></em>`).join("")}</div>`
               : `<div class="rarer"><span>Nothing rarer on the list. Top answer! 🎉</span></div>`}
      <details class="all"><summary>See all ${p.answers.length} answers</summary>${groups.map(g => `<div class="grp"><h5 style="color:${TIERS[g.k].color}">${TIERS[g.k].emoji} ${TIERS[g.k].name} · ${TIERS[g.k].pts}</h5><p>${g.list.map(a => esc(a.name)).join(" · ")}</p></div>`).join("")}</details>
      <button class="btn big" id="next">${last ? "See results ▶" : "Next prompt ▶"}</button>
    </div>`;
  }
  function summaryHTML() {
    const tot = total();
    const rows = S.results.map(r => { const p = G.prompts[r.pid], t = r.tier ? TIERS[r.tier] : null;
      return `<div class="srow"><span class="tdot" style="background:${t ? t.color : "#3a3a3a"}"></span><span class="sq">${esc(p.q)}</span><span class="sa">${t ? esc(r.answer) : "—"}</span><b>${r.pts || 0}</b></div>`; }).join("");
    if (mode === "daily") {
      return `<div class="card summary">
        <div class="ptag">Daily #${dayNum()} · ${esc(G.name)}</div>
        <div class="bigscore">${tot}<small> / ${S.order.length * 100}</small></div>
        <div class="emrow">${S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("")}</div>
        <p class="verdict">${verdict(tot / S.order.length)}</p>
        <div class="srows">${rows}</div>
        <div class="btnrow"><button class="btn" id="share">📋 Share result</button><button class="btn ghost" data-mode="endless">♾️ Play Endless</button></div>
        <p style="margin:16px 0 0;color:var(--muted)">Next party in</p><div class="countdown" id="cd">--:--:--</div>
      </div>`;
    }
    const best = store.get(`ap:${G.id}:endlessBest`, 0);
    return `<div class="card summary">
      <div class="ptag">${esc(G.name)} Endless · game over</div>
      <div class="bigscore">${tot}<small> pts</small></div>
      <p class="verdict">${S.results.filter(r => r.tier).length} answers · best ever ${best} pts${tot >= best && tot > 0 ? " · new best! 🏆" : ""}</p>
      <div class="srows">${rows}</div>
      <div class="btnrow"><button class="btn" id="again">♾️ Play again</button><button class="btn ghost" id="share">📋 Share</button><button class="btn ghost" data-mode="daily">📅 Daily Party</button></div>
    </div>`;
  }
  const verdict = avg => avg >= 80 ? "Lost-episode legend. Nobody parties like you." : avg >= 60 ? "Certified deep-cut otaku." : avg >= 40 ? "Solid run. You know your side characters." : avg >= 20 ? "Main-cast energy. Dig deeper tomorrow!" : "Rough party. Tomorrow's a new episode.";

  /* ---------- flow ---------- */
  function remaining() { return Math.max(0, SECS - (Date.now() - (S.askedAt || Date.now())) / 1000); }
  function startAsk() { S.phase = "ask"; S.askedAt = Date.now(); S.tries = []; save(); render(); }
  function bind() {
    const st = $("#start"); if (st) st.onclick = startAsk;
    const nx = $("#next");
    if (nx) {
      nx.onclick = next; nx.focus({ preventScroll: true });
    }
    const ag = $("#again"); if (ag) ag.onclick = () => { store.set(eKey, null); load(); startAsk(); };
    const sh = $("#share"); if (sh) sh.onclick = share;
    if (S.phase === "summary" && mode === "daily") countdown();
    if (S.phase !== "ask") return;
    const q = $("#q"), fb = $("#fb");
    q.focus({ preventScroll: true });
    $("#f").onsubmit = e => {
      e.preventDefault();
      const res = check(cur(), q.value);
      if (res.kind === "ok") return finish({ pid: cur().id, answer: res.answer.name, tier: res.answer.tier, pts: TIERS[res.answer.tier].pts });
      if (res.kind === "empty") return;
      fb.textContent = res.kind === "close" ? "So close! Check your spelling." : `“${q.value.trim()}” isn't on the list. Try another!`;
      fb.className = "fb " + (res.kind === "close" ? "warn" : "bad");
      q.classList.remove("shake"); void q.offsetWidth; q.classList.add("shake"); q.select();
    };
    $("#pass").onclick = () => finish({ pid: cur().id, pts: 0, passed: true });
    tick(); timer = setInterval(tick, 100);
  }
  function tick() {
    const left = remaining(), bar = $("#tbar"), s = $("#secs");
    if (!bar) return clearInterval(timer);
    bar.style.width = (left / SECS * 100) + "%";
    bar.classList.toggle("low", left <= 5);
    s.textContent = Math.ceil(left) + "s";
    if (left <= 0) finish({ pid: cur().id, pts: 0, timeout: true });
  }
  function finish(r) {
    clearInterval(timer);
    if (S.phase !== "ask") return;
    S.results.push(r);
    if (mode === "endless" && !r.tier) S.lives--;
    S.phase = "reveal"; save(); render();
    if (r.tier >= 5) burst(TIERS[r.tier].color);
  }
  function next() {
    if (mode === "daily") {
      S.idx++;
      if (S.idx >= S.order.length) { S.phase = "summary"; S.done = true; save(); recordDaily(); return render(); }
    } else {
      S.idx++;
      if (S.lives <= 0) { S.phase = "summary"; S.over = true; recordEndless(); save(); return render(); }
    }
    startAsk();
  }
  function recordDaily() {
    const k = `ap:${G.id}:stats`, st = store.get(k, { played: 0, totalPts: 0, best: 0, streak: 0, maxStreak: 0, last: null, tiers: [0, 0, 0, 0, 0, 0, 0] });
    if (st.last === dayKey()) return;
    const tot = total();
    st.played++; st.totalPts += tot; st.best = Math.max(st.best, tot);
    st.streak = st.last === dayKey(-1) ? st.streak + 1 : 1; st.maxStreak = Math.max(st.maxStreak, st.streak); st.last = dayKey();
    S.results.forEach(r => st.tiers[r.tier || 0]++);
    store.set(k, st);
  }
  function recordEndless() {
    const k = `ap:${G.id}:endlessBest`;
    if (total() > store.get(k, 0)) store.set(k, total());
  }
  function share() {
    const head = mode === "daily" ? `🎉 ${D.name} · ${G.name} #${dayNum()}` : `🎉 ${D.name} · ${G.name} Endless`;
    const em = S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("");
    const txt = `${head}\n${em} ${total()} pts\n${location.origin + location.pathname}`;
    (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast("Copied to clipboard!"), () => {
      const ta = document.createElement("textarea"); ta.value = txt; ta.className = "copybox"; $(".summary").appendChild(ta); ta.select(); toast("Copy the text below");
    });
  }
  let cdT;
  function countdown() {
    clearInterval(cdT);
    const el = $("#cd"); if (!el) return;
    const t = () => { const n = Date.now(), s = Math.floor((Math.ceil((n + 1) / DAY_MS) * DAY_MS - n) / 1000);
      el.textContent = [s / 3600, (s % 3600) / 60, s % 60].map(x => String(Math.floor(x)).padStart(2, "0")).join(":");
      if (s <= 0) location.reload(); };
    t(); cdT = setInterval(t, 1000);
  }
  function burst(color) {
    const b = document.createElement("div"); b.className = "burst";
    b.innerHTML = Array.from({ length: 18 }, (_, i) => `<i style="--a:${i * 20}deg;--c:${i % 2 ? color : "var(--accent)"}"></i>`).join("");
    document.body.appendChild(b); setTimeout(() => b.remove(), 900);
  }
  function renderStats() {
    const st = store.get(`ap:${G.id}:stats`, { played: 0, totalPts: 0, best: 0, streak: 0, maxStreak: 0, tiers: [0, 0, 0, 0, 0, 0, 0] });
    const eb = store.get(`ap:${G.id}:endlessBest`, 0), mx = Math.max(1, ...st.tiers);
    $("#statsBody").innerHTML = `<h3>${esc(G.name)} stats</h3>
      <div class="stats"><div><b>${st.played}</b><span>Parties played</span></div><div><b>${st.played ? Math.round(st.totalPts / st.played) : "–"}</b><span>Avg score</span></div><div><b>${st.best}</b><span>Best daily</span></div><div><b>${st.streak}</b><span>Streak</span></div></div>
      <h4 style="margin:14px 0 6px">Your answers by rarity</h4>
      <div class="dist">${[6, 5, 4, 3, 2, 1, 0].map(k => `<div><span style="width:130px">${k ? TIERS[k].emoji + " " + TIERS[k].name : "⬛ Missed"}</span><span class="bar" style="width:${8 + 70 * (st.tiers[k] || 0) / mx}%;background:${k ? TIERS[k].color : "#555"}">${st.tiers[k] || 0}</span></div>`).join("")}</div>
      <p style="margin-top:14px">♾️ Endless best: <b>${eb} pts</b> · Best streak: <b>${st.maxStreak}</b></p>
      <p style="color:var(--muted);font-size:12px">Stats are saved in this browser only.</p>`;
  }
  let tt;
  function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("show"); clearTimeout(tt); tt = setTimeout(() => t.classList.remove("show"), 1800); }
  document.addEventListener("keydown", e => { if (e.key === "Enter" && S && S.phase === "reveal" && !["SUMMARY","BUTTON","A"].includes(document.activeElement.tagName)) { e.preventDefault(); next(); } });

  window.__ap = { check, prompts: G.prompts };   // used by tests
  shell(); go();
})();
