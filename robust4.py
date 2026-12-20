"""Exploratory checks on the existing v3 split. Never alters saved predictions."""
import csv,json,random
from collections import defaultdict,Counter
from itertools import combinations
from pathlib import Path
from statistics import mean
import numpy as np

def read(name):
    return json.loads(Path(name+".json").read_text())

def choose(ads,known,k):
    counts=Counter(t for a in ads for t in a if t not in known)
    pool=sorted(counts,key=lambda t:(-counts[t],t))
    # Only unions of feasible gaps can add coverage. Fill idle slots in pool order.
    gaps=Counter(frozenset(a)-known for a in ads)
    gaps={g:n for g,n in gaps.items() if 0<len(g)<=k}
    possible={frozenset()}
    for g in gaps:
        possible.update([c|g for c in possible if len(c|g)<=k])
    def key(c):
        filled=sorted([pool.index(t) for t in c]+[i for i,t in enumerate(pool) if t not in c][:k-len(c)])
        return (-sum(gaps.get(frozenset(s),0) for j in range(1,len(c)+1) for s in combinations(c,j)),filled)
    best=min(possible,key=key)
    return set(pool[:k]),best|set([t for t in pool if t not in best][:k-len(best)])

def interval(d):
    rng=random.Random(2026)
    v=sorted(sum(rng.choices(d,k=len(d))) for _ in range(5000))
    return [v[125],v[4874]]

def run():
    train,test=read("local_train"),read("local_test")
    with open("holdout.csv",encoding="utf8") as f:
        saved={(x["Role"],x["Profile"],int(x["Budget"]),x["Method"]):x for x in csv.DictReader(f)}
    roles=sorted({r for r,*_ in train})
    profiles=["Excel SQL","Python SQL","Excel","Python"]
    results={}
    breakdown=[]
    for label,drop in [("Original",set()),("Without Software Engineer",set()),
                       ("Remove Spark and Workday",{"Spark","Workday"}),
                       ("Remove Spark, Workday and Excel",{"Spark","Workday","Excel"})]:
        groups=defaultdict(int)
        sizes=Counter()
        scores=[0,0]
        rates=[]
        for r in roles:
            if label=="Without Software Engineer" and r=="Software Engineer": continue
            ads=[set(a)-drop for role,_,_,a in train if role==r]
            targets=[(g,set(a)-drop) for role,g,_,a in test if role==r and a]
            sizes.update(g for g,_ in targets)
            delta=0
            for p in profiles:
                known=set(p.split())
                for k in (1,2,3):
                    choices=choose(ads,known,k)
                    got=[0,0]
                    for g,a in targets:
                        hits=[int(bool(a-known) and a-known<=c) for c in choices]
                        for i,n in enumerate(hits):
                            got[i]+=n
                            scores[i]+=n
                        groups[g]+=hits[1]-hits[0]
                        delta+=hits[1]-hits[0]
                    if not drop:
                        for i,m in enumerate(["Frequency","Full coverage"]):
                            ref=saved[r,p,k,m]
                            assert int(ref["Gain"])==got[i] and set(ref["Tools"].split(" + "))==choices[i]
            rates.append(delta/(12*len(targets)))
            if label=="Original":
                breakdown.append([r,len(targets),delta,86-delta])
        d=list(groups.values())
        results[label]={"ads":sum(sizes.values()),"frequency":scores[0],"full":scores[1],
            "difference":sum(d),"interval":interval(d),"equal_role_pp":100*mean(rates),
            "equal_employer_pp":100*mean(groups[g]/(12*sizes[g]) for g in groups),
            "leave_one_employer_range":[sum(d)-max(d),sum(d)-min(d)]}
        print(label,results[label],flush=True)
    with open("role_influence.csv","w",newline="",encoding="utf8") as f:
        w=csv.writer(f)
        w.writerow(["Role","Eligible ads","Contribution","Difference without role"])
        w.writerows(breakdown)
    scores=(np.load("local_test.npz")["vectors"]@np.load("anchors.npy").T).max(1)
    results["task_counts"]={str(t):int((scores>=t).sum()) for t in (.35,.4,.45,.5,.55)}
    print(results["task_counts"])
    Path("robustness.json").write_text(json.dumps(results,indent=2),encoding="utf8")
if __name__=="__main__":run()


