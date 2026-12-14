"""One Piece bank: wiki sets + category memberships + page links -> 1,000+ prompts (min 30 answers)."""
from wikigen import *
from wikidata import Wiki
from facets import emit, art
def char_phrase(cat):
    """category name -> ('pre'|'suf', text) for a character prompt, or None to skip."""
    c = cat
    if c.startswith(("Non-Canon", "Template", "Episodes", "Season", "One Piece", "Pages")) or "Episodes" in c or "Chapters" in c: return None
    m = re.match(r"^Characters Aged (\d+)–(\d+)$", c)
    if m: return ("suf", f"who is aged {m.group(1)} to {m.group(2)}")
    m = re.match(r"^(.*) Saga Antagonists$", c)
    if m: return ("suf", f"who was an antagonist of the {m.group(1)} Saga")
    m = re.match(r"^(.*) Devil Fruit Users$", c)
    if m: return ("suf", f"who ate a {m.group(1)} Devil Fruit")
    m = re.match(r"^(.*) Haki Users$", c)
    if m: return ("suf", f"who can use {m.group(1)} Haki")
    m = re.match(r"^(.*) Pirates Officers$", c)
    if m: return ("suf", f"who is an officer of the {m.group(1)} Pirates")
    m = re.match(r"^(.*) Pirates' Subordinates$", c)
    if m: return ("suf", f"who is a subordinate of the {m.group(1)} Pirates")
    m = re.match(r"^(.*) Residents$", c)
    if m: return ("suf", f"who is a resident of {m.group(1)}")
    fixed = {"Male Characters": ("pre", "male"), "Female Characters": ("pre", "female"), "Deceased Characters": ("pre", "deceased"), "Swordsmen": ("suf", "who is a swordsman"), "Pirate Captains": ("suf", "who is a pirate captain"),
             "Giants": ("suf", "who is a giant"), "Fish-Men": ("suf", "who is a Fish-Man"), "Children": ("suf", "who is a child"), "Pistol Users": ("suf", "who uses a pistol"), "Former Pirates": ("suf", "who is a former pirate"),
             "Flashback Introduction Characters": ("suf", "who was introduced in a flashback"), "Cover Story Introduction Characters": ("suf", "who debuted in a cover story"), "Odyssey Characters": ("suf", "who appears in the Odyssey story"),
             "Humans": ("suf", "who is human"), "Ninja-Pirate-Mink-Samurai Alliance": ("suf", "who is part of the Ninja-Pirate-Mink-Samurai Alliance"), "Antagonist Groups": ("suf", "who belongs to an antagonist group"),
             "Pets": ("suf", "who is a pet"), "Minks": ("suf", "who is a Mink")}
    if c in fixed: return fixed[c]
    return ("suf", f"in the “{c}” category") if re.search(r"Characters|Users|Members|Officers|Residents|Pirates|Marines|Revolution", c) else None
