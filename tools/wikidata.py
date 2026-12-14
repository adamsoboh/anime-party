"""Loads a wiki's sets, aliases (redirects) and popularity scores."""
from common import *
class Wiki:
    def __init__(self, w):
        d = os.path.join(RAW, w); self.w = w
        self.sets = jload(d + "/sets.json", {}); self.red = jload(d + "/redirects.json", {})
        self.api = jload(d + "/links.json", {}); self.api.update(jload(d + "/deep.json", {})); self.out = jload(d + "/outlinks.json", {})
        self.info = jload(d + "/infobox.json", {})
        self.alias_of = collections.defaultdict(list)
        for t, rs in self.red.items():
            for r in rs: self.alias_of[t].append(r)
        self.score = self._scores()
    def _scores(self):
        titles = {t for v in self.sets.values() for t in v}
        if len(self.api) >= 0.97 * len(titles):   # real wiki backlink counts (capped near 1000)
            c = self.corpus(); return {t: self.api.get(t, 0) + c.get(t, 0) / 1e4 for t in titles}
        if self.out:   # backlinks counted from the answer corpus (how many wiki pages link to each answer)
            key = {}
            for t in titles: key[norm(t)] = t
            for t, rs in self.red.items():
                for r in rs: key.setdefault(norm(r), t)
            c = collections.Counter()
            for src, o in self.out.items():
                tg = {key.get(norm(l)) for l in o["l"]}; tg.discard(None); tg.discard(src)
                for t in tg: c[t] += 1
            return {t: c[t] + (self.out.get(t, {}).get("n", 0) / 1e7) for t in titles}   # page length breaks ties
        return {t: self.api.get(t, 0) for t in titles}
    def scorer(self, titles):
        """True wiki backlinks when (nearly) every title has them; otherwise the in-corpus link count."""
        if titles and sum(t in self.api for t in titles) >= 0.97 * len(titles) and self.api:
            c = self.corpus(); return lambda t, d=0: self.api.get(t, 0) + c.get(t, 0) / 1e4
        c = self.corpus()
        return lambda t, d=0: c.get(t, 0)
    def corpus(self):
        if getattr(self, "_corpus", None) is None:
            titles = {t for v in self.sets.values() for t in v}; key = {norm(t): t for t in titles}
            for t, rs in self.red.items():
                for r in rs: key.setdefault(norm(r), t)
            c = collections.Counter()
            for src, o in self.out.items():
                tg = {key.get(norm(l)) for l in o["l"]}; tg.discard(None); tg.discard(src)
                for t in tg: c[t] += 1
            self._corpus = {t: c[t] + self.out.get(t, {}).get("n", 0) / 1e7 for t in titles}
        return self._corpus
    def have_scores(self):
        return bool(self.out) or len(self.api) >= 0.95 * len({t for v in self.sets.values() for t in v})
    def aliases(self, t, maxn=6):
        out = []
        base = norm(strip_paren(t))
        for a in self.alias_of.get(t, []):
            if len(a) > 40 or "/" in a or ":" in a or "disambig" in a.lower() or a.lower().startswith("list of"): continue
            if norm(a) == base or not norm(a): continue
            out.append(strip_paren(a))
        out = list(dict.fromkeys(out)); out.sort(key=lambda x: (len(x), x))
        return out[:maxn]
