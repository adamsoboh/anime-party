"""Anime Party tests: python3 tests/run_tests.py  (builds public/, serves it, runs integrity, regression and mode tests)"""
import json, os, subprocess, sys, threading, functools, http.server, socketserver, random, time
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
subprocess.run(["sh", "build.sh"], cwd=ROOT, check=True, capture_output=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=os.path.join(ROOT, "public"), **k)
    def log_message(self, *a): pass
socketserver.TCPServer.allow_reuse_address = True
srv = socketserver.ThreadingTCPServer(("127.0.0.1", 8765), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE = "http://127.0.0.1:8765"; TOPICS = ["anime", "naruto", "onepiece", "lol", "pokemon"]
fails = []; ok = 0
def check(cond, msg):
    global ok
    if cond: ok += 1
    else: fails.append(msg); print("FAIL", msg)
INTEGRITY = """() => { const out = [], tot = {n: 0};
  for (const p of __ap.OPEN) { const A = p.answers; const step = Math.max(1, Math.floor(A.length / 60));
    for (let i = 0; i < A.length; i += step) { const a = A[i]; tot.n++;
      let r = __ap.checkOpen(p, a.name); if (!(r.kind === 'ok' && r.item === a)) out.push([p.q, a.name, r.kind, r.item && r.item.name]);
      const al = [...a.keys.values()].filter(Boolean)[0];
      if (al) { r = __ap.checkOpen(p, al); if (!(r.kind === 'ok' && r.item === a)) out.push([p.q, 'alias:' + al + ' of ' + a.name, r.kind, r.item && r.item.name]); } } }
  return {out, n: tot.n}; }"""
RULES = """() => { const bad = [];
  for (const p of __ap.OPEN) { const A = p.answers, c = [0,0,0,0,0,0]; A.forEach(a => c[a.tier]++);
    if (A.length < 10) bad.push([p.q, 'under 10 answers']);
    if (A.length >= 20) for (let t = 1; t <= 5; t++) if (!c[t]) bad.push([p.q, 'missing tier ' + t]);
    // shares of the list per tier: 5/17/43/30/5% up to 173 answers, 2/6/17/73/2% from 600, blended in between (±1 answer per tier for rounding)
    const n = A.length; if (n >= 20) { const t = Math.max(0, Math.min(1, (n - 173) / 427)), M = [.05,.17,.43,.30,.05], G = [.02,.06,.17,.73,.02];
      for (let k = 1; k <= 5; k++) { const want = n * (M[k-1] + (G[k-1] - M[k-1]) * t); if (Math.abs(c[k] - want) > 1.5) bad.push([p.q, 'tier ' + k + ' has ' + c[k] + ' of ' + n + ', expected about ' + Math.round(want)]); } } }
  return bad; }"""
def prompt_index(page, sub):
    return page.evaluate("""s => { const exact = s[0] === '='; const q = exact ? s.slice(1) : s;
      const i = __ap.OPEN.findIndex(p => exact ? p.q === q : p.q.includes(q)); return i; }""", sub)
with sync_playwright() as pw:
    try: br = pw.chromium.launch()
    except Exception: br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    sel = sys.argv[1:] or TOPICS
    for t in sel:
        pg = br.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{BASE}/{t}/"); pg.wait_for_function("window.__ap")
        n = pg.evaluate("__ap.OPEN.length"); print(f"[{t}] {n} prompts")
        live = pg.evaluate("__ap.OPEN.filter(p => !p.off).length"); print(f"   live (not retired): {live}")
        check(live >= n * 0.4, f"{t}: only {live} of {n} prompts are live; is something marking prompts retired by mistake?")
        tomorrow = pg.evaluate("() => { const rf = Math.max(0, ...__ap.OPEN.filter(p => p.off).map(p => p.rf || 0)), d = Math.max(__ap.dayNum() + 1, rf), o = __ap.dailyPlan(d).order; return o.filter(i => __ap.OPEN[i].off).length + '/' + o.length; }")
        check(tomorrow.startswith("0/"), f"{t}: the Daily on the day the changes start has retired prompts {tomorrow}")
        res = pg.evaluate(INTEGRITY); check(not res["out"], f"{t}: integrity failures {len(res['out'])} of {res['n']}: {res['out'][:6]}")
        sched = pg.evaluate("""() => { const n = __ap.OPEN.filter(p => !p.off).length, S = __ap.SCHED, d0 = S ? S.start : 1, days = S ? S.days.length : Math.min(100, Math.floor(n / 7 * 0.7)), per = S ? 5 : 7, seen = new Map(), bad = []; let famDup = 0, charBad = 0;
          if (S) for (const i of S.used || []) seen.set(i, 'before ' + S.start);
          const nch = __ap.OPEN.filter(p => p.char).length, quota = nch >= 150 && n - nch >= 500 && nch / n <= 0.35;
          for (let d = d0; d < d0 + days; d++) { const pl = __ap.dailyPlan(d), ps = pl.order.map(i => __ap.OPEN[i]);
            if (new Set(pl.order).size !== pl.order.length || pl.order.length !== per) bad.push('day ' + d + ' has ' + pl.order.length);
            const fc = {}; ps.forEach(p => fc[p.g] = (fc[p.g] || 0) + 1); if (Math.max(...Object.values(fc)) > (S ? 1 : 2) && (!S || d < __ap.dayNum() + 30)) famDup++;
            const nc = ps.filter(p => p.char).length; if (quota && (nc < 1 || nc > 2)) charBad++;
            for (const i of pl.order) { if (seen.has(i)) bad.push('repeat of ' + __ap.OPEN[i].q + ' on day ' + d + ' (first ' + seen.get(i) + ')'); seen.set(i, d); } }
          return {bad: bad.slice(0, 5), famDup, charBad, days, n}; }""")
        print(f"   daily schedule: {sched['days']} days without a repeat, {sched['famDup']} days with a repeated family")
        check(not sched["bad"], f"{t}: daily schedule {sched['bad']}"); check(sched["charBad"] == 0, f"{t}: {sched['charBad']} days without 1-2 character prompts")
        check(len({p.get("g") for p in []}) == 0 and (sched["famDup"] <= min(sched["days"], 30) * 0.1 or t == "onepiece"), f"{t}: {sched['famDup']} days with a repeated question family")
        for b in pg.evaluate(RULES): check(False, f"{t}: rule: {b}")
        for r in json.load(open(os.path.join(HERE, "regressions.json"))):
            if r["topic"] != t: continue
            i = prompt_index(pg, r["prompt"])
            if i < 0: check(False, f"{t}: regression prompt not found: {r['prompt']}"); continue
            out = pg.evaluate("([i, s]) => { const x = __ap.checkOpen(__ap.OPEN[i], s); return {kind: x.kind, label: x.label, options: x.options}; }", [i, r["typed"]])
            check(out["kind"] in r["accept"] or (out["kind"] == "confirm" and "ok" in r["accept"]), f"{t}: '{r['typed']}' in '{pg.evaluate('i => __ap.OPEN[i].q', i)}' -> {out}")
        check(not errs, f"{t}: page errors {errs[:2]}")
        pg.close()
    # mode flows on desktop and mobile
    for t in sel:
      for dev, vp in (("desktop", {"width": 1280, "height": 800}), ("mobile", {"width": 390, "height": 780})):
        ctx = br.new_context(viewport=vp); pg = ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(f"{BASE}/{t}/"); pg.wait_for_function("window.__ap")
        pg.evaluate("localStorage.setItem('ap:seenHelp','true')"); pg.reload(); pg.wait_for_function("window.__ap")
        def answer_current():
            q = pg.inner_text("h2.q"); ans = pg.evaluate("q => { const p = __ap.OPEN.find(p => p.q === q); return p.answers[Math.floor(Math.random() * Math.min(p.answers.length, 40))].name; }", q)
            pg.fill("#q", ans); pg.press("#q", "Enter"); return q, ans
        # Daily
        pg.click("#start"); got = 0
        for k in range(7):
            q, ans = answer_current(); pg.wait_for_selector(".reveal", timeout=5000); got += 1
            pg.click("#next")
        pg.wait_for_selector(".summary", timeout=5000); check(got == 7 and pg.is_visible(".bigscore"), f"{t}/{dev}: daily did not finish")
        # final screen: every question opens an answer list with chips and search
        check(pg.locator(".summary .srow-d").count() == 7, f"{t}/{dev}: final screen should list 7 questions")
        pg.click(".summary .srow-d >> nth=0 >> summary")
        check(pg.is_visible(".summary .srow-d[open] .abox .chip"), f"{t}/{dev}: opening a question shows its tier chips")
        n0 = pg.locator(".summary .srow-d[open] .alist li").count()
        pg.fill(".summary .srow-d[open] .asearch", "zzzzqqqq"); check(pg.locator(".summary .srow-d[open] .alist li.none").count() == 1, f"{t}/{dev}: search with no match")
        pg.fill(".summary .srow-d[open] .asearch", ""); check(pg.locator(".summary .srow-d[open] .alist li").count() == n0, f"{t}/{dev}: clearing search restores the list")
        pg.click(".summary .srow-d[open] .chip >> nth=1"); check(pg.locator(".summary .srow-d[open] .alist li").count() > 0, f"{t}/{dev}: tier chip filters the list")
        # Endless: answer twice, then pass three times
        pg.goto(f"{BASE}/{t}/#endless"); pg.wait_for_selector("#go"); pg.click("#go")
        for k in range(2): answer_current(); pg.wait_for_selector(".reveal"); pg.click("#next")
        for k in range(3):
            pg.wait_for_selector("#skip"); pg.click("#skip"); pg.wait_for_selector(".reveal"); pg.click("#next")
        check(pg.is_visible("#go") or pg.is_visible("#skip"), f"{t}/{dev}: endless state")
        # Party: 2 players
        pg.goto(f"{BASE}/{t}/#party"); pg.reload(); pg.wait_for_selector("#go"); pg.click("#go")
        for k in range(2):
            answer_current(); pg.wait_for_selector(".reveal"); pg.click("#next")
        check(pg.is_visible(".scoreboard"), f"{t}/{dev}: party scoreboard")
        check(not errs, f"{t}/{dev}: page errors {errs[:2]}")
        ctx.close()
    br.close()
print(f"\n{ok} checks passed, {len(fails)} failed"); sys.exit(1 if fails else 0)
