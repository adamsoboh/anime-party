import json,re,sys
t,rx=sys.argv[1],sys.argv[2]; n=int(sys.argv[3]) if len(sys.argv)>3 else 40
s=open(f"data-{t}.js").read()
ent=json.loads(s[s.index("window.ENT = ")+13:s.index(";\nwindow.ADULT")])
i=s.index("window.OPEN = [")+len("window.OPEN = "); arr=json.loads(s[i:s.rindex("]")+1])
for p in arr:
    if re.search(rx,p["p"]):
        if "e" in p:
            ids=[];prev=0
            for x in p["e"].split(","): prev+=int(x,36); ids.append(prev)
            names=[ent[j].split("/")[0] for j in ids]
        else: names=[a.split(":")[0].split("/")[0] for a in p["a"].split("|")]
        print(f'## {p["p"]}  [{len(names)}]  hint: {p.get("n")}'); print("  ",", ".join(names[:n]), "...", ", ".join(names[-6:]))
