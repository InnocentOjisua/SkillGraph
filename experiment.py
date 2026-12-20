"""Evaluate fixed profiles without exposing held-out ads to model fitting."""
import csv
from collections import Counter
from engine import gain, load, portfolios

rows = load()
with open("results.csv", "w", encoding="utf8", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Profile", "Budget", "Role", "Fold", "Ads", "Method", "Tools", "Gain"])
    for profile in ["Excel SQL", "Python SQL", "Excel", "Python"]:
        known = set(profile.split())
        for k in (1, 2, 3):
            totals = Counter()
            for role in sorted({r[0] for r in rows}):
                for fold in range(5):
                    train = [a for r, f, a, _ in rows if r == role and f != fold]
                    test = [a for r, f, a, _ in rows if r == role and f == fold]
                    gaps = Counter(frozenset(a) - known for a in test)
                    gaps.pop(frozenset(), None)
                    for method, choice in portfolios(train, known, k)[2].items():
                        n = gain(gaps, set(choice))
                        totals[method] += n
                        writer.writerow([profile, k, role, fold, len(test), method, " + ".join(choice), n])
            print(profile, k, *[totals[m] for m in ("Frequency", "Coverage", "Graph")])

