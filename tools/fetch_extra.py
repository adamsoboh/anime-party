"""Character lists for Avatar: The Last Airbender and Yu-Gi-Oh! (wiki categories ranked by incoming links)."""
import json, os, sys, mw, collections
OUT = os.path.join(os.path.dirname(__file__), "..", "raw", "extra_chars.json")
def members(wiki, cat, limit=6000):
    out, cont = [], {}
    while len(out) < limit:
        r = mw.get(wiki, action="query", list="categorymembers", cmtitle=cat, cmlimit="500", cmnamespace="0", **cont)
        out += [m["title"] for m in r["query"]["categorymembers"]]
        if "continue" not in r: break
        cont = {"cmcontinue": r["continue"]["cmcontinue"]}
    return out
def links_here(wiki, titles):
    """number of pages linking to each title (via prop=linkshere in batches of 50, capped at 500)"""
    cnt = {}
    for i in range(0, len(titles), 50):
        b = titles[i:i + 50]; cont = {}
        while True:
            r = mw.get(wiki, action="query", prop="linkshere", titles="|".join(b), lhlimit="max", lhnamespace="0", **cont)
            for p in r["query"]["pages"]: cnt[p["title"]] = cnt.get(p["title"], 0) + len(p.get("linkshere", []))
            if "continue" not in r: break
            cont = {k: v for k, v in r["continue"].items() if k != "continue"}
    return cnt
res = {}
for key, wiki, cat in (("avatar", "avatar", "Category:Characters"), ("yugioh", "yugioh", "Category:Anime_characters")):
    pass
if __name__ == "__main__":
    res = {}
    for key, wiki, cats in (("avatar", "avatar", ["Category:Characters"]), ("yugioh", "yugioh", ["Category:Characters"])):
        t = []
        for c in cats: t += members(wiki, c)
        t = sorted(set(t)); print(key, len(t), t[:5]); res[key] = {"titles": t}
    json.dump(res, open(OUT, "w"))
