"""Build the Naruto round 6 review page from /tmp/n6.json into /home/claude/review6/index.html."""
import json, os
OUT = "/home/claude/review6"; os.makedirs(OUT, exist_ok=True)
C = json.load(open("/tmp/n6.json"))
rows = []
for i, o in enumerate(C):
    a = o["all"]
    rows.append({"id": f"n6-{i+1}", "fam": o["fam"], "p": o["p"], "note": o["note"], "src": o["src"], "n": o["n"], "ex": o["ex"],
                 "top": a[:12], "mid": a[len(a)//2 - 3: len(a)//2 + 3] if len(a) > 30 else [], "last": a[-6:], "all": a[:400], "more": max(0, len(a) - 400)})
data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")
html = open(os.path.join(os.path.dirname(__file__), "review6_template.html")).read().replace("/*DATA*/[]", data)
open(f"{OUT}/index.html", "w").write(html)
print(len(rows), "questions,", round(len(html) / 1024), "KB")
