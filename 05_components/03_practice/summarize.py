"""Пересчёт парной оценки и доверительных интервалов Уилсона без сети."""
import csv
from collections import Counter
from math import sqrt
from pathlib import Path

def interval(k, n):
    z = 1.96
    p = k / n
    center = (p + z*z/(2*n))/(1+z*z/n)
    half = z*sqrt(p*(1-p)/n + z*z/(4*n*n))/(1+z*z/n)
    return center-half, center+half

def summarize():
    rows = list(csv.DictReader(Path("rollout.csv").open()))
    policies = {}
    for model in ["rl", "bc_1k", "bc_10k"]:
        episodes = [e for e in rows if e["policy"] == model]
        labels = {e["seed"]: int(e["success"]) for e in episodes}
        assert len(labels) == len(episodes) == 50
        assert all((e["outcome"] == "success") == bool(int(e["success"])) for e in episodes)
        if policies:
            assert list(labels) == list(policies["rl"])
        policies[model] = labels
        hits = sum(labels.values())
        lo, hi = interval(hits, len(labels))
        print(model, hits, f"из 50, 95% ДИ {lo:.1%}–{hi:.1%}", dict(Counter(e["outcome"] for e in episodes)))
    a, b = policies["bc_1k"], policies["bc_10k"]
    print("Только 1k", sum(a[k] > b[k] for k in a), "Только 10k", sum(a[k] < b[k] for k in a))

if __name__ == "__main__":
    summarize()
