/* Anime Party game engine — shared by every game page.
   A page sets window.GAME (from data/<game>.js) and includes this file. */
(function () {
  "use strict";
  const G = window.GAME, D = window.DOJO;
  const ROOT = document.body.dataset.root || "../";
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  /* ---------- storage (safe) ---------- */
  const store = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };

  /* ---------- data prep ---------- */
  const split = v => Array.isArray(v) ? v : (v === "" || v == null ? [] : String(v).split("|").map(s => s.trim()).filter(Boolean));
  G.items.forEach(it => {
    G.attrs.forEach(a => { if (a.type === "multi") it[a.key] = split(it[a.key]); });
    it.emojiList = split(String(it.emoji || "").replace(/\s+/g, "|"));
    it.aliases = split(it.aliases);
  });
  const byName = Object.fromEntries(G.items.map(i => [i.name, i]));

  /* ---------- daily seed ---------- */
  const DAY_MS = 864e5;
  const dayKey = (off = 0) => new Date(Date.now() + off * DAY_MS).toISOString().slice(0, 10);
  const EPOCH = Date.UTC(2026, 0, 1);
  const dayNum = () => Math.floor((Date.now() - EPOCH) / DAY_MS) + 1;
  function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function dailyTarget(mode, off = 0) {
    const pool = poolFor(mode);
    return pool[hash(G.id + ":" + mode + ":" + dayKey(off)) % pool.length];
  }
  const poolFor = mode => mode === "emoji" ? G.items.filter(i => i.emojiList.length >= 3) : G.items;

  /* ---------- avatar ---------- */
  function initials(n) { const w = n.replace(/[^\p{L}\p{N} ]/gu, "").split(/\s+/).filter(Boolean); return ((w[0] || "?")[0] + (w[1] ? w[1][0] : (w[0] || "")[1] || "")).toUpperCase(); }
  // Character pictures: put files in images/<game>/<slug>.png|jpg|webp (or set item.img to a URL).
  // If no picture exists the avatar falls back to coloured initials.
  const slug = n => n.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
  G.items.forEach(i => { i.slug = slug(i.name); });
  const imgSrc = item => item.img || `${ROOT}images/${G.id}/${item.slug}.png`;
  window.__ddImgErr = el => {
    const order = ["png", "jpg", "webp"], t = +(el.dataset.t || 0);
    if (!el.src.includes(`/images/${G.id}/`) || t >= order.length - 1) { el.remove(); return; }
    el.dataset.t = t + 1; el.src = el.src.replace(/\.(png|jpg|webp)$/, "." + order[t + 1]);
  };
  function ava(item, big) {
    const h = hash(item.name) % 360;
    return `<span class="ava" style="background:linear-gradient(135deg,hsl(${h} 70% 48%),hsl(${(h + 40) % 360} 70% 30%))" title="${esc(item.name)}">${esc(initials(item.name))}<img src="${esc(imgSrc(item))}" alt="" loading="lazy" onerror="__ddImgErr(this)"></span>`;
  }

  /* ---------- comparison ---------- */
  function fmt(a, v) {
    if (a.type === "multi") return v.length ? v.join(", ") : "None";
    if (a.format === "bounty") return v ? "฿" + abbrev(v) : "None";
    if (a.type === "num") return v + (a.unit || "");
    return v === "" || v == null ? "None" : v;
  }
  function abbrev(n) { if (n >= 1e9) return (n / 1e9).toFixed(n % 1e9 ? 3 : 0).replace(/\.?0+$/, "") + "B"; if (n >= 1e6) return (n / 1e6).toFixed(1).replace(/\.0$/, "") + "M"; if (n >= 1e3) return (n / 1e3).toFixed(0) + "K"; return String(n); }
  function compare(a, g, t) {
    const gv = g[a.key], tv = t[a.key];
    if (a.type === "multi") {
      const gs = new Set(gv), ts = new Set(tv);
      if (gs.size === ts.size && [...gs].every(x => ts.has(x))) return { r: "good" };
      return { r: [...gs].some(x => ts.has(x)) ? "part" : "bad" };
    }
    if (a.type === "num" || a.type === "ordered") {
      const gi = a.type === "num" ? gv : a.order.indexOf(gv), ti = a.type === "num" ? tv : a.order.indexOf(tv);
      if (gi === ti) return { r: "good" };
      return { r: "bad", arrow: ti > gi ? "up" : "down" };
    }
    return { r: gv === tv ? "good" : "bad" };
  }

  /* ---------- state ---------- */
  const qs = new URLSearchParams(location.search);
  let mode = D.modes.includes(qs.get("mode")) ? qs.get("mode") : "classic";
  let unlimited = qs.get("play") === "unlimited";
  let S; // {target, guesses[], won, hints{}}
  const saveKey = () => `dd:${G.id}:${mode}:${dayKey()}`;

  function load() {
    if (unlimited) {
      const u = store.get(`dd:${G.id}:${mode}:unl`, null);
      if (u && byName[u.target] && !u.won) S = u;
      else S = newUnlimited();
    } else {
      const t = dailyTarget(mode).name;
      const saved = store.get(saveKey(), null);
      S = saved && saved.target === t ? saved : { target: t, guesses: [], won: false, hints: {} };
    }
  }
  function newUnlimited() {
    const pool = poolFor(mode);
    return { target: pool[Math.floor(Math.random() * pool.length)].name, guesses: [], won: false, hints: {} };
  }
  function persist() { unlimited ? store.set(`dd:${G.id}:${mode}:unl`, S) : store.set(saveKey(), S); }

  function recordStats() {
    if (unlimited) return;
    const k = `dd:${G.id}:${mode}:stats`;
    const st = store.get(k, { played: 0, wins: 0, streak: 0, max: 0, last: null, dist: {} });
    if (st.last === dayKey()) return;
    st.played++; st.wins++;
    st.streak = st.last === dayKey(-1) ? st.streak + 1 : 1;
    st.max = Math.max(st.max, st.streak); st.last = dayKey();
    const n = S.guesses.length, b = n >= 10 ? "10+" : String(n);
    st.dist[b] = (st.dist[b] || 0) + 1;
    store.set(k, st);
  }

  /* ---------- render shell ---------- */
  const app = $("#app");
  function shell() {
    document.title = `${G.name} · ${D.name}: daily ${G.topic} guessing game`;
    app.innerHTML = `
    <header class="topbar">
      <a class="brand" href="${ROOT}"><span class="mark">⛩️</span>${D.name}</a>
      <nav class="topnav">${D.games.map(g => `<a href="${ROOT}${g.path}" class="${g.id === G.id ? "active" : ""}">${g.icon} ${g.name}</a>`).join("")}</nav>
      <div style="display:flex;gap:6px"><button class="iconbtn" id="btnHelp" title="How to play">❔</button><button class="iconbtn" id="btnStats" title="Stats">📊</button></div>
    </header>
    <main class="wrap">
      <div class="banner" style="--banner-img:url('${ROOT}images/${G.id}/banner.jpg')"><div class="gamehead"><div class="kicker">${D.name}</div><h1 class="logo">${G.name}</h1><p class="sub">${esc(G.tagline)}</p></div></div>
      <div class="modes">${D.modes.map(m => `<button class="mode" data-mode="${m}">${m === "classic" ? "🧩 Classic" : "😀 Emoji"} <span class="done"></span></button>`).join("")}</div>
      <div class="playtype"><button data-p="daily">📅 Daily</button><button data-p="unlimited">♾️ Unlimited</button></div>
      <section id="board"></section>
      <div class="others"><h4>More on ${D.name}</h4><div class="minis">${D.games.filter(g => g.id !== G.id).map(g => `<a class="mini" href="${ROOT}${g.path}">${g.icon} ${g.name}</a>`).join("")}</div></div>
    </main>
    <footer>${D.name} is a free, unofficial fan project. ${esc(G.topic)} and all related names belong to their respective owners.<br>New daily puzzle every day at 00:00 UTC.</footer>
    <div class="modal" id="mHelp"><div class="card"><button class="iconbtn x" data-close>✕</button>${helpHTML()}</div></div>
    <div class="modal" id="mStats"><div class="card"><button class="iconbtn x" data-close>✕</button><div id="statsBody"></div></div></div>
    <div class="toast" id="toast"></div>`;
    app.addEventListener("click", e => {
      const m = e.target.closest("[data-mode]"); if (m) { mode = m.dataset.mode; go(); }
      const p = e.target.closest("[data-p]"); if (p) { unlimited = p.dataset.p === "unlimited"; go(); }
      if (e.target.closest("[data-close]") || e.target.classList.contains("modal")) e.target.closest(".modal").classList.remove("open");
    });
    $("#btnHelp").onclick = () => $("#mHelp").classList.add("open");
    $("#btnStats").onclick = () => { renderStats(); $("#mStats").classList.add("open"); };
    if (!store.get("dd:seenHelp", false)) { $("#mHelp").classList.add("open"); store.set("dd:seenHelp", true); }
  }

  function helpHTML() {
    const rows = G.attrs.map(a => `<li><b>${esc(a.label)}</b> — ${esc(a.help || "")}${a.type === "num" || a.type === "ordered" ? " (arrows show higher/lower" + (a.type === "ordered" ? ", i.e. later/earlier" : "") + ")" : ""}${a.type === "multi" ? " (orange = partial match)" : ""}</li>`).join("");
    return `<h3>How to play: ${G.name}</h3>
      <p><b>🧩 Classic:</b> Guess the hidden ${G.noun}. Each guess shows how its attributes compare to the answer.</p>
      <div class="legend" style="justify-content:flex-start"><span><i style="background:var(--good)"></i>Correct</span><span><i style="background:var(--part)"></i>Partial</span><span><i style="background:var(--bad)"></i>Wrong</span><span>▲▼ Higher / lower</span></div>
      <ul style="color:var(--muted);font-size:14px;line-height:1.5;padding-left:18px">${rows}</ul>
      <p><b>😀 Emoji:</b> Guess the ${G.noun} from emoji. A new emoji is revealed after every wrong guess.</p>
      <p><b>📅 Daily</b> puzzles are the same for everyone and reset at 00:00 UTC. <b>♾️ Unlimited</b> lets you keep playing random ones.</p>
      <p style="color:var(--muted);font-size:13px">Hints unlock in Classic after ${G.hintAt?.[0] || 5} and ${G.hintAt?.[1] || 9} guesses.</p>`;
  }

  /* ---------- board ---------- */
  function go() {
    const u = new URL(location.href);
    u.searchParams.set("mode", mode);
    unlimited ? u.searchParams.set("play", "unlimited") : u.searchParams.delete("play");
    try { history.replaceState(null, "", u); } catch (e) {}
    load(); render();
  }

  function render() {
    document.querySelectorAll(".mode").forEach(b => {
      b.classList.toggle("active", b.dataset.mode === mode);
      const sv = store.get(`dd:${G.id}:${b.dataset.mode}:${dayKey()}`, null);
      b.querySelector(".done").textContent = sv && sv.won ? "✓" : "";
    });
    document.querySelectorAll("[data-p]").forEach(b => b.classList.toggle("active", (b.dataset.p === "unlimited") === unlimited));
    const t = byName[S.target];
    const board = $("#board");
    board.innerHTML = `
      <div class="card prompt">${mode === "classic" ? classicPrompt() : emojiPrompt(t)}</div>
      ${S.won ? winHTML(t) : `<div class="search"><form id="f" autocomplete="off"><input id="q" placeholder="Type a ${esc(G.noun)} name…" aria-label="Guess"><button class="go" id="goBtn">Guess</button></form><div class="suggest" id="sug" hidden></div></div>`}
      <div class="counter">${counterText()}</div>
      <div id="results"></div>
      ${unlimited ? "" : `<p class="yesterday">Yesterday's ${G.noun} was <b>${esc(dailyTarget(mode, -1).name)}</b></p>`}`;
    renderResults(false);
    if (!S.won) bindSearch();
    bindHints();
    if (S.won) startCountdown();
  }

  function classicPrompt() {
    const [h1, h2] = G.hintAt || [5, 9];
    const n = S.guesses.length, t = byName[S.target];
    const hint = (id, at, label, value) => {
      const open = S.hints[id] || S.won, ready = n >= at;
      return `<button class="hint ${open ? "open" : ready ? "ready" : ""}" data-hint="${id}" ${ready || S.won ? "" : "disabled"}>${label}${ready || S.won ? "" : ` · in ${at - n}`}</button>`;
    };
    const out = [];
    if (S.hints.h1 || S.won) out.push(`${esc(G.hint1Label || "Emoji clue")}: <b>${esc(G.hint1 ? G.hint1(t) : t.emojiList.slice(0, 2).join(" "))}</b>`);
    if (S.hints.h2 || S.won) out.push(`${esc(G.hint2Label || "First letter")}: <b>${esc(G.hint2 ? G.hint2(t) : t.name[0])}</b>`);
    return `<h2>Guess today's ${esc(G.topic === G.noun ? G.noun : G.topic + " " + G.noun)}!</h2><p>Type any ${esc(G.noun)} to begin.</p>
      <div class="hints">${hint("h1", h1, "💡 " + (G.hint1Label || "Emoji clue"))}${hint("h2", h2, "🔤 " + (G.hint2Label || "First letter"))}</div>
      ${out.length ? `<div class="hint-out">${out.join(" &nbsp;·&nbsp; ")}</div>` : ""}`;
  }
  function emojiPrompt(t) {
    const shown = S.won ? t.emojiList.length : Math.min(t.emojiList.length, S.guesses.length + 1);
    const letter = !S.won && S.guesses.length >= t.emojiList.length + 2;
    return `<h2>Which ${esc(G.noun)} is this?</h2><p>A new emoji appears after each wrong guess.</p>
      <div class="emoji-big">${t.emojiList.map((e, i) => i < shown ? `<span>${e}</span>` : `<span class="hidden">❓</span>`).join("")}</div>
      ${letter ? `<div class="hint-out">🔤 Starts with <b>${esc(t.name[0])}</b></div>` : ""}`;
  }
  function bindHints() {
    document.querySelectorAll("[data-hint]").forEach(b => b.onclick = () => { if (b.disabled) return; S.hints[b.dataset.hint] = true; persist(); render(); });
  }

  function renderResults(animateFirstOnly) {
    const box = $("#results"), t = byName[S.target];
    if (!S.guesses.length) { box.innerHTML = ""; return; }
    const list = [...S.guesses].reverse().map(n => byName[n]);
    if (mode === "emoji") {
      box.innerHTML = `<div class="glist">${list.map((g, i) => `<div class="gitem ${g.name === t.name ? "good" : "bad"}" style="${animateFirstOnly && i ? "animation:none" : ""}">${ava(g)}${esc(g.name)}</div>`).join("")}</div>`;
      return;
    }
    const cols = G.attrs.length + 1;
    let html = `<div class="gridwrap"><div class="grid" style="grid-template-columns:repeat(${cols},auto)"><div class="h">${esc(cap(G.noun))}</div>${G.attrs.map(a => `<div class="h">${esc(a.label)}</div>`).join("")}`;
    list.forEach((g, ri) => {
      const still = animateFirstOnly && ri > 0;
      html += `<div class="cell name" style="${still ? "animation:none" : ""}">${ava(g)}<span>${esc(g.name)}</span></div>`;
      G.attrs.forEach((a, ci) => {
        const c = compare(a, g, t);
        html += `<div class="cell ${c.r}" style="${still ? "animation:none" : `animation-delay:${(ci + 1) * 0.18}s`}">${c.arrow ? `<span class="arr">${c.arrow === "up" ? "▲" : "▼"}</span>` : ""}<span>${esc(fmt(a, g[a.key]))}</span></div>`;
      });
    });
    html += `</div></div><div class="legend"><span><i style="background:var(--good)"></i>Correct</span><span><i style="background:var(--part)"></i>Partial</span><span><i style="background:var(--bad)"></i>Wrong</span><span>▲ Higher / later</span><span>▼ Lower / earlier</span></div>`;
    box.innerHTML = html;
  }
  function counterText() {
    const parts = [unlimited ? "Unlimited" : `Daily #${dayNum()}`];
    if (S.guesses.length) parts.push(`${S.guesses.length} guess${S.guesses.length > 1 ? "es" : ""}`);
    return parts.join(" · ");
  }
  const cap = s => s[0].toUpperCase() + s.slice(1);

  /* ---------- search / autocomplete ---------- */
  function bindSearch() {
    const q = $("#q"), sug = $("#sug"), f = $("#f");
    let sel = 0, matches = [];
    const norm = s => s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]/g, "");
    function update() {
      const v = norm(q.value);
      if (!v) { sug.hidden = true; matches = []; return; }
      const used = new Set(S.guesses);
      matches = G.items.filter(i => !used.has(i.name)).map(i => {
        const keys = [i.name, ...i.aliases].map(norm);
        const words = [i.name, ...i.aliases].flatMap(n => n.split(/\s+/)).map(norm);
        const score = keys.some(k => k.startsWith(v)) ? 0 : words.some(w => w.startsWith(v)) ? 1 : keys.some(k => k.includes(v)) ? 2 : 9;
        return { i, score };
      }).filter(x => x.score < 9).sort((a, b) => a.score - b.score || a.i.name.localeCompare(b.i.name)).slice(0, 8).map(x => x.i);
      sel = 0;
      sug.innerHTML = matches.map((m, k) => `<div data-k="${k}" class="${k === 0 ? "sel" : ""}">${ava(m)}<span>${esc(m.name)}${m.aliases.length ? ` <small>${esc(m.aliases.join(", "))}</small>` : ""}</span></div>`).join("") || `<div style="cursor:default;color:var(--muted)">No match</div>`;
      sug.hidden = false;
    }
    q.addEventListener("input", update);
    q.addEventListener("keydown", e => {
      if (sug.hidden || !matches.length) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") {
        e.preventDefault(); sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + matches.length) % matches.length;
        sug.querySelectorAll("[data-k]").forEach((d, k) => d.classList.toggle("sel", k === sel));
      }
      if (e.key === "Escape") sug.hidden = true;
    });
    sug.addEventListener("mousedown", e => { const d = e.target.closest("[data-k]"); if (d) { e.preventDefault(); guess(matches[+d.dataset.k]); } });
    f.addEventListener("submit", e => { e.preventDefault(); if (matches.length) guess(matches[sel]); else if (q.value) toast(`No ${G.noun} found`); });
    q.addEventListener("blur", () => setTimeout(() => sug.hidden = true, 150));
    q.focus({ preventScroll: true });
  }

  function guess(item) {
    if (!item || S.won || S.guesses.includes(item.name)) return;
    S.guesses.push(item.name);
    if (item.name === S.target) { S.won = true; recordStats(); }
    persist();
    if (S.won) { render(); setTimeout(() => $(".win")?.scrollIntoView({ behavior: "smooth", block: "center" }), mode === "classic" ? 1500 : 300); }
    else {
      // keep the input, refresh prompt (hints/emoji) and results
      $(".prompt").innerHTML = mode === "classic" ? classicPrompt() : emojiPrompt(byName[S.target]);
      bindHints();
      $(".counter").textContent = counterText();
      renderResults(true);
      const q = $("#q"); q.value = ""; $("#sug").hidden = true; q.focus({ preventScroll: true });
    }
  }

  /* ---------- win / share ---------- */
  function winHTML(t) {
    const n = S.guesses.length;
    return `<div class="card win">
      <div style="font-size:40px">🎉</div><h2>You got it!</h2>
      <div class="ans">${ava(t, true)}${esc(t.name)}</div>
      <p style="color:var(--muted);margin:0">Solved in <b style="color:var(--text)">${n}</b> ${n === 1 ? "try — first shot!" : "tries"}</p>
      ${unlimited ? "" : `<p style="margin:14px 0 0;color:var(--muted)">Next puzzle in</p><div class="countdown" id="cd">--:--:--</div>`}
      <div class="btnrow">
        <button class="btn" id="share">📋 Share result</button>
        ${unlimited ? `<button class="btn ghost" id="again">♾️ Play again</button>` : `<button class="btn ghost" data-p="unlimited">♾️ Play unlimited</button>`}
        <button class="btn ghost" data-mode="${mode === "classic" ? "emoji" : "classic"}">Try ${mode === "classic" ? "😀 Emoji" : "🧩 Classic"} mode</button>
      </div></div>`;
  }
  function shareText() {
    const t = byName[S.target];
    const head = `${G.icon} ${D.name} · ${G.name} ${unlimited ? "Unlimited" : "#" + dayNum()} · ${mode === "classic" ? "Classic" : "Emoji"} — ${S.guesses.length} ${S.guesses.length === 1 ? "guess" : "guesses"}`;
    let body;
    if (mode === "classic") {
      const sq = { good: "🟩", part: "🟧", bad: "🟥" };
      const rows = S.guesses.map(n => G.attrs.map(a => { const c = compare(a, byName[n], t); return c.arrow ? (c.arrow === "up" ? "⬆️" : "⬇️") : sq[c.r]; }).join(""));
      body = rows.length > 6 ? [...rows.slice(0, 5), `…+${rows.length - 5} more`].join("\n") : rows.join("\n");
    } else body = S.guesses.map(n => n === t.name ? "🟩" : "🟥").join("");
    return `${head}\n${body}\n${location.origin + location.pathname}`;
  }
  document.addEventListener("click", e => {
    if (e.target.id === "share") {
      const txt = shareText();
      (navigator.clipboard ? navigator.clipboard.writeText(txt) : Promise.reject()).then(() => toast("Copied to clipboard!"), () => prompt("Copy your result:", txt));
    }
    if (e.target.id === "again") { S = newUnlimited(); persist(); render(); }
  });

  let cdTimer;
  function startCountdown() {
    clearInterval(cdTimer);
    const el = $("#cd"); if (!el) return;
    const tick = () => {
      const now = Date.now(), next = Math.ceil((now + 1) / DAY_MS) * DAY_MS, s = Math.floor((next - now) / 1000);
      el.textContent = [s / 3600, (s % 3600) / 60, s % 60].map(x => String(Math.floor(x)).padStart(2, "0")).join(":");
      if (s <= 0) location.reload();
    };
    tick(); cdTimer = setInterval(tick, 1000);
  }

  function renderStats() {
    const st = store.get(`dd:${G.id}:${mode}:stats`, { played: 0, wins: 0, streak: 0, max: 0, dist: {} });
    const keys = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10+"];
    const mx = Math.max(1, ...keys.map(k => st.dist[k] || 0));
    $("#statsBody").innerHTML = `<h3>${G.name} · ${mode === "classic" ? "Classic" : "Emoji"} stats</h3>
      <div class="stats"><div><b>${st.played}</b><span>Daily wins</span></div><div><b>${st.streak}</b><span>Current streak</span></div><div><b>${st.max}</b><span>Best streak</span></div><div><b>${avg(st.dist)}</b><span>Avg guesses</span></div></div>
      <h4 style="margin:14px 0 6px">Guess distribution</h4>
      <div class="dist">${keys.map(k => `<div><span style="width:28px">${k}</span><span class="bar" style="width:${8 + 88 * (st.dist[k] || 0) / mx}%">${st.dist[k] || 0}</span></div>`).join("")}</div>
      <p style="color:var(--muted);font-size:12px">Stats are saved in this browser only. Streaks count consecutive daily wins.</p>`;
  }
  const avg = d => { let s = 0, c = 0; for (const k in d) { s += (k === "10+" ? 10 : +k) * d[k]; c += d[k]; } return c ? (s / c).toFixed(1) : "–"; };

  let tt;
  function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("show"); clearTimeout(tt); tt = setTimeout(() => t.classList.remove("show"), 1800); }

  shell(); go();
})();
