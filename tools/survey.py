import sys, json, os
from mw import *
for w in sys.argv[1:]:
    cats = all_categories(w, 40)
    cats.sort(key=lambda x: -x[1])
    json.dump(cats, open(os.path.join(ROOT, f"categories-{w}.json"), "w"))
    print(w, len(cats), "categories >=40 pages")
