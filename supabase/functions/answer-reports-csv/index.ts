// CSV of player answer reports for the owner's Google Sheet (=IMPORTDATA). One row per game + prompt + answer,
// in order of the first report, so rows never move and the sheet's checkbox columns stay lined up.
// Access needs ?key= matching app_secrets.reports_csv_key (checked with the service role, never exposed to the site).
const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const H = { apikey: SRK, Authorization: `Bearer ${SRK}` };
const GAMES: Record<string, string> = { anime: "All Anime", naruto: "Naruto", onepiece: "One Piece", lol: "League of Legends", pokemon: "Pokémon" };
const csv = (v: unknown) => { const s = v == null ? "" : String(v); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
const et = (iso: string) => new Date(iso).toLocaleString("en-US", { timeZone: "America/New_York", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit" });

Deno.serve(async (req) => {
  const key = new URL(req.url).searchParams.get("key") || "";
  const s = await fetch(`${URL_}/rest/v1/app_secrets?name=eq.reports_csv_key&select=value`, { headers: H }).then(r => r.json());
  if (!key || !Array.isArray(s) || !s[0] || s[0].value !== key) return new Response("not allowed", { status: 403 });
  const rows = await fetch(`${URL_}/rest/v1/answer_reports?select=id,created_at,game,mode,prompt,prompt_index,answer,note,closest,username,suggested_pts,suggested_basis,player_pts&order=id.asc&limit=20000`, { headers: H }).then(r => r.json());
  const groups = new Map<string, any>();
  for (const r of rows) {
    const k = `${r.game}|${r.prompt_index}|${String(r.answer).trim().toLowerCase()}`;
    let g = groups.get(k);
    if (!g) { g = { id: `${r.game}-${r.prompt_index}-${r.id}`, first: r.created_at, game: r.game, prompt: r.prompt, answer: r.answer, closest: r.closest || "", modes: new Set(), players: new Set(), notes: [], n: 0, picks: new Map<number, number>(), pts: r.suggested_pts, why: r.suggested_basis || "" }; groups.set(k, g); }
    g.n++; g.modes.add(r.mode); g.players.add(r.username ? "@" + r.username : "guest"); if (r.note) g.notes.push(r.note);
    if (r.player_pts != null) g.picks.set(r.player_pts, (g.picks.get(r.player_pts) || 0) + 1);
    if (!g.closest && r.closest) g.closest = r.closest;
    if (g.pts == null && r.suggested_pts != null) { g.pts = r.suggested_pts; g.why = r.suggested_basis || ""; }
  }
  // one player's pick shows as "85"; several players show each pick with its count, most picked first: "85 ×2, 100 ×1"
  const picks = (m: Map<number, number>) => { const a = [...m].sort((x, y) => y[1] - x[1] || y[0] - x[0]); return a.length === 1 && a[0][1] === 1 ? a[0][0] : a.map(([p, c]) => `${p} ×${c}`).join(", "); };
  const head = ["Date (ET)", "Player(s)", "Game", "Mode", "Question", "Their answer", "Closest accepted answer", "Times reported", "Note", "Report ID", "Player's score pick", "Suggested score", "Why that score"];
  const out = [head.join(",")];
  for (const g of groups.values()) out.push([et(g.first), [...g.players].join(" "), GAMES[g.game] || g.game, [...g.modes].join(" "), g.prompt, g.answer, g.closest, g.n, g.notes.join(" | ").slice(0, 400), g.id, picks(g.picks), g.pts == null ? "" : g.pts, g.why].map(csv).join(","));
  return new Response(out.join("\n") + "\n", { headers: { "Content-Type": "text/csv; charset=utf-8", "Cache-Control": "no-store" } });
});
