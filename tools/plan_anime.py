"""All Anime batch: approved cuts (single years, title words) + audit fixes. Usage: plan_anime.py START_DATE"""
import json, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from batch import Bank
START = sys.argv[1] if len(sys.argv) > 1 else "2026-12-23"
b = Bank("anime", START)
for i, r in b.live():
    if re.search(r"first aired in (19|20)\d\d$", r["p"]): b.retire(i, "single years: your call (decades stay)")
    elif re.search(r"in its title$", r["p"]): b.retire(i, "title words: your call, too hard with so many long titles")
if "aang" in b.by: b.add_answers("Name an airbender from Avatar", ["Aang"], "Aang was missing")
EX = {"Name an anime character": "Naruto Uzumaki", "Name an airbender from Avatar": "Aang", "Name a Chimera Ant from Hunter x Hunter": "Meruem",
      "Name a Quincy from Bleach": "Uryū Ishida", "Name a demon from Yu Yu Hakusho": "Hiei", "Name a player from Sword Art Online": "Kirigaya Kazuto",
      "Name an anime character who is a mech pilot": "Shinji Ikari", "Name an anime character who is a swordfighter or samurai": "Guts",
      "Name an anime character with red eyes": "Kaguya Shinomiya", "Name an anime character with purple eyes": "Lelouch Lamperouge",
      "Name an anime character with blue eyes": "Rem"}
for p, x in EX.items():
    try: b.example(p, x)
    except (ValueError, KeyError) as e: print("example skipped:", e)
b.save(); json.dump(b.log, open("/tmp/log_anime.json", "w"), ensure_ascii=False)
from collections import Counter
print(Counter(k for k, *_ in b.log)); print("live now:", len(b.live()))
