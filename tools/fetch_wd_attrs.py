"""Anime characters with an occupation, narrative role, eye color or species-like class (Wikidata) -> raw/wikidata/attrs.json"""
import subprocess, json, os
def q(Q):
    r = subprocess.run(["curl", "-s", "-m", "150", "-A", "AnimePartyDataBot/1.0", "-G", "https://query.wikidata.org/sparql", "--data-urlencode", "query=" + Q, "-H", "Accept: application/sparql-results+json"], capture_output=True)
    return json.loads(r.stdout)["results"]["bindings"]
base = '?c wdt:P1441 ?w . ?w wdt:P31/wdt:P279* wd:Q1107 . ?c wikibase:sitelinks ?sl .'
out = []
for prop, kind in (("P106", "occupation"), ("P5800", "role"), ("P1340", "eyes"), ("P31", "instance")):
    rows = q(f'SELECT ?c ?cLabel ?vLabel ?wLabel ?sl WHERE {{ {base} ?c wdt:{prop} ?v . SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }} }}')
    out += [{"kind": kind, "name": x["cLabel"]["value"], "val": x["vLabel"]["value"], "work": x["wLabel"]["value"], "sl": int(x["sl"]["value"])} for x in rows]
    print(kind, len(rows), flush=True)
json.dump(out, open(os.path.join(os.path.dirname(__file__), "..", "raw", "wikidata", "attrs.json"), "w"), ensure_ascii=False)
