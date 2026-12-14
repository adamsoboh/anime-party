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
  for (const p of __ap.OPEN) { const A = p.answers; const step = Math.max(1, Math.floor(A.length / 800));
    for (let i = 0; i < A.length; i += step) { const a = A[i]; tot.n++;
      let r = __ap.checkOpen(p, a.name); if (!(r.kind === 'ok' && r.item === a)) out.push([p.q, a.name, r.kind, r.item && r.item.name]);
      const al = [...a.keys.values()].filter(Boolean)[0];
      if (al) { r = __ap.checkOpen(p, al); if (!(r.kind === 'ok' && r.item === a)) out.push([p.q, 'alias:' + al + ' of ' + a.name, r.kind, r.item && r.item.name]); } } }
  return {out, n: tot.n}; }"""
RULES = """() => { const bad = [];
  for (const p of __ap.OPEN) { const A = p.answers, c = [0,0,0,0,0,0]; A.forEach(a => c[a.tier]++);
    if (A.length < 50) bad.push([p.q, 'under 50 answers']);
    for (let t = 1; t <= 5; t++) if (!c[t]) bad.push([p.q, 'missing tier ' + t]);
    if (c[5] > 3) bad.push([p.q, 'more than 3 answers at 100']);
    const n = A.length; if (Math.abs(c[1] - Math.max(1, Math.round(n * .05))) > 1) bad.push([p.q, 'tier1 count ' + c[1] + ' of ' + n]); }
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
        res = pg.evaluate(INTEGRITY); check(not res["out"], f"{t}: integrity failures {len(res['out'])} of {res['n']}: {res['out'][:6]}")
        for b in pg.evaluate(RULES): check(False, f"{t}: rule: {b}")
        for r in json.load(open(os.path.join(HERE, "regressions.json"))):
            if r["topic"] != t: continue
            i = prompt_index(pg, r["prompt"])
            if i < 0: check(False, f"{t}: regression prompt not found: {r['prompt']}"); continue
            out = pg.evaluate("([i, s]) => { const x = __ap.checkOpen(__ap.OPEN[i], s); return {kind: x.kind, label: x.label, options: x.options}; }", [i, r["typed"]])
            check(out["kind"] in r["accept"], f"{t}: '{r['typed']}' in '{pg.evaluate('i => __ap.OPEN[i].q', i)}' -> {out}")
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
