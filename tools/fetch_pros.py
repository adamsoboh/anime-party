"""Pro players from Leaguepedia Cargo -> raw/lol/pros.json  ({ID: {country, role, team, retired, residency, games}})"""
import json, os, sys, time
from mw import *
fp = os.path.join(ROOT, "lol", "pros.json")
def q(**kw): return get("leaguepedia", action="cargoquery", **kw)
players, off = {}, 0
while True:
    r = get("leaguepedia", _nocache=True, action="cargoquery", tables="Players", fields="_pageName=PN,ID,Country,Role,Team,IsRetired,Residency,Name", limit=500, offset=off, order_by="ID")
    if "cargoquery" not in r: print("API said", str(r)[:200]); time.sleep(5); continue
    rows = [x["title"] for x in r.get("cargoquery", [])]
    for x in rows: players[x["PN"]] = {"country": x["Country"], "role": x["Role"], "team": x["Team"], "retired": x["IsRetired"] == "1", "res": x["Residency"], "name": x["Name"]}
    off += 500; print(len(players), flush=True)
    if len(rows) < 500 or off > 40000: break
games, off = {}, 0
while True:
    try: r = q(tables="ScoreboardPlayers", fields="Link=L,COUNT(*)=N", group_by="Link", order_by="N DESC", limit=500, offset=off)
    except Exception as e: print("games fail", repr(e)[:100]); break
    rows = [x["title"] for x in r.get("cargoquery", [])]
    for x in rows: games[x["L"]] = int(x["N"])
    off += 500; print("games", len(games), flush=True)
    if len(rows) < 500 or off > 15000 or (rows and int(rows[-1]["N"]) < 5): break
for k, v in players.items(): v["games"] = games.get(k, 0)
json.dump(players, open(fp, "w"), ensure_ascii=False); print("saved", len(players), sum(1 for v in players.values() if v["games"]))
