#!/usr/bin/env python3
"""Fixed-evaluation synthetic benchmarks for the repeated-panel audit.

Unlike simulation_validation.py and simulation_iid_null.py, this script uses
the primary fixed evaluation set and projects control-deleted configurations
into each reduced PCA solution. It therefore validates the exact estimator used
in the revised main analysis.

Scenarios
---------
H0 repeated configurations:
    60 studies; each Bernoulli base pattern replicated eight times.
H1 planted study:
    H0 with one all-parameter study.
IID rows:
    Independent Bernoulli(0.30) rows assigned to study blocks.

Outputs are median per-study ratios across 100 synthetic corpora. Each ratio is
block drift divided by median control drift. The clustered benchmarks report
row-count, sampled whole-configuration, collapsed, and paired log A--Bblock
contrasts; empirical Bblock in the main audit is exhaustive. Bblock donor
streams are independent across corpora but common across scenarios within a
corpus. Legacy corpora are frozen by replaying the 30-draw RNG consumption, and
each paper receives an independent A/C RNG stream so 30- and 100-draw runs use
identical corpora and nested donor draws. Per-corpus medians are retained for
paired and marginal summaries. Intervals are 2.5--97.5% across corpora, not
bootstrap confidence intervals.
"""
from __future__ import annotations

import argparse
import copy
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from common import unique_mask  # noqa: E402
from unit_revision_fixed import fit_pca, median_drift, ratio_of_medians  # noqa: E402

SEED = 20261125
BBLOCK_SEED = 20261126
S = 60
R = 8
P = 30
DRAWS = 30
REPS = 100
OUT = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results", "post_audit", "simulation_fixed.json",
)
OUT_BLOCK100 = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results", "post_audit", "simulation_fixed_100bblock.json",
)
OUT_AC100 = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "results", "post_audit", "simulation_fixed_100ac.json",
)


def simulate(rng: np.random.Generator, kind: str):
    X, labels = [], []
    planted = None
    if kind == "planted":
        planted = int(rng.integers(0, S))
    for s in range(S):
        label = f"S{s:02d}"
        if kind == "iid":
            rows = (rng.random((R, P)) < 0.30).astype(float)
        else:
            if s == planted:
                base = np.ones(P, dtype=float)
            else:
                base = (rng.random(P) < 0.30).astype(float)
                if base.sum() == 0:
                    base[int(rng.integers(0, P))] = 1.0
            rows = np.repeat(base[None, :], R, axis=0)
        X.append(rows)
        labels.extend([label] * R)
    return np.vstack(X).astype(float), np.asarray(labels, dtype=object), planted


def build_audit_rngs(X: np.ndarray, paper: np.ndarray, rng: np.random.Generator, draws: int) -> dict:
    """Replay legacy RNG consumption and freeze an independent stream per paper.

    The historical 30-draw protocol used one RNG for both corpus generation and
    A/C donor draws. Replaying only the donor choices preserves the exact legacy
    corpus sequence. Per-paper copies then make a 100-draw audit nested: each
    paper uses the same first 30 donor draws as the legacy run, independently of
    draw counts used for other papers.
    """
    papers = sorted(set(paper))
    pc = paper[unique_mask(X, paper)]
    audit_rngs = {}
    for p in papers:
        paper_rng = np.random.default_rng()
        paper_rng.bit_generator.state = copy.deepcopy(rng.bit_generator.state)
        audit_rngs[p] = paper_rng
        n_p = int(np.sum(paper == p))
        nu = int(np.sum(pc == p))
        donors = np.where(paper != p)[0]
        donors_c = np.where(pc != p)[0]
        for _ in range(draws):
            rng.choice(donors, size=n_p, replace=False)
            rng.choice(donors_c, size=nu, replace=False)
    return audit_rngs


def build_corpora(replicates: int, legacy_draws: int = DRAWS) -> list[dict]:
    """Freeze legacy corpora and independent audit RNG states for each scenario."""
    rng = np.random.default_rng(SEED)
    corpora = []
    for _ in range(replicates):
        record = {}
        for kind in ("repeated", "planted", "iid"):
            X, paper, planted = simulate(rng, kind)
            audit_rngs = build_audit_rngs(X, paper, rng, legacy_draws)
            record[kind] = (X, paper, planted, audit_rngs)
        corpora.append(record)
    return corpora


