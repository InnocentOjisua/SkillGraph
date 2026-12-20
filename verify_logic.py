"""Run data-dependent assertions against planner and research exports."""
from collections import Counter,defaultdict
import csv,json
from pathlib import Path
from engine import load,graph
from planner import explain,make_report
from robust4 import choose

def read(filename):
    return json.loads(Path(filename).read_text(encoding="utf8"))

def check(ads,known,k):
    r=explain(ads,known,k)
    solution=r["chosen"]
    assert len(solution)<=k and not solution & known
    gaps=[set(a)-known for a in ads]
    def score(choice):
        return sum(bool(g) and g<=choice for g in gaps)
    pop,reference=choose(ads,known,k)
    assert r["before"]==gaps.count(set())
    assert r["extra"]==score(solution)==score(reference)
    assert r["baseline"]==score(pop)<=r["extra"] and pop==r["popular"]
    assert all(score(solution-{t})<r["extra"] for t in solution)
    for t,f,s,j in r["evidence"]:
        assert f==sum(t in a for a in ads)
        assert s==gaps.count({t})
        assert j+s==score(solution)-score(solution-{t})
    assert r["extra"]+r["before"]<=len(ads)
    return r

def validate():
    groups=defaultdict(list)
    folds=defaultdict(list)
    for role,fold,tools,industries in load():
        folds[role,fold].append(set(tools))
        for sector in [None,*industries]:
            groups[role,sector].append(tools)
    for role,data in read("model_v3.json")["roles"].items():
        assert (role,None) not in groups
        groups[role,None]=[a for a,_ in data["rows"]]
    count=0
    for (role,sector),ads in groups.items():
        assert all(a and len(a)==len(set(a)) for a in ads)
        nodes,edges=graph(ads)
        assert all(n==sum(t in a for a in ads) for t,n in nodes.items())
        assert all(n==sum(x in a and y in a for a in ads) for (x,y),n in edges.items())
        profiles=[{"AWS","HTML","MS Project","WordPress"}] if sector else [set(),{"Excel","SQL"},{"SQL","Python"},set(nodes)]
        for known in profiles:
            last=0
            for k in (1,2,3):
                r=check(ads,known,k)
                assert last<=r["extra"]
                last=r["extra"]
                count+=1
    print(count,"planner checks on",len(groups),"role/industry groups",flush=True)
    ads=groups["Data Scientist","Banking"]
    for known in [set(["AWS","HTML","MS Project","WordPress"]),{"Python"},{"Python","SQL"}]:
        r=check(ads,known,3)
        print("Banking",sorted(known),sorted(r["chosen"]),r["before"],r["extra"])
    for file in ["comparison.csv","holdout.csv"]:
        if file=="holdout.csv":
            folds.clear()
            for role,_,_,a in read("local_test.json"):
                if a: folds[role,0].append(set(a))
        totals=Counter()
        with open(file,encoding="utf8") as f:
            for i,row in enumerate(csv.DictReader(f),1):
                known=set(row["Profile"].split())
                selected=set(row["Tools"].split(" + ")) if row["Tools"] else set()
                assert not selected&known and len(selected)<=int(row["Budget"])
                ads=folds[row["Role"],int(row.get("Fold",0))]
                value=sum(not a<=known and a<=known|selected for a in ads)
                assert value==int(row["Gain"]),(file,i,row)
                totals[row["Method"]]+=value
        print(file,i,totals,flush=True)
        if file=="holdout.csv":
            assert totals==read("summary_v3.json")["totals"]
if __name__=="__main__":
    validate()

