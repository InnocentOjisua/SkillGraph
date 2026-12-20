"""Paired employer bootstrap on fixed out-of-fold predictions, using local data."""
from collections import Counter, defaultdict
import csv
import hashlib
import json
import random
from pathlib import Path
from engine import load

pred = defaultdict(list)
totals = defaultdict(Counter)
with open("comparison.csv", encoding="utf8") as f:
    for row in csv.DictReader(f):
        r,p,k,m = (row[a] for a in ("Role","Profile","Budget","Method"))
        pred[r,int(row["Fold"])].append((m,set(p.split()),set(row["Tools"].split(" + "))))
        totals[p,k][m] += int(row["Gain"])
scores = defaultdict(Counter)
records = iter(load())
sample = json.loads(Path("sample.json").read_text(encoding="utf8"))
for r, ads in sample.items():
    for date,company,title,hits,job in ads:
        if not hits:
            continue
        group = company.strip().lower()
        fold = int(hashlib.sha256(group.encode()).hexdigest(),16)%5
        assert next(records)[:3] == [r,fold,sorted(hits)]
        for method,known,choice in pred[r,fold]:
            missing = hits.keys()-known
            scores[group][method] += int(bool(missing) and missing <= choice)
assert next(records,None) is None
print(len(scores),"groups")
for pair, counts in totals.items():
    print(pair, *(counts[m] for m in ["Frequency","Coverage","Light prior","Nested"]))
groups = list(scores.values())
for method in ("Light prior","Nested"):
    diff = [s[method]-s["Frequency"] for s in groups]
    rng = random.Random(123)
    draws = sorted(sum(rng.choices(diff,k=len(diff))) for _ in range(5000))
    print(method,sum(diff),draws[125],draws[4874])
