#!/usr/bin/env python3
"""Summarize how A and Bstudy reorder paper-level drift ratios."""
from __future__ import annotations

import csv
import json
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIXED = os.path.join(ROOT, "results", "unit_revision_fixed")
SOURCE = os.path.join(FIXED, "convergence_1000.json")
OUT_JSON = os.path.join(FIXED, "ranking_summary.json")
OUT_CSV = os.path.join(FIXED, "ranking_by_paper.csv")


def subset_summary(papers, data):
    a = np.asarray([data["per_paper"]["A"][p] for p in papers], float)
    b = np.asarray([data["per_paper"]["Bstudy"][p] for p in papers], float)
    rank_a = pd.Series(a, index=papers).rank(ascending=False, method="average")
    rank_b = pd.Series(b, index=papers).rank(ascending=False, method="average")
    top = {}
    for k in (5, 10, 15, 20):
        if len(papers) >= k:
            ta = set(np.asarray(papers)[np.argsort(-a)[:k]])
            tb = set(np.asarray(papers)[np.argsort(-b)[:k]])
            top[f"top{k}_overlap"] = int(len(ta & tb))
            top[f"top{k}_jaccard"] = float(len(ta & tb) / len(ta | tb))
    return {
        "n": int(len(papers)),
        "spearman_A_Bstudy": float(spearmanr(a, b).statistic),
        **top,
    }


def main() -> int:
    data = json.load(open(SOURCE, encoding="utf-8"))
    papers = sorted(data["per_paper"]["Bstudy"])
    a = pd.Series({p: data["per_paper"]["A"][p] for p in papers}, dtype=float)
    b = pd.Series({p: data["per_paper"]["Bstudy"][p] for p in papers}, dtype=float)
    rank_a = a.rank(ascending=False, method="average")
    rank_b = b.rank(ascending=False, method="average")
    rows = []
    for p in papers:
        rows.append({
            "paper": p,
            "rows": int(data["meta"][p]["n_rows"]),
            "A_ratio": float(a[p]),
            "Bstudy_ratio": float(b[p]),
            "rank_A": float(rank_a[p]),
            "rank_Bstudy": float(rank_b[p]),
            "rank_change_Bstudy_minus_A": float(rank_b[p] - rank_a[p]),
        })
    summary = {
        "source": "results/unit_revision_fixed/convergence_1000.json",
        "overall": subset_summary(papers, data),
        "by_stratum": {},
        "largest_downward_rank_changes": sorted(rows, key=lambda r: -r["rank_change_Bstudy_minus_A"])[:10],
        "largest_upward_rank_changes": sorted(rows, key=lambda r: r["rank_change_Bstudy_minus_A"])[:10],
    }
    for label, low, high in (("2-5", 2, 5), ("6-10", 6, 10), (">=11", 11, 10**9)):
        subset = [p for p in papers if low <= data["meta"][p]["n_rows"] <= high]
        summary["by_stratum"][label] = subset_summary(subset, data)
    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2, allow_nan=False)
        fh.write("\n")
    with open(OUT_CSV, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(json.dumps(summary["overall"], indent=2))
    print(f"wrote {OUT_JSON} and {OUT_CSV}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
