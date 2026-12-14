"""Rebuild every data-<topic>.js from raw/. Usage: python3 tools/build_all.py [topic ...]"""
import sys
from topics import naruto, onepiece, lol, pokemon
from topic_anime import anime
B = {"anime": anime, "naruto": naruto, "onepiece": onepiece, "lol": lol, "pokemon": pokemon}
for t in sys.argv[1:] or B: B[t]().write()
