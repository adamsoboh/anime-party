"""Type-level review page: one card per question type with its questions inside. Usage: review_types.py OUT_DIR TITLE GAME=/tmp/x.json ..."""
import json, os, sys
out, title, specs = sys.argv[1], sys.argv[2], sys.argv[3:]
rows, fams = [], {}
for sp in specs:
    game, fp = sp.split("=", 1)
    for i, o in enumerate(json.load(open(fp))):
        a = o["all"]; key = f"{game} · {o['fam']}"
        q = {"id": f"{game[:3].lower()}-{len(rows)+1}", "p": o["p"], "n": o["n"], "ex": o["ex"], "note": o["note"], "top": a[:8], "last": a[-4:], "all": a[:300], "more": max(0, len(a) - 300), "src": o["src"]}
        rows.append(q); fams.setdefault(key, []).append(q)
types = [{"t": k, "qs": v} for k, v in fams.items()]
os.makedirs(out, exist_ok=True)
html = open(os.path.join(os.path.dirname(__file__), "review_types_template.html")).read()
html = html.replace("/*DATA*/[]", json.dumps(types, ensure_ascii=False).replace("</", "<\\/")).replace("{{TITLE}}", title)
open(f"{out}/index.html", "w").write(html); print(len(types), "types,", len(rows), "questions")
