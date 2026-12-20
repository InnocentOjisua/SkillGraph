"""Generate a deterministic local task review sample, excluded from release."""
import json, csv, random
from pathlib import Path
import numpy as np
from semantic import TASKS, excerpt

archive=np.load("local_test.npz")
sims=archive["vectors"]@np.load("anchors.npy").T
texts={k:excerpt(ad) for _,_,k,ad in json.loads(Path("local_cohort.json").read_text())}
indices=[i for i,x in enumerate(sims.max(axis=1)) if x>=.45]
chosen=random.Random(2026).sample(indices,min(20,len(indices)))
with open("local_audit.csv","w",encoding="utf8",newline="") as f:
    writer=csv.writer(f)
    writer.writerow(["Sample","Inferred task","Passage"])
    for j,i in enumerate(chosen):
        text=texts[archive["keys"][i]]
        label=list(TASKS)[int(sims[i].argmax())]
        writer.writerow([j+1,label,text])
        print(j+1,label,text[:240].encode("ascii","replace").decode())

