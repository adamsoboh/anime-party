/* Anime Party accounts: stats panel (works for guests from this browser's saves), optional Google sign-in through
   Supabase, cross-device sync of Daily results and Endless bests, friends (code, invite link, username) and a
   friend leaderboard. Loaded after engine.js on game pages. */
(function () {
  "use strict";
  const CFG = window.AP_SUPABASE || null;            // {url, key} from config.js; without it the panel shows local stats only
  const G = window.GAME, GAMES = (window.DOJO && window.DOJO.games) || [];
  const ROOT = document.body.dataset.root || "./";
  const $ = (s, el = document) => el.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const today = () => window.AP_DAY(0), yesterday = () => window.AP_DAY(-1);
  const LS = {
    get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} },
    del(k) { try { localStorage.removeItem(k); } catch (e) {} }
  };
  const GAME_IDS = ["anime", "naruto", "onepiece", "lol", "pokemon"];
  const gameName = id => (GAMES.find(g => g.id === id) || {}).name || id;
  const gameIcon = id => (GAMES.find(g => g.id === id) || {}).icon || "";

  /* ---------------- local saves (this browser) ---------------- */
  // Finished Daily saves look like ap:<game>:dp<version>:<YYYY-MM-DD> with done = true.
  function localDays() {
    const best = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i), m = /^ap:(\w+):dp(\d+):(\d{4}-\d\d-\d\d)$/.exec(k || "");
      if (!m || !GAME_IDS.includes(m[1])) continue;
      const v = LS.get(k, null); if (!v || !v.done || !Array.isArray(v.results)) continue;
      const id = m[1] + "|" + m[3], ver = +m[2];
      if (!best[id] || best[id].ver < ver) best[id] = { game: m[1], day: m[3], score: v.results.reduce((t, r) => t + (r.pts || 0), 0), save: v, ver };
    }
    return Object.values(best);
  }
  const localEndless = g => LS.get(`ap:${g}:endlessBest`, 0) || 0;

  /* ---------------- stats from a list of {game, day, score} ---------------- */
  const addDays = (d, n) => { const t = new Date(d + "T12:00:00Z"); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  function statsFor(rows, g) {
    const r = rows.filter(x => x.game === g).sort((a, b) => a.day < b.day ? -1 : 1);
    const days = new Set(r.map(x => x.day));
    let cur = 0, d = days.has(today()) ? today() : yesterday();
    while (days.has(d)) { cur++; d = addDays(d, -1); }
    let bestRun = 0, run = 0, prev = null;
    for (const x of r) { run = prev && addDays(prev, 1) === x.day ? run + 1 : 1; bestRun = Math.max(bestRun, run); prev = x.day; }
    const scores = r.map(x => x.score);
    return { rows: r, played: r.length, streak: cur, bestStreak: bestRun, best: scores.length ? Math.max(...scores) : 0,
             avg: scores.length ? Math.round(scores.reduce((a, b) => a + b, 0) / scores.length) : 0 };
  }

  /* ---------------- Supabase (lazy) ---------------- */
  let sb = null, user = null, profile = null, remoteRows = null, remoteEndless = {};
  function loadLib() {
    return new Promise((res, rej) => {
      if (window.supabase) return res();
      const s = document.createElement("script"); s.src = ROOT + "assets/supabase.js"; s.onload = res; s.onerror = rej; document.head.appendChild(s);
    });
  }
  async function init() {
    if (!CFG) return;
    try { await loadLib(); } catch (e) { return; }
    sb = window.supabase.createClient(CFG.url, CFG.key, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: "pkce" } });
    sb.auth.onAuthStateChange((ev, session) => {
      const was = user && user.id; user = session ? session.user : null;
      if (user && user.id !== was) setTimeout(onSignedIn, 0);
      if (!user) { asking = 0; profile = null; remoteRows = null; remoteEndless = {}; }
      paintButton(); if (panelOpen()) paint();
    });
  }
  async function onSignedIn() {
    await loadProfile();
    await sync();
    const pend = LS.get("ap:pendingAdd", null);
    if (pend && profile && profile.username) { LS.del("ap:pendingAdd"); addFriend(pend, true); }

    paintButton(); if (panelOpen()) paint();
    fillFriendsToday(); loadAsks();
  }
  async function loadProfile() {
    const { data } = await sb.from("profiles").select("id, username, friend_code, display_name, avatar_kind, avatar_value, avatar_bg").eq("id", user.id).maybeSingle();
    profile = data || null;
  }
  // Upload this browser's finished Dailies and Endless bests, then pull everything back
  async function sync() {
    if (!user) return;
    const mine = localDays().map(x => ({ user_id: user.id, game: x.game, day: x.day, score: Math.min(800, x.score), save: x.save }));
    for (let i = 0; i < mine.length; i += 100)
      await sb.from("daily_scores").upsert(mine.slice(i, i + 100), { onConflict: "user_id,game,day", ignoreDuplicates: true });
    const eb = GAME_IDS.map(g => ({ user_id: user.id, game: g, best: localEndless(g) })).filter(x => x.best > 0);
    if (eb.length) await sb.from("endless_best").upsert(eb, { onConflict: "user_id,game" });
    const { data: rows } = await sb.from("daily_scores").select("game, day, score").eq("user_id", user.id).order("day", { ascending: false }).limit(5000);
    remoteRows = rows || [];
    const { data: ebs } = await sb.from("endless_best").select("game, best").eq("user_id", user.id);
    remoteEndless = {}; (ebs || []).forEach(x => { remoteEndless[x.game] = x.best; if (x.best > localEndless(x.game)) LS.set(`ap:${x.game}:endlessBest`, x.best); });
    // Finished today on another device? Show that result here instead of a fresh game.
    if (G && window.AP_DKEY) {
      const key = window.AP_DKEY(today()), local = LS.get(key, null);
      if (!(local && local.done) && remoteRows.some(r => r.game === G.id && r.day === today())) {
        const { data } = await sb.from("daily_scores").select("save").eq("user_id", user.id).eq("game", G.id).eq("day", today()).maybeSingle();
        if (data && data.save && data.save.done) { LS.set(key, data.save); window.dispatchEvent(new Event("ap:sync")); }
      }
    }
  }
  window.addEventListener("ap:daily", async e => {
    const d = e.detail; if (!sb || !user) return;
    await sb.from("daily_scores").upsert([{ user_id: user.id, game: d.game, day: d.day, score: Math.min(800, d.score), save: d.save }], { onConflict: "user_id,game,day", ignoreDuplicates: true });
    if (remoteRows && !remoteRows.some(r => r.game === d.game && r.day === d.day)) remoteRows.unshift({ game: d.game, day: d.day, score: d.score });
    fillFriendsToday();
  });
  window.addEventListener("ap:endless", e => {
    const d = e.detail; if (!sb || !user) return;
    sb.from("endless_best").upsert([{ user_id: user.id, game: d.game, best: d.score }], { onConflict: "user_id,game" });
    remoteEndless[d.game] = Math.max(remoteEndless[d.game] || 0, d.score);
  });

  /* ---------------- friends ---------------- */
  const errText = e => (e && (e.message || e.error_description)) || "Something went wrong";
  async function addFriend(who, quiet) {
    if (!sb || !user) { LS.set("ap:pendingAdd", who); return open("friends"); }
    const { data, error } = await sb.rpc("dolled_friend_request", { who });
    toast(error ? errText(error) : data.status === "friends" ? `You and ${data.name} are now friends 🎉` : data.status === "already" ? `You're already friends with ${data.name}` : `Friend request sent to ${data.name} 💌`);
    if (!error) { leaderCache = {}; if (panelOpen()) paint(); fillFriendsToday(); }
    return !error;
  }
  // a dot on the account button when someone is waiting for an answer
  let asking = 0;
  async function loadAsks() {
    if (!sb || !user) return;
    const { data, error } = await sb.rpc("dolled_friend_requests");
    if (!error && data) { asking = (data.incoming || []).length; paintButton(); }
  }
  setInterval(() => { if (document.visibilityState === "visible") loadAsks(); }, 60000);
  let leaderCache = {};
  async function leaderboard(g) {
    if (leaderCache[g]) return leaderCache[g];
    const { data, error } = await sb.rpc("leaderboard", { g, d: today() });
    if (error) return [];
    return (leaderCache[g] = data || []);
  }
  async function friendList() {
    const { data: fr } = await sb.from("friendships").select("friend_id").eq("user_id", user.id);
    const ids = (fr || []).map(x => x.friend_id); if (!ids.length) return [];
    const { data } = await sb.from("profiles").select("username, friend_code").in("id", ids);
    return (data || []).sort((a, b) => (a.username || "").localeCompare(b.username || ""));
  }
  const inviteLink = () => `${location.origin}${location.pathname}?add=${profile.friend_code}`;

  /* ---------------- UI ---------------- */
  let tab = "stats", gsel = G ? G.id : "anime";
  const panelOpen = () => { const m = $("#mAcct"); return m && m.classList.contains("open"); };
  function ensureModal() {
    if ($("#mAcct")) return;
    const m = document.createElement("div"); m.className = "modal"; m.id = "mAcct";
    m.innerHTML = `<div class="card acct"><button class="iconbtn x" data-close>✕</button><div id="acctBody"></div></div>`;
    document.body.appendChild(m);
    m.addEventListener("click", e => { if (e.target === m || e.target.closest("[data-close]")) m.classList.remove("open"); });
    m.addEventListener("click", onClick); m.addEventListener("input", onInput); m.addEventListener("submit", onSubmit);
  }
  // the full profile lives on its own page now
  function open(t) { location.href = ROOT + "account/?g=" + (G ? G.id : "") + (t === "friends" ? "#friends" : ""); }
  function paintButton() {
    const b = $("#btnAcct"); if (!b) return;
    const pic = user && user.user_metadata && (user.user_metadata.avatar_url || user.user_metadata.picture);
    b.innerHTML = profile && window.AP_AVATARS ? `<span class="hav">${window.AP_AVATARS.html(profile)}</span>` : pic ? `<img src="${esc(pic)}" alt="" referrerpolicy="no-referrer">` : "👤";
    b.title = asking ? "You have a friend request" : user ? "Your stats and friends" : "Your stats (sign in to sync and add friends)";
    b.classList.toggle("new", asking > 0);
  }
  function rowsFor() {
    const map = {};
    localDays().forEach(x => { map[x.game + x.day] = x; });
    (remoteRows || []).forEach(x => { if (!map[x.game + x.day]) map[x.game + x.day] = x; });
    return Object.values(map);
  }
  function chart(rows) {
    const last = []; for (let i = 29; i >= 0; i--) last.push(addDays(today(), -i));
    const by = {}; rows.forEach(r => by[r.day] = r.score);
    const W = 300, H = 70, bw = W / 30;
    const bars = last.map((d, i) => { const v = by[d]; if (v == null) return `<rect x="${i * bw + 1}" y="${H - 2}" width="${bw - 2}" height="2" fill="var(--muted)" opacity=".35"><title>${d}: not played</title></rect>`;
      const h = Math.max(3, Math.round(v / 800 * (H - 4))); return `<rect x="${i * bw + 1}" y="${H - h}" width="${bw - 2}" height="${h}" rx="1.5" fill="var(--accent,#ff6b6b)"><title>${d}: ${v} pts</title></rect>`; }).join("");
    return `<svg class="hist" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Daily scores for the last 30 days">${bars}</svg><div class="histlab"><span>30 days ago</span><span>today</span></div>`;
  }
  function gamePicker() {
    return `<div class="gpick">${GAME_IDS.map(g => `<button class="${g === gsel ? "on" : ""}" data-g="${g}">${gameIcon(g)} ${esc(gameName(g))}</button>`).join("")}</div>`;
  }
  function statsHTML() {
    const s = statsFor(rowsFor(), gsel), eb = Math.max(localEndless(gsel), remoteEndless[gsel] || 0);
    const tiles = [["🔥", s.streak, "Current streak"], ["🏆", s.bestStreak, "Best streak"], ["⭐", s.best, "Best Daily score"], ["📅", s.played, "Dailies played"], ["📊", s.avg, "Average score"], ["♾️", eb, "Endless best"]];
    const recent = s.rows.slice(-10).reverse();
    return `${gamePicker()}<div class="stiles">${tiles.map(t => `<div><span>${t[0]}</span><b>${t[1]}</b><small>${t[2]}</small></div>`).join("")}</div>
      <h4>Last 30 days</h4>${chart(s.rows)}
      <h4>Recent Dailies</h4>${recent.length ? `<ul class="recent">${recent.map(r => `<li><span>${r.day}</span><b>${r.score} pts</b></li>`).join("")}</ul>` : `<p class="muted">No Dailies finished yet for ${esc(gameName(gsel))}.</p>`}
      ${!user ? `<p class="muted small">These stats are saved in this browser only.${CFG ? " Sign in to keep them on every device." : ""}</p>` : ""}`;
  }
  function signInHTML(why) {
    if (!CFG) return `<p class="muted">Accounts are coming soon.</p>`;
    return `<div class="signin"><p>${why}</p><button class="btn gbtn" data-act="google"><svg viewBox="0 0 48 48" width="20" height="20" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg> Sign in with Google</button>
      <p class="muted small">Optional. Your scores from this browser come with you.</p></div>`;
  }
  function usernameHTML() {
    return `<form class="uname" data-form="uname"><h3>Pick a username</h3><p class="muted">Friends can find you by it. 3 to 20 characters: letters, numbers and _.</p>
      <div class="addrow"><input name="u" maxlength="20" autocomplete="off" placeholder="e.g. hokage_fan" value="${esc((user.email || "").split("@")[0].toLowerCase().replace(/[^a-z0-9_]/g, "").slice(0, 20))}"><button class="btn">Save</button></div><p class="err" id="unErr"></p></form>`;
  }
  async function friendsHTML() {
    if (!user) return signInHTML("Sign in to add friends and see a friend leaderboard.");
    if (!profile || !profile.username) return usernameHTML();
    const [lb, fl] = await Promise.all([leaderboard(gsel), friendList()]);
    const pend = LS.get("ap:pendingAdd", null);
    return `<div class="me"><b>@${esc(profile.username)}</b> · friend code <code>${esc(profile.friend_code)}</code>
        <div class="btnrow"><button class="btn ghost sm" data-act="copycode">Copy code</button><button class="btn ghost sm" data-act="copylink">Copy invite link</button></div></div>
      <form class="addfr" data-form="add"><div class="addrow"><input name="who" autocomplete="off" placeholder="Friend code or username" value="${esc(pend || "")}"><button class="btn">Add</button></div><div class="sugg" id="sugg"></div></form>
      ${gamePicker()}
      <h4>Today's ${esc(gameName(gsel))} Daily</h4>${lbTable(lb)}
      <h4>Friends (${fl.length})</h4>${fl.length ? `<ul class="frlist">${fl.map(f => `<li><span>@${esc(f.username || f.friend_code)}</span><button class="linkbtn" data-rm="${esc(f.username || f.friend_code)}">Remove</button></li>`).join("")}</ul>` : `<p class="muted">No friends yet. Share your code or invite link.</p>`}
      <p class="muted small"><button class="linkbtn" data-act="signout">Sign out</button></p>`;
  }
  function lbTable(lb, compact) {
    if (!lb || !lb.length) return `<p class="muted">Nobody to compare with yet.</p>`;
    return `<table class="lb"><thead><tr><th></th><th>Player</th><th>Today</th>${compact ? "" : "<th>Best</th><th>🔥</th><th>♾️</th>"}</tr></thead><tbody>${lb.map((r, i) =>
      `<tr class="${r.me ? "me" : ""}"><td>${r.score != null ? i + 1 : ""}</td><td><a class="lbp" href="${ROOT}account/?u=${encodeURIComponent(r.username)}">${window.AP_AVATARS ? `<span class="mav">${window.AP_AVATARS.html(r)}</span>` : ""}<span>${esc(r.display_name || "@" + r.username)}${r.tags && r.tags.length ? " " + r.tags.slice(0, 2).map(t => t.emoji ? esc(t.emoji) : "").join("") : ""}</span></a></td><td>${r.score != null ? `<b>${r.score}</b>` : `<span class="muted">not yet</span>`}</td>${compact ? "" : `<td>${r.best ?? "–"}</td><td>${r.streak || 0}</td><td>${r.endless ?? "–"}</td>`}</tr>`).join("")}</tbody></table>`;
  }
  async function paint() {
    const body = $("#acctBody"); if (!body) return;
    const head = `<h2>${user && profile && profile.username ? `@${esc(profile.username)}` : "Your Anime Party"}</h2>
      <div class="atabs"><button class="${tab === "stats" ? "on" : ""}" data-tab2="stats">📈 Stats</button><button class="${tab === "friends" ? "on" : ""}" data-tab2="friends">👥 Friends</button></div>`;
    if (tab === "stats") { body.innerHTML = head + statsHTML() + (!user && CFG ? signInHTML("Sign in with Google to save your streaks on every device and compete with friends.") : ""); return; }
    body.innerHTML = head + `<p class="muted">Loading…</p>`;
    const html = await friendsHTML(); if (tab === "friends") body.innerHTML = head + html;
  }
  async function onClick(e) {
    const t = e.target.closest("button"); if (!t) return;
    if (t.dataset.tab2) { tab = t.dataset.tab2; return paint(); }
    if (t.dataset.g) { gsel = t.dataset.g; return paint(); }
    if (t.dataset.rm) { if (!confirmRemove(t)) return; await sb.rpc("remove_friend", { who: t.dataset.rm }); leaderCache = {}; return paint(); }
    if (t.dataset.pick) { const f = $("[data-form=add] input"); f.value = t.dataset.pick; $("#sugg").innerHTML = ""; return; }
    const a = t.dataset.act;
    if (a === "google") { t.disabled = true; await sb.auth.signInWithOAuth({ provider: "google", options: { redirectTo: location.origin + location.pathname + location.search } }); }
    if (a === "signout") { await sb.auth.signOut(); tab = "stats"; paint(); }
    if (a === "copycode") copy(profile.friend_code, "Friend code copied");
    if (a === "copylink") copy(inviteLink(), "Invite link copied");
  }
  // two-step remove (no browser dialogs)
  function confirmRemove(btn) { if (btn.dataset.sure) return true; btn.dataset.sure = 1; btn.textContent = "Tap again to remove"; return false; }
  let sT;
  function onInput(e) {
    if (!e.target.matches("[data-form=add] input")) return;
    clearTimeout(sT); const q = e.target.value.trim();
    if (q.length < 2 || /^[A-Z2-9]{8}$/.test(q)) { $("#sugg").innerHTML = ""; return; }
    sT = setTimeout(async () => {
      const { data } = await sb.rpc("search_users", { q });
      const el = $("#sugg"); if (el) el.innerHTML = (data || []).map(r => `<button type="button" data-pick="${esc(r.username)}">@${esc(r.username)}</button>`).join("");
    }, 250);
  }
  async function onSubmit(e) {
    e.preventDefault(); const f = e.target;
    if (f.dataset.form === "add") { const who = f.who.value.trim(); if (!who) return; LS.del("ap:pendingAdd"); if (await addFriend(who)) f.who.value = ""; }
    if (f.dataset.form === "uname") {
      const u = f.u.value.trim().toLowerCase(), err = $("#unErr");
      if (!/^[a-z0-9_]{3,20}$/.test(u)) { err.textContent = "Use 3 to 20 letters, numbers or _."; return; }
      const { error } = await sb.rpc("set_username", { u });
      if (error) { err.textContent = errText(error); return; }
      await loadProfile(); paintButton();
      const pend = LS.get("ap:pendingAdd", null); if (pend) { LS.del("ap:pendingAdd"); await addFriend(pend); }
      paint(); fillFriendsToday();
    }
  }
  function copy(text, msg) { try { navigator.clipboard.writeText(text).then(() => toast(msg), () => toast(text)); } catch (e) { toast(text); } }
  function toast(msg) { const t = $("#toast"); if (!t) return; t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2600); }

  // friend leaderboard on the Daily results screen
  async function fillFriendsToday() {
    const el = $("#friendsToday"); if (!el || !G) return;
    if (!CFG) return;
    if (!user) { el.innerHTML = `<div class="ftoday"><h4>Friends today</h4><p class="muted">Sign in to compare today's score with friends. <button class="linkbtn" data-open-acct="friends">Sign in</button></p></div>`; return; }
    if (!profile || !profile.username) { el.innerHTML = `<div class="ftoday"><p class="muted"><button class="linkbtn" data-open-acct="friends">Pick a username</button> to add friends.</p></div>`; return; }
    leaderCache[G.id] = null;
    const lb = await leaderboard(G.id);
    el.innerHTML = `<div class="ftoday"><h4>Friends today</h4>${lb.length > 1 ? lbTable(lb, true) : `<p class="muted">Add friends to see their scores here. <button class="linkbtn" data-open-acct="friends">Add friends</button></p>`}</div>`;
  }
  window.addEventListener("ap:summary", fillFriendsToday);
  document.addEventListener("click", e => {
    const o = e.target.closest("[data-open-acct]"); if (o) { e.preventDefault(); open(o.dataset.openAcct); }
    if (e.target.closest("#btnAcct")) open(asking ? "friends" : "");
  });

  // invite link: ?add=CODE
  const qs = new URLSearchParams(location.search), inv = qs.get("add");
  if (inv) {
    LS.set("ap:pendingAdd", inv.toUpperCase().replace(/[^A-Z0-9_]/g, ""));
    qs.delete("add"); history.replaceState(null, "", location.pathname + (qs.toString() ? "?" + qs : "") + location.hash);
    location.replace(ROOT + "account/?add=" + encodeURIComponent(inv));
  }
  // answer reports: one per device per answer; the database adds the username itself
  async function report(r) {
    let dev = localStorage.getItem("ap:device");
    if (!dev) { dev = (crypto.randomUUID ? crypto.randomUUID() : String(Math.random()).slice(2) + Date.now()); localStorage.setItem("ap:device", dev); }
    const row = { ...r, device: dev.slice(0, 64) };
    try {
      if (sb) { const { error } = await sb.from("answer_reports").insert(row); return !error || error.code === "23505"; }
      if (!CFG) return false;
      const res = await fetch(CFG.url + "/rest/v1/answer_reports", { method: "POST", headers: { apikey: CFG.key, "Content-Type": "application/json", Prefer: "return=minimal" }, body: JSON.stringify(row) });
      return res.ok || res.status === 409;
    } catch (e) { return false; }
  }
  window.AP_ACCOUNT = { open, statsFor, localDays, report };
  paintButton(); init();
})();
