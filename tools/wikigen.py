"""Helpers shared by the wiki-based banks (Naruto, One Piece, League)."""
import re, collections
from build_banks import *
from topics import META
def wiki_entities(B, W, keys, kind, excl=META, keep_paren=False, alias_ok=None, flt=None, scorer_titles=None):
    """title -> entity for every page of the given sets (names, aliases and rarity as in items_from)."""
    its = []
    for k in keys: its += W.sets.get(k, [])
    ex = {norm(x) for x in excl}
    titles = [t for t in dict.fromkeys(its) if not BAD.search(t) and norm(strip_paren(t)) not in ex and norm(t) not in ex and (not flt or flt(t))]
    sc = W.scorer(scorer_titles or titles)
    coll = collections.Counter(norm(strip_paren(t)) for t in titles)
    out = {}
    for t in titles:
        pm = re.search(r"\(([^()]*)\)\s*$", t); media = pm and pm.group(1).strip().lower() in MEDIA
        name = t if (pm and not media and (keep_paren or coll[norm(strip_paren(t))] > 1)) else strip_paren(t)
        al = W.aliases(t)
        if alias_ok: al = [a for a in al if alias_ok(name, a)]
        e = B.entity(kind, name, al, sc(t, 0))
        if e: out[t] = e
    return out
def plist(val):
    """'[[A]]~~Former, B<!-- x -->, {{t|x}} C' -> ['A', 'B', 'C']"""
    if not val: return []
    v = re.sub(r"<!--.*?-->", "", val); v = re.sub(r"\{\{.*?\}\}", "", v); v = re.sub(r"<[^>]+>", "", v)
    out = []
    for part in re.split(r",|;|\n|<br\s*/?>", v):
        part = re.sub(r"~~.*$", "", part); part = re.sub(r"~.*$", "", part)
        part = re.sub(r"\[\[([^\]|]*\|)?([^\]]*)\]\]", r"\2", part).strip(" '*")
        if part and len(part) < 60: out.append(part)
    return out
def first_int(v):
    m = re.search(r"\d+", v or ""); return int(m.group()) if m else None
def letters(s): return re.sub(r"[^a-z]", "", s.lower())
def letter_atoms(add, names, fam, noun_start="whose name starts with", prio=3, ends=True, lens=True, extra=True):
    """names: key -> display name. Adds starts-with / ends-with / length / shape atoms."""
    L = {k: letters(v) for k, v in names.items()}
    for c in "abcdefghijklmnopqrstuvwxyz":
        add(fam, "suf", f"{noun_start} {c.upper()}", {k for k, l in L.items() if l[:1] == c}, prio)
        if ends: add(fam, "suf", f"whose name ends with {c.upper()}", {k for k, l in L.items() if l[-1:] == c}, prio)
    if lens:
        for n in range(3, 13): add(fam, "suf", f"whose name has exactly {n} letters", {k for k, l in L.items() if len(l) == n}, prio)
        for n in (8, 10, 12, 14): add(fam, "suf", f"whose name has {n} or more letters", {k for k, l in L.items() if len(l) >= n}, prio)
        for n in (1, 2, 3, 4): add(fam, "suf", f"whose name has {n} word{'s' if n > 1 else ''}", {k for k, v in names.items() if len(v.split()) == n}, prio)
    if extra:
        add(fam, "suf", "whose name has a J, Q, X or Z", {k for k, l in L.items() if re.search(r"[jqxz]", l)}, prio)
        add(fam, "suf", "with a double letter in its name", {k for k, l in L.items() if re.search(r"(.)\1", l)}, prio)
        add(fam, "suf", "whose name starts with a vowel", {k for k, l in L.items() if l[:1] in "aeiou" and l}, prio)
        add(fam, "suf", "whose name ends with a vowel", {k for k, l in L.items() if l[-1:] in "aeiou" and l}, prio)
        add(fam, "suf", "whose name has 4 or more vowels", {k for k, l in L.items() if len(re.findall(r"[aeiou]", l)) >= 4}, prio)

META_HUB = re.compile(r"\b(Manga|Anime|Polls?|Colou?red|Volumes?|Chapters?|Episodes?|Wiki|Trivia|SBS|Databooks?|Covers?|Jump|Seasons?|Gallery|Template|Canon|Merchandise|Video Games?|Movies?|Films?|OVA|Specials?|Themes?|Openings?|Endings?|Soundtrack|Staff|Voice|Seiyuu|Debut|Appearances?|Translations?|Nippon|Pirate|Haki|Mobile|Storm|Revolution|Ultimate Ninja|Navigation|Infobox|Disambiguation|Category|Real World|Japan|Odex|Funimation|Viz|Shueisha|Toei)\b|^(Pirates?|Marines?|Anime|Manga)$", re.I)
def link_hubs(W, titles, minn=30, maxn=None, skip=(), min_frac=0.0):
    """hub display name -> set of titles whose wiki page links to it. Redirect variants are merged ('Konoha' -> 'Konohagakure')."""
    canon = {}
    for t in {t for v in W.sets.values() for t in v}: canon[norm(t)] = t
    for t, rs in W.red.items():
        for r in rs: canon.setdefault(norm(r), t)
    hubs = collections.defaultdict(set); disp = {}
    for t in titles:
        seen = set()
        for l in W.out.get(t, {}).get("l", []):
            k = norm(l)
            if not k or k in seen: continue
            seen.add(k)
            c = canon.get(k); key = norm(c) if c else k
            hubs[key].add(t); disp.setdefault(key, c or (l[:1].upper() + l[1:]))
    skipk = {norm(s) for s in skip}
    out = {}
    for k, st in hubs.items():
        if len(st) < minn or k in skipk or len(st) > len(titles) * (1 - min_frac) and min_frac: continue
        name = strip_paren(disp[k])
        if len(name) < 3 or re.match(r"^\d+$", name) or BAD.search(name) or META_HUB.search(name): continue
        out[name] = st
    return dict(sorted(out.items(), key=lambda kv: -len(kv[1]))[:maxn] if maxn else out)
