"""Rebuild every data-<topic>.js from raw/. Usage: python3 tools/build_all.py [topic ...]"""
import sys
from topics import naruto, onepiece, lol, pokemon
from topic_anime import anime
import gen_anime, gen_naruto, gen_onepiece, gen_lol
import gen_pokemon
B = {"anime": lambda: gen_anime.run(), "naruto": lambda: gen_naruto.run(), "onepiece": lambda: gen_onepiece.run(), "lol": lambda: gen_lol.run(), "pokemon": lambda: gen_pokemon.run()[0]}
CAP = {"anime": 1500, "pokemon": 1500, "naruto": 1500, "onepiece": 1500, "lol": 1500}
for t in sys.argv[1:] or B: B[t]().write(max_prompts=CAP[t])
