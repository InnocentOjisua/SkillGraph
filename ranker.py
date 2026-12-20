"""Pairwise ranking of small portfolios. No model download at serving time."""
import itertools
import numpy as np
from collections import Counter

PROFILES = ["Excel SQL","Python SQL","Excel","Python"]
FEATURES = ["mentions","complete","fraction","single","weakest","central","central_complete"]

def features(rows, known, budget):
    # Rows contain detected tool lists and mean cosine to the role's training ads.
    gaps = [(frozenset(a)-known,w) for a,w in rows]
    counts = Counter(t for g,_ in gaps for t in g)
    pool = sorted(counts,key=lambda t:(-counts[t],t))[:12]
    choices = list(itertools.combinations(pool,min(len(pool),budget)))
    if not pool:
        return [()], np.zeros((1,len(FEATURES)))
    freq,partial,central,full,similar = (Counter() for _ in range(5))
    for g,w in gaps:
        if not g: continue
        full[g]+=1
        similar[g]+=w
        for t in g:
            freq[t]+=1
            partial[t]+=1/len(g)
            central[t]+=w
    values=[]
    for p in choices:
        subsets = [frozenset(q) for i in range(1,len(p)+1) for q in itertools.combinations(p,i)]
        values.append([sum(freq[t] for t in p),sum(full[q] for q in subsets),
                       sum(partial[t] for t in p),sum(full[frozenset([t])] for t in p),
                       min(freq[t] for t in p),sum(central[t] for t in p),
                       sum(similar[q] for q in subsets)])
    x=np.array(values,dtype=float)
    return choices,x/np.maximum(x.max(axis=0),1e-10)


def train(differences):
    """Penalized pairwise logistic loss with fixed gradient steps."""
    x=np.vstack(differences)
    w=np.zeros(x.shape[1])
    for _ in range(120):
        z=np.einsum("ij,j->i",x,w)
        w+=0.5*(np.einsum("ij,i->j",x,1/(1+np.exp(z)))/len(x)-0.02*w)
    return w.tolist()


def predict(rows,known,k,weights):
    choices,x=features(rows,known,k)
    result={"Frequency":choices[0],"Coverage (12)":choices[int(x[:,1].argmax())]}
    for name,w in weights.items():
        result[name]=choices[int((x[:,:len(w)]@w).argmax())]
    return result

