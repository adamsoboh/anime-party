"""Safe edits to a built data-<topic>.js without moving any prompt (saved games point at prompts by position).

  b = Bank("naruto", start="2026-12-23")    # day the changes reach the Daily (Endless/Party get them at once)
  b.retire(i, why)          prompt leaves (field r, and rf = start day)
  b.reword(i, text, note)   new wording; old text kept in k so the Daily schedule never shifts
  b.example(i, name)        the 10-point example answer shown with the prompt
  b.keep_answers(i, fn)     drop answers where fn(name) is False (refuses if it would change thin status)
  b.add(p, note, family, names, example)   new prompt at the end (af = start day); names best-known first
  b.rename_entity(old, new) fix an answer's display name everywhere (old stays accepted as an alias)
  b.save()
Every action is logged to b.log for the summary."""
import json, re, os, datetime
ROOT = os.path.join(os.path.dirname(__file__), "..")

def unpack(e):
    ids, c = [], 0
    for d in (e or "").split(","):
        if d: c += int(d, 36); ids.append(c)
    return ids
def pack(ids):
    out, prev = [], 0
    for i in sorted(set(ids)):
        out.append(_b36(i - prev)); prev = i
    return ",".join(out)   # same as build_banks.pack: no trailing comma (the engine would read one as NaN)
def _b36(n):
    s = "0123456789abcdefghijklmnopqrstuvwxyz"; o = ""
    while True:
        n, r = divmod(n, 36); o = s[r] + o
        if not n: return o
def daynum(iso):
    return (datetime.date.fromisoformat(iso) - datetime.date(2026, 1, 1)).days + 1

