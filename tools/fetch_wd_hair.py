"""Anime characters with a hair color (Wikidata P1884), with the anime they appear in -> raw/wikidata/hair.json"""
import subprocess, json, sys, os
Q = '''SELECT ?c ?cLabel ?hairLabel ?workLabel ?sl WHERE { ?c wdt:P1884 ?hair . ?c wdt:P1441 ?work . ?work wdt:P31/wdt:P279* wd:Q1107 . ?c wikibase:sitelinks ?sl .
 SERVICE wikibase:label { bd:serviceParam wikibase:language "en". } }'''
r = subprocess.run(["curl", "-s", "-m", "120", "-A", "AnimePartyDataBot/1.0", "-G", "https://query.wikidata.org/sparql", "--data-urlencode", "query=" + Q, "-H", "Accept: application/sparql-results+json"], capture_output=True)
d = json.loads(r.stdout)["results"]["bindings"]
rows = [{"id": x["c"]["value"].rsplit("/", 1)[1], "name": x["cLabel"]["value"], "hair": x["hairLabel"]["value"], "work": x["workLabel"]["value"], "sl": int(x["sl"]["value"])} for x in d]
json.dump(rows, open(os.path.join(os.path.dirname(__file__), "..", "raw", "wikidata", "hair.json"), "w"), ensure_ascii=False)
import collections
print(len(rows), collections.Counter(x["hair"] for x in rows).most_common(25))
