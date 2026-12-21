#!/bin/sh
# Rebuild the content batch from the committed data files for a start date (the day changes reach the Daily; pick tomorrow).
# Usage: sh tools/ship_batch.sh 2026-12-23   (starts from commit 4ec16c5, the data before this batch)
set -e
D=${1:?start date YYYY-MM-DD}
cd "$(dirname "$0")/.."
python3 tools/round5.py >/dev/null
python3 tools/naruto_ideas.py >/dev/null
git checkout 4ec16c5 -- data-anime.js data-naruto.js data-onepiece.js data-lol.js data-pokemon.js
python3 tools/plan_naruto.py "$D" > /tmp/plan_naruto.out; grep "live now" /tmp/plan_naruto.out
python3 tools/plan_onepiece.py "$D" > /tmp/plan_onepiece.out; grep "live now" /tmp/plan_onepiece.out
python3 tools/plan_lol.py "$D" > /tmp/plan_lol.out; grep "live now" /tmp/plan_lol.out
(cd tools && python3 plan_pokemon.py "$D" > /tmp/plan_pokemon.out; tail -2 /tmp/plan_pokemon.out)
python3 tools/plan_anime.py "$D"
git reset -q -- data-*.js
sh build.sh >/dev/null
