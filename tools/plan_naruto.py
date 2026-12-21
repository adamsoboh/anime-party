"""Naruto batch: audit fixes + approved new prompts (rounds 4-5 and the idea round). Usage: plan_naruto.py START_DATE"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-23"
R = os.path.join(os.path.dirname(__file__), "..", "raw")
I = json.load(open(f"{R}/naruto/infobox.json")); S = json.load(open(f"{R}/naruto/smw_all.json")); JU = json.load(open(f"{R}/naruto/jutsu_users.json"))
R5 = {p["p"]: p["all"] for f in json.load(open("/tmp/r5.json")) if f["game"] == "Naruto" for p in f["ps"]}
b = Bank("naruto", START)

TAG = re.compile(r"\s*\((?:game|anime|movie|jutsu|novel|manga|spectator|Genin|missing-nin|Watari)\)$", re.I)
def media(n):
    v = I.get(n) or I.get(TAG.sub("", n))
    return (v or {}).get("media") if v else None
def seen_in_show(n):   # characters only: in the manga or the anime (anime-only filler counts)
    m = media(n)
    return m is None or "Manga" in m or "Anime" in m
def boruto_only(n):
    v = I.get(n) or {}
    d = (v.get("manga debut") or "") + " " + (v.get("anime debut") or "")
    return bool(re.search(r"Boruto", d)) and not re.search(r"Naruto|Shipp", d)

# ---------------- cuts ----------------
for i, r in b.live():
    if " connected to " in r["p"]: b.retire(i, "built from page links; you asked to remove all 'connected to'")
for w in ["Beast", "Black", "Bullet", "Chakra"]: b.retire(f"Name a jutsu with “{w}” in its name", "your call in round 4-5")
for p, why in [("Name a Naruto term", "too vague (you flagged it before)"),
               ("Name a rank, title, team or group in Naruto", "grab-bag of different kinds of things; too vague"),
               ("Name a Naruto character who is affiliated with Land of Fire", "unclear what counts (monks, daimyō, guards)"),
               ("Name a Naruto character who is affiliated with the Hidden Leaf Village", "same list as 'a Konoha ninja'"),
               ("Name a Naruto character who is affiliated with Allied Shinobi Forces", "same list as 'fought in the Fourth Great Ninja War'"),
               ("Name a deceased Naruto character", "same list as 'a character who died'"),
               ("Name a male Naruto character who is affiliated with the Hidden Sound Village", "'male' adds nothing; near-copy of the Sound prompt"),
               ("Name a living Naruto character who can use Wind Release", "'living' status data is unreliable"),
               ("Name a living Naruto character who is affiliated with the Hidden Mist Village", "'living' status data is unreliable"),
               ("Name a living Naruto character who is affiliated with the Hidden Sand Village", "'living' status data is unreliable"),
               ("Name a Naruto character who can use Yin Release", "obscure; you dropped the Yin/Yang jutsu prompts"),
               ("Name a Naruto character who can use Yang Release", "obscure; you dropped the Yin/Yang jutsu prompts"),
               ("Name a living Naruto character", "'living' status data is broken: Naruto himself isn't on the list"),
               ("Name a creature or animal in Naruto", "list mixes in things like 'Ōtsutsuki Clan'; summoned creatures prompt covers animals")]:
    b.retire(p, why)

# ---------------- answer fixes ----------------
for w in ["Jutsu", "Technique", "Clone", "Dance", "Earth", "Eight", "Flash", "Formation", "Great", "Ice", "Ninja", "Sand", "Shadow", "Super"]:
    p = (f"Name a jutsu that has “{w}” in its name" if w in ("Jutsu", "Technique") else f"Name a jutsu with “{w}” in its name")
    rx = re.compile(r"(?<![A-Za-z])" + re.escape(w) + r"(?![a-z])")
    i = b.find(p)
    if not b.keep_answers(i, lambda n: bool(rx.search(TAG.sub("", n))), "letters inside other words, like 'Ice' in 'Practice'") and b.log[-1][0] == "skipped":
        b.log.pop(); b.retire(i, "matched letters inside other words; too few left after fixing")
CHAR_FAM = re.compile(r"^(char |naruto (rank|eyes|clan|rank held)|hand:Name a Naruto villain)")
for i, r in b.live():
    if CHAR_FAM.match(r["g"]): b.keep_answers(i, seen_in_show, "characters only in games or novels")
b.keep_answers("Name a Naruto character with the Byakugan", lambda n: n not in ("Boruto Uzumaki",), "Boruto has the Jōgan, not the Byakugan")
for e in list(b.ENT):
    n = e.split("/")[0]
    if TAG.search(n) and not re.search(r"\((?:Genin|spectator|Watari)\)$", n): b.rename_entity(n, TAG.sub("", n))

# ---------------- better 10-point examples ----------------
EX = {"Name a Naruto character who can use Earth Release": "Ōnoki", "Name a Naruto character who can use Fire Release": "Sasuke Uchiha",
      "Name a Naruto character who can use Lightning Release": "Kakashi Hatake", "Name a Naruto character who can use Water Release": "Kisame Hoshigaki",
      "Name a Naruto character who can use Wind Release": "Temari", "Name a Naruto character who is affiliated with Root": "Danzō Shimura",
      "Name a Naruto character who is affiliated with the Akatsuki": "Itachi Uchiha", "Name a summoned animal or creature in Naruto": "Gamabunta",
      "Name a Naruto character with the Byakugan": "Hinata Hyūga", "Name a ninja from a village other than the Hidden Leaf": "Gaara",
      "Name a sealing technique": "Dead Demon Consuming Seal", "Name a barrier jutsu": "Four Violet Flames Formation", "Name a space-time jutsu": "Flying Thunder God Technique",
      "Name a jutsu used by Sasuke Uchiha": "Chidori", "Name a jutsu used by Kakashi Hatake": "Chidori", "Name a jutsu used by Sakura Haruno": "Cherry Blossom Impact",
      "Name a jutsu used by Madara Uchiha": "Susanoo", "Name a jutsu used by Gaara": "Sand Binding Coffin", "Name a jutsu used by Obito Uchiha": "Kamui",
      "Name a jutsu used by Tsunade": "Strength of a Hundred Seal", "Name a jutsu used by Might Guy": "Eight Gates", "Name a jutsu used by Itachi Uchiha": "Amaterasu",
      "Name a jutsu used by Minato Namikaze": "Flying Thunder God Technique", "Name a jutsu used by Orochimaru": "Hidden Shadow Snake Hands",
      "Name a Naruto clan": "Uchiha Clan", "Name a Naruto character who has been a Kage": "Gaara",
      "Name a Naruto character who is affiliated with the Hidden Mist Village": "Kisame Hoshigaki"}
for p, x in EX.items():
    try: b.example(p, x)
    except (ValueError, KeyError) as e: print("example skipped:", e)

# ---------------- new prompts ----------------
fk = b.by.pop("fukai", None)   # the bank had merged Fukai into Blue B; they are two different Eight-Tails hosts
if fk is not None: b.ENT[fk] = "/".join(x for x in b.ENT[fk].split("/") if x != "Fukai")
def vals(x):
    o = []
    for it in x:
        if isinstance(it, str): o.append(it)
        elif isinstance(it, dict):
            for sub in it.values():
                if isinstance(sub, dict): o += [i["fulltext"] for i in sub.get("item", []) if isinstance(i, dict) and i.get("fulltext")]
    return o
def chars(**f):
    return [t for t, e in S["chars"].items() if all(v in vals(e.get(k, [])) for k, v in f.items())]
def rank(names):    # best-known first (the bank's own order), new names last
    return sorted(dict.fromkeys(TAG.sub("", n) for n in names), key=lambda n: (b.by.get(n.lower(), 10**6), n))
def add(p, note, fam, names, ex=None, people=True, min_n=20, thin_ok=False):
    ns = [n for n in names if (seen_in_show(n) if people else True)]
    ns = rank(ns)
    if len(ns) < min_n and not thin_ok: print(f"  not added (only {len(ns)}): {p}"); return
    pick = ex or next((n for n in ns if not (people and boruto_only(n)) and n != "Naruto Uzumaki"), ns[0])
    b.add(p, note, fam, ns, pick)
V = {"Hidden Leaf": "Konohagakure", "Hidden Sand": "Sunagakure", "Hidden Mist": "Kirigakure", "Hidden Stone": "Iwagakure"}
for v, rk, word in [("Hidden Leaf", "Genin", "genin"), ("Hidden Sand", "Genin", "genin"), ("Hidden Leaf", "Chūnin", "chūnin"), ("Hidden Leaf", "Jōnin", "jōnin"),
                    ("Hidden Sand", "Jōnin", "jōnin"), ("Hidden Leaf", "Anbu", "ANBU member")]:
    extra = ["Kakashi Hatake"] if rk == "Anbu" and v == "Hidden Leaf" else []   # served in ANBU; the wiki's rank field leaves him out
    add(f"Name a {v} {word}", f"Ninja the wiki lists as {word}s of the {v} Village.", "naruto rank village", chars(**{"Ninja Rank": rk, "Affiliation": V[v]}) + extra)
for v, el in [("Hidden Leaf", "Fire"), ("Hidden Leaf", "Water"), ("Hidden Mist", "Water"), ("Hidden Leaf", "Wind"), ("Hidden Leaf", "Earth")]:
    add(f"Name a {v} ninja who uses {el} Release", f"{v} ninja with {el} Release as one of their natures.", "naruto nature village", chars(**{"Chakra Nature": f"{el} Release", "Affiliation": V[v]}))
for p, note in [("Name a secret clan technique (hiden)", "Techniques passed down inside one clan, like the Nara shadows or Hyūga Gentle Fist."),
                ("Name a shuriken or thrown-weapon technique", "Techniques built around shuriken, kunai and other thrown weapons."),
                ("Name a Kekkei Genkai (bloodline) jutsu", "Jutsu only a bloodline can use: Sharingan, Byakugan, Wood Release, Ice Release and more."),
                ("Name a Mangekyō Sharingan technique", "Amaterasu, Tsukuyomi, Kamui, Susanoo and the rest."),
                ("Name a Rinnegan technique", "Jutsu of the Rinnegan and the Rinne Sharingan."), ("Name a Byakugan technique", "Hyūga eye techniques and the Gentle Fist moves that need them.")]:
    add(p, note, "naruto jutsu type" if "technique (" in p or "thrown" in p or "Kekkei" in p else "naruto jutsu eyes", R5[p], people=False)
add("Name a member of the Hyūga, Nara, Akimichi, Yamanaka, Aburame or Inuzuka clan", "Konoha's big clans, any generation.", "naruto clan", R5["Name a member of the Hyūga, Nara, Akimichi, Yamanaka, Aburame or Inuzuka clan"])
add("Name a member of the Senju, Uzumaki or Sarutobi clan", "Any generation.", "naruto clan", R5["Name a member of the Senju, Uzumaki or Sarutobi clan"])
add("Name a character with the Mangekyō Sharingan or Rinnegan", "Anyone who has had either eye, even borrowed.", "naruto eyes", R5["Name a character with the Mangekyō Sharingan or Rinnegan"])
use = lambda j: [u for u in JU.get(j, [])]
add("Name a character who can use the Shadow Clone Technique", "Anyone shown making solid clones.", "naruto who can use", use("Shadow Clone Technique"))
add("Name a character who can use the Summoning Technique", "Anyone shown summoning an animal, weapon or creature.", "naruto who can use", use("Summoning Technique"))
EDO = ["Hashirama Senju", "Hiruzen Sarutobi", "Minato Namikaze", "Tobirama Senju", "Osoi", "Third Kazekage", "Yota", "A (Third Raikage)", "Ameyuri Ringo", "Asuma Sarutobi", "Blue B", "Chen", "Chiyo",
       "Chūkaku", "Chūkichi", "Dan Katō", "Daimaru", "Deidara", "Fū", "Fuguki Suikazan", "Gari", "Gengetsu Hōzuki", "Ginkaku", "Haku", "Han", "Hanzō", "Hayate Gekkō", "Heiji", "Hizashi Hyūga",
       "Inabi Uchiha", "Itachi Uchiha", "Jinin Akebino", "Jinpachi Munashi", "Jirōbō", "Kakuzu", "Kidōmaru", "Kimimaro", "Kinkaku", "Kushimaru Kuriarare", "Madara Uchiha", "Mangetsu Hōzuki", "Mū",
       "Nagato", "Pakura", "Rasa", "Rōshi", "Sakon and Ukon", "Sasori", "Shin", "Tatewaki", "Tayuya", "Toroi", "Torune Aburame", "Utakata", "Yagura Karatachi", "Yugito Nii", "Zabuza Momochi"]
add("Name a character revived with Impure World Reincarnation", "Brought back by Orochimaru or Kabuto (the wiki's full list).", "naruto story edo", EDO)
EXAMS = ["Naruto Uzumaki", "Sasuke Uchiha", "Sakura Haruno", "Shikamaru Nara", "Ino Yamanaka", "Chōji Akimichi", "Kiba Inuzuka", "Hinata Hyūga", "Shino Aburame", "Rock Lee", "Neji Hyūga",
         "Tenten", "Gaara", "Kankurō", "Temari", "Kabuto Yakushi", "Yoroi Akadō", "Misumi Tsurugi", "Dosu Kinuta", "Zaku Abumi", "Kin Tsuchi", "Oboro", "Mubi", "Kagari", "Kakashi Hatake",
         "Might Guy", "Obito Uchiha", "Konohamaru Sarutobi", "Moegi Kazamatsuri", "Udon Ise", "Fū", "Idate Morino", "Sukima", "Komaza", "Suiu", "Samidare", "Jimei", "Hōsei", "Nejiri",
         "Boruto Uzumaki", "Sarada Uchiha", "Mitsuki", "Shikadai Nara", "Inojin Yamanaka", "Chōchō Akimichi", "Shinki", "Yurui", "Araya", "Yodo", "Tarui", "Metal Lee", "Iwabee Yuino",
         "Sumire Kakei", "Wasabi Izuno", "Namida Suzumeno", "Denki Kaminarimon", "Hōki Taketori", "Tsubaki Kurogane"]
add("Name a character who took the Chūnin Exams", "Examinees in any Chūnin Exam shown in the show, not the proctors.", "naruto story exams", EXAMS)
JIN = ["Naruto Uzumaki", "Gaara", "Killer B", "Kushina Uzumaki", "Mito Uzumaki", "Minato Namikaze", "Yugito Nii", "Yagura Karatachi", "Rōshi", "Han", "Utakata", "Fū", "Rin Nohara",
       "Bunpuku", "Obito Uchiha", "Madara Uchiha", "Hagoromo Ōtsutsuki", "Blue B", "Fukai", "Himawari Uzumaki"]
add("Name a jinchūriki, past or present", "Anyone who had a tailed beast sealed inside them (the wiki's list).", "naruto story jinchuriki", JIN, ex="Gaara")
sys.path.insert(0, os.path.dirname(__file__))
ideas = {o["p"]: o["a"] for o in json.load(open("/tmp/nideas.json"))}
add("Name someone Naruto fought", "Anyone he fought on screen, including in the anime-only arcs.", "naruto story fought", ideas["Name someone Naruto fought"], ex="Sasuke Uchiha")
add("Name someone Sasuke fought", "Anyone he fought on screen, including in the anime-only arcs.", "naruto story fought", ideas["Name someone Sasuke fought"], ex="Naruto Uzumaki")
add("Name a Naruto character who has a sibling", "Brothers, sisters and twins, from the wiki's family records.", "naruto family", ideas["Name a character who has a sibling"])
add("Name a Naruto character who is someone's parent", "Any mother or father of another named character.", "naruto family", ideas["Name a character who is someone's parent"])

EX2 = {"Name a Hidden Leaf ANBU member": "Kakashi Hatake", "Name a Hidden Leaf ninja who uses Fire Release": "Sasuke Uchiha",
       "Name a Hidden Leaf ninja who uses Water Release": "Kakashi Hatake", "Name a Hidden Mist ninja who uses Water Release": "Kisame Hoshigaki",
       "Name a Hidden Leaf ninja who uses Wind Release": "Asuma Sarutobi", "Name a Hidden Leaf ninja who uses Earth Release": "Yamato",
       "Name a Kekkei Genkai (bloodline) jutsu": "Amaterasu", "Name a Rinnegan technique": "Shinra Tensei",
       "Name a character who can use the Shadow Clone Technique": "Naruto Uzumaki", "Name a character who can use the Summoning Technique": "Jiraiya",
       "Name a Naruto character who has a sibling": "Itachi Uchiha", "Name a Naruto character who is someone's parent": "Minato Namikaze"}
for p, x in EX2.items():
    try: b.example(p, x)
    except (ValueError, KeyError) as e: print("example skipped:", e)
b.log = [l for l in b.log if not (l[0] == "example" and any(l[1] == a[1] for a in b.log if a[0] == "add"))]
b.save()
json.dump(b.log, open("/tmp/log_naruto.json", "w"), ensure_ascii=False)
from collections import Counter
print(Counter(k for k, *_ in b.log)); print("live now:", len(b.live()))
for k, p, why in b.log:
    if k in ("add", "skipped", "reword") or (k == "cut" and "connected" not in why): print(f"  {k:8} {p} | {why}")
