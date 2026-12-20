"""Deterministic context review of one random tool per sampled positive ad."""
import json, random
from pathlib import Path
from tools_v3 import RX, NAMES
def sample():
    rng=random.Random(404)
    ads=[(k,a) for r,g,k,a in json.loads(Path("local_test.json").read_text()) if a]
    texts={k:d for _,_,k,d in json.loads(Path("local_cohort.json").read_text())}
    for i,(k,tools) in enumerate(rng.sample(ads,60),1):
        tool=rng.choice(tools)
        d=texts[k]
        hits=[m for m in RX.finditer(d) if NAMES[int(m.lastgroup[1:])]==tool]
        yield i,tool,[d[max(0,m.start()-44):m.end()+45] for m in hits]
if __name__=="__main__":
    for i,t,contexts in sample():
        print(i,t,contexts[0].encode("ascii","replace").decode())

