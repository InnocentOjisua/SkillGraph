"""Pure Python portfolio models. Each ad is a set of tool nodes."""
from collections import Counter
from itertools import combinations
from pathlib import Path
import json
import math


def load():
    return json.loads(Path(__file__).with_name("records.json").read_text(encoding="utf8"))


def graph(ads):
    nodes, edges = Counter(), Counter()
    for ad in ads:
        nodes.update(ad)
        edges.update(combinations(sorted(ad), 2))
    return nodes, edges


def gain(gaps, chosen):
    return sum(n for gap, n in gaps.items() if gap <= chosen)


def portfolios(ads, known, k):
    nodes, edges = graph(ads)
    tools = sorted(nodes.keys() - known, key=lambda t: (-nodes[t], t))
    gaps = Counter(frozenset(ad) - known for ad in ads)
    before = gaps.pop(frozenset(), 0)
    # Only subsets of a proposed portfolio can contribute new coverage.
    sim = {pair: n / math.sqrt(nodes[a] * nodes[b])
           for pair, n in edges.items() for a, b in [pair]}
    def weight(a, b):
        return sim.get(tuple(sorted((a, b))), 0)
    affinity = {a: sum(weight(a, b) for b in sorted(known)) for a in tools}
    size = min(k, len(tools))
    best, cluster = (), ()
    high, strongest = -1, -1
    for choice in combinations(tools, size):
        score = sum(gaps[frozenset(s)] for j in range(1, size + 1)
                    for s in combinations(choice, j))
        density = sum(affinity[a] for a in choice) + sum(
            weight(a, b) for a, b in combinations(choice, 2))
        if score > high:
            high, best = score, choice
        if density > strongest:
            strongest, cluster = density, choice
    return before, gaps, {"Frequency": tuple(tools[:size]), "Coverage": best, "Graph": cluster}


def alternatives(ads, known, k):
    """Smooth exact coverage with partial credit for incomplete tool sets."""
    nodes, _ = graph(ads)
    tools = sorted(nodes.keys() - known, key=lambda t: (-nodes[t], t))
    gaps = Counter(frozenset(ad) - known for ad in ads)
    gaps.pop(frozenset(), None)
    weighted = Counter()
    for gap, count in gaps.items():
        for t in gap:
            weighted[t] += count / len(gap)
    models = {}
    # A complete gap earns one point. Two variants mix this objective
    # with the share of the gap covered. Others add raw mention priors.
    for choice in combinations(tools, min(k, len(tools))):
        exact = sum(gaps[frozenset(s)] for j in range(1, len(choice)+1)
                    for s in combinations(choice, j))
        demand = sum(nodes[t] for t in choice)
        partial = sum(weighted[t] for t in choice)
        scores = {"Balanced": exact + partial, "Fractional": partial,
                  "Light prior": exact + .1*demand, "Strong prior": exact + .5*demand}
        for name, score in scores.items():
            if name not in models or score > models[name][0]:
                models[name] = (score, choice)
    return {name: choice for name, (_, choice) in models.items()}
