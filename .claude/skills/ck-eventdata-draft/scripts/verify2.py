import sys, json, tomllib, subprocess, re
from collections import Counter
sys.stdout.reconfigure(encoding="utf-8")
EV="C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/"
P=json.load(open(EV+"plan.json",encoding="utf-8"))
norm=lambda d: json.dumps({k:re.sub(r"\s+"," ",v).strip() for k,v in d.items() if v!=""},sort_keys=True,ensure_ascii=False)
files=sorted({o["file"] for o in P["append"]}|{m["file"] for m in P["modify"]})
ok=True
for f in files:
    head=tomllib.loads(subprocess.run(["git","show",f"HEAD:text/{f}.toml"],capture_output=True).stdout.decode("utf-8"))
    cur=tomllib.loads(open(f"C:/Users/USER/AppData/Local/Temp/claude/s/111770776595/scratchpad/ev/clude_toml/{f}.toml",encoding="utf-8").read())
    for sh in sorted(set(head)|set(cur)):
        if not isinstance(cur.get(sh),dict): continue
        if head.get(sh,{}).get("_schema")!=cur[sh].get("_schema"): print("SCHEMA CHANGED",f,sh); ok=False
        h=Counter(norm(r) for r in head.get(sh,{}).get("rows",[])); c=Counter(norm(r) for r in cur[sh].get("rows",[]))
        added=c-h; removed=h-c
        exp=Counter(norm(o["new_row"]) for o in P["append"] if o["file"]==f and o["sheet"]==sh)
        mods=[m for m in P["modify"] if m["file"]==f and m["sheet"]==sh]
        if mods:
            for m in mods:
                rr=[r for r in cur[sh]["rows"] if all(re.sub(r"\s+","",r.get(k,""))==re.sub(r"\s+","",v) for k,v in m["match"].items())]
                good=len(rr)==1 and all(re.sub(r"\s+","",rr[0].get(k,""))==re.sub(r"\s+","",v) for k,v in m["set"].items())
                print("MODIFY",f,sh,m["match"],"OK" if good else "FAIL"); ok&=good
            if sum(removed.values())!=len(mods) or sum((added-exp).values())!=len(mods):
                print("  unexpected diff in modified sheet",f,sh,sum(removed.values()),sum((added-exp).values())); ok=False
            added=added-(added-exp)
            removed=Counter()
        if added!=exp or removed:
            ok=False
            print("MISMATCH",f,sh,"added",sum(added.values()),"expected",sum(exp.values()),"removed",sum(removed.values()))
            for x in list((exp-added).elements())[:3]: print("   missing:",x[:300])
            for x in list((added-exp).elements())[:3]: print("   extra:  ",x[:300])
            for x in list(removed.elements())[:3]: print("   removed:",x[:300])
        elif exp: print("ok",f,sh,sum(exp.values()))
print("ALL OK" if ok else "PROBLEMS")