def audit(
    X: np.ndarray,
    paper: np.ndarray,
    rng: np.random.Generator | dict[str, np.random.Generator],
    *,
    ac_draws: int = DRAWS,
    bblock_draws: int = DRAWS,
    bblock_seed: int = BBLOCK_SEED,
    return_ac30: bool = False,
):
    papers = sorted(set(paper))
    uni = unique_mask(X, paper)
    Xc, pc = X[uni], paper[uni]
    n, nc = len(X), len(Xc)

    config_rows = []
    for j, p in enumerate(pc):
        config_rows.append(
            np.where((paper == p) & np.all(X == Xc[j], axis=1))[0]
        )

    config_size = np.array([len(rr) for rr in config_rows])

    full = fit_pca(X)
    full_c = fit_pca(Xc)
    rng_b = np.random.default_rng(bblock_seed)  # independent Bblock stream
    S_full = full.transform(X)
    S_full_c = full_c.transform(Xc)

    A, Bblock, C = {}, {}, {}
    A30, C30 = {}, {}
    for p in papers:
        paper_rng = rng[p] if isinstance(rng, dict) else rng
        n_p = int(np.sum(paper == p))
        nu = int(np.sum(uni[paper == p]))
        keep_block = paper != p
        keep_block_c = pc != p
        E = np.where(keep_block_c)[0]
        reps = np.array([config_rows[j][0] for j in E], int)
        ref = S_full[reps]
        ref_c = S_full_c[E]

        P_block = fit_pca(X[keep_block])
        d_block = median_drift(ref, P_block.transform(X[reps]))
        P_block_c = fit_pca(Xc[keep_block_c])
        d_block_c = median_drift(ref_c, P_block_c.transform(Xc[E]))

        donors = np.where(keep_block)[0]
        donors_c = np.where(keep_block_c)[0]
        exact_block = [j for j in donors_c if config_size[j] == n_p]
        drift_A, drift_B, drift_C = [], [], []
        for _ in range(ac_draws):
            drop_A = paper_rng.choice(donors, size=n_p, replace=False)
            keep_A = np.ones(n, bool)
            keep_A[drop_A] = False
            P_A = fit_pca(X[keep_A])
            drift_A.append(median_drift(ref, P_A.transform(X[reps])))

            drop_C = paper_rng.choice(donors_c, size=nu, replace=False)
            keep_C = np.ones(nc, bool)
            keep_C[drop_C] = False
            P_C = fit_pca(Xc[keep_C])
            drift_C.append(median_drift(ref_c, P_C.transform(Xc[E])))

        for _ in range(bblock_draws):
            if exact_block:
                j = exact_block[int(rng_b.integers(0, len(exact_block)))]
                keep_B = np.ones(n, bool)
                keep_B[config_rows[j]] = False
                P_B = fit_pca(X[keep_B])
                drift_B.append(median_drift(ref, P_B.transform(X[reps])))

        A[p] = ratio_of_medians(d_block, drift_A)
        if drift_B:
            Bblock[p] = ratio_of_medians(d_block, drift_B)
        C[p] = ratio_of_medians(d_block_c, drift_C)
        if return_ac30:
            A30[p] = ratio_of_medians(d_block, drift_A[:DRAWS])
            C30[p] = ratio_of_medians(d_block_c, drift_C[:DRAWS])
    if return_ac30:
        return A, Bblock, C, A30, C30
    return A, Bblock, C


def summarise(values) -> dict:
    x = np.asarray(values, float)
    return {
        "median": float(np.median(x)),
        "q025": float(np.quantile(x, 0.025)),
        "q975": float(np.quantile(x, 0.975)),
        "mean": float(np.mean(x)),
    }


def paired_log_summary(a: dict, b: dict) -> dict:
    papers = sorted(set(a).intersection(b))
    if not papers:
        return {
            "n_papers": 0,
            "median": None,
            "q025": None,
            "q975": None,
            "positive_pct": None,
        }
    values = np.asarray([np.log(a[p] / b[p]) for p in papers], float)
    summary = summarise(values)
    summary.update({
        "n_papers": int(len(values)),
        "positive_pct": float(100 * np.mean(values > 0)),
    })
    return summary


