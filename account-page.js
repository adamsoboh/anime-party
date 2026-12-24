/* My Anime Party (/account/): player card, display name, profile picture, tags, per-game stats,
   friends and friend leaderboard, friend profiles (?u=username) and the admin panel.
   Guests see this browser's saves; Google sign-in (Supabase) syncs everything across devices. */
(function () {
  "use strict";
  const CFG = window.AP_SUPABASE || null, D = window.DOJO, GAMES = D.games, AV = window.AP_AVATARS;
  const $ = s => document.querySelector(s);
  const esc = s => String(s == null ? "" : s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const LS = { get(k, d) { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
               set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }, del(k) { try { localStorage.removeItem(k); } catch (e) {} } };
  const IDS = GAMES.map(g => g.id), G = id => GAMES.find(g => g.id === id) || {};
  const today = () => window.AP_DAY(0), yesterday = () => window.AP_DAY(-1);
  const addDays = (d, n) => { const t = new Date(d + "T12:00:00Z"); t.setUTCDate(t.getUTCDate() + n); return t.toISOString().slice(0, 10); };
  let qs = new URLSearchParams(location.search);
  let gsel = IDS.includes(qs.get("g")) ? qs.get("g") : (LS.get("ap:lastGame", null) || IDS[0]);
  const nameOf = p => p.display_name || "@" + (p.username || "player");
  const fmtDate = d => new Date(d).toLocaleDateString([], { month: "short", day: "numeric", year: "numeric" });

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
  let editing = false, adminTags = null, adminQ = "", adminHits = null;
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
        if (!user) { asks = { incoming: [], outgoing: [] }; asksKey = ""; profile = null; remote = null; remoteEndless = {}; friends = null; lbCache = {}; adminTags = null; adminHits = null; render(); }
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
    const { data } = await sb.from("profiles").select("id, username, friend_code, display_name, avatar_kind, avatar_value, avatar_bg, username_changed_at, is_admin").eq("id", user.id).maybeSingle();
    profile = data || null;
    if (profile) { const { data: t } = await sb.from("user_tags").select("tags(id, name, emoji, color)").eq("user_id", user.id).order("granted_at"); profile.tags = (t || []).map(x => x.tags).filter(Boolean); }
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
  /* friends: adding someone sends a request they accept or decline (the same requests on all the Party sites) */
  let asks = { incoming: [], outgoing: [] }, asksKey = "";
  async function loadAsks() {
    const { data, error } = await sb.rpc("dolled_friend_requests");
    if (!error && data) asks = data;
    asksKey = JSON.stringify(asks);
  }
  const sentText = r => r.status === "friends" ? `You and ${r.name} are now friends 🎉` : r.status === "already" ? `You're already friends with ${r.name}` : `Request sent to ${r.name}. You're friends once they accept 💌`;
  async function addFriend(who) {
    if (!user) { LS.set("ap:pendingAdd", who); toast("Sign in to add friends"); return false; }
    const { data, error } = await sb.rpc("dolled_friend_request", { who });
    toast(error ? errText(error) : sentText(data));
    if (!error) { const i = $("[data-form=add] input"); if (i) i.value = ""; lbCache = {}; friends = null; await refreshFriends(); }
    return !error;
  }
  // redraw only the friends panel, so the page doesn't jump and a half-typed name stays
  async function refreshFriends() {
    if (!user || viewing || !$("#friends")) return;
    const typed = ($("[data-form=add] input") || {}).value;
    const h = await friendsHTML(), el = $("#friends");
    if (!el || !h) return;
    el.outerHTML = h;
    const i = $("[data-form=add] input"); if (i && typed) i.value = typed;
  }
  setInterval(async () => {
    if (!sb || !user || viewing || document.visibilityState !== "visible" || (document.activeElement && document.activeElement.matches("[data-form=add] input"))) return;
    const was = asksKey; await loadAsks();
    if (asksKey !== was) { lbCache = {}; friends = null; refreshFriends(); }
  }, 45000);
  const askRow = (p, buttons) => `<li class="askrow">${mini(p)}<span class="pn"><b>${esc(nameOf(p) || "A player")}</b>${p.display_name && p.username ? `<small>@${esc(p.username)}</small>` : ""}</span><span class="askbtns">${buttons}</span></li>`;
  function asksHTML() {
    const inc = asks.incoming || [], out = asks.outgoing || [];
    return (inc.length ? `<h3 class="sec">Friend requests (${inc.length})</h3><ul class="list">${inc.map(p => askRow(p, `<button class="btn sm mint" data-reqyes="${+p.id}">Accept</button><button class="btn sm ghost" data-reqno="${+p.id}">Decline</button>`)).join("")}</ul>` : "")
      + (out.length ? `<h3 class="sec">Waiting for an answer</h3><ul class="list">${out.map(p => askRow(p, `<button class="linkbtn" data-reqcancel="${+p.id}">Cancel request</button>`)).join("")}</ul>` : "");
  }
  async function leaderboard(g) {
    if (lbCache[g]) return lbCache[g];
    const { data } = await sb.rpc("leaderboard", { g, d: today() }); return (lbCache[g] = data || []);
  }
  async function friendList() {
    if (friends) return friends;
    const { data: fr } = await sb.from("friendships").select("friend_id").eq("user_id", user.id);
    const ids = (fr || []).map(x => x.friend_id); if (!ids.length) return (friends = []);
    const { data } = await sb.from("profiles").select("username, friend_code, display_name, avatar_kind, avatar_value, avatar_bg").in("id", ids);
    return (friends = (data || []).sort((a, b) => nameOf(a).localeCompare(nameOf(b))));
  }
  const inviteLink = () => `${location.origin}/account/?add=${profile.friend_code}`;
  // uploaded pictures live in avatars/<user id>/; keep only the newest
  async function clearUploads(uid, keep) {
    const { data } = await sb.storage.from("avatars").list(uid, { limit: 100 });
    const old = (data || []).map(f => `${uid}/${f.name}`).filter(p => p !== keep);
    if (old.length) await sb.storage.from("avatars").remove(old);
  }

  /* ---------- small pieces ---------- */
  const GOOGLE = `<svg viewBox="0 0 48 48" width="22" height="22" aria-hidden="true"><path fill="#FFC107" d="M43.6 20.5H42V20H24v8h11.3C33.7 32.7 29.2 36 24 36c-6.6 0-12-5.4-12-12s5.4-12 12-12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 12.9 4 4 12.9 4 24s8.9 20 20 20 20-8.9 20-20c0-1.3-.1-2.4-.4-3.5z"/><path fill="#FF3D00" d="M6.3 14.7l6.6 4.8C14.7 15.1 19 12 24 12c3.1 0 5.8 1.2 7.9 3.1l5.7-5.7C34 6.1 29.3 4 24 4 16.3 4 9.7 8.3 6.3 14.7z"/><path fill="#4CAF50" d="M24 44c5.2 0 9.9-2 13.4-5.2l-6.2-5.2C29.2 35.1 26.7 36 24 36c-5.2 0-9.6-3.3-11.3-8l-6.5 5C9.5 39.6 16.2 44 24 44z"/><path fill="#1976D2" d="M43.6 20.5H42V20H24v8h11.3c-.8 2.2-2.2 4.2-4.1 5.6l6.2 5.2C37 39.2 44 34 44 24c0-1.3-.1-2.4-.4-3.5z"/></svg>`;
  function inkOn(hex) { const n = parseInt((hex || "#ff5c8a").slice(1), 16), r = n >> 16, g = (n >> 8) & 255, b = n & 255; return (r * 299 + g * 587 + b * 114) / 1000 > 150 ? "#231a33" : "#fff"; }
  const tagPill = (t, extra) => `<span class="ptag" style="background:${esc(t.color)};color:${inkOn(t.color)}"${extra || ""}>${t.emoji ? esc(t.emoji) + " " : ""}${esc(t.name)}</span>`;
  const tagsRow = tags => tags && tags.length ? `<div class="ptags">${tags.map(t => tagPill(t)).join("")}</div>` : "";
  const mini = p => `<span class="mav">${AV.html(p)}</span>`;
  const viewLink = (p, inner) => p.username ? `<button class="plink" data-view="${esc(p.username)}">${inner}</button>` : inner;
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
  function tilesHTML(s, eb) {
    const tiles = [["🔥 Current streak", s.streak], ["🏆 Best streak", s.bestStreak], ["⭐ Best Daily", s.best], ["📅 Dailies played", s.played], ["📊 Average", s.avg], ["♾️ Endless best", eb]];
    return `<div class="tiles">${tiles.map(t => `<div class="tile"><div class="k">${t[0]}</div><div class="v">${t[1]}</div></div>`).join("")}</div>`;
  }
  const recentHTML = rows => rows.length ? `<ul class="list">${rows.map(r => `<li><span>${new Date(r.day + "T12:00:00").toLocaleDateString([], { weekday: "short", month: "short", day: "numeric" })}</span><span class="pts">${r.score}</span></li>`).join("")}</ul>` : `<p class="muted">No Dailies finished yet.</p>`;

  /* ---------- my page ---------- */
  function unameLock() {
    if (!profile || !profile.username_changed_at || profile.is_admin) return null;
    const until = new Date(new Date(profile.username_changed_at).getTime() + 30 * 864e5);
    return until > new Date() ? until : null;
  }
  function cardHTML(rows) {
    if (!user) return `<section class="panel pcard"><div class="avatar">🙂</div><div class="who"><div class="name">Guest player</div><span class="title">${esc(rankTitle(rows))}</span>
        <div class="meta">Scores below are saved in this browser only.</div></div>
        <div class="side">${CFG ? `<div class="gsi"></div>` : `<span class="muted">Accounts coming soon</span>`}</div></section>`;
    if (!profile) return `<section class="panel"><p class="muted">Loading your player card…</p></section>`;
    if (!profile.username) return `<section class="panel"><span class="tag">Almost there</span><h2>Make your player card</h2><p class="lead">Your <b>username</b> is yours alone, and friends find you by it. Your <b>display name</b> is what shows on leaderboards, and it can be anything.</p>
        <form data-form="setup" class="stack">
          <label>Username <span class="hint">3 to 20 letters, numbers or _</span><div class="field"><span class="at">@</span><input name="u" maxlength="20" autocomplete="off" placeholder="hokage_fan" value="${esc((user.email || "").split("@")[0].toLowerCase().replace(/[^a-z0-9_]/g, "").slice(0, 20))}"></div></label>
          <label>Display name <span class="hint">optional, up to 24 characters, emoji welcome</span><div class="field"><input name="n" maxlength="24" autocomplete="off" placeholder="Future Pirate King 👒"></div></label>
          <div><button class="btn">Save my card</button></div></form><p class="err" id="setErr"></p></section>`;
    const lock = unameLock();
    const edit = editing ? `<form data-form="names" class="stack editbox">
        <label>Display name <span class="hint">anything you like, up to 24 characters</span><div class="field"><input name="n" maxlength="24" autocomplete="off" value="${esc(profile.display_name || "")}" placeholder="${esc("@" + profile.username)}"></div></label>
        <label>Username <span class="hint">${lock ? `you can change it again on ${lock.toLocaleDateString([], { month: "long", day: "numeric" })}` : "unique, and you can change it once every 30 days"}</span>
          <div class="field"><span class="at">@</span><input name="u" maxlength="20" autocomplete="off" value="${esc(profile.username)}" ${lock ? "disabled" : ""}></div></label>
        <div class="row"><button class="btn mint">Save</button><button type="button" class="btn ghost" data-act="canceledit">Cancel</button></div><p class="err" id="nameErr"></p></form>` : "";
    return `<section class="panel pcard${editing ? " editing" : ""}"><button class="avatar avbtn" data-act="avatar" title="Change your picture">${AV.html(profile)}<span class="pen">✏️</span></button>
      <div class="who"><div class="name">${esc(nameOf(profile))}</div>${profile.display_name ? `<div class="handle">@${esc(profile.username)}</div>` : ""}
        <div class="row tight"><span class="title">${esc(rankTitle(rows))}</span>${profile.is_admin ? `<span class="title adm">👑 Admin</span>` : ""}</div>
        ${tagsRow(profile.tags)}
        <div class="meta">${esc(user.email || "")}${syncedAt ? ` · synced ${syncedAt.toLocaleTimeString([], { hour: "numeric", minute: "2-digit" })}` : " · syncing…"}</div></div>
      <div class="side"><span class="code" title="Your friend code">🎫 ${esc(profile.friend_code)}</span>
        <div class="row">${editing ? "" : `<button class="btn sm" data-act="edit">✏️ Edit names</button>`}<button class="btn sm sun" data-act="copylink">Copy invite link</button><button class="btn sm ghost" data-act="sync">Sync</button></div></div>
      ${edit}</section>`;
  }
  function recordHTML(rows) {
    const s = statsFor(rows, gsel), g = G(gsel);
    return `<section class="panel"><span class="tag">Daily record</span><h2>${g.icon} ${esc(g.name)}</h2><p class="lead">${s.today ? `Today: <b>${s.today.score} pts</b>. Nice!` : `Today's Daily is waiting. <a href="../${g.path}">Play now →</a>`}</p>
      ${chips()}${tilesHTML(s, endlessBest(gsel))}
      <h3 class="sec">Last 30 days</h3>${chart(s.rows)}
      <h3 class="sec">Recent Dailies</h3>${s.rows.length ? recentHTML(s.rows.slice(-8).reverse()) : `<p class="muted">No Dailies finished yet. Your first one starts a streak!</p>`}
      <p class="note">Streaks count Dailies on back-to-back days. A new Daily starts at midnight Eastern.</p></section>`;
  }
  function allGamesHTML(rows) {
    return `<section class="panel"><span class="tag">Every game</span><h2>All your games</h2><p class="lead">Tap a game to see its record.</p><ul class="list">${GAMES.map(g => { const s = statsFor(rows, g.id);
      return `<li class="gamerow"><button class="linkbtn g" data-g="${g.id}" style="text-decoration:none;color:inherit"><span class="ico">${g.icon}</span><span>${esc(g.name)}<br><span class="mini">${s.played} played · best ${s.best} · 🔥 ${s.streak}</span></span></button>
        <a class="btn sm ${s.today ? "ghost" : ""}" href="../${g.path}">${s.today ? "Done ✓" : "Play"}</a></li>`; }).join("")}</ul></section>`;
  }
  function lbHTML(lb) {
    let rank = 0;
    const rowsH = lb.map(r => { const rk = r.score != null ? ++rank : null;
      return `<tr class="${r.me ? "me" : ""} ${rk && rk <= 3 ? "r" + rk : ""}"><td>${rk || "–"}</td>
        <td>${viewLink(r, `${mini(r)}<span class="pn"><b>${esc(nameOf(r))}${r.me ? " (you)" : ""}</b>${r.display_name ? `<small>@${esc(r.username)}</small>` : ""}${r.tags && r.tags.length ? `<span class="ptags sm">${r.tags.slice(0, 3).map(t => tagPill(t)).join("")}</span>` : ""}</span>`)}</td>
        <td class="score">${r.score != null ? r.score : `<span class="muted" style="font-family:Nunito;font-size:14px">not yet</span>`}</td><td class="num">${r.best ?? "–"}</td><td class="num">🔥 ${r.streak || 0}</td><td class="num">${r.endless ?? "–"}</td></tr>`; }).join("");
    return `<div class="lbwrap"><table class="lb"><thead><tr><th>#</th><th>Player</th><th>Today</th><th class="num">Best</th><th class="num">Streak</th><th class="num">Endless</th></tr></thead><tbody>${rowsH}</tbody></table></div>`;
  }
  async function friendsHTML() {
    if (!user) return `<section class="panel" id="friends"><span class="tag">Friends</span><h2>Play with friends</h2><div class="signin"><p>Sign in to add friends by code, invite link or username, and see who scored highest on today's Daily.</p>${CFG ? `<div class="gsi"></div>` : ""}</div></section>`;
    if (!profile || !profile.username) return "";
    const [lb, fl] = await Promise.all([leaderboard(gsel), friendList(), loadAsks()]);
    const pend = LS.get("ap:pendingAdd", null);
    return `<section class="panel" id="friends"><span class="tag">Friends</span><h2>Friend leaderboard</h2><p class="lead">Today's ${esc(G(gsel).name)} Daily. Tap a friend to see their profile.</p>
      ${asksHTML()}
      ${chips()}
      ${lb.length > 1 ? lbHTML(lb) : `<p class="muted">No friends yet. Send a request below; once they accept, you'll both show up here.</p>`}
      <h3 class="sec">Add a friend</h3>
      <form data-form="add" class="field"><input name="who" autocomplete="off" placeholder="Friend code or @username" value="${esc(pend || "")}"><button class="btn mint">Send request</button></form><div class="sugg" id="sugg"></div><p class="muted small">They choose whether to accept.</p>
      <div class="row" style="margin-top:14px"><button class="btn sm sun" data-act="copylink">Copy invite link</button><button class="btn sm ghost" data-act="copycode">Copy code ${esc(profile.friend_code)}</button></div>
      <h3 class="sec">Your friends (${fl.length})</h3>${fl.length ? `<ul class="list">${fl.map(f => `<li>${viewLink(f, `${mini(f)}<span class="pn"><b>${esc(nameOf(f))}</b>${f.display_name ? `<small>@${esc(f.username)}</small>` : ""}</span>`)}<button class="linkbtn" data-rm="${esc(f.username || f.friend_code)}">Remove</button></li>`).join("")}</ul>` : `<p class="muted">Share your invite link to get started.</p>`}
    </section>`;
  }

  /* ---------- admin panel (only for admins; the database checks too) ---------- */
  const SWATCH = ["#ff5c8a", "#ffd166", "#3ddc97", "#5ab8ff", "#b69cff", "#ffb26b", "#ff6b6b", "#231a33", "#cfd6e3", "#ffffff"];
  let adminOpen = null;   // player whose tag picker is open in the admin list
  async function loadAdmin() {
    if (!adminTags) { const { data } = await sb.from("tags").select("id, name, emoji, color").order("created_at"); adminTags = data || []; }
    if (!adminHits) { const { data, error } = await sb.rpc("admin_search", { q: adminQ }); adminHits = error ? [] : (data || []); }
  }
  function swatches(name, sel) {
    return `<div class="swatches">${SWATCH.map(c => `<label class="sw" style="background:${c}"><input type="radio" name="${name}" value="${c}" ${c === sel ? "checked" : ""}><span></span></label>`).join("")}
      <label class="sw custom" title="Any color"><input type="color" name="${name}c" value="${SWATCH.includes(sel) ? "#ff5c8a" : sel}"></label></div>`;
  }
  async function adminHTML() {
    if (!user || !profile || !profile.is_admin) return "";
    await loadAdmin();
    return `<section class="panel admin" id="admin"><span class="tag">👑 Admin</span><h2>Admin tools</h2><p class="lead">Only you see this. Make tags, give them to players, and open anyone's profile.</p>
      <h3 class="sec">Tags</h3>
      <div class="ptags big">${adminTags.length ? adminTags.map(t => `<span class="tagedit">${tagPill(t)}<button class="linkbtn" data-tagedit="${t.id}">Edit</button><button class="linkbtn" data-tagdel="${t.id}">Delete</button></span>`).join("") : `<span class="muted">No tags yet. Make your first one below.</span>`}</div>
      <form data-form="tag" class="stack tagform"><input type="hidden" name="tid" value="">
        <div class="field"><input name="em" maxlength="4" placeholder="🧪" class="emo-in" autocomplete="off"><input name="nm" maxlength="30" placeholder="Tag name, e.g. Beta Tester" autocomplete="off"></div>
        ${swatches("col", "#ff5c8a")}
        <div class="row"><span class="muted">Preview:</span> <span id="tagPrev">${tagPill({ name: "Tag name", color: "#ff5c8a" })}</span></div>
        <div class="row"><button class="btn">Save tag</button><button type="button" class="btn ghost sm" data-act="tagnew">Clear</button></div><p class="err" id="tagErr"></p></form>
      <h3 class="sec">Players</h3>
      <form data-form="asearch" class="field"><input name="q" value="${esc(adminQ)}" placeholder="Search username, display name, email or friend code" autocomplete="off"><button class="btn sun">Search</button></form>
      <p class="muted small">${adminQ ? `Results for “${esc(adminQ)}”` : "Newest players"} (${adminHits.length})</p>
      <ul class="list plist">${adminHits.map(p => { const open = adminOpen === p.id, has = new Set((p.tags || []).map(t => t.id));
        return `<li class="arow${open ? " open" : ""}"><div class="arow-top">${viewLink(p.username ? p : { ...p, username: p.id }, `${mini(p)}<span class="pn"><b>${esc(p.display_name || (p.username ? "@" + p.username : "(no username yet)"))}</b><small>${p.username && p.display_name ? "@" + esc(p.username) + " · " : ""}${esc(p.email || "")} · joined ${fmtDate(p.joined)}</small>${p.tags && p.tags.length ? `<span class="ptags sm">${p.tags.map(t => tagPill(t)).join("")}</span>` : ""}</span>`)}
          <button class="btn sm ${open ? "" : "ghost"}" data-tagsfor="${esc(p.id)}">🏷️ ${open ? "Done" : "Tags"}</button></div>
          ${open ? `<div class="qtags">${adminTags.length ? adminTags.map(t => `<button class="tagtoggle ${has.has(t.id) ? "on" : ""}" data-qtag="${t.id}" data-quid="${esc(p.id)}">${tagPill(t)}${has.has(t.id) ? " ✓" : ""}</button>`).join("") : `<span class="muted small">Make a tag above first.</span>`}<p class="muted small">Tap a tag to give it, tap again to take it away.</p></div>` : ""}</li>`; }).join("")}</ul>
    </section>`;
  }
  function footHTML() {
    if (!user) return "";
    return `<section class="panel"><span class="tag">Account</span><h2>Account</h2><p class="lead">Finished Dailies and Endless bests sync. Games in progress stay on the device you're playing on.</p>
      <div class="row"><button class="btn ghost" data-act="signout">Sign out</button><button class="btn ghost" data-act="delete">Delete my account</button></div><p class="err" id="delErr"></p></section>`;
  }

  /* ---------- someone's profile (?u=username) ---------- */
  let viewing = null, viewData = null;
  async function profileHTML() {
    if (!user) return `<section class="panel"><h2>Sign in to see profiles</h2><div class="signin"><p>Profiles are shared with friends.</p>${CFG ? `<div class="gsi"></div>` : ""}</div></section>`;
    if (!viewData || viewData._who !== viewing) {
      const { data, error } = await sb.rpc("view_profile", { who: viewing });
      if (error) return `<section class="panel"><button class="btn sm ghost" data-act="back">← Back</button><h2 style="margin-top:14px">Can't open this profile</h2><p class="lead">${esc(errText(error))}</p></section>`;
      viewData = data; viewData._who = viewing;
      if (profile && profile.is_admin && !adminTags) await loadAdmin();
    }
    const p = viewData, rows = p.dailies || [], s = statsFor(rows, gsel), adm = p.admin_view;
    let html = `<section class="panel pcard view"><div class="avatar">${AV.html(p)}</div>
      <div class="who"><div class="name">${esc(nameOf(p))}</div>${p.display_name ? `<div class="handle">@${esc(p.username)}</div>` : ""}
        <div class="row tight"><span class="title">${esc(rankTitle(rows))}</span>${p.is_admin ? `<span class="title adm">👑 Admin</span>` : ""}</div>${tagsRow(p.tags)}
        <div class="meta">Joined ${fmtDate(p.joined)}${p.me ? " · this is you" : p.friend ? " · friends" : ""}</div></div>
      <div class="side"><button class="btn sm ghost" data-act="back">← Back</button></div></section>`;
    if (adm) {
      const has = new Set((p.tags || []).map(t => t.id));
      html += `<section class="panel admin"><span class="tag">👑 Admin view</span><h2>Player details</h2>
        <ul class="list kv"><li><span>Email</span><b>${esc(p.email || "")}</b></li><li><span>User ID</span><b class="mono">${esc(p.id)}</b></li><li><span>Friend code</span><b>${esc(p.friend_code || "")}</b></li>
          <li><span>Last sign-in</span><b>${p.last_sign_in ? new Date(p.last_sign_in).toLocaleString() : "–"}</b></li><li><span>Username last changed</span><b>${p.username_changed_at ? fmtDate(p.username_changed_at) : "never"}</b></li>
          <li><span>Picture</span><b>${esc(p.avatar_kind)}</b></li><li><span>Dailies played (all games)</span><b>${rows.length}</b></li></ul>
        <h3 class="sec">Tags</h3><p class="muted small">Tap to give or take away.</p>
        <div class="ptags big">${(adminTags || []).map(t => `<button class="tagtoggle ${has.has(t.id) ? "on" : ""}" data-tagto="${t.id}">${tagPill(t)}${has.has(t.id) ? " ✓" : ""}</button>`).join("") || `<span class="muted">Make tags in the Admin tools on your own page first.</span>`}</div>
        <h3 class="sec">Tidy up</h3><div class="row"><button class="btn sm ghost" data-reset="display_name">Clear display name</button><button class="btn sm ghost" data-reset="avatar">Reset picture to Google photo</button></div>
        <h3 class="sec">Their friends (${(p.friends || []).length})</h3>${(p.friends || []).length ? `<ul class="list">${p.friends.map(f => `<li>${viewLink(f.username ? f : { ...f, username: f.id }, `${mini(f)}<span class="pn"><b>${esc(nameOf(f))}</b>${f.display_name && f.username ? `<small>@${esc(f.username)}</small>` : ""}</span>`)}</li>`).join("")}</ul>` : `<p class="muted">No friends yet.</p>`}
      </section>`;
    }
    html += `<section class="panel"><span class="tag">Daily record</span><h2>${G(gsel).icon} ${esc(G(gsel).name)}</h2><p class="lead">${s.today ? `Today: <b>${s.today.score} pts</b>` : "Hasn't played today's Daily yet."}</p>
      ${chips()}${tilesHTML(s, (p.endless || {})[gsel] || 0)}
      <h3 class="sec">Last 30 days</h3>${chart(s.rows)}
      <h3 class="sec">Recent Dailies</h3>${recentHTML(s.rows.slice(-8).reverse())}</section>
      <section class="panel"><span class="tag">Every game</span><h2>All games</h2><ul class="list">${GAMES.map(g => { const t = statsFor(rows, g.id);
        return `<li class="gamerow"><button class="linkbtn g" data-g="${g.id}" style="text-decoration:none;color:inherit"><span class="ico">${g.icon}</span><span>${esc(g.name)}<br><span class="mini">${t.played} played · best ${t.best} · 🔥 ${t.streak} · ♾️ ${(p.endless || {})[g.id] || 0}</span></span></button></li>`; }).join("")}</ul></section>`;
    return html;
  }

  /* ---------- avatar picker ---------- */
  let pick = null, pickTab = "set";
  function openPicker() {
    pick = { avatar_kind: profile.avatar_kind, avatar_value: profile.avatar_value, avatar_bg: profile.avatar_bg, display_name: profile.display_name, username: profile.username, file: null };
    pickTab = { preset: "set", emoji: "emoji", upload: "upload" }[profile.avatar_kind] || "set";
    paintPicker(); $("#mPick").classList.add("open"); document.body.classList.add("noscroll");
  }
  const EMOJI = ["🍥", "🍙", "🍜", "⚡", "🔥", "🌸", "🦊", "🐉", "👒", "⚔️", "🏴‍☠️", "🥷", "🧙", "👑", "💎", "🌙", "⭐", "🎮", "🐱", "🐼", "👻", "🤖", "😎", "🥰"];
  function paintPicker() {
    const tabs = [["set", "🎨 Anime"], ["emoji", "😀 Emoji"], ["upload", "📷 Upload"], ["google", `${GOOGLE} Google`]];
    let body = "";
    if (pickTab === "set") body = `<div class="avgrid">${AV.list.map(a => { const on = pick.avatar_kind === "preset" && pick.avatar_value === a.id;
      return `<button class="avpick ${on ? "on" : ""}" data-preset="${a.id}" aria-pressed="${on}"><span class="pic">${AV.svg(a.id)}</span><span class="nm">${esc(a.name)}</span>${on ? `<span class="tick">✓</span>` : ""}</button>`; }).join("")}</div>`;
    if (pickTab === "emoji") body = `<div class="field"><input id="emoIn" maxlength="8" placeholder="Type or paste any emoji" value="${pick.avatar_kind === "emoji" ? esc(pick.avatar_value) : ""}"></div>
      <div class="emogrid">${EMOJI.map(e => `<button class="emopick" data-emo="${e}">${e}</button>`).join("")}</div><h3 class="sec">Background</h3>
      <div class="swatches">${AV.colors.map(c => `<button class="sw ${pick.avatar_bg === c ? "on" : ""}" style="background:${c}" data-bg="${c}"></button>`).join("")}</div>`;
    if (pickTab === "upload") body = `<label class="drop"><input type="file" id="upIn" accept="image/png,image/jpeg,image/webp,image/gif,image/heic"><b>Choose a picture</b><span class="muted">PNG, JPG or WebP. We crop it to a square and shrink it.</span></label>`;
    if (pickTab === "google") { const g = user.user_metadata && (user.user_metadata.picture || user.user_metadata.avatar_url);
      body = `<div class="signin"><p>${g ? "Use the picture from your Google account." : "Your Google account has no picture."}</p>${g ? `<button class="btn ghost" data-act="usegoogle">${GOOGLE} Use my Google photo</button>` : ""}</div>`; }
    $("#pickBody").innerHTML = `<div class="mhead"><div class="pickhead"><div class="avatar big">${pick.file ? `<img src="${pick.file.url}" alt="">` : AV.html(pick)}</div><div><h2>Your picture</h2><p class="muted">Friends see it on leaderboards and your profile.</p></div></div>
      <div class="ptabs">${tabs.map(t => `<button class="ptab ${pickTab === t[0] ? "on" : ""}" data-ptab="${t[0]}">${t[1]}</button>`).join("")}</div></div>
      <div class="mbody">${body}</div>
      <div class="mfoot"><p class="err" id="pickErr"></p><div class="row end"><button class="btn ghost" data-close>Cancel</button><button class="btn" data-act="savepic">Save picture</button></div></div>`;
    const sel = $("#pickBody .avpick.on"); if (sel) sel.scrollIntoView({ block: "nearest" });
  }
  async function shrink(file) {
    const img = await new Promise((res, rej) => { const i = new Image(); i.onload = () => res(i); i.onerror = () => rej(new Error("That file isn't a picture we can read")); i.src = URL.createObjectURL(file); });
    const c = document.createElement("canvas"); c.width = c.height = 256; const x = c.getContext("2d");
    const s = Math.min(img.naturalWidth, img.naturalHeight);
    x.drawImage(img, (img.naturalWidth - s) / 2, (img.naturalHeight - s) / 2, s, s, 0, 0, 256, 256);
    let blob = await new Promise(r => c.toBlob(r, "image/webp", .86));
    if (!blob || blob.type !== "image/webp") blob = await new Promise(r => c.toBlob(r, "image/jpeg", .88));
    return { blob, url: c.toDataURL("image/jpeg", .9) };
  }
  async function savePicture() {
    const err = $("#pickErr"); err.textContent = "";
    let kind = pick.avatar_kind, val = pick.avatar_value, bg = pick.avatar_bg || null;
    if (pick.file) {
      const ext = pick.file.blob.type === "image/webp" ? "webp" : "jpg", path = `${user.id}/${Date.now()}.${ext}`;
      const { error } = await sb.storage.from("avatars").upload(path, pick.file.blob, { contentType: pick.file.blob.type, cacheControl: "31536000", upsert: false });
      if (error) { err.textContent = errText(error); return; }
      kind = "upload"; val = path; bg = null;
    }
    if (kind !== "emoji") bg = null;
    const { error } = await sb.rpc("set_avatar", { kind, val, bg });
    if (error) { err.textContent = errText(error); return; }
    clearUploads(user.id, kind === "upload" ? val : null);
    await loadProfile(); lbCache = {}; adminHits = null; closePick(); toast("Picture saved ✨"); render();
  }

  function closePick() { $("#mPick").classList.remove("open"); document.body.classList.remove("noscroll"); }

  /* ---------- render ---------- */
  let renderN = 0;
  async function render() {
    const n = ++renderN;
    $(".hero h1").textContent = viewing ? "Player Card" : "My Anime Party";
    $(".hero .eyebrow").textContent = viewing ? "Friend profile" : "Your player card";
    $(".hero .sub").textContent = viewing ? "Their streaks, best scores and badges." : "Streaks, scores and friends. One history on every device.";
    $("#crumb").innerHTML = viewing ? `<a href="./" data-home>My Anime Party</a> › Profile` : "";
    if (viewing) {
      $("#root").innerHTML = `<section class="panel"><p class="muted">Loading profile…</p></section>`;
      const h = await profileHTML(); if (n === renderN) $("#root").innerHTML = h;
      mountGoogle(); return;
    }
    const rows = allRows();
    $("#root").innerHTML = cardHTML(rows) + `<div id="fr"></div>` + recordHTML(rows) + allGamesHTML(rows) + `<div id="adm"></div>` + footHTML();
    const [fh, ah] = await Promise.all([friendsHTML(), adminHTML()]);
    if (n !== renderN) return;
    if ($("#fr")) $("#fr").outerHTML = fh;
    if ($("#adm")) $("#adm").outerHTML = ah;
    mountGoogle();
    if (location.hash === "#friends" && $("#friends")) { $("#friends").scrollIntoView({ block: "start" }); history.replaceState(null, "", location.pathname + location.search); }
  }
  function go(username) {
    viewing = username || null; viewData = null;
    const q = new URLSearchParams(location.search); if (viewing) q.set("u", viewing); else q.delete("u");
    history.pushState(null, "", location.pathname + (q.toString() ? "?" + q : ""));
    window.scrollTo(0, 0); render();
  }
  window.addEventListener("popstate", () => { qs = new URLSearchParams(location.search); viewing = qs.get("u"); viewData = null; render(); });

  /* ---------- Google sign-in on this page ---------- */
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
    if (e.target.closest("[data-home]")) { e.preventDefault(); return go(null); }
    const t = e.target.closest("button"); if (!t) { if (e.target.id === "mPick") closePick(); return; }
    if (t.dataset.close !== undefined) return closePick();
    if (t.dataset.view) return go(t.dataset.view);
    if (t.dataset.g) { gsel = t.dataset.g; LS.set("ap:lastGame", gsel); return render(); }
    if (t.dataset.reqyes || t.dataset.reqno) {
      t.disabled = true; const yes = !!t.dataset.reqyes;
      const { error } = await sb.rpc("dolled_friend_answer", { request: +(t.dataset.reqyes || t.dataset.reqno), accept: yes });
      toast(error ? errText(error) : yes ? "You're friends now 🎉" : "Request declined"); lbCache = {}; friends = null; return refreshFriends();
    }
    if (t.dataset.reqcancel) {
      t.disabled = true; const { error } = await sb.rpc("dolled_friend_cancel", { request: +t.dataset.reqcancel });
      toast(error ? errText(error) : "Request cancelled"); return refreshFriends();
    }
    if (t.dataset.rm) { if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again to remove"; return; } await sb.rpc("remove_friend", { who: t.dataset.rm }); lbCache = {}; friends = null; return render(); }
    if (t.dataset.pick) { const i = $("[data-form=add] input"); i.value = t.dataset.pick; $("#sugg").innerHTML = ""; return; }
    // picture picker
    if (t.dataset.ptab) { pickTab = t.dataset.ptab; return paintPicker(); }
    if (t.dataset.preset) { Object.assign(pick, { avatar_kind: "preset", avatar_value: t.dataset.preset, file: null });
      document.querySelectorAll("#pickBody .avpick").forEach(b => { const on = b === t; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); const k = b.querySelector(".tick"); if (on && !k) b.insertAdjacentHTML("beforeend", `<span class="tick">✓</span>`); if (!on && k) k.remove(); });
      $(".pickhead .avatar").innerHTML = AV.html(pick); return; }
    if (t.dataset.emo) { Object.assign(pick, { avatar_kind: "emoji", avatar_value: t.dataset.emo, avatar_bg: pick.avatar_bg || "#ffd166", file: null }); return paintPicker(); }
    if (t.dataset.bg) { Object.assign(pick, { avatar_bg: t.dataset.bg }); if (pick.avatar_kind !== "emoji") Object.assign(pick, { avatar_kind: "emoji", avatar_value: "🍥", file: null }); return paintPicker(); }
    // admin
    if (t.dataset.tagsfor) { adminOpen = adminOpen === t.dataset.tagsfor ? null : t.dataset.tagsfor; return render(); }
    if (t.dataset.qtag) {
      const tid = +t.dataset.qtag, uid = t.dataset.quid, on = t.classList.contains("on"), hit = (adminHits || []).find(h => h.id === uid);
      t.disabled = true;
      const { error } = await sb.rpc(on ? "admin_take_tag" : "admin_give_tag", { uid, tid });
      t.disabled = false;
      if (error) return toast(errText(error));
      if (hit) hit.tags = on ? (hit.tags || []).filter(x => x.id !== tid) : [...(hit.tags || []), adminTags.find(x => x.id === tid)].filter(Boolean);
      if (profile && uid === profile.id) await loadProfile();
      toast(on ? "Tag removed" : "Tag given 🎉"); return render();
    }
    if (t.dataset.tagto) {
      const tid = +t.dataset.tagto, on = t.classList.contains("on");
      const { error } = await sb.rpc(on ? "admin_take_tag" : "admin_give_tag", { uid: viewData.id, tid });
      if (error) return toast(errText(error));
      viewData = null; adminHits = null; toast(on ? "Tag removed" : "Tag given 🎉"); if (viewData === null && profile && viewing === profile.username) await loadProfile(); return render();
    }
    if (t.dataset.reset) {
      if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again to confirm"; return; }
      if (t.dataset.reset === "avatar" && viewData.avatar_kind === "upload") await clearUploads(viewData.id, null);
      const { error } = await sb.rpc("admin_reset", { uid: viewData.id, what: t.dataset.reset });
      toast(error ? errText(error) : "Done ✓"); viewData = null; adminHits = null; return render();
    }
    if (t.dataset.tagedit) { const tg = adminTags.find(x => x.id === +t.dataset.tagedit), f = $("[data-form=tag]");
      f.tid.value = tg.id; f.nm.value = tg.name; f.em.value = tg.emoji || ""; setTagColor(f, tg.color); tagPreview(); f.scrollIntoView({ block: "center" }); return; }
    if (t.dataset.tagdel) {
      if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again (removes it from everyone)"; return; }
      const { error } = await sb.rpc("admin_delete_tag", { tid: +t.dataset.tagdel }); toast(error ? errText(error) : "Tag deleted");
      adminTags = null; adminHits = null; await loadProfile(); return render();
    }
    const a = t.dataset.act;
    if (a === "back") { if (history.length > 1 && document.referrer.indexOf(location.host) >= 0) history.back(); else go(null); }
    if (a === "avatar") openPicker();
    if (a === "savepic") { t.disabled = true; await savePicture(); t.disabled = false; }
    if (a === "usegoogle") { Object.assign(pick, { avatar_kind: "google", avatar_value: user.user_metadata.picture || user.user_metadata.avatar_url, file: null }); paintPicker(); }
    if (a === "edit") { editing = true; render(); }
    if (a === "canceledit") { editing = false; render(); }
    if (a === "tagnew") { const f = $("[data-form=tag]"); f.reset(); f.tid.value = ""; tagPreview(); }
    if (a === "google") { t.disabled = true; await sb.auth.signInWithOAuth({ provider: "google", options: { redirectTo: location.origin + location.pathname } }); }
    if (a === "signout") { await sb.auth.signOut(); toast("Signed out. Your scores stay saved in your account."); }
    if (a === "sync") { t.disabled = true; await sync(); toast("Synced ✓"); render(); }
    if (a === "copylink") copy(inviteLink(), "Invite link copied. Send it to a friend!");
    if (a === "copycode") copy(profile.friend_code, "Friend code copied");
    if (a === "delete") {
      if (!t.dataset.sure) { t.dataset.sure = 1; t.textContent = "Tap again to delete everything"; return; }
      t.disabled = true; await clearUploads(user.id, null).catch(() => {});
      const { error } = await sb.rpc("delete_account");
      if (error) { $("#delErr").textContent = errText(error); return; }
      await sb.auth.signOut(); toast("Your account and its scores were deleted.");
    }
  });
  function setTagColor(f, c) { const r = f.querySelector(`input[name=col][value="${c}"]`); if (r) r.checked = true; else { f.querySelectorAll("input[name=col]").forEach(x => x.checked = false); f.colc.value = c; f.colc.dataset.used = 1; } }
  function tagColor(f) { const r = f.querySelector("input[name=col]:checked"); return r ? r.value : f.colc.value; }
  function tagPreview() { const f = $("[data-form=tag]"); if (!f) return; $("#tagPrev").innerHTML = tagPill({ name: f.nm.value.trim() || "Tag name", emoji: f.em.value.trim(), color: tagColor(f) }); }
  let sT;
  document.addEventListener("input", e => {
    const el = e.target;
    if (el.closest("[data-form=tag]")) { if (el.name === "colc") el.form.querySelectorAll("input[name=col]").forEach(x => x.checked = false); return tagPreview(); }
    if (el.id === "emoIn") { const v = el.value.trim(); if (v) { Object.assign(pick, { avatar_kind: "emoji", avatar_value: v, avatar_bg: pick.avatar_bg || "#ffd166", file: null }); $(".pickhead .avatar").innerHTML = AV.html(pick); } return; }
    if (!el.matches("[data-form=add] input")) return;
    clearTimeout(sT); const q = el.value.trim(), box = $("#sugg");
    if (q.length < 2 || /^[A-Z2-9]{8}$/.test(q)) { box.innerHTML = ""; return; }
    sT = setTimeout(async () => { const { data } = await sb.rpc("search_users", { q });
      if ($("#sugg")) $("#sugg").innerHTML = (data || []).map(r => `<button type="button" class="chip person" data-pick="${esc(r.username)}">${mini(r)} ${esc(nameOf(r))}${r.display_name ? ` <small>@${esc(r.username)}</small>` : ""}</button>`).join(""); }, 250);
  });
  document.addEventListener("change", async e => {
    if (e.target.id !== "upIn" || !e.target.files[0]) return;
    try { pick.file = await shrink(e.target.files[0]); paintPicker(); } catch (er) { $("#pickErr").textContent = er.message; }
  });
  document.addEventListener("keydown", e => { if (e.key === "Escape") closePick(); });
  document.addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target;
    if (f.dataset.form === "add") { const who = f.who.value.trim(); if (!who) return; LS.del("ap:pendingAdd"); await addFriend(who); }
    if (f.dataset.form === "setup" || f.dataset.form === "names") {
      const err = f.dataset.form === "setup" ? $("#setErr") : $("#nameErr"); err.textContent = "";
      const u = f.u.value.trim().toLowerCase().replace(/^@/, ""), n = f.n.value;
      if (!f.u.disabled && u !== (profile.username || "")) {
        if (!/^[a-z0-9_]{3,20}$/.test(u)) { err.textContent = "Usernames use 3 to 20 letters, numbers or _."; return; }
        const { error } = await sb.rpc("set_username", { u }); if (error) { err.textContent = errText(error); return; }
      }
      if ((n.trim() || null) !== (profile.display_name || null)) { const { error } = await sb.rpc("set_display_name", { n }); if (error) { err.textContent = errText(error); return; } }
      const first = f.dataset.form === "setup";
      editing = false; await loadProfile(); lbCache = {}; friends = null; adminHits = null; toast(first ? `Welcome, ${nameOf(profile)}! 🎉` : "Saved ✓");
      const pend = LS.get("ap:pendingAdd", null); if (pend) { LS.del("ap:pendingAdd"); await addFriend(pend); }
      render();
    }
    if (f.dataset.form === "tag") {
      const tid = f.tid.value ? +f.tid.value : null;
      const { error } = await sb.rpc("admin_save_tag", { tid, nm: f.nm.value, em: f.em.value, col: tagColor(f) });
      if (error) { $("#tagErr").textContent = errText(error); return; }
      toast(tid ? "Tag updated" : "Tag made 🏷️"); adminTags = null; adminHits = null; await loadProfile(); render();
    }
    if (f.dataset.form === "asearch") { adminQ = f.q.value.trim(); adminHits = null; const h = await adminHTML(); $("#admin").outerHTML = h; }
  });
  function copy(text, msg) { try { navigator.clipboard.writeText(text).then(() => toast(msg), () => toast(text)); } catch (e) { toast(text); } }
  function toast(msg) { const t = $("#toast"); t.textContent = msg; t.classList.add("show"); clearTimeout(t._h); t._h = setTimeout(() => t.classList.remove("show"), 2800); }

  /* nav, picker shell, invite links, profile links */
  $("#gnav").innerHTML = GAMES.map(g => `<a href="../${g.path}">${g.icon} ${esc(g.name)}</a>`).join("");
  const m = document.createElement("div"); m.className = "modal"; m.id = "mPick"; m.innerHTML = `<div class="mcard" role="dialog" aria-label="Change your picture"><button class="xbtn" data-close aria-label="Close">✕</button><div id="pickBody"></div></div>`; document.body.appendChild(m);
  const inv = qs.get("add");
  if (inv) { LS.set("ap:pendingAdd", inv.toUpperCase().replace(/[^A-Z0-9_]/g, "")); qs.delete("add"); history.replaceState(null, "", location.pathname + (qs.toString() ? "?" + qs : "") + "#friends"); }
  viewing = qs.get("u") || null;
  init();
})();
