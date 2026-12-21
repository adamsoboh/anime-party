"""Mark retired prompts in the built data-<topic>.js files without moving any prompt (saved games refer to prompts by position).
A retired prompt gets "r":1 (engine: out of Endless and Party at once, out of the Daily from RETIRED_FROM). A reworded prompt keeps its
old text in "k" so the Daily schedule doesn't shift. Rules live in curate.py (wordplay, naruto_fix).
Usage: python3 tools/retire.py [git-rev-of-unmarked-files]"""
import json, subprocess, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from curate import wordplay, naruto_fix
rev = sys.argv[1] if len(sys.argv) > 1 else None
for topic in ["anime", "naruto", "onepiece", "lol", "pokemon"]:
    f = f"data-{topic}.js"
    src = subprocess.check_output(["git", "show", f"{rev}:{f}"], text=True) if rev else open(f).read()
    out, n, r = [], 0, 0
    for line in src.split("\n"):
        if line.startswith('{"p"'):
            tail = "," if line.endswith(",") else ""
            o = json.loads(line.rstrip(","))
            c = {"p": o.get("k") or o["p"], "n": o.get("n", ""), "g": o.get("g", "")}
            old = c["p"]
            if wordplay(old) or (topic == "naruto" and not naruto_fix(c)): o["r"] = 1; n += 1
            elif c["p"] != old: o["k"] = old; o["p"] = c["p"]; o["n"] = c["n"]; r += 1
            line = json.dumps(o, ensure_ascii=False, separators=(",", ":")) + tail
        out.append(line)
    open(f, "w").write("\n".join(out)); print(topic, "retired", n, "reworded", r)
