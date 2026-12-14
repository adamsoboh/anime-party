import json, os, re, unicodedata, collections
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
RAW = os.path.join(ROOT, "raw")
def norm(s):
    s = unicodedata.normalize("NFD", str(s)); s = "".join(c for c in s if not unicodedata.combining(c)).lower().replace("∕", "/")
    s = s.replace("&", " and "); s = re.sub(r"\b(the|an|a)\s+", "", s); return re.sub(r"[^a-z0-9]", "", s)
def jload(p, d=None):
    return json.load(open(p)) if os.path.exists(p) else d
def strip_paren(t):
    return re.sub(r"\s*\([^()]*\)\s*$", "", t).strip() or t
def safe(s):
    return str(s).replace("|", " ").replace("/", "∕").replace("\n", " ").strip()
def tiers(n):
    """Fixed split: top 5% -> 1, next 15% -> 2, next 40% -> 3, the rest -> 4, the 3 rarest -> 5."""
    n1 = max(1, int(n * .05 + .5)); n2 = int(n * .15 + .5); n3 = int(n * .40 + .5)
    out = []
    for i in range(n):
        out.append(5 if i >= n - 3 else 1 if i < n1 else 2 if i < n1 + n2 else 3 if i < n1 + n2 + n3 else 4)
    return out
def fmt_answer(name, aliases, tier, adult=False):
    names = [safe(name)] + [safe(a) for a in aliases]
    seen, keep = set(), []
    for x in names:
        k = norm(x)
        if k and k not in seen: seen.add(k); keep.append(x)
    return "/".join(keep) + ":" + str(tier) + ("!" if adult else "")
