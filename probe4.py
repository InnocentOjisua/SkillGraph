"""Post-hoc sensitivity probe. Only edit three narrow patterns in local labels."""
import json,re
from pathlib import Path
from collections import Counter
from tools_v3 import ALIASES
from robust4 import choose,read
from collections import defaultdict
from robust4 import interval

texts={k:d for _,_,k,d in read("local_cohort")}
excel=re.compile(r"(?<!\w)(?:Microsoft |MS )?Excel(?! (?:in|at|as|with|within)\b)(?!\w)",re.I)
js=re.compile(r"(?<![\w.])JS(?!\w)")
spark=re.compile(r"\b(?:py)?spark\b(?! of inspiration)",re.I)

def adjust(split):
    rows=[]
    changes=Counter()
    for r,g,key,tools in read("local_"+split):
        new=set(tools)
        text=texts[key]
        if "Excel" not in new and excel.search(text):
            changes["added_excel"]+=1
            new.add("Excel")
        if "JavaScript" not in new and js.search(text):
            changes["added_js"]+=1
            new.add("JavaScript")
        if "Spark" in new and not spark.search(text):
            changes["removed_spark"]+=1
            new.remove("Spark")
        rows.append((r,g,new))
    return rows,changes

train,tc=adjust("train")
test,vc=adjust("test")
totals=Counter()
groups=defaultdict(int)
for role in sorted({r for r,_,_ in train}):
    rows=[a for r,g,a in train if role==r and a]
    targets=[(g,a) for r,g,a in test if role==r and a]
    totals["eligible"]+=len(targets)
    for k in (1,2,3):
        for profile in ("Excel SQL","Python SQL","Excel","Python"):
            known=set(profile.split())
            baseline,full=choose(rows,known,k)
            for g,a in targets:
                gap=a-known
                b=int(bool(gap) and gap<=baseline)
                f=int(bool(gap) and gap<=full)
                totals["frequency"]+=b
                totals["full"]+=f
                groups[g]+=f-b
report=dict(development=tc,test=vc,results=totals,delta=sum(groups.values()),interval=interval(list(groups.values())))
print(report)
Path("probe4.json").write_text(json.dumps(report,indent=2),encoding="utf8")

