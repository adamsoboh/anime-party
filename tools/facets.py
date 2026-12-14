"""Shared prompt emitter. atoms = (family, 'pre'|'suf', text, set_of_keys, prio). Singles first, then prefix x suffix pairs."""
import random, collections
def art(w): return "an" if (w[0].lower() in "aeiou" or (len(w) == 1 and w.lower() in "fhlmnrsx")) else "a"
def emit(B, atoms, ents, kind, fmt, notes, famname, room=600, seed=1, c=0, minimum=None, prio_pairs=6, single_cap=None):
    """ents: key -> entity. fmt(pre_text_or_None, suf_text_or_None) -> question text."""
    minimum = minimum or B.min
    n0 = len(B.cands)
    def mk(a_set): return [ents[k] for k in a_set if k in ents]
    for a in sorted(atoms, key=lambda a: (a[4], a[0], a[2])):
        B.prompt(fmt(a[2] if a[1] == "pre" else None, a[2] if a[1] == "suf" else None), notes.get(a[0], ""), mk(a[3]), kind, g=famname[a[0]], c=c, prio=a[4])
    pres = [a for a in atoms if a[1] == "pre"]; sufs = [a for a in atoms if a[1] == "suf"]
    pairs = [(p, s) for p in pres for s in sufs if len(p[3] & s[3]) >= minimum]
    random.Random(seed).shuffle(pairs)
    by = collections.defaultdict(list)
    for p, s in pairs: by[s[0]].append((p, s))
    n1 = len(B.cands)
    while len(B.cands) - n1 < room and any(by.values()):
        for fam in sorted(by):
            if by[fam]:
                p, s = by[fam].pop()
                B.prompt(fmt(p[2], s[2]), notes.get(s[0], ""), mk(p[3] & s[3]), kind, g=famname[s[0]], c=c, prio=prio_pairs)
    return len(B.cands) - n0
