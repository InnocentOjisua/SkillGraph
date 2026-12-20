"""Learn global portfolio weights using only development employers."""
from collections import Counter
from pathlib import Path
import json
import numpy as np
from ranker import features, train, PROFILES
from semantic import TASKS


def summarize(rows, vectors):
    # Similarity to the normalized mean vector of the source role.
    if not rows:
        return []
    x=np.stack([vectors[k] for _,_,k,_ in rows])
    center=x.mean(0)
    sim=x@(center/np.linalg.norm(center))
    return [[a,round(float(w),6)] for (*_,a),w in zip(rows,sim)]


def fit():
    data=json.loads(Path("local_train.json").read_text())
    archive=np.load("local_train.npz")
    assert list(archive["keys"])==[k for _,_,k,_ in data]
    vec=dict(zip(archive["keys"],archive["vectors"]))
    archive.close()
    anchors=np.load("anchors.npy")
    rng=np.random.default_rng(2026)
    diffs=[]
    result={}
    for role in sorted({r for r,*_ in data}):
        all_rows=[row for row in data if row[0]==role]
        eligible=[row for row in all_rows if row[-1]]
        sims=np.stack([vec[row[2]] for row in all_rows])@anchors.T
        topics=Counter(list(TASKS)[int(i)] for i,val in zip(sims.argmax(1),sims.max(1)) if val>=0.45)
        result[role]={"total":len(all_rows),"topics":topics.most_common(),
                      "rows":summarize(eligible,vec)}
        for fold in range(4):
            source=[row for row in eligible if (int(row[1],16)//5)%4!=fold]
            validation=[row[-1] for row in eligible if (int(row[1],16)//5)%4==fold]
            inputs=summarize(source,vec)
            for profile in PROFILES:
                known=set(profile.split())
                gaps=Counter(frozenset(a)-known for a in validation)
                gaps.pop(frozenset(),None)
                for k in (1,2,3):
                    choices,x=features(inputs,known,k)
                    gains=np.array([sum(n for g,n in gaps.items() if g<=set(c)) for c in choices])
                    i,j=np.where(gains[:,None]>gains[None,:])
                    if not len(i):
                        continue
                    take=rng.choice(len(i),size=min(100,len(i)),replace=False)
                    diffs.append(x[i[take]]-x[j[take]])
    d=np.vstack(diffs)
    weights={"Rank only":train(d[:,:5]),"Rank + text":train(d)}
    print(len(d),weights)
    Path("model_v3.json").write_text(json.dumps({"weights":weights,"roles":result,
        "pairs":len(d),"tasks":TASKS}),encoding="utf8")


if __name__=="__main__":
    fit()

