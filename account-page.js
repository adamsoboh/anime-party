/* My Anime Party (/account/): player card, per-game stats, score history, friends and friend leaderboard.
   Works for guests from this browser's saves; Google sign-in (Supabase) syncs everything across devices. */
(function () {
  "use strict";
  const CFG = window.AP_SUPABASE || null, D = window.DOJO, GAMES = D.games;
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
               set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }, del(k) { try { localStorage.removeItem(k); } catch (e) {} } };
  const IDS = GAMES.map(g => g.id), G = id => GAMES.find(g => g.id === id) || {};
  const today = () => window.AP_DAY(0), yesterday = () => window.AP_DAY(-1);
  const addDays = (d, n) => { const t = new Date(d + "T12:00:00Z"); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  const qs = new URLSearchParams(location.search);
  let gsel = IDS.includes(qs.get("g")) ? qs.get("g") : (LS.get("ap:lastGame", null) || IDS[0]);

  /* ---------- this browser's saves ---------- */
  function localDays() {
    const best = {};
    for (let i = 0; i < localStorage.length; i++) {
      const k = localStorage.key(i), m = /^ap:(\w+):dp(\d+):(\d{4}-\d\d-\d\d)$/.exec(k || "");
      if (!m || !IDS.includes(m[1])) continue;
      const v = LS.get(k, null); if (!v || !v.done || !Array.isArray(v.results)) continue;
      const id = m[1] + "|" + m[3], ver = +m[2];
      if (!best[id] || best[id].ver < ver) best[id] = { game: m[1], day: m[3], score: v.results.reduce((t, r) => t + (r.pts || 0), 0), save: v, ver };
    }
    return Object.values(best);
  }
  const localEndless = g => LS.get(`ap:${g}:endlessBest`, 0) || 0;

  /* ---------- state ---------- */
  let sb = null, user = null, profile = null, remote = null, remoteEndless = {}, syncedAt = null, lbCache = {}, friends = null;
  function allRows() {
    const map = {};
    localDays().forEach(x => { map[x.game + x.day] = x; });
    (remote || []).forEach(x => { if (!map[x.game + x.day]) map[x.game + x.day] = x; });
    return Object.values(map);
  }
  function statsFor(rows, g) {
    const r = rows.filter(x => x.game === g).sort((a, b) => a.day < b.day ? -1 : 1), days = new Set(r.map(x => x.day));
    let cur = 0, d = days.has(today()) ? today() : yesterday();
    while (days.has(d)) { cur++; d = addDays(d, -1); }
    let bestRun = 0, run = 0, prev = null;
    for (const x of r) { run = prev && addDays(prev, 1) === x.day ? run + 1 : 1; bestRun = Math.max(bestRun, run); prev = x.day; }
    const sc = r.map(x => x.score);
    return { rows: r, played: r.length, streak: cur, bestStreak: bestRun, best: sc.length ? Math.max(...sc) : 0,
             avg: sc.length ? Math.round(sc.reduce((a, b) => a + b, 0) / sc.length) : 0, today: r.find(x => x.day === today()) };
  }
  const endlessBest = g => Math.max(localEndless(g), remoteEndless[g] || 0);
  const RANKS = [[0, "New recruit"], [1, "Rookie"], [3, "Regular"], [7, "Veteran"], [14, "Elite"], [30, "Legend"], [60, "Mythic"]];
  function rankTitle(rows) { const b = Math.max(0, ...IDS.map(g => statsFor(rows, g).bestStreak)); return RANKS.filter(r => b >= r[0]).pop()[1]; }

  /* ---------- Supabase ---------- */
  async function init() {
    if (CFG && window.supabase) {
      sb = window.supabase.createClient(CFG.url, CFG.key, { auth: { persistSession: true, autoRefreshToken: true, detectSessionInUrl: true, flowType: "pkce" } });
      sb.auth.onAuthStateChange((ev, s) => {
        const was = user && user.id; user = s ? s.user : null;
        if (user && user.id !== was) setTimeout(afterSignIn, 0);
        if (!user) { profile = null; remote = null; remoteEndless = {}; friends = null; lbCache = {}; render(); }
      });
      const { data } = await sb.auth.getSession();
      if (!data || !data.session) render();
    } else render();
  }
  async function afterSignIn() {
    await loadProfile(); render();
    await sync();
    const pend = LS.get("ap:pendingAdd", null);
    if (pend && profile && profile.username) { LS.del("ap:pendingAdd"); await addFriend(pend); }
    render();
  }
  async function loadProfile() {
    const { data } = await sb.from("profiles").select("id, username, friend_code").eq("id", user.id).maybeSingle();
    profile = data || null;
  }
  async function sync() {
    if (!user) return;
    const mine = localDays().map(x => ({ user_id: user.id, game: x.game, day: x.day, score: Math.min(800, x.score), save: x.save }));
    for (let i = 0; i < mine.length; i += 100) await sb.from("daily_scores").upsert(mine.slice(i, i + 100), { onConflict: "user_id,game,day", ignoreDuplicates: true });
    const eb = IDS.map(g => ({ user_id: user.id, game: g, best: localEndless(g) })).filter(x => x.best > 0);
    if (eb.length) await sb.from("endless_best").upsert(eb, { onConflict: "user_id,game" });
    const { data: rows } = await sb.from("daily_scores").select("game, day, score").eq("user_id", user.id).order("day", { ascending: false }).limit(5000);
    remote = rows || [];
    const { data: ebs } = await sb.from("endless_best").select("game, best").eq("user_id", user.id);
    remoteEndless = {}; (ebs || []).forEach(x => { remoteEndless[x.game] = x.best; if (x.best > localEndless(x.game)) LS.set(`ap:${x.game}:endlessBest`, x.best); });
    syncedAt = new Date(); lbCache = {}; friends = null;
  }
  const errText = e => (e && (e.message || e.error_description)) || "Something went wrong";
  async function addFriend(who) {
    if (!user) { LS.set("ap:pendingAdd", who); toast("Sign in to add friends"); return false; }
    const { data, error } = await sb.rpc("add_friend", { who });
    toast(error ? errText(error) : `Added @${data} as a friend 🎉`);
    if (!error) { lbCache = {}; friends = null; render(); }
    return !error;
  }
  async function leaderboard(g) {
    if (lbCache[g]) return lbCache[g];
    const { data } = await sb.rpc("leaderboard", { g, d: today() }); return (lbCache[g] = data || []);
  }
  async function friendList() {
    if (friends) return friends;
    const { data: fr } = await sb.from("friendships").select("friend_id").eq("user_id", user.id);
    const ids = (fr || []).map(x => x.friend_id); if (!ids.length) return (friends = []);
    const { data } = await sb.from("profiles").select("username, friend_code").in("id", ids);
    return (friends = (data || []).sort((a, b) => (a.username || "").localeCompare(b.username || "")));
  }
  const inviteLink = () => `${location.origin}/account/?add=${profile.friend_code}`;

  /* ---------- views ---------- */
  const GOOGLE = `<svg viewBox="0 0 48 48" width="22" height="22" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>`;
  function cardHTML(rows) {
    if (!user) return `<section class="panel pcard"><div class="avatar">🙂</div><div class="who"><div class="name">Guest player</div><span class="title">${esc(rankTitle(rows))}</span>
        <div class="meta">Scores below are saved in this browser only.</div></div>
        <div class="side">${CFG ? `<div class="gsi"></div>` : `<span class="muted">Accounts coming soon</span>`}</div></section>`;
    const pic = user.user_metadata && (user.user_metadata.avatar_url || user.user_metadata.picture);
    if (!profile || !profile.username) return `<section class="panel"><span class="tag">Almost there</span><h2>Pick a username</h2><p class="lead">Friends find you by it. 3 to 20 letters, numbers or _.</p>
        <form data-form="uname" class="field"><input name="u" maxlength="20" autocomplete="off" placeholder="e.g. hokage_fan" value="${esc((user.email || "").split("@")[0].toLowerCase().replace(/[^a-z0-9_]/g, "").slice(0, 20))}"><button class="btn">Save username</button></form><p class="err" id="unErr"></p></section>`;
    return `<section class="panel pcard"><div class="avatar">${pic ? `<img src="${esc(pic)}" alt="" referrerpolicy="no-referrer">` : "😎"}</div>
      <div class="who"><div class="name">@${esc(profile.username)}</div><span class="title">${esc(rankTitle(rows))}</span>
        <div class="meta">${esc(user.email || "")}${syncedAt ? ` · synced ${syncedAt.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}` : " · syncing…"}</div></div>
      <div class="side"><span class="code" title="Your friend code">🎫 ${esc(profile.friend_code)}</span>
        <div class="row"><button class="btn sm sun" data-act="copylink">Copy invite link</button><button class="btn sm ghost" data-act="sync">Sync now</button></div></div></section>`;
  }
  function chips() { return `<div class="chips">${GAMES.map(g => `<button class="chip ${g.id === gsel ? "on" : ""}" data-g="${g.id}">${g.icon} ${esc(g.name)}</button>`).join("")}</div>`; }
  function chart(rows) {
    const last = []; for (let i = 29; i >= 0; i--) last.push(addDays(today(), -i));
    const by = {}; rows.forEach(r => by[r.day] = r.score);
    const W = 300, H = 100, bw = W / 30;
    const bars = last.map((d, i) => { const v = by[d];
      if (v == null) return `<rect x="${i * bw + 1.5}" y="${H - 3}" width="${bw - 3}" height="3" rx="1.5" fill="#231a33" opacity=".15"><title>${d}: not played</title></rect>`;
      const h = Math.max(6, Math.round(v / 800 * (H - 6)));
      return `<rect x="${i * bw + 1.5}" y="${H - h}" width="${bw - 3}" height="${h}" rx="2" fill="${d === today() ? "#ffd166" : "#ff5c8a"}" stroke="#231a33" stroke-width="1"><title>${d}: ${v} pts</title></rect>`; }).join("");
    return `<div class="chart"><svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Daily scores, last 30 days">${bars}</svg><div class="lab"><span>30 days ago</span><span>today</span></div></div>`;
  }
  function recordHTML(rows) {
    const s = statsFor(rows, gsel), g = G(gsel);
    const tiles = [["🔥 Current streak", s.streak], ["🏆 Best streak", s.bestStreak], ["⭐ Best Daily", s.best], ["📅 Dailies played", s.played], ["📊 Average", s.avg], ["♾️ Endless best", endlessBest(gsel)]];
    const recent = s.rows.slice(-8).reverse();
    return `<section class="panel"><span class="tag">Daily record</span><h2>${g.icon} ${esc(g.name)}</h2><p class="lead">${s.today ? `Today: <b>${s.today.score} pts</b>. Nice!` : `Today's Daily is waiting. <a href="../${g.path}">Play now →</a>`}</p>
      ${chips()}<div class="tiles">${tiles.map(t => `<div class="tile"><div class="k">${t[0]}</div><div class="v">${t[1]}</div></div>`).join("")}</div>
      <h3 class="sec">Last 30 days</h3>${chart(s.rows)}
      <h3 class="sec">Recent Dailies</h3>${recent.length ? `<ul class="list">${recent.map(r => `<li><span>${new Date(r.day + "T12:00:00").toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" })}</span><span class="pts">${r.score}</span></li>`).join("")}</ul>` : `<p class="muted">No Dailies finished yet. Your first one starts a streak!</p>`}
      <p class="note">Streaks count Dailies on back-to-back days. A new Daily starts at midnight Eastern.</p></section>`;
  }
  function allGamesHTML(rows) {
    return `<section class="panel"><span class="tag">Every game</span><h2>All your games</h2><p class="lead">Tap a game to see its record.</p><ul class="list">${GAMES.map(g => { const s = statsFor(rows, g.id);
      return `<li class="gamerow"><button class="linkbtn g" data-g="${g.id}" style="text-decoration:none;color:inherit"><span class="ico">${g.icon}</span><span>${esc(g.name)}<br><span class="mini">${s.played} played · best ${s.best} · 🔥 ${s.streak}</span></span></button>
        <a class="btn sm ${s.today ? "ghost" : ""}" href="../${g.path}">${s.today ? "Done ✓" : "Play"}</a></li>`; }).join("")}</ul></section>`;
  }
  async function friendsHTML() {
    if (!user) return `<section class="panel" id="friends"><span class="tag">Friends</span><h2>Play with friends</h2><div class="signin"><p>Sign in to add friends by code, invite link or username, and see who scored highest on today's Daily.</p>${CFG ? `<div class="gsi"></div>` : ""}</div></section>`;
    if (!profile || !profile.username) return "";
    const [lb, fl] = await Promise.all([leaderboard(gsel), friendList()]);
    let rank = 0;
    const rowsH = lb.map(r => { const rk = r.score != null ? ++rank : null;
      return `<tr class="${r.me ? "me" : ""} ${rk && rk <= 3 ? "r" + rk : ""}"><td>${rk || "–"}</td><td>@${esc(r.username)}${r.me ? " (you)" : ""}</td><td class="score">${r.score != null ? r.score : `<span class="muted" style="font-family:Nunito;font-size:14px">not yet</span>`}</td><td class="num">${r.best ?? "–"}</td><td class="num">🔥 ${r.streak || 0}</td><td class="num">${r.endless ?? "–"}</td></tr>`; }).join("");
    const pend = LS.get("ap:pendingAdd", null);
    return `<section class="panel" id="friends"><span class="tag">Friends</span><h2>Friend leaderboard</h2><p class="lead">Today's ${esc(G(gsel).name)} Daily. Ranks show once a friend finishes.</p>
      ${chips()}
      ${lb.length > 1 ? `<div class="lbwrap"><table class="lb"><thead><tr><th>#</th><th>Player</th><th>Today</th><th class="num">Best</th><th class="num">Streak</th><th class="num">Endless</th></tr></thead><tbody>${rowsH}</tbody></table></div>` : `<p class="muted">No friends yet. Add one below and you'll both show up here.</p>`}
      <h3 class="sec">Add a friend</h3>
      <form data-form="add" class="field"><input name="who" autocomplete="off" placeholder="Friend code or @username" value="${esc(pend || "")}"><button class="btn mint">Add friend</button></form><div class="sugg" id="sugg"></div>
      <div class="row" style="margin-top:14px"><button class="btn sm sun" data-act="copylink">Copy invite link</button><button class="btn sm ghost" data-act="copycode">Copy code ${esc(profile.friend_code)}</button></div>
      <h3 class="sec">Your friends (${fl.length})</h3>${fl.length ? `<ul class="list">${fl.map(f => `<li><span>@${esc(f.username || f.friend_code)}</span><button class="linkbtn" data-rm="${esc(f.username || f.friend_code)}">Remove</button></li>`).join("")}</ul>` : `<p class="muted">Share your invite link to get started.</p>`}
    </section>`;
  }
  function footHTML() {
    if (!user) return "";
    return `<section class="panel"><span class="tag">Account</span><h2>Account</h2><p class="lead">Finished Dailies and Endless bests sync. Games in progress stay on the device you're playing on.</p>
      <div class="row"><button class="btn ghost" data-act="signout">Sign out</button><button class="btn ghost" data-act="delete">Delete my account</button></div><p class="err" id="delErr"></p></section>`;
  }
  let renderN = 0;
  async function render() {
    const n = ++renderN, rows = allRows();
    const top = cardHTML(rows), rec = recordHTML(rows), all = allGamesHTML(rows), ft = footHTML();
    $("#root").innerHTML = top + `<div id="fr"></div>` + rec + all + ft;
    const fh = await friendsHTML(); if (n === renderN && $("#fr")) $("#fr").outerHTML = fh;
    mountGoogle();
    if (location.hash === "#friends" && $("#friends")) { $("#friends").scrollIntoView({ block: "start" }); history.replaceState(null, "", location.pathname + location.search); }
  }

  /* ---------- Google sign-in on this page (no redirect through another site) ---------- */
  let gsiReady = null, rawNonce = null;
  const sha256 = async s => Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)))).map(b => b.toString(16).padStart(2, "0")).join("");
  function loadGsi() {
    if (gsiReady) return gsiReady;
    return (gsiReady = new Promise((res, rej) => { const s = document.createElement("script"); s.src = "https://accounts.google.com/gsi/client"; s.async = true; s.onload = res; s.onerror = rej; document.head.appendChild(s); }));
  }
  async function mountGoogle() {
    const boxes = document.querySelectorAll(".gsi"); if (!boxes.length || !window.AP_GOOGLE_CLIENT || !sb) return;
    try { await loadGsi(); } catch (e) { boxes.forEach(b => b.innerHTML = `<button class="btn google" data-act="google">${GOOGLE} Sign in with Google</button>`); return; }
    rawNonce = rawNonce || Array.from(crypto.getRandomValues(new Uint8Array(16))).map(b => b.toString(16).padStart(2, "0")).join("");
    google.accounts.id.initialize({ client_id: window.AP_GOOGLE_CLIENT, nonce: await sha256(rawNonce), use_fedcm_for_button: true, ux_mode: "popup",
      callback: async resp => {
        const { error } = await sb.auth.signInWithIdToken({ provider: "google", token: resp.credential, nonce: rawNonce });
        if (error) toast("Sign-in failed: " + errText(error)); else toast("Signed in ✓");
      } });
    boxes.forEach(b => { b.innerHTML = ""; google.accounts.id.renderButton(b, { theme: "outline", size: "large", shape: "pill", text: "signin_with", logo_alignment: "left", width: 260 }); });
  }

  /* ---------- events ---------- */
  document.addEventListener("click", async e => {
    const t = e.target.closest("button"); if (!t) return;
    if (t.dataset.g) { gsel = t.dataset.g; LS.set("ap:lastGame", gsel); return render(); }
    if (t.dataset.rm) { if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again to remove"; return; } await sb.rpc("remove_friend", { who: t.dataset.rm }); lbCache = {}; friends = null; return render(); }
    if (t.dataset.pick) { const i = $("[data-form=add] input"); i.value = t.dataset.pick; $("#sugg").innerHTML = ""; return; }
    const a = t.dataset.act;
    if (a === "google") { t.disabled = true; await sb.auth.signInWithOAuth({ provider: "google", options: { redirectTo: location.origin + location.pathname } }); }
    if (a === "signout") { await sb.auth.signOut(); toast("Signed out. Your scores stay saved in your account."); }
    if (a === "sync") { t.disabled = true; await sync(); toast("Synced ✓"); render(); }
    if (a === "copylink") copy(inviteLink(), "Invite link copied. Send it to a friend!");
    if (a === "copycode") copy(profile.friend_code, "Friend code copied");
    if (a === "delete") {
      if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again to delete everything"; return; }
      t.disabled = true; const { error } = await sb.rpc("delete_account");
      if (error) { $("#delErr").textContent = errText(error); return; }
      await sb.auth.signOut(); toast("Your account and its scores were deleted.");
    }
  });
  let sT;
  document.addEventListener("input", e => {
    if (!e.target.matches("[data-form=add] input")) return;
    clearTimeout(sT); const q = e.target.value.trim(), box = $("#sugg");
    if (q.length < 2 || /^[A-Z2-9]{8}$/.test(q)) { box.innerHTML = ""; return; }
    sT = setTimeout(async () => { const { data } = await sb.rpc("search_users", { q });
      if ($("#sugg")) $("#sugg").innerHTML = (data || []).map(r => `<button type="button" class="chip" data-pick="${esc(r.username)}">@${esc(r.username)}</button>`).join(""); }, 250);
  });
  document.addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target;
    if (f.dataset.form === "add") { const who = f.who.value.trim(); if (!who) return; LS.del("ap:pendingAdd"); await addFriend(who); }
    if (f.dataset.form === "uname") {
      const u = f.u.value.trim().toLowerCase(), err = $("#unErr");
      if (!/^[a-z0-9_]{3,20}$/.test(u)) { err.textContent = "Use 3 to 20 letters, numbers or _."; return; }
      const { error } = await sb.from("profiles").update({ username: u }).eq("id", user.id);
      if (error) { err.textContent = /duplicate|unique/i.test(error.message) ? "That username is taken. Try another!" : errText(error); return; }
      await loadProfile(); toast(`Welcome, @${u}! 🎉`);
      const pend = LS.get("ap:pendingAdd", null); if (pend) { LS.del("ap:pendingAdd"); await addFriend(pend); }
      render();
    }
  });
  function copy(text, msg) { try { navigator.clipboard.writeText(text).then(() => toast(msg), () => toast(text)); } catch (e) { toast(text); } }
  function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2800); }

  /* nav, invite links */
  $("#gnav").innerHTML = GAMES.map(g => `<a href="../${g.path}">${g.icon} ${esc(g.name)}</a>`).join("");
  const inv = qs.get("add");
  if (inv) { LS.set("ap:pendingAdd", inv.toUpperCase().replace(/[^A-Z0-9_]/g, "")); qs.delete("add"); history.replaceState(null, "", location.pathname + (qs.toString() ? "?" + qs : "") + "#friends"); }
  init();
})();
