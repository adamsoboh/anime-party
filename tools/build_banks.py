"""raw/ -> data-<topic>.js. Usage: python3 build_banks.py [topic ...]"""
import sys, re
from common import *
from aliases import HAND
from wikidata import Wiki
MIN = 50
OLD = {}   # existing hand-written prompts, read from the committed data files (HEAD copy kept in raw/old/)
def old_prompts(topic):
    s = open(os.path.join(RAW, "old", f"data-{topic}.js")).read()
    out = {}
    for m in re.finditer(r'\{"p": "([^"]+)", "n": "([^"]*)", "a": "((?:[^"\\]|\\.)*)"(, "c": 1)?\}', s):
        out[m.group(1)] = (m.group(2), m.group(3), bool(m.group(4)))
    return out
def header(topic):
    s = open(os.path.join(RAW, "old", f"data-{topic}.js")).read()
    return s[:s.index("window.OPEN")]

class Bank:
    def __init__(self, topic): self.topic = topic; self.prompts = []; self.dropped = []; self.hand = old_prompts(topic)
    def add(self, p, n, items, c=0):
        """items: list of dicts {name, aliases, score, adult}"""
        best = {}
        for it in items: it["aliases"] = list(it["aliases"]) + HAND.get(self.topic, {}).get(it["name"], [])
        for it in items:
            k = norm(it["name"])
            if not k: continue
            if k not in best or it["score"] > best[k]["score"]:
                if k in best: it["aliases"] = list(dict.fromkeys(it["aliases"] + best[k]["aliases"]))
                best[k] = it
            else: best[k]["aliases"] = list(dict.fromkeys(best[k]["aliases"] + it["aliases"]))
        items = list(best.values())
        if len(items) < MIN: self.dropped.append((p, len(items))); return False
        # an alias that points at two answers of this prompt is dropped (the engine asks "did you mean")
        owner = collections.Counter()
        for it in items:
            for a in set(map(norm, it["aliases"])): owner[a] += 1
        names = {norm(it["name"]) for it in items}
        for it in items: it["aliases"] = [a for a in it["aliases"] if owner[norm(a)] == 1 and norm(a) not in names]
        items.sort(key=lambda it: (-it["score"], len(it["name"]), it["name"]))
        t = tiers(len(items))
        a = "|".join(fmt_answer(it["name"], it["aliases"], tt, it.get("adult")) for it, tt in zip(items, t))
        self.prompts.append({"p": p, "n": n, "a": a, **({"c": 1} if c else {})}); return True
    def add_hand(self, p, c=None):
        if p not in self.hand: print("  !! missing hand prompt", p); return
        n, a, ch = self.hand[p]
        parts = a.split("|"); items = []
        for i, part in enumerate(parts):
            cut = part.rindex(":"); nm = part[:cut].split("/"); tier = int(part[cut+1:])
            items.append({"name": nm[0], "aliases": nm[1:], "score": -(tier * 100000 + i)})
        self.add(p, n, items, c=ch if c is None else c)
    def write(self):
        fp = os.path.join(ROOT, f"data-{self.topic}.js")
        with open(fp, "w") as f:
            f.write(header(self.topic) + "window.OPEN = [\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in self.prompts) + "\n];\n")
        print(f"{self.topic}: {len(self.prompts)} prompts, {os.path.getsize(fp)/1e6:.2f} MB, dropped {self.dropped}")

MEDIA = {"anime", "adventures", "manga", "game", "games", "tcg", "pokémon adventures", "pokémon", "masters", "movie", "film", "series", "character", "video game", "novel", "episode", "ova", "anime and manga", "manga and anime", "pocket monsters"}
BAD = re.compile(r"/|^List of |disambiguation|^Category:|^Template:", re.I)
def items_from(W, keys, flt=None, score=None, extra=None, excl=(), keep_paren=False, alias_ok=None):
    titles = []
    for k in keys: titles += W.sets.get(k, [])
    ex = {norm(x) for x in excl}
    titles = [t for t in dict.fromkeys(titles) if not BAD.search(t) and norm(strip_paren(t)) not in ex and norm(t) not in ex and (not flt or flt(t))]
    sc = score or W.scorer(titles)
    coll = collections.Counter(norm(strip_paren(t)) for t in titles)
    out = []
    for t in titles:
        pm = re.search(r"\(([^()]*)\)\s*$", t); media = pm and pm.group(1).strip().lower() in MEDIA
        name = t if (pm and not media and (keep_paren or coll[norm(strip_paren(t))] > 1)) else strip_paren(t)
        al = W.aliases(t) + (extra or {}).get(t, [])
        if alias_ok: al = [a for a in al if alias_ok(name, a)]
        out.append({"name": name, "aliases": al, "score": sc(t, 0)})
    return out