def per_corpus_record(rep: int, A: dict, Bblock: dict, C: dict) -> dict:
    paired = paired_log_summary(A, Bblock)
    return {
        "corpus": rep,
        "A_median": float(np.median(list(A.values()))),
        "Bblock_median": (
            float(np.median(list(Bblock.values()))) if Bblock else None
        ),
        "C_median": float(np.median(list(C.values()))),
        "paired_log_A_Bblock_median": paired["median"],
        "paired_log_A_Bblock_positive_pct": paired["positive_pct"],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=REPS)
    parser.add_argument("--ac-draws", type=int, default=DRAWS)
    parser.add_argument("--bblock-draws", type=int, default=DRAWS)
    parser.add_argument("--out", default=OUT)
    args = parser.parse_args()
    if args.replicates < 1:
        parser.error("--replicates must be positive")
    if args.ac_draws < 1:
        parser.error("--ac-draws must be positive")
    if args.bblock_draws < 1:
        parser.error("--bblock-draws must be positive")
    if (args.ac_draws != DRAWS or args.bblock_draws != DRAWS) and args.out == OUT:
        parser.error("--out is required when draw counts differ from 30")

    corpora = build_corpora(args.replicates, legacy_draws=DRAWS)
    return_ac30 = args.ac_draws > DRAWS
    out = {
        "design": {
            "studies": S,
            "rows_per_study": R,
            "parameters": P,
            "draws": args.ac_draws,
            "replicates": args.replicates,
            "seed": SEED,
            "corpus_rule": "legacy corpus sequence frozen by replaying 30-draw A/C RNG consumption; identical across A/C draw counts",
            "ac_convergence_reference_draws": DRAWS,
            "simulation_bblock_seed": BBLOCK_SEED,
            "simulation_bblock_seed_rule": "independent across corpora; common across scenarios within replicate; BBLOCK_SEED + 1009 * replicate",
            "estimator": "ratio_of_medians",
            "estimator_formula": "R_s = block_drift_s / median(control_drifts_s)",
            "evaluation": "fixed nonfocal configuration set with out-of-fit projection",
            "empirical_bblock_enumeration": "exhaustive in unit_revision_fixed.py and pcoa_fixed.py",
            "simulation_bblock_enumeration": "sampled_with_replacement",
            "simulation_bblock_draws": args.bblock_draws,
            "all_zero_repair": "rare all-zero repeated base patterns are repaired by setting one random bit; IID rows are unrepaired",
            "caption_metadata": (
                f"A and C use {args.ac_draws} donor draws per focal paper. Synthetic Bblock uses {args.bblock_draws} exact-size configuration donor draws with "
                "replacement to bound runtime; empirical Bblock is exhaustive. Bblock streams are "
                "independent across corpora and common across scenarios within each corpus. All ratios "
                "are block drift divided by the median control drift."
            ),
        },
        "H0_repeated": {},
        "H1_planted": {},
        "IID_rows": {},
        "per_corpus": {
            "H0_repeated": [],
            "H1_planted": [],
            "IID_rows": [],
        },
    }
    h0_A, h0_B, h0_C = [], [], []
    h0_pair_log, h0_pair_pos = [], []
    h1_A, h1_B, h1_C, planted_C, planted_top1, planted_above2 = [], [], [], [], [], []
    h1_pair_log, h1_pair_pos = [], []
    iid_A, iid_B, iid_C = [], [], []
    h0_A30, h0_C30, h0_pair30 = [], [], []
    h1_A30, h1_C30, h1_pair30 = [], [], []
    iid_A30, iid_C30 = [], []

    for rep in range(args.replicates):
        X, paper, _, audit_rng = corpora[rep]["repeated"]
        result = audit(X, paper, audit_rng, ac_draws=args.ac_draws, bblock_draws=args.bblock_draws, bblock_seed=BBLOCK_SEED + 1009 * rep, return_ac30=return_ac30)
        if return_ac30:
            A, Bblock, C, A30, C30 = result
            h0_A30.append(float(np.median(list(A30.values()))))
            h0_C30.append(float(np.median(list(C30.values()))))
            h0_pair30.append(paired_log_summary(A30, Bblock)["median"])
        else:
            A, Bblock, C = result
        h0_A.append(float(np.median(list(A.values()))))
        h0_B.append(float(np.median(list(Bblock.values()))))
        h0_C.append(float(np.median(list(C.values()))))
        paired0 = paired_log_summary(A, Bblock)
        h0_pair_log.append(paired0["median"])
        h0_pair_pos.append(paired0["positive_pct"])
        out["per_corpus"]["H0_repeated"].append(
            per_corpus_record(rep, A, Bblock, C)
        )

        X, paper, planted, audit_rng = corpora[rep]["planted"]
        result = audit(X, paper, audit_rng, ac_draws=args.ac_draws, bblock_draws=args.bblock_draws, bblock_seed=BBLOCK_SEED + 1009 * rep, return_ac30=return_ac30)
        if return_ac30:
            A, Bblock, C, A30, C30 = result
            h1_A30.append(float(np.median(list(A30.values()))))
            h1_C30.append(float(np.median(list(C30.values()))))
            h1_pair30.append(paired_log_summary(A30, Bblock)["median"])
        else:
            A, Bblock, C = result
        h1_A.append(float(np.median(list(A.values()))))
        h1_B.append(float(np.median(list(Bblock.values()))))
        h1_C.append(float(np.median(list(C.values()))))
        paired1 = paired_log_summary(A, Bblock)
        h1_pair_log.append(paired1["median"])
        h1_pair_pos.append(paired1["positive_pct"])
        out["per_corpus"]["H1_planted"].append(
            per_corpus_record(rep, A, Bblock, C)
        )
        pid = f"S{planted:02d}"
        planted_C.append(C[pid])
        rank = sorted(C, key=C.get, reverse=True).index(pid) + 1
        planted_top1.append(rank == 1)
        planted_above2.append(C[pid] > 2)

        X, paper, _, audit_rng = corpora[rep]["iid"]
        result = audit(X, paper, audit_rng, ac_draws=args.ac_draws, bblock_draws=args.bblock_draws, bblock_seed=BBLOCK_SEED + 1009 * rep, return_ac30=return_ac30)
        if return_ac30:
            A, Bblock, C, A30, C30 = result
            iid_A30.append(float(np.median(list(A30.values()))))
            iid_C30.append(float(np.median(list(C30.values()))))
        else:
            A, Bblock, C = result
        iid_A.append(float(np.median(list(A.values()))))
        if Bblock:
            iid_B.append(float(np.median(list(Bblock.values()))))
        iid_C.append(float(np.median(list(C.values()))))
        out["per_corpus"]["IID_rows"].append(
            per_corpus_record(rep, A, Bblock, C)
        )

        if (rep + 1) % 10 == 0:
            print(f"fixed simulation {rep + 1}/{args.replicates}", flush=True)

    out["H0_repeated"] = {
        "full_ratio": summarise(h0_A),
        "whole_configuration_ratio": summarise(h0_B),
        "collapsed_ratio": summarise(h0_C),
        "paired_log_A_Bblock": summarise(h0_pair_log),
        "paired_log_A_Bblock_positive_corpora": int(np.sum(np.asarray(h0_pair_log) > 0)),
        "paired_log_A_Bblock_mean_paper_positive_pct": float(np.mean(h0_pair_pos)),
    }
    out["H1_planted"] = {
        "full_ratio": summarise(h1_A),
        "whole_configuration_ratio": summarise(h1_B),
        "collapsed_ratio": summarise(h1_C),
        "paired_log_A_Bblock": summarise(h1_pair_log),
        "paired_log_A_Bblock_positive_corpora": int(np.sum(np.asarray(h1_pair_log) > 0)),
        "paired_log_A_Bblock_mean_paper_positive_pct": float(np.mean(h1_pair_pos)),
        "planted_collapsed_ratio": summarise(planted_C),
        "planted_top1_pct": float(100 * np.mean(planted_top1)),
        "planted_above_2x_pct": float(100 * np.mean(planted_above2)),
    }
    out["IID_rows"] = {
        "full_ratio": summarise(iid_A),
        "collapsed_ratio": summarise(iid_C),
    }
    if iid_B:
        out["IID_rows"]["whole_configuration_ratio"] = summarise(iid_B)
    if return_ac30:
        out["ac30"] = {
            "H0_repeated": {
                "full_ratio": summarise(h0_A30),
                "collapsed_ratio": summarise(h0_C30),
                "paired_log_A_Bblock": summarise(h0_pair30),
            },
            "H1_planted": {
                "full_ratio": summarise(h1_A30),
                "collapsed_ratio": summarise(h1_C30),
                "paired_log_A_Bblock": summarise(h1_pair30),
            },
            "IID_rows": {
                "full_ratio": summarise(iid_A30),
                "collapsed_ratio": summarise(iid_C30),
            },
        }

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)
        fh.write("\n")
    print(json.dumps({
        key: value for key, value in out.items() if key != "per_corpus"
    }, indent=2))
    print(f"wrote {args.out}")


if __name__ == "__main__":
    main()
