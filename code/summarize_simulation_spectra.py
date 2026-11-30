#!/usr/bin/env python3
"""Deposit spectral diagnostics for the mixed-block-size simulation."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "code"))
from simulation_mixed import SCENARIOS, SEED, simulate  # noqa: E402
from unit_revision_fixed import fit_pca  # noqa: E402

DEFAULT_OUT = ROOT / "results" / "post_audit" / "simulation_spectral_diagnostics.json"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=100)
    parser.add_argument("--out", default=str(DEFAULT_OUT))
    args = parser.parse_args()
    if args.replicates < 1:
        parser.error("--replicates must be positive")

    output = {
        "design": {
            "replicates": args.replicates,
            "seed": SEED,
            "scenarios": ["coherent_single_configuration", "independent_rows"],
            "definition": "Mean PCA spectrum, retained-plane leverage, and top-two variance contribution across synthetic corpora",
        },
        "scenarios": {},
    }
    for scenario in output["design"]["scenarios"]:
        eigenvalues = []
        gaps = []
        large_fraction = []
        leverage = {size: [] for size in (2, 4, 6, 8, 12, 16)}
        energy_fraction = {size: [] for size in (2, 4, 6, 8, 12, 16)}
        for rep in range(args.replicates):
            rng = np.random.default_rng(SEED + 1009 * rep + 17 * SCENARIOS.index(scenario))
            X, paper, block_sizes = simulate(rng, scenario)
            pca = fit_pca(X, 4)
            eigenvalues.append(pca.explained_variance_)
            gaps.append([
                pca.explained_variance_[i] - pca.explained_variance_[i + 1]
                for i in range(3)
            ])
            V = pca.components_[:2]
            Xc = X - X.mean(axis=0)
            C = Xc.T @ Xc / (len(X) - 1)
            large = np.asarray([block_sizes[p] >= 12 for p in paper])
            C_large = Xc[large].T @ Xc[large] / (len(X) - 1)
            large_fraction.append(float(np.trace(V @ C_large @ V.T) / np.trace(V @ C @ V.T)))
            h = np.sum((Xc @ V.T) ** 2, axis=1)
            row_energy = np.sum(Xc * Xc, axis=1)
            for size in leverage:
                mask = np.asarray([block_sizes[p] == size for p in paper])
                leverage[size].append(float(np.mean(h[mask])))
                energy_fraction[size].append(float(np.mean(h[mask] / row_energy[mask])))
        output["scenarios"][scenario] = {
            "mean_eigenvalues": np.mean(eigenvalues, axis=0).tolist(),
            "mean_eigengaps": np.mean(gaps, axis=0).tolist(),
            "mean_top2_variance_fraction_from_12_16_row_blocks": float(np.mean(large_fraction)),
            "mean_top2_squared_projection_by_size": {
                str(size): float(np.mean(values)) for size, values in leverage.items()
            },
            "mean_top2_energy_fraction_by_size": {
                str(size): float(np.mean(values)) for size, values in energy_fraction.items()
            },
            "definitions": {
                "mean_top2_squared_projection_by_size": "Mean squared length of each centered row's projection onto the retained PC1-PC2 subspace",
                "mean_top2_energy_fraction_by_size": "Mean within-row ratio of retained PC1-PC2 projected energy to total centered-row energy",
                "mean_top2_variance_fraction_from_12_16_row_blocks": "Trace of the retained two-dimensional covariance contribution from 12- and 16-row blocks divided by total retained two-dimensional covariance",
            },
        }
    path = Path(args.out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(output, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(output, indent=2))
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