class Bank:
    def __init__(self, topic, start):
        self.topic, self.fp = topic, os.path.join(ROOT, f"data-{topic}.js")
        src = open(self.fp).read()
        self.head = src[:src.index("window.ENT = ")]
        self.ENT = json.loads(re.search(r"window\.ENT = (\[.*?\]);\n", src).group(1))
        self.ADULT = json.loads(re.search(r"window\.ADULT = (\".*?\");\n", src).group(1))
        self.rows = [json.loads(l.rstrip(",")) for l in src.split("\n") if l.startswith('{"p"')]
        self.orig_rows = [dict(r) for r in self.rows]
        self.day = daynum(start); self.log = []
        self.by = {}
        for i, e in enumerate(self.ENT):
            for n in e.split("/"): self.by.setdefault(n.strip().lower(), i)
        self.orig_thin = [self.thin(r) for r in self.rows]; self.unthinned = set()
    # ---------- helpers
    def live(self): return [(i, r) for i, r in enumerate(self.rows) if not r.get("r")]
    def find(self, text):
        hits = [i for i, r in enumerate(self.rows) if r["p"] == text or r.get("k") == text]
        if not hits: raise KeyError(f"{self.topic}: no prompt {text!r}")
        return hits[0]
    def names(self, i):
        r = self.rows[i]
        if r.get("e"): return [self.ENT[j].split("/")[0] for j in unpack(r["e"])]
        return [p[:p.rfind(":")].split("/")[0] for p in r["a"].split("|")]
    def thin(self, r): return (len(unpack(r["e"])) if r.get("e") else len(r.get("a", "").split("|"))) < 20
    def ent_id(self, name, aliases=()):
        k = name.strip().lower()
        if k in self.by: return self.by[k]
        self.ENT.append("/".join([name] + [a for a in aliases if a.lower() not in self.by]))
        i = len(self.ENT) - 1
        for n in [name, *aliases]: self.by.setdefault(n.lower(), i)
        return i
    # ---------- actions
    def retire(self, i, why):
        if isinstance(i, str): i = self.find(i)
        r = self.rows[i]
        if r.get("r"): return
        r["r"], r["rf"] = 1, self.day; self.log.append(("cut", r["p"], why))
    def reword(self, i, text, note=None, why=""):
        if isinstance(i, str): i = self.find(i)
        r = self.rows[i]
        if r["p"] == text: return
        r.setdefault("k", r["p"]); self.log.append(("reword", r["p"], f"→ {text}" + (f" ({why})" if why else ""))); r["p"] = text
        if note: r["n"] = note
    def example(self, i, name, why=""):
        if isinstance(i, str): i = self.find(i)
        r = self.rows[i]
        if name not in self.names(i): raise ValueError(f"{self.topic}: example {name!r} is not an answer of {r['p']!r}")
        if r.get("x") != name: self.log.append(("example", r["p"], f"{r.get('x') or '(none)'} → {name}" + (f" ({why})" if why else ""))); r["x"] = name
    def keep_answers(self, i, fn, why):
        if isinstance(i, str): i = self.find(i)
        r = self.rows[i]
        if r.get("e"):
            ids = unpack(r["e"]); keep = [j for j in ids if fn(self.ENT[j].split("/")[0])]
            if len(keep) == len(ids): return 0
            new = dict(r, e=pack(keep))
        else:
            parts = r["a"].split("|"); keep = [p for p in parts if fn(p[:p.rfind(":")].split("/")[0])]
            if len(keep) == len(parts): return 0
            new = dict(r, a="|".join(keep))
        if self.thin(new) != self.thin(r):
            self.log.append(("skipped", r["p"], f"removing {why} would make it thin (keeps the Daily schedule unchanged)")); return 0
        n = (len(ids) if r.get("e") else len(parts)) - len(keep)
        r.update(new)
        if r.get("x") and r["x"] not in self.names(i): r["x"] = self.names(i)[0]
        self.log.append(("answers", r["p"], f"removed {n} ({why})")); return n
    def add_answers(self, i, names, why, unthin_ok=False, aliases=None, pool=None):
        """unthin_ok: a thin prompt (kept out of the Daily) may grow past 20 answers; it then joins the Daily from the
        start day only (af), so every earlier day's Daily is unchanged."""
        if isinstance(i, str): i = self.find(i)
        r = self.rows[i]
        if not r.get("e"): raise ValueError("add_answers works on list prompts only")
        ids = unpack(r["e"]); have = set(ids)
        def pick(n):   # several answers can share a name (an item and a skin line, say): use the one this prompt or its pool already has
            c = self._multi().get(n.strip().lower(), [])
            for grp in (have, pool or set()):
                for j in c:
                    if j in grp: return j
            return self.ent_id(n, (aliases or {}).get(n, ()))
        new = [pick(n) for n in names]; new = list(dict.fromkeys(j for j in new if j not in have))
        if not new: return 0
        cand = dict(r, e=pack(ids + new))
        if self.thin(cand) != self.thin(r):
            if not (unthin_ok and self.thin(r) and not self.thin(cand)):
                self.log.append(("skipped", r["p"], f"adding {why} would change thin status")); return 0
            cand["af"] = max(r.get("af", 0), self.day); self.unthinned.add(i)
            self.log.append(("joins Daily", r["p"], f"now {len(ids) + len(new)} answers, in the Daily from the start day"))
        r.update(cand); self.log.append(("answers", r["p"], f"added {len(new)} ({why})")); return len(new)
    def _multi(self):   # every answer id for each name or alias (rebuilt when answers are added)
        if getattr(self, "_mi_len", -1) != len(self.ENT):
            m = {}
            for j, e in enumerate(self.ENT):
                for x in e.split("/"): m.setdefault(x.strip().lower(), []).append(j)
            self._mi, self._mi_len = m, len(self.ENT)
        return self._mi
    def reorder(self, key):
        """Re-rank every answer: entities are re-sorted by key(id) (lower = more popular = fewer points) and every
        prompt's ids and the adult list are remapped. Prompt order and answer sets don't change."""
        order = sorted(range(len(self.ENT)), key=lambda i: (key(i), i))
        new_of = {old: new for new, old in enumerate(order)}
        self.ENT = [self.ENT[o] for o in order]
        for r in self.rows:
            if r.get("e"): r["e"] = pack([new_of[j] for j in unpack(r["e"])])
        self.ADULT = pack([new_of[j] for j in unpack(self.ADULT)]); self._mi_len = -1
        self.by = {}
        for i, e in enumerate(self.ENT):
            for n in e.split("/"): self.by.setdefault(n.strip().lower(), i)
        self.log.append(("re-rank", "all answers", f"{len(order)} answers re-ranked"))
    def add(self, p, note, family, names, example=None, aliases=None):
        if any(r["p"] == p or r.get("k") == p for r in self.rows): raise ValueError(f"{self.topic}: duplicate prompt {p!r}")
        seen, ids = set(), []
        for n in names:
            if n.lower() in seen: continue
            seen.add(n.lower()); ids.append(self.ent_id(n, (aliases or {}).get(n, ())))
        # answers are ranked by entity order; new entities land at the end (rarest)
        row = {"p": p, "n": note, "e": pack(ids), "g": family, "x": example or names[0], "af": self.day}
        if example and example not in names: raise ValueError(f"example {example!r} not in answers of {p!r}")
        self.rows.append(row); self.log.append(("add", p, f"{len(set(ids))} answers"))
        return len(self.rows) - 1
    def rename_entity(self, old, new):
        i = self.by.get(old.lower())
        if i is None: return
        parts = self.ENT[i].split("/")
        if parts[0] == new: return
        if self.by.get(new.lower(), i) != i: return   # another answer already goes by that name; keep the tag so they stay distinct
        self.ENT[i] = "/".join([new] + [a for a in parts if a != new]); self.by[new.lower()] = i
    def save(self):
        for i, r in enumerate(self.rows):
            if i < len(self.orig_thin) and not r.get("r") and self.thin(r) != self.orig_thin[i] and i not in self.unthinned:
                raise RuntimeError(f"{self.topic}: thin status changed for {r['p']!r}")
        body = ",\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in self.rows)
        out = (self.head + "window.ENT = " + json.dumps(self.ENT, ensure_ascii=False, separators=(",", ":")) + ";\n"
               + "window.ADULT = " + json.dumps(self.ADULT) + ";\n" + "window.OPEN = [\n" + body + "\n];\n")
        open(self.fp, "w").write(out)
        return out
