"""Naruto bank: wiki sets + infoboxes + page links -> 1,000+ prompts (min 30 answers)."""
import re
from wikigen import *
from wikidata import Wiki
from facets import emit, art
def run():
    W = Wiki("naruto"); B = Bank("naruto", min_answers=30); I = W.info; O = W.out
    CH = wiki_entities(B, W, ["characters"], "char")
    JU = wiki_entities(B, W, ["jutsu"], "jutsu")
    print("characters", len(CH), "jutsu", len(JU))
    names = {t: e["name"] for t, e in CH.items()}
    atoms = []
    def add(fam, kind, text, st, prio=3): atoms.append((fam, kind, text, st, prio))
    def S(f): return {t for t in CH if f(I.get(t, {}))}
    # --- character facets from infoboxes ---
    add("gender", "pre", "female", S(lambda f: f.get("gender") == "Female"), 1); add("gender", "pre", "male", S(lambda f: f.get("gender") == "Male"), 1)
    add("status", "pre", "deceased", S(lambda f: "Deceased" in f.get("deceased state", "")), 1); add("status", "pre", "living", S(lambda f: f.get("deceased state", "").startswith("Alive")), 1)
    add("species", "suf", "who isn't human", S(lambda f: f.get("species") not in ("Human", "", None)), 2)
    add("boruto", "suf", "who appears in Boruto", S(lambda f: f.get("boruto") == "Yes" or f.get("boruto anime") == "Yes"), 1)
    add("boruto", "suf", "who first appeared in Naruto Part I", S(lambda f: (first_int(f.get("anime debut")) or 9999) <= 220), 2)
    add("boruto", "suf", "who first appeared in Naruto Shippuden", S(lambda f: 220 < (first_int(f.get("anime debut")) or 0) <= 720), 2)
    add("boruto", "suf", "who is anime-only (no manga debut)", S(lambda f: f.get("anime debut") and not f.get("manga debut")), 2)
    add("boruto", "suf", "who first appeared in the manga", S(lambda f: bool(f.get("manga debut"))), 3)
    for lab, fld in (("a movie", "movie debut"), ("a video game", "game debut"), ("a light novel", "novel debut"), ("an OVA", "ova debut")):
        add("debut medium", "suf", f"who debuted in {lab}", S(lambda f, fld=fld: bool(f.get(fld))), 2)
    for b in "A B AB O".split(): add("blood", "suf", f"with blood type {b}", S(lambda f, b=b: f.get("blood type", "").strip().upper().startswith(b) and (b in ("AB",) or f.get("blood type", "").strip().upper() == b)), 3)
    for lo in range(1, 720, 30):
        add("debut episode", "suf", f"who debuted in anime episodes {lo} to {lo + 29}", S(lambda f, lo=lo: lo <= (first_int(f.get("anime debut")) or -1) <= lo + 29), 3)
    for lo in range(1, 700, 25):
        add("debut chapter", "suf", f"who debuted in manga chapters {lo} to {lo + 24}", S(lambda f, lo=lo: lo <= (first_int(f.get("manga debut")) or -1) <= lo + 24), 3)
    def multi(field, fam, fmt, minn=30, prio=2, skip=()):
        cnt = collections.defaultdict(set)
        for t in CH:
            for x in plist(I.get(t, {}).get(field, "")): cnt[x].add(t)
        for x, st in sorted(cnt.items(), key=lambda kv: -len(kv[1])):
            if len(st) >= minn and x not in skip: add(fam, "suf", fmt.format(x), st, prio)
    multi("affiliations", "affiliation", "who is affiliated with {}")
    multi("occupations", "occupation", "whose occupation includes {}", prio=3)
    multi("nature type", "nature", "who can use {}", prio=2)
    multi("classification", "classification", "classified as {}", prio=3)
    multi("clan", "clan", "from the {}", prio=3)
    multi("japanese voice", "voice", "voiced in Japanese by {}", prio=3); multi("english voice", "voice", "voiced in English by {}", prio=3)
    multi("teams", "team", "who has been on {}", prio=3, minn=30)
    letter_atoms(add, names, "name letters", "whose name starts with")
    LN = {t: letters(n_) for t, n_ in names.items()}
    for sub in ("ko", "ka", "ta", "ra", "ri", "mi", "ki", "sa", "na", "shi", "chi", "tsu", "ru", "ro", "yu", "ha", "ma", "da", "ya", "an", "en", "er", "ar", "on", "in", "maru", "uchiha", "uzumaki", "hyuga", "kun", "chan", "sama", "ou", "uu", "ii", "ake", "ato", "ori", "aku", "oku", "iku"):
        add("name parts", "suf", f"with “{sub}” in their name", {t for t, l in LN.items() if sub in l}, 3)
    # --- link graph: arcs, jutsu users ---
    key = {}
    for t in CH: key[norm(t)] = ("c", t)
    for t in W.sets.get("arcs", []): key.setdefault(norm(t), ("a", t))
    for t in JU: key.setdefault(norm(t), ("j", t))
    appears = collections.defaultdict(set); uses = collections.defaultdict(set); usedby = collections.defaultdict(set)
    for t in CH:
        for l in O.get(t, {}).get("l", []):
            kind_, tt = key.get(norm(l), (None, None))
            if kind_ == "a": appears[tt].add(t)
            elif kind_ == "j": uses[tt].add(t); usedby[t].add(tt)
    for a, st in appears.items():
        if len(st) >= 30: add("arc", "suf", f"who appears in the {strip_paren(a).replace(' Arc', '')} Arc", st, 2)
    for j, st in sorted(uses.items(), key=lambda kv: -len(kv[1])):
        if len(st) >= 30: add("uses jutsu", "suf", f"who uses {strip_paren(j)}", st, 2)
    for name, st in link_hubs(W, list(CH), 30, maxn=230, skip=["Naruto", "Boruto", "Masashi Kishimoto"]).items():
        add("connected to", "suf", f"connected to {name}", st, 3)
    def fmt(pre, suf):
        if pre and suf: return f"Name {art(pre)} {pre} Naruto character {suf}"
        if pre: return f"Name {art(pre)} {pre} Naruto character"
        return f"Name a Naruto character {suf}"
    fam = {k: "char " + k for k in {a[0] for a in atoms}}
    notes = {"arc": "Based on appearances in the story arc.", "uses jutsu": "Based on the wiki's character pages.", "connected to": "Based on links between the character pages on the wiki."}
    B.prompt("Name a Naruto or Boruto character", "Hundreds of named shinobi across Naruto, Shippuden and Boruto. Deep cuts score big.", list(CH.values()), "char", g="char:all", c=1, prio=0)
    n = emit(B, atoms, CH, "char", fmt, notes, fam, room=800, seed=4, c=1)
    print("character prompts", n)
    # jutsu used by a character
    for t, st in sorted(usedby.items(), key=lambda kv: -len(kv[1])):
        if len(st) >= 30: B.prompt(f"Name a jutsu used by {names.get(t, strip_paren(t))}", "Based on the wiki's character pages.", [JU[j] for j in st if j in JU], "jutsu", g="jutsu by user", prio=2)
    # --- jutsu facets ---
    jat = []
    def jadd(fam_, kind, text, st, prio=3): jat.append((fam_, kind, text, st, prio))
    JN = {t: e["name"] for t, e in JU.items()}
    for nat in ("Fire", "Water", "Wind", "Earth", "Lightning", "Lava", "Boil", "Dust", "Magnet", "Storm", "Wood", "Ice", "Scorch", "Steam", "Explosion", "Yin", "Yang", "Yin-Yang", "Sound", "Crystal", "Swift", "Particle", "Magma"):
        jadd("jutsu nature", "pre", f"{nat} Release", {t for t, n_ in JN.items() if n_.startswith(nat + " Release") or n_.startswith(nat + " Style")}, 1)
    wc = collections.Counter(w for n_ in JN.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
    stop = set("the and release technique jutsu art style secret with from".split())
    for w, n in wc.most_common(160):
        if n >= 30 and w not in stop: jadd("jutsu words", "suf", f"with “{w.title()}” in its name", {t for t, n_ in JN.items() if w in n_.lower()}, 2)
    jadd("jutsu words", "suf", "that has “Technique” in its name", {t for t, n_ in JN.items() if "technique" in n_.lower()}, 2)
    jadd("jutsu words", "suf", "that has “Jutsu” in its name", {t for t, n_ in JN.items() if "jutsu" in n_.lower()}, 2)
    jadd("jutsu words", "suf", "that has “Art” in its name", {t for t, n_ in JN.items() if re.search(r"\bart\b", n_.lower())}, 2)
    jadd("jutsu words", "suf", "that has a number in its name", {t for t, n_ in JN.items() if re.search(r"\d", n_)}, 2)
    jadd("jutsu words", "suf", "that has a colon in its name", {t for t, n_ in JN.items() if ":" in n_}, 2)
    letter_atoms(jadd, JN, "jutsu letters", "whose name starts with", ends=True)
    def jfmt(pre, suf):
        if pre and suf: return f"Name {art(pre)} {pre} jutsu {suf}"
        if pre: return f"Name {art(pre)} {pre} jutsu"
        return f"Name a jutsu {suf}"
    B.prompt("Name a Naruto jutsu or ninja technique", "Thousands of named techniques exist.", list(JU.values()), "jutsu", g="jutsu:all", prio=0)
    for name, st in link_hubs(W, list(JU), 30, maxn=300).items(): jadd("jutsu connected", "suf", f"connected to {name}", st, 3)
    n = emit(B, jat, JU, "jutsu", jfmt, {}, {k: k for k in {a[0] for a in jat}}, room=400, seed=6)
    print("jutsu prompts", n)
    # --- episodes and chapters ---
    for key, kind, noun, pl in (("episodes", "episode", "an episode of Naruto, Shippuden or Boruto", "episode"), ("chapters", "chapter", "a Naruto or Boruto manga chapter", "chapter")):
        EN = wiki_entities(B, W, [key], "wk:" + kind, excl=())
        nm = {t: e["name"] for t, e in EN.items()}; eat = []
        def eadd(f_, k_, tx, st, pr=3, eat=eat): eat.append((f_, k_, tx, st, pr))
        wc = collections.Counter(w for n_ in nm.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
        stop = set("the and for with from that this you your are was his her what who why how not but all".split())
        for w, n in wc.most_common(120):
            if n >= 30 and w not in stop: eadd(pl + " words", "suf", f"with “{w.title()}” in the title", {t for t, n_ in nm.items() if w in n_.lower()}, 2)
        for lab, rx in (("an exclamation mark", r"!"), ("a question mark", r"\?"), ("a colon", r":"), ("a number", r"\d"), ("an ellipsis", r"…|\.\.\.")):
            eadd(pl + " shape", "suf", f"with {lab} in the title", {t for t, n_ in nm.items() if re.search(rx, n_)}, 2)
        eadd(pl + " shape", "suf", "whose title starts with “The”", {t for t, n_ in nm.items() if n_.lower().startswith("the ")}, 2)
        for n_w in (2, 3, 4, 5, 6): eadd(pl + " shape", "suf", f"whose title has {n_w} words", {t for t, n_ in nm.items() if len(n_.split()) == n_w}, 3)
        eadd(pl + " shape", "suf", "whose title has 7 or more words", {t for t, n_ in nm.items() if len(n_.split()) >= 7}, 3)
        letter_atoms(eadd, nm, pl + " letters", "whose title starts with", ends=False, lens=False, extra=False)
        for hub, st in link_hubs(W, list(EN), 30, maxn=250, skip=["Naruto", "Boruto", "Anime", "Manga"]).items():
            if not re.match(r"^(Episode|Chapter|Volume|Arc)\b", hub): eadd(pl + " features", "suf", f"featuring {hub}", st, 3)
        B.prompt(f"Name {noun}", f"Titles from the anime and manga. {'Boruto episodes count too.' if kind == 'episode' else ''}".strip(), list(EN.values()), "wk:" + kind, g="naruto:" + pl, prio=0)
        efmt = lambda pre, suf, noun=noun: f"Name {noun} {suf}"
        n = emit(B, eat, EN, "wk:" + kind, efmt, {}, {k: "naruto:" + pl for k in {a_[0] for a_ in eat}}, room=0)
        print(pl, "prompts", n)
    # --- the other sets ---
    for p_, n_, keys, kind, kw in (("Name a ninja tool, weapon or item", "Kunai are too easy. Think deeper.", ["tools"], "tool", {}), ("Name a place in the Naruto world", "Villages, countries, landmarks and battlefields.", ["places"], "place", {}),
            ("Name a Naruto clan", "Famous bloodlines and forgotten families.", ["clans"], "clan", {}), ("Name a team or organization in Naruto", "Squads, task forces and secret groups.", ["teams"], "team", {}),
            ("Name a Naruto story arc or big event", "Manga, anime and filler arcs.", ["arcs"], "arc", {}), ("Name a Naruto term", "Ranks, concepts and world terminology.", ["terms"], "term", {}),
            ("Name a Naruto song", "Openings, endings and soundtrack themes.", ["songs"], "song", {}), ("Name a Naruto video game", "Ultimate Ninja, Storm and every other game.", ["games"], "game", {"keep_paren": True}),
            ("Name a creature or animal in Naruto", "Summons, ninken, tailed beasts and wild animals.", ["creatures"], "creature", {}),
            ("Name a country or land in Naruto", "Lands, countries and islands.", ["countries"], "country", {}), ("Name a hidden village or settlement in Naruto", "Villages big and tiny.", ["villages"], "village", {}),
            ("Name a Kekkei Genkai or special bloodline in Naruto", "Bloodline limits and special abilities.", ["kekkei"], "kekkei", {})):
        ents = wiki_entities(B, W, keys, "wk:" + kind, **kw)
        B.prompt(p_, n_, list(ents.values()), "wk:" + kind, g="naruto:" + kind, prio=0)
        if len(ents) >= 60:   # letters for the bigger lists
            nm = {t: e["name"] for t, e in ents.items()}; la = []
            letter_atoms(lambda f_, k_, tx, st, pr=3: la.append((f_, k_, tx, st, pr)), nm, "wk letters", "whose name starts with", ends=False, lens=False, extra=False)
            emit(B, la, ents, "wk:" + kind, lambda pre, suf, p_=p_: p_.replace("Name a ", "Name a ", 1) + " " + suf if False else f"{p_} {suf}", {}, {"wk letters": "naruto:" + kind}, room=0)
    # --- requested casual prompts, straight from the infoboxes ---
    def has(f, field, rx): return re.search(rx, f.get(field, ""), re.I) is not None
    asc = lambda f: f.get("affiliations", "")
    NAMED = (("Name a Naruto character who died", "Characters whose infobox says deceased.", S(lambda f: has(f, "deceased state", r"^deceased"))),
             ("Name a Naruto character who appears in Boruto", "Anyone from the Boruto era counts.", S(lambda f: f.get("boruto") == "Yes" or f.get("boruto anime") == "Yes")),
             ("Name a kunoichi (female ninja) in Naruto", "Female shinobi from any village.", S(lambda f: f.get("gender") == "Female" and has(f, "affiliations", r"gakure"))),
             ("Name a Naruto character who is a Konoha ninja", "Anyone from the Hidden Leaf Village.", S(lambda f: has(f, "affiliations", r"Konohagakure"))),
             ("Name a ninja from a village other than the Hidden Leaf", "Sand, Mist, Cloud, Stone, Rain and the rest.", S(lambda f: has(f, "affiliations", r"(Suna|Kiri|Kumo|Iwa|Ame|Oto|Taki|Kusa|Yuga|Hoshi|Uzu)gakure"))),
             ("Name a jonin in Naruto", "Elite ninja of any village.", S(lambda f: has(f, "occupations", r"J[oō]nin|Jounin"))),
             ("Name a Naruto character who fought in the Fourth Great Ninja War", "Members of the Allied Shinobi Forces and their enemies.", S(lambda f: has(f, "affiliations", r"Allied Shinobi|Fourth Shinobi World War") or has(f, "occupations", r"Allied Shinobi"))),
             ("Name a Naruto character with a Kekkei Genkai", "Bloodline limits like Sharingan, Byakugan and Wood Release.", S(lambda f: has(f, "classification", r"Kekkei|bloodline") or has(f, "unique traits", r"Kekkei|Sharingan|Byakugan|Rinnegan"))),
             ("Name a Naruto character who is part of a clan", "Uchiha, Hyuga, Nara, Akimichi and more.", S(lambda f: bool(f.get("clan")))))
    for q_, n_, st in NAMED:
        print("  naruto named", len(st), q_); B.prompt(q_, n_, [CH[t] for t in st if t in CH], "char", g="char casual", c=1, prio=1, nogate=True, nodup=True)
    for p_ in ("Name a Naruto villain or antagonist", "Name a rank, title, team or group in Naruto"):
        B.add_hand(p_, c=1 if "villain" in p_ else 0)
    return B
if __name__ == "__main__":
    B = run(); B.write(max_prompts=1500)
