"""Prepare blinded local materials or score completed, adjudicated annotations."""
import csv,json,random,sys
from collections import Counter,defaultdict
from pathlib import Path
from tools_v3 import NAMES

COLUMNS=["Required","Preferred","Optional","Unspecified"]
def cohort():
    groups=defaultdict(list)
    for r,g,key,tools in json.loads(Path("local_test.json").read_text()):
        groups[r].append((key,set(tools)))
    rng=random.Random(404)
    buckets=[rng.sample(groups[r],len(groups[r])) for r in sorted(groups)]
    rows=[]
    while len(rows)<200:
        rng.shuffle(buckets)
        for b in buckets:
            if b and len(rows)<200:
                rows.append(b.pop())
    rng.shuffle(rows)
    return {f"A{i:03d}":v for i,v in enumerate(rows,1)}

def prepare(rows):
    texts={k:d for _,_,k,d in json.loads(Path("local_cohort.json").read_text())}
    for name in ["A","B","consensus"]:
        p=Path("local_reviewer_"+name+".csv")
        if not p.exists():
            with p.open("x",encoding="utf8",newline="") as f:
                w=csv.writer(f)
                w.writerow(["ID","Reviewed",*COLUMNS,"Notes"])
                w.writerows([[key,"","","","","",""] for key in rows])
    Path("local_passages.txt").write_text("\n\n".join(f"=== {i} ===\n{texts[k]}" for i,(k,_) in rows.items()),encoding="utf8")
    print(len(rows),"ads,",sum(not t for k,t in rows.values()),"no detections")
    print("Maximum length",max(len(texts[k]) for k,_ in rows.values()))

def read_labels(filename,rows):
    labels={}
    with open(filename,encoding="utf-8-sig",newline="") as f:
        for row in csv.DictReader(f):
            key=row["ID"]
            if key in labels or key not in rows or row["Reviewed"].lower().strip()!="yes":
                raise ValueError("Incomplete, duplicate or unknown ID "+key)
            tags={}
            for status in COLUMNS:
                for item in row[status].split("|"):
                    tool=item.strip()
                    if not tool: continue
                    if tool not in NAMES or tool in tags:
                        raise ValueError(f"Unknown or repeated label {key} {tool}")
                    tags[tool]=status
            labels[key]=tags
    if labels.keys()!=rows.keys(): raise ValueError("Missing IDs")
    return labels

def metrics(rows,labels):
    tp=fp=fn=0
    for key,(_,pred) in rows.items():
        gold=set(labels[key])
        tp+=len(gold&pred)
        fp+=len(pred-gold)
        fn+=len(gold-pred)
    def ratio(x,n): return x/n if n else None
    return dict(tp=tp,fp=fp,fn=fn,precision=ratio(tp,tp+fp),recall=ratio(tp,tp+fn),f1=ratio(2*tp,2*tp+fp+fn))

if __name__=="__main__":
    rows=cohort()
    if len(sys.argv)==1:
        prepare(rows)
    elif len(sys.argv)==2:
        print(metrics(rows,read_labels(sys.argv[1],rows)))
    elif len(sys.argv)==3:
        a,b=[read_labels(p,rows) for p in sys.argv[1:]]
        print("Exact agreements including status",sum(a[i]==b[i] for i in rows),"/",len(rows))
        print("Disagreements",[i for i in rows if a[i]!=b[i]])
    else: raise SystemExit("Provide zero, one or two annotation files")

