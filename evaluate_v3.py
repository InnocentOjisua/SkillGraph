"""Run the pre-specified evaluation with a frozen ranker."""
import csv, json, random
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from ranker import predict, PROFILES
from engine import portfolios

def read(name):
    return json.loads(Path(name+".json").read_text())

model=read("model_v3")
train=read("local_train")
test=read("local_test")
for i in (1,2):
    assert not {row[i] for row in train} & {row[i] for row in test}
scores=defaultdict(Counter)
totals=Counter()
summary={}
with open("holdout.csv","w",encoding="utf8",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["Role","Profile","Budget","Method","Tools","Ads","Gain"])
    for role,info in model["roles"].items():
        rows=info["rows"]
        targets=[(g,set(a)) for r,g,_,a in test if r==role and a]
        summary[role]=len(targets)
        for p in PROFILES:
            known=set(p.split())
            for k in (1,2,3):
                choices=predict(rows,known,k,model["weights"])
                choices["Full coverage"]=portfolios([a for a,_ in rows],known,k)[2]["Coverage"]
                for m,choice in choices.items():
                    n=0
                    for g,a in targets:
                        hit=int(bool(a-known) and a-known<=set(choice))
                        scores[g][m]+=hit
                        n+=hit
                    totals[m]+=n
                    writer.writerow([role,p,k,m," + ".join(choice),len(targets),n])
intervals={}
for m in totals:
    if m=="Rank + text":
        continue
    diff=[v["Rank + text"]-v[m] for v in scores.values()]
    rng=random.Random(2026)
    draws=sorted(sum(rng.choices(diff,k=len(diff))) for _ in range(5000))
    intervals[m]=[sum(diff),draws[125],draws[4874]]
# Descriptive only. No mapping to task truth is implied.
archive=np.load("local_test.npz")
assert list(archive["keys"])==[row[2] for row in test]
x=archive["vectors"]
archive.close()
sims=x@np.load("anchors.npy").T
labels=list(model["tasks"])
picked=sims.max(1)>=0.45
diff=[s["Full coverage"]-s["Frequency"] for s in scores.values()]
rng=random.Random(2026)
draws=sorted(sum(rng.choices(diff,k=len(diff))) for _ in range(5000))
output={"secondary":[sum(diff),draws[125],draws[4874]],"roles":summary,"test_total":len(test),"test_groups":len(scores),
        "eligible":sum(summary.values()),"totals":totals,"intervals":intervals,
        "task_count":int(picked.sum()),"test_tasks":Counter(labels[i] for i in sims[picked].argmax(1))}
Path("summary_v3.json").write_text(json.dumps(output),encoding="utf8")
print(output)

