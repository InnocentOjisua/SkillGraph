"""Nested strategy selection. Fit each unique subset only once."""
import csv
from collections import Counter
from functools import lru_cache
from engine import load, portfolios, alternatives, gain

PROFILES = ("Excel SQL", "Python SQL", "Excel", "Python")
FOLDS = frozenset(range(5))
ROWS = load()
ROLES = sorted({r for r, *_ in ROWS})


@lru_cache(None)
def fit(role, folds, profile, k):
    ads = [a for r,f,a,_ in ROWS if r == role and f in folds]
    known = set(profile.split())
    return portfolios(ads, known, k)[2] | alternatives(ads, known, k)


def evaluate(folds, test):
    assert test not in folds
    for role in ROLES:
        ads = [a for r,f,a,_ in ROWS if r == role and f == test]
        for profile in PROFILES:
            gaps = Counter(frozenset(a) - set(profile.split()) for a in ads)
            gaps.pop(frozenset(), None)
            for k in range(1,4):
                choices = fit(role, folds, profile, k)
                scores = {m:gain(gaps,set(v)) for m,v in choices.items()}
                yield role,profile,k,choices,scores


def select(folds):
    totals = Counter()
    for validation in sorted(folds):
        for *_, scores in evaluate(folds-{validation}, validation):
            totals.update(scores)
    return max(totals, key=totals.get)


if __name__ == "__main__":
    totals = Counter()
    with open("comparison.csv","w",newline="",encoding="utf8") as file:
        writer = csv.writer(file)
        writer.writerow(["Role","Profile","Budget","Fold","Method","Selected","Tools","Gain"])
        for test in sorted(FOLDS):
            train = FOLDS-{test}
            winner = select(train)
            print(test,winner,flush=True)
            for role,profile,k,choices,scores in evaluate(train,test):
                scores["Nested"] = scores[winner]
                totals.update(scores)
                for m,n in scores.items():
                    chosen = winner if m == "Nested" else m
                    writer.writerow([role,profile,k,test,m,chosen," + ".join(choices[chosen]),n])
    print(totals,select(FOLDS))
