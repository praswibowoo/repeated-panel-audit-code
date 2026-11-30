#!/usr/bin/env python3
"""Reproduce PCA, Jaccard, size, radius, and exact-clique diagnostics."""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial.distance import pdist, squareform
from scipy.stats import spearmanr
from sklearn.decomposition import PCA

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from common import SEED, load_primary  # noqa: E402

DEFAULT_OUT = ROOT / "results" / "unit_revision_fixed" / "ordination_diagnostics.json"
CANONICAL = ROOT / "results" / "unit_revision_fixed" / "convergence_1000.json"
EIGENVALUE_TOLERANCE = 1e-10


def correlation(x, y) -> dict:
    result = spearmanr(x, y)
    return {"rho": float(result.statistic), "p": float(result.pvalue)}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()

    loaded = load_primary(return_metadata=True)
    X, paper, rho = loaded.X, loaded.paper, loaded.rho
    pca = PCA(n_components=4, svd_solver="full", random_state=SEED).fit(X)
    scores = pca.transform(X)
    frame = pd.DataFrame({
        "paper": paper,
        "rho": rho,
        "pc1": scores[:, 0],
        "pc2": scores[:, 1],
    })
    paper_means = frame.groupby("paper", sort=True).mean()
    pc1 = correlation(paper_means["pc1"], paper_means["rho"])
    pc2 = correlation(paper_means["pc2"], paper_means["rho"])

    canonical = json.loads(CANONICAL.read_text(encoding="utf-8"))
    eligible = sorted(canonical["per_paper"]["Bstudy"])
    row_counts = np.asarray([canonical["meta"][p]["n_rows"] for p in eligible], dtype=int)
    log_contrast = np.asarray([
        np.log(canonical["per_paper"]["A"][p] / canonical["per_paper"]["Bstudy"][p])
        for p in eligible
    ], dtype=float)
    density = paper_means.loc[eligible, "rho"].to_numpy(float)
    centroid = X.mean(axis=0)
    centroid_distance = np.asarray([
        np.linalg.norm(X[np.where(paper == p)[0][0]] - centroid)
        for p in eligible
    ], dtype=float)

    cliques = []
    for size in sorted(set(row_counts.tolist())):
        mask = row_counts == size
        papers = [p for p, keep in zip(eligible, mask) if keep]
        values = log_contrast[mask]
        donors = sorted({int(canonical["meta"][p]["whole_study_donors"]) for p in papers})
        cliques.append({
            "rows": int(size),
            "papers": papers,
            "n_papers": int(len(papers)),
            "bstudy_donors": donors,
            "log_median": float(np.median(values)),
            "log_q25": float(np.quantile(values, 0.25)),
            "log_q75": float(np.quantile(values, 0.75)),
            "log_min": float(np.min(values)),
            "log_max": float(np.max(values)),
        })

    combined_mask = np.isin(row_counts, [8, 10])
    combined_values = log_contrast[combined_mask]
    combined_cliques = [item for item in cliques if item["rows"] in {8, 10}]

    n_eval = 92
    rms_radius = float(1.0 / np.sqrt(n_eval))
    median_focal_drift = float(np.median([
        canonical["per_paper_block_drift"]["A"][p] for p in eligible
    ]))

    D = squareform(pdist(X, metric="jaccard"))
    H = np.eye(len(X)) - np.ones((len(X), len(X))) / len(X)
    B = -0.5 * H @ (D * D) @ H
    eigenvalues = np.linalg.eigvalsh((B + B.T) / 2)
    negative = eigenvalues < -EIGENVALUE_TOLERANCE
    leading_positive = eigenvalues[eigenvalues > EIGENVALUE_TOLERANCE][::-1]

    out = {
        "source": str(Path(loaded.source).relative_to(ROOT)),
        "canonical_source": str(CANONICAL.relative_to(ROOT)),
        "corpus": loaded.corpus,
        "rows": int(X.shape[0]),
        "papers": int(len(set(paper))),
        "parameters": int(X.shape[1]),
        "dimensions": 4,
        "seed": SEED,
        "eigenvalues": [float(v) for v in pca.explained_variance_],
        "explained_variance_ratio": [float(v) for v in pca.explained_variance_ratio_],
        "cumulative_explained_variance": [float(v) for v in np.cumsum(pca.explained_variance_ratio_)],
        "eigengaps": {
            "lambda1_minus_lambda2": float(pca.explained_variance_[0] - pca.explained_variance_[1]),
            "lambda2_minus_lambda3": float(pca.explained_variance_[1] - pca.explained_variance_[2]),
            "lambda3_minus_lambda4": float(pca.explained_variance_[2] - pca.explained_variance_[3]),
        },
        "paper_mean_spearman": {
            "pc1_vs_density": pc1,
            "pc2_vs_density": pc2,
            "definition": "PCA scores and row density averaged within paper before Spearman correlation",
        },
        "size_diagnostics": {
            "n": int(len(eligible)),
            "rows_vs_log_ABstudy": correlation(row_counts, log_contrast),
            "rows_vs_density": correlation(row_counts, density),
            "rows_vs_centroid_distance": correlation(row_counts, centroid_distance),
            "centroid_distance_definition": "Euclidean distance from each paper's unique coverage vector to the full-matrix row-weighted centroid",
        },
        "coordinate_radius": {
            "evaluation_configurations": n_eval,
            "unit_frobenius_rms_radius": rms_radius,
            "median_focal_drift": median_focal_drift,
            "median_focal_drift_over_rms_radius": median_focal_drift / rms_radius,
        },
        "exact_size_cliques": cliques,
        "combined_exact_size_cliques": [{
            "rows": [8, 10],
            "n_papers": int(np.sum(combined_mask)),
            "bstudy_donors": [3, 4],
            "log_median": float(np.median(combined_values)),
            "log_q25": float(np.quantile(combined_values, 0.25)),
            "log_q75": float(np.quantile(combined_values, 0.75)),
            "log_min": float(np.min(combined_values)),
            "log_max": float(np.max(combined_values)),
            "component_cliques": combined_cliques,
        }],
        "jaccard_pcoa": {
            "method": "classical MDS on raw Jaccard dissimilarity",
            "eigenvalue_tolerance": EIGENVALUE_TOLERANCE,
            "negative_eigenvalue_count": int(np.sum(negative)),
            "most_negative_eigenvalue": float(np.min(eigenvalues)),
            "leading_positive_eigenvalues": [float(v) for v in leading_positive[:4]],
            "negative_eigenvalue_sum": float(np.sum(eigenvalues[negative])),
        },
    }
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2))
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
