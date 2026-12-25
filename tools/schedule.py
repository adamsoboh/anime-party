"""Daily schedule: every game gets a fixed list of prompts per day, and a prompt that has been in a Daily never comes back.

  python3 tools/schedule.py [DAYS_AHEAD]      (default 30)

- Days already in sched-<game>.js up to tomorrow are frozen; later days keep their prompts unless one was retired.
- Each run fills the schedule out to DAYS_AHEAD days past today with prompts never used in a Daily (saved history in
  raw/daily_used.json, plus everything already scheduled). New prompts only ever join future days.
- Per day: 5 prompts, all from different families, at most one name-shape filler, and for All Anime 1-2 character prompts.
- Prints each game's runway: scheduled days + days the unused pool could still fill.
The engine reads window.SCHED (build.sh appends sched-<game>.js to the game's data file)."""
import json, os, re, subprocess, sys, datetime, hashlib, random
ROOT = os.path.join(os.path.dirname(__file__), "..")
GAMES = ["anime", "naruto", "onepiece", "lol", "pokemon"]
START = 360            # Dec 26, 2026: first 5-prompt Daily (days before keep the old 7-prompt plan)
PER_DAY = 5
SHAPE = re.compile(r"letters|words|name parts|title shape|name length|name shape")
AHEAD = int(sys.argv[1]) if len(sys.argv) > 1 else 3650   # default: schedule every unused prompt
LOCK = 7                # days after today that never change once scheduled

def dnum(d): return (d - datetime.date(2026, 1, 1)).days + 1
def today_et():
    now = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=5)   # Eastern (standard time; DST shifts this by an hour at most)
    return now.date()
def rows(g):
    js = f"global.window={{}};require({json.dumps(os.path.abspath(os.path.join(ROOT, f'data-{g}.js')))});console.log(JSON.stringify(window.OPEN.map(o=>({{p:o.p,g:o.g||'',c:!!o.c,r:!!o.r,rf:o.rf||0,af:o.af||0,n:o.e?o.e.split(',').length:(o.a||'').split('|').length}}))))"
    return json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
def load_sched(g):
    f = os.path.join(ROOT, f"sched-{g}.js")
    if not os.path.exists(f): return {"start": START, "days": [], "dbl": []}
    return json.loads(open(f).read().split("=", 1)[1].rstrip().rstrip(";"))
def save_sched(g, s):
    open(os.path.join(ROOT, f"sched-{g}.js"), "w").write(
        "// Daily schedule (tools/schedule.py): days[k] are the prompts for day start+k; a prompt is never in two Dailies.\n"
        "window.SCHED = " + json.dumps(s, separators=(",", ":")) + ";\n")

USED = json.load(open(os.path.join(ROOT, "raw", "daily_used.json")))
tdn = dnum(today_et())
for g in GAMES:
    R = rows(g); s = load_sched(g); s["used"] = sorted(set(USED[g]["used"]))
    live = lambda i, day: not R[i]["r"] and R[i]["n"] >= 20 and (R[i]["af"] or 0) <= day
    frozen = max(0, min(len(s["days"]), tdn + LOCK - s["start"] + 1))   # today through a week out stay as they are
    s["days"], s["dbl"] = s["days"][:frozen], s["dbl"][:frozen]          # later days are re-planned with new prompts mixed in
    taken = set(s["used"]) | {i for d in s["days"] for i in d}
    pool = [i for i in range(len(R)) if i not in taken]
    def fill(day, have):
        rng = random.Random(int(hashlib.md5(f"{g}:{day}".encode()).hexdigest(), 16))
        avail = [i for i in pool if live(i, day)]
        fams = {}
        for i in avail: fams.setdefault(R[i]["g"] or f"q{i}", []).append(i)
        for v in fams.values(): rng.shuffle(v)
        out = list(have); used_f = {R[i]["g"] or f"q{i}" for i in out}; shape = sum(1 for i in out if SHAPE.search(R[i]["g"]))
        kind = lambda i: " ".join(re.sub(r"[^\w ]", "", R[i]["p"].lower()).split()[:5])   # "name a jutsu used by": same kind of question
        used_k = {kind(i) for i in out}
        want_char = 0
        if g == "anime" and sum(R[i]["c"] for i in avail) >= 30: want_char = 1 + rng.randrange(2) - sum(R[i]["c"] for i in out)
        while len(out) < PER_DAY:
            need_char = want_char > 0
            base = [(f, v) for f, v in fams.items() if v and f not in used_f and not (SHAPE.search(f) and shape)
                    and (R[v[0]]["c"] == need_char if g == "anime" and want_char >= 0 else True)]
            cands = [(f, v) for f, v in base if kind(v[0]) not in used_k] or base
            if not cands: cands = [(f, v) for f, v in fams.items() if v and f not in used_f]
            if not cands: cands = [(f, v) for f, v in fams.items() if v]
            if not cands: return None
            top = max(len(v) for _, v in cands); f, v = rng.choice([c for c in cands if len(c[1]) >= top * 0.8])   # biggest families first: fewest forced pairs later
            i = v.pop(0); out.append(i); pool.remove(i); used_f.add(f); used_k.add(kind(i)); shape += bool(SHAPE.search(f))
            if R[i]["c"]: want_char -= 1
        return out
    k = frozen
    while s["start"] + k <= tdn + AHEAD:
        day = s["start"] + k
        have = s["days"][k] if k < len(s["days"]) else []
        if len(have) >= PER_DAY: k += 1; continue
        got = fill(day, have)
        if got is None: print(f"  {g}: unused pool ran out on day {day}"); break
        if k < len(s["days"]): s["days"][k] = got
        else: s["days"].append(got); s["dbl"].append(int(hashlib.md5(f"{g}:dbl:{day}".encode()).hexdigest(), 16) % PER_DAY)
        k += 1
    s["dbl"] = s["dbl"][:len(s["days"])]
    save_sched(g, s)
    left = [i for i in pool if live(i, tdn + 1)]
    ahead = s["start"] + len(s["days"]) - 1 - tdn
    print(f"{g:9} scheduled through day {s['start'] + len(s['days']) - 1} ({ahead} days ahead) · unused Daily-ready prompts left: {len(left)} (+{len(left) // PER_DAY} days) · runway {ahead + len(left) // PER_DAY} days")
