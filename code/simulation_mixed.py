#!/usr/bin/env python3
"""Mixed-block-size synthetic benchmarks for the deletion-control audit.

Scenarios
---------
coherent_single_configuration:
    One repeated coverage configuration per paper, with block sizes
    {2, 4, 6, 8, 12, 16}. A is compared with exhaustive exact-size
    whole-paper donors (Bstudy-equivalent).
independent_rows:
    Independent Bernoulli rows within the same mixed block sizes. A is
    compared with exhaustive exact-size whole-paper donors (Bpaper), because
    papers are not single-configuration.
multi_configuration:
    Each paper has one focal configuration of the target block size plus one
    singleton configuration. A is compared with exhaustive exact-size
    configuration donors (Bblock); Bstudy is unavailable by construction.

Every focal/control comparison uses the same fixed nonfocal configuration
evaluation set. Ratios use block drift divided by the median control drift,
matching the empirical estimator. Intervals are 2.5--97.5% across synthetic
corpora, not bootstrap confidence intervals.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import numpy as np
from scipy.stats import spearmanr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import unique_mask  # noqa: E402
from unit_revision_fixed import fit_pca, median_drift, ratio_of_medians  # noqa: E402

SEED = 20261127
SIZES = (2, 4, 6, 8, 12, 16)
PAPERS_PER_SIZE = 10
P = 30
DRAWS = 30
REPS = 100
OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results", "post_audit", "simulation_mixed.json",
)
SCENARIOS = ("coherent_single_configuration", "independent_rows", "multi_configuration")


def simulate(rng: np.random.Generator, scenario: str):
    X, labels, block_sizes = [], [], {}
    for size in SIZES:
        for j in range(PAPERS_PER_SIZE):
            paper = f"{scenario[:2].upper()}_n{size:02d}_{j:02d}"
            if scenario == "independent_rows":
                rows = (rng.random((size, P)) < 0.30).astype(float)
                empty = rows.sum(axis=1) == 0
                for i in np.where(empty)[0]:
                    rows[i, int(rng.integers(0, P))] = 1.0
            else:
                base = (rng.random(P) < 0.30).astype(float)
                if base.sum() == 0:
                    base[int(rng.integers(0, P))] = 1.0
                rows = np.repeat(base[None, :], size, axis=0)
                if scenario == "multi_configuration":
                    singleton = base.copy()
                    if base.sum() == 1:
                        singleton[(int(np.argmax(base)) + 1) % P] = 1.0
                    else:
                        bit = int(rng.integers(0, P))
                        singleton[bit] = 1 - singleton[bit]
                    rows = np.vstack([rows, singleton])
            X.append(rows)
            labels.extend([paper] * len(rows))
            block_sizes[paper] = size
    matrix = np.vstack(X).astype(float)
    if np.any(matrix.sum(axis=1) == 0):
        raise RuntimeError("simulation generated an all-zero row")
    return matrix, np.asarray(labels, dtype=object), block_sizes


def audit(X: np.ndarray, paper: np.ndarray, block_sizes: dict, rng: np.random.Generator, scenario: str, draws: int):
    papers = sorted(set(paper))
    uni = unique_mask(X, paper)
    Xc, pc = X[uni], paper[uni]
    config_rows = [
        np.where((paper == p) & np.all(X == Xc[j], axis=1))[0]
        for j, p in enumerate(pc)
    ]
    config_size = np.array([len(rr) for rr in config_rows], int)
    paper_rows = {p: np.where(paper == p)[0] for p in papers}
    paper_configs = {p: np.where(pc == p)[0] for p in papers}

    full = fit_pca(X)
    S_full = full.transform(X)
    records = []

    for p in papers:
        if scenario == "multi_configuration":
            focal_config = max(paper_configs[p], key=lambda j: config_size[j])
            block_rows = config_rows[focal_config]
        else:
            block_rows = paper_rows[p]
        n_block = len(block_rows)
        keep_block = np.ones(len(X), bool)
        keep_block[block_rows] = False
        E = np.where(pc != p)[0]
        reps = np.array([config_rows[j][0] for j in E], int)
        ref = S_full[reps]
        P_block = fit_pca(X[keep_block])
        d_block = median_drift(ref, P_block.transform(X[reps]))

        donor_rows = np.where(paper != p)[0]
        drift_A = []
        for _ in range(draws):
            drop_A = rng.choice(donor_rows, size=n_block, replace=False)
            keep_A = np.ones(len(X), bool)
            keep_A[drop_A] = False
            P_A = fit_pca(X[keep_A])
            drift_A.append(median_drift(ref, P_A.transform(X[reps])))

        if scenario == "independent_rows":
            donor_blocks = [paper_rows[q] for q in papers if q != p and len(paper_rows[q]) == n_block]
            control_label = "Bpaper"
        else:
            donor_blocks = [config_rows[j] for j in range(len(pc)) if pc[j] != p and config_size[j] == n_block]
            control_label = "Bstudy" if scenario == "coherent_single_configuration" else "Bblock"
        control_drifts = []
        for rows in donor_blocks:
            keep = np.ones(len(X), bool)
            keep[rows] = False
            P_control = fit_pca(X[keep])
            control_drifts.append(median_drift(ref, P_control.transform(X[reps])))
        r_control = ratio_of_medians(d_block, control_drifts)
        # Match the empirical estimator: block drift divided by the median
        # control drift across donor draws.
        r_a = ratio_of_medians(d_block, drift_A)
        paired = float(np.log(r_a / r_control)) if r_control and r_control > 0 else None
        records.append({
            "paper": p,
            "block_size": int(block_sizes[p]),
            "n_rows": int(len(paper_rows[p])),
            "n_configurations": int(len(paper_configs[p])),
            "A_ratio": r_a,
            "control_label": control_label,
            "control_ratio": r_control,
            "control_donors": int(len(donor_blocks)),
            "paired_log_A_control": paired,
        })
    return records


def summarize_records(records: list[dict]) -> dict:
    sizes = sorted(set(r["block_size"] for r in records))
    result = {"overall": summarize_subset(records), "by_block_size": {}}
    for size in sizes:
        result["by_block_size"][str(size)] = summarize_subset([r for r in records if r["block_size"] == size])
    return result


def summarize_subset(records: list[dict]) -> dict:
    a = np.asarray([r["A_ratio"] for r in records], float)
    c = np.asarray([r["control_ratio"] for r in records], float)
    paired = np.asarray([r["paired_log_A_control"] for r in records], float)
    top = {}
    for k in (5, 10):
        if len(records) >= k:
            ta = set(np.asarray([r["paper"] for r in records])[np.argsort(-a)[:k]])
            tc = set(np.asarray([r["paper"] for r in records])[np.argsort(-c)[:k]])
            top[f"top{k}_overlap"] = int(len(ta & tc))
    return {
        "n": int(len(records)),
        "A_median": float(np.median(a)),
        "control_median": float(np.median(c)),
        "paired_log_median": float(np.median(paired)),
        "paired_positive_fraction": float(np.mean(paired > 0)),
        "spearman_A_control": float(spearmanr(a, c).statistic),
        **top,
    }


def across_corpora(corpus_summaries: list[dict]) -> dict:
    result = {}
    for scope in ("overall", "by_block_size"):
        if scope == "overall":
            groups = {"overall": [c["overall"] for c in corpus_summaries]}
        else:
            groups = {
                size: [c["by_block_size"][size] for c in corpus_summaries]
                for size in corpus_summaries[0]["by_block_size"]
            }
        result[scope] = {}
        for size, values in groups.items():
            paired = np.asarray([v["paired_log_median"] for v in values], float)
            result[scope][size] = {
                "corpora": int(len(values)),
                "paired_log_median_of_corpora": float(np.median(paired)),
                "paired_log_q025": float(np.quantile(paired, 0.025)),
                "paired_log_q975": float(np.quantile(paired, 0.975)),
                "positive_corpora": int(np.sum(paired > 0)),
                "A_median_of_corpora": float(np.median([v["A_median"] for v in values])),
                "control_median_of_corpora": float(np.median([v["control_median"] for v in values])),
                "spearman_median": float(np.median([v["spearman_A_control"] for v in values])),
                "top5_overlap_median": float(np.median([v.get("top5_overlap", 0) for v in values])),
                "top10_overlap_median": float(np.median([v.get("top10_overlap", 0) for v in values])),
            }
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=REPS)
    parser.add_argument("--draws", type=int, default=DRAWS)
    parser.add_argument("--out", default=OUT)
    args = parser.parse_args()

    output = {
        "design": {
            "block_sizes": list(SIZES),
            "papers_per_size": PAPERS_PER_SIZE,
            "parameters": P,
            "draws": args.draws,
            "replicates": args.replicates,
            "seed": SEED,
            "probability": 0.30,
            "scenarios": list(SCENARIOS),
            "interval": "2.5th-97.5th percentile across synthetic corpora",
            "estimator": "ratio_of_medians",
            "estimator_formula": "R_s = block_drift_s / median(control_drifts_s)",
        },
        "scenarios": {},
    }
    for scenario in SCENARIOS:
        corpora = []
        per_paper = []
        for rep in range(args.replicates):
            rng = np.random.default_rng(SEED + 1009 * rep + 17 * SCENARIOS.index(scenario))
            X, paper, block_sizes = simulate(rng, scenario)
            records = audit(X, paper, block_sizes, rng, scenario, args.draws)
            for record in records:
                record["replicate"] = rep
            per_paper.extend(records)
            corpora.append(summarize_records(records))
            if (rep + 1) % 10 == 0:
                print(f"{scenario}: {rep + 1}/{args.replicates}", flush=True)
        output["scenarios"][scenario] = {
            "summary": across_corpora(corpora),
            "per_corpus": corpora,
            "per_paper": per_paper,
        }
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(output, fh, indent=2, allow_nan=False)
        fh.write("\n")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