def run():
    W = Wiki("onepiece"); B = Bank("onepiece", min_answers=30)
    CM = json.load(open(os.path.join(RAW, "onepiece", "catmembers.json"))); TT = json.load(open(os.path.join(RAW, "onepiece", "titles.json")))
    TT = {k: re.sub(r"\s+", " ", re.sub(r"\s*\((?:sub|dub|DVD|TV)\)\s*$", "", (v or "").split(";")[0].strip(), flags=re.I)).strip() or None for k, v in TT.items()}
    CH = wiki_entities(B, W, ["characters"], "char"); print("characters", len(CH))
    names = {t: e["name"] for t, e in CH.items()}; atoms = []
    def add(fam, kind, text, st, prio=3): atoms.append((fam, kind, text, st, prio))
    chset = set(CH)
    for cat, mem in CM.items():
        ph = char_phrase(cat)
        if not ph: continue
        st = chset & set(mem)
        if len(st) >= 30: add("category", ph[0], ph[1], st, 1 if ph[0] == "pre" else 2)
    # casual prompts requested by name, straight from wiki categories (canon only)
    def cu(rx): return chset & {t for k, mem in CM.items() if re.search(rx, k) and not k.startswith("Non-Canon") for t in mem}
    for q_, n_, st in (("Name a One Piece character who ate a Devil Fruit", "Paramecia, Zoan and Logia users all count.", cu(r"Devil Fruit Users$")),
                       ("Name a One Piece character who uses a sword", "Swordsmen from every crew and country.", cu(r"^Swordsmen$")),
                       ("Name a One Piece character who died", "Characters who die in the story, including flashbacks.", cu(r"^Deceased Characters$")),
                       ("Name a pirate captain in One Piece", "Captains of any crew.", cu(r"^Pirate Captains$")),
                       ("Name a One Piece villain", "Antagonists from every saga.", cu(r"Saga Antagonists$|^Flashback Antagonists$")),
                       ("Name a Marine in One Piece", "Marines of every rank, from recruits to Admirals.", cu(r"^Marine|Marines$")),
                       ("Name a giant, Fish-Man or Mink in One Piece", "Giants, Fish-Men and Minks.", cu(r"^Giants$|^Fish-Men$|^Minks$")),
                       ("Name a One Piece character who can use Haki", "Observation, Armament and Conqueror's Haki users.", cu(r"Haki Users$"))):
        print("  op named", len(st), q_); B.prompt(q_, n_, [CH[t] for t in st], "char", g="op char casual", c=1, prio=1, nodup=True, min_answers=20)
    letter_atoms(add, names, "name letters", "whose name starts with")
    LN = {t: letters(n_) for t, n_ in names.items()}
    for sub in ("ko", "ka", "ta", "ra", "ri", "mi", "ki", "sa", "na", "shi", "chi", "ru", "ro", "yu", "ha", "ma", "da", "an", "en", "er", "ar", "on", "in", "ou", "uu", "ii", "ie", "ia", "ly", "ie", "oro", "zo", "ni", "ya", "ba", "bo", "go", "gi", "ku", "ke", "ze", "te", "to"):
        add("name parts", "suf", f"with “{sub}” in their name", {t for t, l in LN.items() if sub in l}, 3)
    for name, st in link_hubs(W, list(CH), 30, maxn=260, skip=["One Piece", "Monkey D. Luffy"]).items(): add("connected to", "suf", f"connected to {name}", st, 3)
    def fmt(pre, suf):
        if pre and suf: return f"Name {art(pre)} {pre} One Piece character {suf}"
        if pre: return f"Name {art(pre)} {pre} One Piece character"
        return f"Name a One Piece character {suf}"
    fam = {k: "op char " + k for k in {a[0] for a in atoms}}
    B.prompt("Name a One Piece character", "Pirates, Marines, civilians and monsters. Deep cuts score big.", list(CH.values()), "char", g="op:char", c=1, prio=0)
    n = emit(B, atoms, CH, "char", fmt, {"connected to": "Based on links between the wiki's character pages.", "category": "Based on the wiki's character categories."}, fam, room=700, seed=3, c=1)
    print("character prompts", n)
    # --- Devil Fruits ---
    FR = wiki_entities(B, W, ["fruits"], "fruit", flt=lambda t: t.endswith("Mi")); fa = []
    fadd = lambda f_, k_, tx, st, pr=3: fa.append((f_, k_, tx, st, pr))
    for cat, ph in (("Paramecia", "Paramecia"), ("Zoan", "Zoan"), ("Logia", "Logia"), ("Mythical Zoan", "Mythical Zoan"), ("Shown Devil Fruits", "")):
        st = set(FR) & set(CM.get(cat, []))
        if st and ph: fadd("fruit type", "pre", ph, st, 1)
    FN = {t: e["name"] for t, e in FR.items()}
    letter_atoms(fadd, FN, "fruit letters", "whose name starts with", ends=False, lens=False, extra=False)
    B.prompt("Name a Devil Fruit", "Paramecia, Zoan and Logia.", list(FR.values()), "fruit", g="op:fruit", prio=0)
    emit(B, fa, FR, "fruit", lambda pre, suf: f"Name {art(pre)} {pre} Devil Fruit" if pre and not suf else f"Name a Devil Fruit {suf}" if suf and not pre else f"Name {art(pre)} {pre} Devil Fruit {suf}", {}, {k: "op:fruit" for k in {a[0] for a in fa}}, room=40)
    # --- episodes and chapters ---
    for key, kind, noun, pl in (("episodes", "episode", "a One Piece anime episode", "episode"), ("chapters", "chapter", "a One Piece manga chapter", "chapter")):
        its = list(dict.fromkeys(W.sets[key])); sc = W.scorer(its); EN = {}
        for t in its:
            ttl = TT.get(t)
            if not ttl: continue
            num = first_int(t); al = [t] + ([f"Episode {num}" if key == "episodes" else f"Chapter {num}"] if False else [])
            e = B.entity("op:" + kind, ttl, al, sc(t, 0) - (num or 0) * 1e-6)
            if e: EN[t] = e
        nm = {t: e["name"] for t, e in EN.items()}; eat = []
        def eadd(f_, k_, tx, st, pr=3, eat=eat): eat.append((f_, k_, tx, st, pr))
        for cat, mem in CM.items():
            st = set(EN) & set(mem)
            if len(st) < 30: continue
            m = re.match(r"^Episodes (Written|Animated|Directed|Art Directed) by (.+)$", cat)
            if m and key == "episodes": eadd("by staff", "suf", f"{m.group(1).lower()} by {m.group(2)}", st, 2); continue
            m = re.match(r"^(.*) Arc (Episodes|Chapters)$", cat)
            if m: eadd("by arc", "suf", f"from the {m.group(1)} Arc", st, 1); continue
            m = re.match(r"^Season (\d+)$", cat)
            if m and key == "episodes": eadd("by season", "suf", f"from Season {m.group(1)}", st, 2); continue
            if cat == "Filler Episodes" and key == "episodes": eadd("by arc", "suf", "that is a filler episode", st, 1); continue
            m = re.match(r"^(.*) Chapters$", cat)
            if m and key == "chapters": eadd("by arc", "suf", f"from “{m.group(1)}”", st, 2)
        for hub, st in link_hubs(W, list(EN), 30, maxn=260, skip=["One Piece", "Anime", "Manga", "Monkey D. Luffy"]).items():
            if not re.match(r"^(Episode|Chapter|Season|Volume|Arc)\b", hub): eadd("features", "suf", f"featuring {hub}", st, 3)
        nums = {t: first_int(t) for t in EN}
        step = 40 if key == "episodes" else 35
        for lo in range(1, 1250, step): eadd("by number", "suf", f"numbered {lo} to {lo + step - 1}", {t for t, n_ in nums.items() if n_ and lo <= n_ <= lo + step - 1}, 3)
        wc = collections.Counter(w for n_ in nm.values() for w in set(re.findall(r"[a-z]{3,}", n_.lower())))
        stop = set("the and for with from that this you your are was his her what who why how not but all one into".split())
        for w, n in wc.most_common(150):
            if n >= 30 and w not in stop: eadd("title words", "suf", f"with “{w.title()}” in the title", {t for t, n_ in nm.items() if w in n_.lower()}, 2)
        for lab, rx in (("an exclamation mark", r"!"), ("a question mark", r"\?"), ("a colon", r":"), ("a number", r"\d"), ("an ellipsis", r"…|\.\.\.")): eadd("title shape", "suf", f"with {lab} in the title", {t for t, n_ in nm.items() if re.search(rx, n_)}, 2)
        for n_w in range(2, 9): eadd("title shape", "suf", f"whose title has {n_w} words", {t for t, n_ in nm.items() if len(n_.split()) == n_w}, 3)
        letter_atoms(eadd, nm, "title letters", "whose title starts with", ends=False, lens=False, extra=False)
        B.prompt(f"Name {noun}", "Titles in English. You can also type the number, like “Episode 1”." if key == "episodes" else "Chapter titles. You can also type the number.", list(EN.values()), "op:" + kind, g="op:" + kind, prio=0)
        n = emit(B, eat, EN, "op:" + kind, lambda pre, suf, noun=noun: f"Name {noun} {suf}", {}, {k: "op:" + kind + " " + k for k in {a_[0] for a_ in eat}}, room=0)
        print(kind, "prompts", n)
    # --- the other sets ---
    for p_, n_, keys, kind in (("Name an island or place in One Piece", "Islands, kingdoms, towns and landmarks.", ["places"], "place"), ("Name a sword, weapon or item in One Piece", "Famous blades and wacky gadgets.", ["weapons"], "weapon"),
            ("Name a ship in One Piece", "Pirate ships and Marine vessels.", ["ships"], "ship"), ("Name a pirate crew or organization in One Piece", "Crews great and small.", ["crews"], "crew"),
            ("Name an animal or beast in One Piece", "Sea Kings, pets and wild animals.", ["animals"], "animal"), ("Name a One Piece term", "Concepts and world terminology.", ["terms"], "term")):
        ents = wiki_entities(B, W, keys, "wk:" + kind)
        B.prompt(p_, n_, list(ents.values()), "wk:" + kind, g="op:" + kind, prio=0)
        if len(ents) >= 60:
            nm = {t: e["name"] for t, e in ents.items()}; la = []
            letter_atoms(lambda f_, k_, tx, st, pr=3: la.append((f_, k_, tx, st, pr)), nm, "wk letters", "whose name starts with", ends=False, lens=False, extra=False)
            emit(B, la, ents, "wk:" + kind, lambda pre, suf, p_=p_: f"{p_} {suf}", {}, {"wk letters": "op:" + kind}, room=0)
    for p_ in ("Name a Marine or World Government member", "Name a One Piece villain or antagonist", "Name a Straw Hat attack or technique", "Name a One Piece arc", "Name a weapon, item or treasure from One Piece", "Name a pirate"):
        B.add_hand(p_, c=1 if p_ in ("Name a Marine or World Government member", "Name a One Piece villain or antagonist", "Name a pirate") else 0)
    print("hand prompts available:", list(B.hand)[:30])
    return B
if __name__ == "__main__":
    B = run(); B.write(max_prompts=1500)
