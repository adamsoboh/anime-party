/* Anime Party game engine, shared by every topic page.
   Modes follow Petri Party: Daily Party, Endless, Flashcards, Review, Progress, Party Mode and the Databook.
   A page loads games.js, then data-<topic>.js (window.GAME, window.OPEN, window.RECALL), then this file. */
(function () {
  "use strict";
  const G = window.GAME, D = window.DOJO;
  const ROOT = document.body.dataset.root || "../";
  const ROUND = 7, DAILY_SECS = 60, PARTY_SECS = 30, STRIKES = 3;
  const TIERS = [null,
    { name: "Protagonist",    pts: 10,  color: "#9ca3af", emoji: "⚪", blurb: "the answer everyone gives" },
    { name: "Main Cast",      pts: 30,  color: "#22c55e", emoji: "🟢", blurb: "well known" },
    { name: "Side Character", pts: 55,  color: "#3b82f6", emoji: "🔵", blurb: "a solid pick" },
    { name: "Filler Arc",     pts: 80,  color: "#a855f7", emoji: "🟣", blurb: "a deep cut" },
    { name: "Lost Episode",   pts: 100, color: "#facc15", emoji: "🌟", blurb: "the rarest answers" }];
  const MODES = [
    ["daily", "📅", "Daily Party"], ["endless", "♾️", "Endless"], ["flashcards", "🃏", "Flashcards"],
    ["review", "🔁", "Review"], ["progress", "📈", "Progress"], ["party", "🎉", "Party Mode"], ["databook", "📖", "Databook"]];
  const AVATARS = ["🦊", "🐸", "🍜", "⚡", "🌸", "🐉"];
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  const K = s => `ap:${G.id}:${s}`;

  /* ---------- parsing & matching ---------- */
  const norm = s => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/∕/g, "/")
    .replace(/&/g, " and ").replace(/\b(the|an)\s+/g, "").replace(/[^a-z0-9]/g, "");
  const show = s => s.replace(/∕/g, "/");
  const GENERIC = new Set(["team", "professor", "sailor", "hidden", "village", "pirates", "ball", "drake", "dragon", "studio", "king", "great", "fruit", "island", "kingdom", "club", "sage"]);
  function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  const OPEN = (window.OPEN || []).map((o, i) => {
    const answers = o.a.split("|").map(part => {
      const cut = part.lastIndexOf(":"), names = part.slice(0, cut).split("/").map(s => s.trim()).filter(Boolean);
      return { name: show(names[0]), tier: +part.slice(cut + 1), keys: new Set(names.map(norm).filter(Boolean)) };
    });
    const count = {}, cands = answers.map(a => {
      const w = a.name.split(/[\s\-]+/).map(norm).filter(t => t.length >= 4 && !GENERIC.has(t));
      const c = w.length > 1 ? [...new Set([w[0], w[w.length - 1]])] : [];
      c.forEach(t => count[t] = (count[t] || 0) + 1); return c;
    });
    const all = new Set(answers.flatMap(a => [...a.keys]));
    answers.forEach((a, j) => cands[j].forEach(t => { if (count[t] === 1 && !all.has(t)) a.keys.add(t); }));
    return { id: i, q: o.p, note: o.n || "", answers };
  });
  const SUBJECTS = [], RECALL = [];
  { let subj = "General";
    String(window.RECALL || "").split("\n").map(l => l.trim()).filter(Boolean).forEach(l => {
      const parts = l.split("|");
      if (parts.length < 3) { subj = l; if (!SUBJECTS.includes(subj)) SUBJECTS.push(subj); return; }
      const names = parts[2].split("/").map(s => s.trim()).filter(Boolean);
      RECALL.push({ id: "r" + hash(parts[1]).toString(36), subject: subj, diff: +parts[0] || 1, q: parts[1], answer: show(names[0]), alts: names.slice(1).map(show), keys: new Set(names.map(norm)) });
    }); }
  function lev(a, b) {
    if (Math.abs(a.length - b.length) > 3) return 9;
    const d = Array.from({ length: a.length + 1 }, (_, i) => [i]);
    for (let j = 1; j <= b.length; j++) d[0][j] = j;
    for (let i = 1; i <= a.length; i++) for (let j = 1; j <= b.length; j++)
      d[i][j] = Math.min(d[i - 1][j] + 1, d[i][j - 1] + 1, d[i - 1][j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1));
    return d[a.length][b.length];
  }
  // Matches typed text against items that each have a Set of keys. Small typos are accepted; nothing looser.
  function match(items, raw) {
    const n = norm(raw);
    if (!n) return { kind: "empty" };
    let best = null, bd = 9;
    for (const it of items) for (const k of it.keys) {
      if (k === n) return { kind: "ok", item: it };
      const d = lev(n, k);
      if (d < bd || (d === bd && best && (it.tier || 0) > (best.tier || 0))) { bd = d; best = it; }
    }
    const allow = n.length >= 8 ? 2 : n.length >= 5 ? 1 : 0;
    if (best && bd <= allow) return { kind: "ok", item: best };
    if (best && n.length >= 4 && bd <= 3) return { kind: "close" };
    return { kind: "no" };
  }
  const checkOpen = (p, raw) => match(p.answers, raw);
  const checkRecall = (q, raw) => match([q], raw);

  /* ---------- days ---------- */
  const DAY_MS = 864e5;
  const dayKey = (off = 0) => new Date(Date.now() + off * DAY_MS).toISOString().slice(0, 10);
  const dayNum = () => Math.floor((Date.now() - Date.UTC(2026, 0, 1)) / DAY_MS) + 1;
  function shuffle(arr, seed) {
    const a = arr.slice(); let s = (seed >>> 0) || 1;
    const r = () => { s ^= s << 13; s ^= s >>> 17; s ^= s << 5; return (s >>> 0) / 4294967296; };
    for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; }
    return a;
  }
  const dailyOrder = () => shuffle(OPEN.map(p => p.id), hash(G.id + ":" + dayKey())).slice(0, Math.min(ROUND, OPEN.length));

  /* ---------- progress, review, streak ---------- */
  const prog = () => store.get(K("progress"), {});
  function record(qid, ok) {
    const p = prog(), r = p[qid] || { seen: 0, correct: 0 };
    r.seen++; if (ok) r.correct++; r.last = ok ? 1 : 0; p[qid] = r; store.set(K("progress"), p);
    const rev = new Set(store.get(K("review"), []));
    ok ? rev.delete(qid) : rev.add(qid);
    store.set(K("review"), [...rev]);
    studied();
  }
  function studied() {
    const s = store.get("ap:study", { last: null, streak: 0 });
    if (s.last === dayKey()) return;
    s.streak = s.last === dayKey(-1) ? s.streak + 1 : 1; s.last = dayKey(); store.set("ap:study", s);
  }
  const reviewIds = () => store.get(K("review"), []).filter(id => RECALL.some(q => q.id === id));

  /* ---------- shell ---------- */
  const app = $("#app");
  let mode = "daily", timer = null, keyHandler = null;
  function shell() {
    document.title = `${G.name} · ${D.name}: the daily anime guessing game`;
    app.innerHTML = `
    <header class="topbar">
      <a class="brand" href="${ROOT}"><span class="mark">⛩️</span>${D.name}</a>
      <nav class="topnav">${D.games.map(g => `<a href="${ROOT}${g.path}" class="${g.id === G.id ? "active" : ""}">${g.icon} ${g.name}</a>`).join("")}</nav>
      <div style="display:flex;gap:6px"><button class="iconbtn" id="btnHelp" title="How to play">❔</button></div>
    </header>
    <main class="wrap">
      <div class="banner" style="--banner-img:url('${ROOT}images/${G.id}/banner.jpg')"><div class="gamehead"><div class="kicker">${D.name}</div><h1 class="logo">${esc(G.name)}</h1><p class="sub">${esc(G.tagline)}</p></div></div>
      <nav class="tabs" id="tabs">${MODES.map(([id, ic, label]) => `<a href="#${id}" data-tab="${id}">${ic} <span>${label}</span><b class="badge" data-badge="${id}"></b></a>`).join("")}</nav>
      <section id="board"></section>
      <div class="others"><h4>More on ${D.name}</h4><div class="minis">${D.games.filter(g => g.id !== G.id).map(g => `<a class="mini" href="${ROOT}${g.path}">${g.icon} ${g.name}</a>`).join("")}</div></div>
    </main>
    <footer>${D.name} is a free, unofficial fan project. ${esc(G.topic)} and all related names belong to their respective owners.<br>Rarity tiers are curated by hand, not live player data. Progress is saved in this browser.</footer>
    <div class="modal" id="mHelp"><div class="card"><button class="iconbtn x" data-close>✕</button>${helpHTML()}</div></div>
    <div class="toast" id="toast" role="status" aria-live="polite"></div>`;
    app.addEventListener("click", e => {
      if (e.target.closest("[data-close]") || e.target.classList.contains("modal")) e.target.closest(".modal").classList.remove("open");
    });
    $("#btnHelp").onclick = () => $("#mHelp").classList.add("open");
    if (!store.get("ap:seenHelp", false)) { $("#mHelp").classList.add("open"); store.set("ap:seenHelp", true); }
    window.addEventListener("hashchange", route);
    document.addEventListener("keydown", e => { if (keyHandler) keyHandler(e); });
  }
  function helpHTML() {
    return `<h3>How to play</h3>
      <p><b>📅 Daily Party:</b> ${ROUND} “Name a ___” prompts, one minute each, the same for everyone today. Any correct answer counts, but <b>rarer answers score more</b>:</p>
      <div class="tierlist">${TIERS.slice(1).map(t => `<div><span class="tdot" style="background:${t.color}"></span><b>${t.name}</b><span>${t.pts} pts</span><small>${t.blurb}</small></div>`).join("")}</div>
      <p><b>♾️ Endless:</b> nonstop quick questions. Pick a subject and a timer. Hints cost half the points.</p>
      <p><b>🃏 Flashcards:</b> flip and mark what you knew. Space flips, 1 = missed, 2 = got it.</p>
      <p><b>🔁 Review:</b> anything you miss comes back here until you get it right.</p>
      <p><b>🎉 Party Mode:</b> pass one device around. Take turns naming answers, with no repeats. Three strikes and you're knocked out.</p>
      <p><b>📖 Databook:</b> every prompt and accepted answer, searchable.</p>
      <p style="color:var(--muted);font-size:13px">Small typos are accepted. Daily prompts reset at 00:00 UTC.</p>`;
  }
  function route() {
    const h = (location.hash || "").slice(1);
    const [m, arg] = h.split(":");
    mode = MODES.some(x => x[0] === m) ? m : "daily";
    clearInterval(timer); keyHandler = null;
    document.querySelectorAll("#tabs a").forEach(a => a.classList.toggle("active", a.dataset.tab === mode));
    const rv = reviewIds().length; $('[data-badge="review"]').textContent = rv ? rv : "";
    const d = store.get(K("daily:" + dayKey()), null);
    $('[data-badge="daily"]').textContent = d && d.done ? "✓" : "";
    ({ daily: Daily, endless: Endless, flashcards: Flash, review: Review, progress: Progress, party: Party, databook: Databook })[mode](arg);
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
  const answerForm = (placeholder = "Type your answer…") => `<form id="f" class="answer" autocomplete="off"><input id="q" placeholder="${esc(placeholder)}" aria-label="Your answer" autocapitalize="off" spellcheck="false"><button class="go">Submit</button></form><div class="fb" id="fb" role="status" aria-live="polite"></div>`;
  function feedback(kind, raw) {
    const fb = $("#fb");
    fb.textContent = kind === "close" ? "So close! Check your spelling." : kind === "taken" ? raw : `“${raw.trim()}” isn't on the list. Try another!`;
    fb.className = "fb " + (kind === "close" ? "warn" : "bad");
    shake($("#q"));
  }
  function revealOpen(p, tier, answerName) {
    const t = tier ? TIERS[tier] : null;
    const rarer = p.answers.filter(a => a.tier > (tier || 0)).sort((a, b) => b.tier - a.tier).slice(0, 4);
    const groups = [5, 4, 3, 2, 1].map(k => ({ k, list: p.answers.filter(a => a.tier === k) })).filter(g => g.list.length);
    return `${t ? `<div class="tierbadge" style="--tc:${t.color}">${t.emoji} ${t.name}</div><div class="got">“${esc(answerName)}” <b style="color:${t.color}">+${t.pts}</b></div>`
                : `<div class="tierbadge miss">${esc(answerName)}</div>`}
      ${p.note ? `<p class="note">💡 ${esc(p.note)}</p>` : ""}
      ${rarer.length ? `<div class="rarer"><span>${t ? "Rarer answers you could have given:" : "Answers that would have worked:"}</span>${rarer.map(a => `<em style="--c:${TIERS[a.tier].color}">${esc(a.name)} <small>${TIERS[a.tier].pts}</small></em>`).join("")}</div>`
                     : `<div class="rarer"><span>Nothing rarer on the list. Top answer! 🎉</span></div>`}
      <details class="all"><summary>See all ${p.answers.length} answers</summary>${groups.map(g => `<div class="grp"><h5 style="color:${TIERS[g.k].color}">${TIERS[g.k].emoji} ${TIERS[g.k].name} · ${TIERS[g.k].pts}</h5><p>${g.list.map(a => esc(a.name)).join(" · ")}</p></div>`).join("")}</details>`;
  }
  const enterNext = fn => { keyHandler = e => { if (e.key === "Enter" && !["SUMMARY", "BUTTON", "A", "INPUT", "SELECT"].includes(document.activeElement.tagName)) { e.preventDefault(); fn(); } }; };

  /* ================= DAILY PARTY ================= */
  function Daily() {
    const key = K("daily:" + dayKey());
    let S = store.get(key, null);
    if (!S || !S.order) S = { order: dailyOrder(), idx: 0, results: [], phase: "intro" };
    const save = () => store.set(key, S);
    const total = () => S.results.reduce((t, r) => t + (r.pts || 0), 0);
    const cur = () => OPEN[S.order[S.idx]];
    const dots = () => `<div class="progress"><div class="pdots">${S.order.map((_, i) => { const r = S.results[i]; return `<span class="pdot ${i === S.idx && S.phase === "ask" ? "now" : ""}" style="${r ? `background:${r.tier ? TIERS[r.tier].color : "#3a3a3a"}` : ""}"></span>`; }).join("")}</div><div class="pscore">${total()} pts</div></div>`;
    function render() {
      clearInterval(timer); keyHandler = null;
      if (S.phase === "intro") {
        board(`<div class="card intro"><h2>Today's ${esc(G.name)} Party</h2>
          <p>${S.order.length} prompts · one minute each · the same for everyone today</p>
          <div class="tierlist mini">${TIERS.slice(1).map(t => `<div><span class="tdot" style="background:${t.color}"></span><b>${t.name}</b><span>${t.pts}</span></div>`).join("")}</div>
          <p class="hintline">Name something that fits. The rarer it is, the more points you get.</p>
          <button class="btn big" id="start">Start today's party ▶</button><p class="yesterday">Daily #${dayNum()}</p></div>`);
        $("#start").onclick = () => { S.phase = "ask"; S.askedAt = Date.now(); save(); render(); };
        return;
      }
      if (S.phase === "ask") {
        const p = cur();
        board(dots() + `<div class="card ask"><div class="ptag">Prompt ${S.idx + 1} of ${S.order.length}</div><h2 class="q">${esc(p.q)}</h2>
          ${timerHTML(DAILY_SECS)}${answerForm()}<button class="pass" id="pass">Pass (0 pts)</button></div>`);
        const q = $("#q"); q.focus({ preventScroll: true });
        $("#f").onsubmit = e => { e.preventDefault(); const r = checkOpen(p, q.value);
          if (r.kind === "ok") return finish({ pid: p.id, answer: r.item.name, tier: r.item.tier, pts: TIERS[r.item.tier].pts });
          if (r.kind !== "empty") feedback(r.kind, q.value); };
        $("#pass").onclick = () => finish({ pid: p.id, pts: 0, passed: true });
        startTimer(DAILY_SECS, S.askedAt, left => paintTimer(left, DAILY_SECS), () => finish({ pid: p.id, pts: 0, timeout: true }));
        return;
      }
      if (S.phase === "reveal") {
        const r = S.results[S.results.length - 1], p = OPEN[r.pid], last = S.idx + 1 >= S.order.length;
        board(dots() + `<div class="card reveal"><div class="ptag">${esc(p.q)}</div>${revealOpen(p, r.tier, r.tier ? r.answer : r.passed ? "Passed" : "⏰ Time's up")}
          <button class="btn big" id="next">${last ? "See results ▶" : "Next prompt ▶"}</button></div>`);
        $("#next").onclick = next; $("#next").focus({ preventScroll: true }); enterNext(next);
        return;
      }
      const tot = total();
      board(`<div class="card summary"><div class="ptag">Daily #${dayNum()} · ${esc(G.name)}</div>
        <div class="bigscore">${tot}<small> / ${S.order.length * 100}</small></div>
        <div class="emrow">${S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("")}</div>
        <p class="verdict">${verdict(tot / S.order.length)}</p>
        <div class="srows">${S.results.map(r => { const t = r.tier ? TIERS[r.tier] : null; return `<div class="srow"><span class="tdot" style="background:${t ? t.color : "#3a3a3a"}"></span><span class="sq">${esc(OPEN[r.pid].q)}</span><span class="sa">${t ? esc(r.answer) : "—"}</span><b>${r.pts || 0}</b></div>`; }).join("")}</div>
        <div class="btnrow"><button class="btn" id="share">📋 Share result</button><a class="btn ghost" href="#endless">♾️ Play Endless</a><a class="btn ghost" href="#party">🎉 Party Mode</a></div>
        <p style="margin:16px 0 0;color:var(--muted)">Next party in</p><div class="countdown" id="cd">--:--:--</div></div>`);
      $("#share").onclick = () => share(`🎉 ${D.name} · ${G.name} #${dayNum()}\n${S.results.map(r => r.tier ? TIERS[r.tier].emoji : "⬛").join("")} ${tot} pts`);
      countdown();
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
    store.set(K("stats"), st); studied();
  }
  let cdT;
  function countdown() {
    clearInterval(cdT); const el = $("#cd"); if (!el) return;
    const t = () => { if (!document.body.contains(el)) return clearInterval(cdT);
      const n = Date.now(), s = Math.floor((Math.ceil((n + 1) / DAY_MS) * DAY_MS - n) / 1000);
      el.textContent = [s / 3600, (s % 3600) / 60, s % 60].map(x => String(Math.floor(x)).padStart(2, "0")).join(":"); };
    t(); cdT = setInterval(t, 1000);
  }
  function share(text) {
    const txt = `${text}\n${location.origin + location.pathname}`;
    (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast("Copied to clipboard!"), () => {
      const ta = document.createElement("textarea"); ta.value = txt; ta.className = "copybox"; $("#board .card").appendChild(ta); ta.select(); toast("Copy the text below");
    });
  }

  /* ================= ENDLESS (quick recall questions) ================= */
  function Endless(arg) {
    const set = store.get(K("endlessSettings"), { subject: "All", secs: 60 });
    if (arg && SUBJECTS.includes(decodeURIComponent(arg))) set.subject = decodeURIComponent(arg);
    let pool = [], streak = 0, score = 0, cur = null, askedAt = 0, hinted = false;
    const best = () => store.get(K("endlessBest"), 0);
    function refill() { pool = shuffle(RECALL.filter(q => set.subject === "All" || q.subject === set.subject), Date.now()); }
    function frame(inner) {
      board(`<div class="settings"><label>Subject <select id="subj"><option>All</option>${SUBJECTS.map(s => `<option ${s === set.subject ? "selected" : ""}>${esc(s)}</option>`).join("")}</select></label>
        <label>Timer <select id="tsel">${[[30, "30 s"], [60, "1 min"], [90, "90 s"], [0, "Untimed"]].map(([v, l]) => `<option value="${v}" ${v === set.secs ? "selected" : ""}>${l}</option>`).join("")}</select></label>
        <span class="sstat">🔥 ${streak} · ${score} pts · best ${best()}</span></div>${inner}`);
      $("#subj").onchange = e => { set.subject = e.target.value; store.set(K("endlessSettings"), set); streak = 0; refill(); ask(); };
      $("#tsel").onchange = e => { set.secs = +e.target.value; store.set(K("endlessSettings"), set); ask(true); };
    }
    function ask(same) {
      clearInterval(timer); keyHandler = null;
      if (!same || !cur) { if (!pool.length) refill(); cur = pool.pop(); }
      if (!cur) return frame(`<div class="card intro"><p>No questions for this subject yet.</p></div>`);
      hinted = false; askedAt = Date.now();
      frame(`<div class="card ask"><div class="ptag">${esc(cur.subject)} · ${"★".repeat(cur.diff)}${"☆".repeat(3 - cur.diff)}</div><h2 class="q small">${esc(cur.q)}</h2>
        ${timerHTML(set.secs)}${answerForm()}<div class="hint-out" id="hint"></div>
        <div class="rowbtns"><button class="pass" id="hintBtn">💡 Hint (half points)</button><button class="pass" id="skip">I don't know</button></div></div>`);
      const q = $("#q"); q.focus({ preventScroll: true });
      $("#f").onsubmit = e => { e.preventDefault(); const r = checkRecall(cur, q.value);
        if (r.kind === "ok") return done(true); if (r.kind !== "empty") feedback(r.kind, q.value); };
      $("#hintBtn").onclick = () => { hinted = true; $("#hint").innerHTML = `Starts with <b>${esc(cur.answer[0].toUpperCase())}</b> · ${cur.answer.split(" ").map(w => "_ ".repeat(w.length).trim()).join("   ")}`; $("#hintBtn").disabled = true; q.focus(); };
      $("#skip").onclick = () => done(false);
      if (set.secs) startTimer(set.secs, askedAt, left => paintTimer(left, set.secs), () => done(false, true));
    }
    function done(ok, timeout) {
      clearInterval(timer); record(cur.id, ok);
      let msg;
      if (ok) {
        const pts = Math.round(cur.diff * 10 / (hinted ? 2 : 1)); score += pts; streak++;
        if (score > best()) store.set(K("endlessBest"), score);
        msg = `<div class="tierbadge" style="--tc:var(--good)">✓ Correct +${pts}</div>`;
        if ([5, 10, 20, 30, 50, 100].includes(streak)) { toast(`${streak} in a row! You're on fire. 🔥`); burst("#facc15"); }
      } else { streak = 0; msg = `<div class="tierbadge miss">${timeout ? "⏰ Time's up" : "Not this time"}</div>`; }
      frame(`<div class="card reveal"><div class="ptag">${esc(cur.subject)}</div><h2 class="q small">${esc(cur.q)}</h2>${msg}
        <div class="got">Answer: <b>${esc(cur.answer)}</b>${cur.alts.length ? `<small class="alts"> (also: ${cur.alts.map(esc).join(", ")})</small>` : ""}</div>
        ${ok ? "" : `<p class="note">Added to 🔁 Review. It comes back until you get it right.</p>`}
        <button class="btn big" id="next">Next question ▶</button></div>`);
      $("#next").onclick = () => ask(); $("#next").focus({ preventScroll: true }); enterNext(() => ask());
    }
    refill(); ask();
  }

  /* ================= FLASHCARDS ================= */
  function Flash() {
    let subject = "All", deck = [], i = 0, flipped = false, got = 0, missed = 0;
    function build() { deck = shuffle(RECALL.filter(q => subject === "All" || q.subject === subject), Date.now()); i = 0; got = missed = 0; }
    function render() {
      const c = deck[i];
      board(`<div class="settings"><label>Subject <select id="subj"><option>All</option>${SUBJECTS.map(s => `<option ${s === subject ? "selected" : ""}>${esc(s)}</option>`).join("")}</select></label><span class="sstat">Card ${Math.min(i + 1, deck.length)} / ${deck.length} · ✓ ${got} · ✗ ${missed}</span></div>
        ${c ? `<div class="flash ${flipped ? "flipped" : ""}" id="card" tabindex="0" role="button" aria-label="Flip card">
            <div class="face front"><div class="ptag">${esc(c.subject)}</div><h2 class="q small">${esc(c.q)}</h2><p class="tap">Tap or press Space to flip</p></div>
            <div class="face back"><div class="ptag">Answer</div><h2 class="q">${esc(c.answer)}</h2>${c.alts.length ? `<p class="alts">also: ${c.alts.map(esc).join(", ")}</p>` : ""}</div></div>
          <div class="btnrow"><button class="btn ghost" id="miss" ${flipped ? "" : "disabled"}>✗ Missed it <kbd>1</kbd></button><button class="btn" id="gotit" ${flipped ? "" : "disabled"}>✓ Got it <kbd>2</kbd></button></div>`
          : `<div class="card intro"><h2>Deck done! 🎉</h2><p>✓ ${got} got it · ✗ ${missed} missed${missed ? " (added to Review)" : ""}</p><button class="btn big" id="again">Shuffle again</button></div>`}`);
      $("#subj").onchange = e => { subject = e.target.value; build(); flipped = false; render(); };
      if (!c) { $("#again").onclick = () => { build(); render(); }; keyHandler = null; return; }
      const flip = () => { flipped = !flipped; render(); };
      $("#card").onclick = flip;
      const mark = ok => { if (!flipped) return; record(c.id, ok); ok ? got++ : missed++; i++; flipped = false; render(); };
      $("#miss").onclick = () => mark(false); $("#gotit").onclick = () => mark(true);
      keyHandler = e => { if (e.target.tagName === "SELECT") return; if (e.key === " ") { e.preventDefault(); flip(); } if (e.key === "1") mark(false); if (e.key === "2") mark(true); };
    }
    build(); render();
  }

  /* ================= REVIEW ================= */
  function Review() {
    let cur = null;
    function ask() {
      keyHandler = null;
      const ids = reviewIds();
      $('[data-badge="review"]').textContent = ids.length || "";
      if (!ids.length) return board(`<div class="card intro"><h2>Nothing to review 🎉</h2><p>Questions you miss in Endless or Flashcards show up here until you get them right.</p><a class="btn big" href="#endless">♾️ Play Endless</a></div>`);
      const pick = ids[Math.floor(Math.random() * ids.length)];
      cur = RECALL.find(q => q.id === pick);
      board(`<div class="card ask"><div class="ptag">🔁 Review · ${ids.length} left · ${esc(cur.subject)}</div><h2 class="q small">${esc(cur.q)}</h2>${answerForm()}
        <div class="rowbtns"><button class="pass" id="skip">Show answer</button></div></div>`);
      const q = $("#q"); q.focus({ preventScroll: true });
      $("#f").onsubmit = e => { e.preventDefault(); const r = checkRecall(cur, q.value); if (r.kind === "ok") return done(true); if (r.kind !== "empty") feedback(r.kind, q.value); };
      $("#skip").onclick = () => done(false);
    }
    function done(ok) {
      record(cur.id, ok);
      board(`<div class="card reveal"><div class="ptag">${esc(cur.subject)}</div><h2 class="q small">${esc(cur.q)}</h2>
        <div class="tierbadge ${ok ? "" : "miss"}" style="--tc:var(--good)">${ok ? "✓ Got it! Removed from Review" : "Still learning"}</div>
        <div class="got">Answer: <b>${esc(cur.answer)}</b></div><button class="btn big" id="next">Next ▶</button></div>`);
      $("#next").onclick = ask; $("#next").focus({ preventScroll: true }); enterNext(ask);
    }
    ask();
  }

  /* ================= PROGRESS ================= */
  function Progress() {
    const p = prog(), st = store.get(K("stats"), { played: 0, totalPts: 0, best: 0, streak: 0, maxStreak: 0, tiers: [0, 0, 0, 0, 0, 0] });
    const study = store.get("ap:study", { streak: 0, last: null });
    const rows = SUBJECTS.map(s => {
      const qs = RECALL.filter(q => q.subject === s), seen = qs.filter(q => p[q.id]);
      const tries = seen.reduce((t, q) => t + p[q.id].seen, 0), right = seen.reduce((t, q) => t + p[q.id].correct, 0);
      return { s, total: qs.length, seen: seen.length, acc: tries ? Math.round(right / tries * 100) : null, tries, right };
    });
    const weak = rows.filter(r => r.tries >= 3).sort((a, b) => a.acc - b.acc)[0];
    const allTries = rows.reduce((t, r) => t + r.tries, 0), allRight = rows.reduce((t, r) => t + r.right, 0);
    const mx = Math.max(1, ...st.tiers);
    board(`<div class="card prog">
      <div class="stats"><div><b>${allTries ? Math.round(allRight / allTries * 100) + "%" : "–"}</b><span>Accuracy</span></div><div><b>${(study.last === dayKey() || study.last === dayKey(-1)) ? study.streak : 0}</b><span>Study streak 🔥</span></div><div><b>${st.played}</b><span>Daily parties</span></div><div><b>${st.best}</b><span>Best daily</span></div></div>
      ${weak ? `<div class="weak">Weakest subject: <b>${esc(weak.s)}</b> (${weak.acc}%) <a class="btn" href="#endless:${encodeURIComponent(weak.s)}">Drill it ▶</a></div>` : `<p class="note">Answer a few questions in Endless or Flashcards to find your weakest subject.</p>`}
      <h4>By subject</h4>
      <div class="subjrows">${rows.map(r => `<div class="subj"><div class="sh"><b>${esc(r.s)}</b><span>${r.acc === null ? "not started" : r.acc + "% correct"} · seen ${r.seen}/${r.total}</span><a href="#endless:${encodeURIComponent(r.s)}">Drill</a></div>
        <div class="pbar"><i style="width:${r.total ? r.seen / r.total * 100 : 0}%"></i>${r.acc === null ? "" : `<u style="left:${r.acc}%"></u>`}</div></div>`).join("")}</div>
      <p class="key"><span class="k1"></span> Bar: how much of the subject you've seen <span class="k2"></span> Line: your accuracy</p>
      <h4>Daily Party answers by rarity</h4>
      <div class="dist">${[5, 4, 3, 2, 1, 0].map(k => `<div><span style="width:140px">${k ? TIERS[k].emoji + " " + TIERS[k].name : "⬛ Missed"}</span><span class="bar" style="width:${8 + 70 * (st.tiers[k] || 0) / mx}%;background:${k ? TIERS[k].color : "#555"}">${st.tiers[k] || 0}</span></div>`).join("")}</div>
      <p style="margin-top:14px">♾️ Endless best: <b>${store.get(K("endlessBest"), 0)} pts</b> · Best daily streak: <b>${st.maxStreak}</b> · 🔁 In review: <b>${reviewIds().length}</b></p>
      <p style="color:var(--muted);font-size:12px">Progress is saved in this browser only, so it won't carry over to another device.</p></div>`);
  }

  /* ================= PARTY MODE ================= */
  let PARTY = null;
  function Party() { if (!PARTY) return partySetup(); partyRender(); }
  function partySetup() {
    let names = store.get("ap:partyNames", ["Player 1", "Player 2", "Player 3"]).slice(0, 6);
    function render() {
      board(`<div class="card intro"><h2>🎉 Party Mode</h2><p>Pass one device around. Everyone answers the same prompt in turn, and <b>no repeats</b>. Rarer answers score more. A timeout or a pass is a strike, and three strikes knocks you out. Last one standing, or the top score after 8 rounds, wins!</p>
        <div class="players">${names.map((n, i) => `<div class="pl"><span class="av">${AVATARS[i]}</span><input data-i="${i}" value="${esc(n)}" maxlength="16" aria-label="Player ${i + 1} name">${names.length > 2 ? `<button class="iconbtn" data-rm="${i}" aria-label="Remove player">✕</button>` : ""}</div>`).join("")}</div>
        ${names.length < 6 ? `<button class="btn ghost" id="add">+ Add player</button>` : ""}
        <button class="btn big" id="go">Start the party ▶</button></div>`);
      document.querySelectorAll(".pl input").forEach(inp => inp.oninput = () => { names[+inp.dataset.i] = inp.value; });
      document.querySelectorAll("[data-rm]").forEach(b => b.onclick = () => { names.splice(+b.dataset.rm, 1); render(); });
      const add = $("#add"); if (add) add.onclick = () => { names.push(`Player ${names.length + 1}`); render(); };
      $("#go").onclick = () => {
        names = names.map((n, i) => n.trim() || `Player ${i + 1}`); store.set("ap:partyNames", names);
        PARTY = { phase: "turn", players: names.map((n, i) => ({ name: n, av: AVATARS[i], pts: 0, strikes: 0 })), order: shuffle(OPEN.map(p => p.id), Date.now()), round: 0, turn: 0, used: {}, log: [], askedAt: Date.now() };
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
      $("#again").onclick = () => { P.players.forEach(pl => { pl.pts = 0; pl.strikes = 0; }); Object.assign(P, { phase: "turn", round: 0, turn: 0, used: {}, log: [], order: shuffle(OPEN.map(x => x.id), Date.now()), askedAt: Date.now() }); partyRender(); };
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
    board(sb + `<div class="card ask"><div class="ptag">Round ${P.round + 1} of 8 · ${pl.av} ${esc(pl.name)}'s turn</div><h2 class="q">${esc(p.q)}</h2>
      ${used.length ? `<div class="used">Already said: ${used.map(u => `<em>${esc(u)}</em>`).join("")}</div>` : ""}
      ${timerHTML(PARTY_SECS)}${answerForm(`${pl.name}, your answer…`)}<button class="pass" id="pass">Pass (take a strike)</button></div>`);
    const q = $("#q"); q.focus({ preventScroll: true });
    $("#f").onsubmit = e => { e.preventDefault(); const r = checkOpen(p, q.value);
      if (r.kind === "ok") { if (used.includes(r.item.name)) return feedback("taken", `“${r.item.name}” was already said this round!`); return partyAnswer(r.item); }
      if (r.kind !== "empty") feedback(r.kind, q.value); };
    $("#pass").onclick = () => partyAnswer(null);
    startTimer(PARTY_SECS, P.askedAt, left => paintTimer(left, PARTY_SECS), () => partyAnswer(null));
  }
  function partyAnswer(item) {
    const P = PARTY, pl = P.players[P.turn];
    if (P.phase !== "turn") return;
    clearInterval(timer);
    if (item) { pl.pts += TIERS[item.tier].pts; (P.used[P.round] = P.used[P.round] || []).push(item.name); P.log.push({ who: pl.name, answer: item.name, tier: item.tier }); if (item.tier >= 4) burst(TIERS[item.tier].color); }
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

  /* ================= DATABOOK ================= */
  function Databook() {
    board(`<div class="card book"><h2>📖 ${esc(G.name)} Databook</h2><p class="note">Every prompt and accepted answer. Search for anything.</p>
      <input id="search" class="search-in" placeholder="Search prompts, answers and questions…" aria-label="Search the Databook">
      <div id="bookBody"></div></div>`);
    const body = $("#bookBody"), inp = $("#search");
    function render() {
      const term = norm(inp.value), hit = s => !term || norm(s).includes(term);
      const open = OPEN.filter(p => hit(p.q) || p.answers.some(a => hit(a.name)));
      const rec = RECALL.filter(q => hit(q.q) || hit(q.answer) || q.alts.some(hit));
      body.innerHTML = `<h3>“Name a ___” prompts <small>(${open.length})</small></h3>
        ${open.map(p => `<details class="all" ${term ? "open" : ""}><summary>${esc(p.q)} <small>· ${p.answers.length} answers</small></summary>${p.note ? `<p class="note">💡 ${esc(p.note)}</p>` : ""}
          ${[5, 4, 3, 2, 1].map(k => { const l = p.answers.filter(a => a.tier === k); return l.length ? `<div class="grp"><h5 style="color:${TIERS[k].color}">${TIERS[k].emoji} ${TIERS[k].name} · ${TIERS[k].pts}</h5><p>${l.map(a => term && hit(a.name) ? `<mark>${esc(a.name)}</mark>` : esc(a.name)).join(" · ")}</p></div>` : ""; }).join("")}</details>`).join("") || "<p>No matching prompts.</p>"}
        <h3>Quick questions <small>(${rec.length})</small></h3>
        ${SUBJECTS.map(s => { const l = rec.filter(q => q.subject === s); return l.length ? `<h5 class="subjh">${esc(s)}</h5><div class="qa">${l.map(q => `<div><span>${esc(q.q)}</span><b>${esc(q.answer)}</b></div>`).join("")}</div>` : ""; }).join("") || "<p>No matching questions.</p>"}`;
    }
    inp.oninput = render; render();
  }

  window.__ap = { checkOpen, checkRecall, OPEN, RECALL, SUBJECTS };   // used by tests
  shell(); route();
})();
