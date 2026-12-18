"""raw/ -> data-<topic>.js. Usage: python3 build_banks.py [topic ...]"""
import sys, re, random
from common import *
from aliases import HAND
from wikidata import Wiki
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

def rnd(x): return int(x + 0.5)
def tiers(n):
    """Mirror of the engine's tierOf(): top 5% -> 1, next 15% -> 2, next 40% -> 3, rest -> 4, 3 rarest -> 5."""
    n1 = max(1, rnd(n * .05)); n2 = rnd(n * .15); n3 = rnd(n * .40)
    return [5 if i >= n - 3 else 1 if i < n1 else 2 if i < n1 + n2 else 3 if i < n1 + n2 + n3 else 4 for i in range(n)]
def pack(ids):
    out, prev = [], 0
    for i in ids: out.append(base36(i - prev)); prev = i
    return ",".join(out)
def base36(n):
    d = "0123456789abcdefghijklmnopqrstuvwxyz"
    if n == 0: return "0"
    s = ""
    while n: n, r = divmod(n, 36); s = d[r] + s
    return s

class Bank:
    """Shared answer table + prompts that list answer ids. Entities are (kind, name); within a kind they are
    ordered most common -> rarest, so a prompt's tiers come from each answer's rank inside the prompt."""
    def __init__(self, topic, min_answers=50, jaccard=0.85, fam_jaccard=0.65):
        self.topic = topic; self.min = int(os.environ.get("MIN", min_answers)); self.jac = jaccard; self.fjac = fam_jaccard; self.nbit = collections.Counter(); self.seen_q = set()
        self.gate = {}; self.ents = {}; self.cands = []; self.legacy = []; self.dropped = []; self.hand = old_prompts(topic)
    def entity(self, kind, name, aliases=(), score=0, adult=False):
        name = safe(name); k = (kind, norm(name))
        if not k[1]: return None
        hand = HAND.get(self.topic, {}).get(name, []); al = list(aliases) + hand
        e = self.ents.get(k)
        if e is None:
            self.ents[k] = e = {"kind": kind, "name": name, "al": [], "score": score, "adult": bool(adult), "id": None, "bit": self.nbit[kind]}; self.nbit[kind] += 1
        else:
            if score > e["score"]: e["score"] = score
            e["adult"] = e["adult"] or bool(adult)
        for a in al:
            a = safe(a)
            if norm(a) and norm(a) != k[1] and a not in e["al"]: e["al"].append(a)
        e.setdefault("force", set()).update(norm(safe(a)) for a in hand)
        return e
    def prompt(self, q, n, ents, kind, g=None, c=0, prio=5, min_answers=None, nogate=False, nodup=False):
        """ents: entity dicts. g = question family. Near-duplicates of an accepted prompt are refused here."""
        if NOPROMPT.search(q): self.dropped.append((q, "not family friendly")); return False
        ents = list({id(e): e for e in ents if e}.values()); g = g or q
        if len(ents) < (min_answers or self.min): self.dropped.append((q, len(ents))); return False
        if norm(q) in self.seen_q: return False
        gt = self.gate.get(kind)
        if gt and not nogate:   # recognizability gate: the k-th best-known answer must be well known, or casual players have nothing to say
            sc = sorted((e["score"] for e in ents), reverse=True)
            if len(sc) < gt[0] or sc[gt[0] - 1] < gt[1]: self.dropped.append((q, "not recognizable")); return False
        m = 0
        for e in ents: m |= 1 << e["bit"]
        size = len(ents)
        for o in ([] if nodup else self.cands):
            if o["k"] != kind: continue
            lo, hi = (size, o["size"]) if size < o["size"] else (o["size"], size)
            lim = self.fjac if o["g"] == g else self.jac
            if lo / hi < lim: continue
            if (m & o["mask"]).bit_count() / (m | o["mask"]).bit_count() >= lim: self.dropped.append((q, "near-duplicate")); return False
        self.seen_q.add(norm(q))
        self.cands.append({"p": q, "n": n, "k": kind, "ents": ents, "g": g, "c": 1 if c else 0, "prio": prio, "seq": len(self.cands), "mask": m, "size": size}); return True
    def add(self, p, n, items, c=0, kind=None, g=None, prio=5):
        kind = kind or ("char" if c else p)
        ents = [self.entity(kind, it["name"], it["aliases"], it["score"], it.get("adult")) for it in items]
        return self.prompt(p, n, ents, kind, g=g, c=c, prio=prio)
    def add_hand(self, p, c=None):
        if p not in self.hand: print("  !! missing hand prompt", p); return
        n, a, ch = self.hand[p]
        parts = a.split("|"); items = []
        for i, part in enumerate(parts):
            cut = part.rindex(":"); nm = part[:cut].split("/"); tier = int(part[cut+1:])
            items.append({"name": nm[0], "aliases": nm[1:], "score": -(tier * 100000 + i)})
        items = list({norm(it["name"]): it for it in items}.values())
        if len(items) < self.min: self.dropped.append((p, len(items))); return False
        items.sort(key=lambda it: -it["score"])
        self.legacy.append({"p": p, "n": n, "a": "|".join(fmt_answer(it["name"], it["aliases"], tt) for it, tt in zip(items, tiers(len(items)))),
                            **({"c": 1} if (ch if c is None else c) else {}), "g": "hand:" + p})
        return True
    def select(self, max_prompts):
        """Keep the best max_prompts candidates: lower prio first, the last (partial) prio class filled round-robin across families."""
        if not max_prompts or len(self.cands) <= max_prompts: return
        rng = random.Random(3); keep = []
        for pr in sorted({c["prio"] for c in self.cands}):
            cls = [c for c in self.cands if c["prio"] == pr]
            if len(keep) + len(cls) <= max_prompts: keep += cls; continue
            fams = collections.defaultdict(list)
            for c in cls: fams[c["g"]].append(c)
            for l in fams.values(): rng.shuffle(l)
            while len(keep) < max_prompts and any(fams.values()):
                for g in sorted(fams):
                    if fams[g] and len(keep) < max_prompts: keep.append(fams[g].pop())
            break
        self.dropped.append(("cap", len(self.cands) - len(keep))); self.cands = sorted(keep, key=lambda c: c["seq"])
    def write(self, out=None, max_prompts=None):
        self.select(max_prompts)
        # global alias hygiene: an alias that belongs to two answers of the same kind (or is another answer's name) is dropped
        owner = collections.defaultdict(set)
        for k, e in self.ents.items(): owner[(e["kind"], k[1])].add(id(e))
        for e in self.ents.values():
            for a in e["al"]: owner[(e["kind"], norm(a))].add(id(e))
        forced = {(e["kind"], f) for e in self.ents.values() for f in e.get("force", ())}   # hand-written nicknames always win
        for e in self.ents.values():
            e["al"] = [a for a in e["al"] if (norm(a) in e.get("force", ())) or ((e["kind"], norm(a)) not in forced and len(owner[(e["kind"], norm(a))]) == 1)][:8]
        for e in self.ents.values():   # suggestive or dark names stay accepted but are never listed to players
            if HIDE.search(e["name"]): e["adult"] = True
        try:
            from round2 import extend
            extend(self)
        except ImportError: pass
        from round3 import extend3
        extend3(self)
        from curate import curate
        self.cands = curate(self.topic, self.cands, self.dropped); keep = self.cands
        from hints import hint, fix_prompt, FALLBACK
        for c in keep:
            c["p"] = fix_prompt(c["p"])
            if not c["n"]: c["n"] = hint(c["p"]) or FALLBACK
        from curate import legacy_ok
        self.legacy = [l for l in self.legacy if legacy_ok(self.topic, l)]
        used = {id(e): e for c in keep for e in c["ents"]}.values()
        order = sorted(used, key=lambda e: (e["kind"], -e["score"], len(e["name"]), e["name"]))
        for i, e in enumerate(order): e["id"] = i
        prompts = []
        for c in sorted(keep, key=lambda c: c["seq"]):
            ids = sorted(e["id"] for e in c["ents"])
            byid = sorted(c["ents"], key=lambda e: e["id"]); c1 = max(3, min(10, rnd(len(byid) / 100)))
            ok = getattr(self, "ex_ok", None) or (lambda e: True)
            ex = next((e["name"] for e in byid[:c1] if not e["adult"] and ok(e)), "")
            prompts.append({"p": c["p"], "n": c["n"], "e": pack(ids), "g": c["g"], "x": ex, **({"c": 1} if c["c"] else {})})
        prompts += self.legacy
        fp = out or os.path.join(ROOT, f"data-{self.topic}.js")
        ent = ["/".join([e["name"]] + e["al"]) for e in order]
        with open(fp, "w") as f:
            f.write(header(self.topic) + "window.ENT = " + json.dumps(ent, ensure_ascii=False, separators=(",", ":")) + ";\n")
            f.write("window.ADULT = " + json.dumps(pack([e["id"] for e in order if e["adult"]])) + ";\n")
            f.write("window.OPEN = [\n" + ",\n".join(json.dumps(p, ensure_ascii=False, separators=(",", ":")) for p in prompts) + "\n];\n")
        fam = collections.Counter(p["g"].split(":")[0] for p in prompts)
        print(f"{self.topic}: {len(prompts)} prompts ({len(self.cands)} candidates), {len(order)} answers, {os.path.getsize(fp)/1e6:.2f} MB, {len(fam)} families, dropped {len(self.dropped)}")

MEDIA = {"anime", "adventures", "manga", "game", "games", "tcg", "pokémon adventures", "pokémon", "masters", "movie", "film", "series", "character", "video game", "novel", "episode", "ova", "anime and manga", "manga and anime", "pocket monsters"}
NOPROMPT = re.compile(r"suicid|self[- ]?harm|\brape|molest|incest|porn|hentai|nsfw|erotic|sexual|\bsex\b|nudity|bondage|fetish", re.I)
HIDE = re.compile(r"\b(sex\w*|porn\w*|hentai|ecchi|erotic\w*|ero|nude|nudity|naked|rape\w*|fuck\w*|shit|shitty|shittier|bitch\w*|incest|loli\w*|shota\w*|nsfw|fetish|bdsm|orgy|genital\w*|boob\w*|booby|nipple\w*|slut\w*|whore\w*|pussy|vagina|penis|cunt|suicid\w*|molest\w*|pedo\w*|masturbat\w*|panty|panties|bikini|lingerie|futanari|harem|tits?|bangable|anal)\b", re.I)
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
