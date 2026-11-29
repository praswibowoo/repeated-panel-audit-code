#!/usr/bin/env python3
"""Primary figure for the fixed-evaluation whole-paper control audit."""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANONICAL = os.path.join(ROOT, "results", "unit_revision_fixed", "convergence_1000.json")
FALLBACK = os.path.join(ROOT, "results", "unit_revision_fixed", "common_contrast.json")
COMMON = CANONICAL if os.path.exists(CANONICAL) else FALLBACK
OUT = os.path.join(ROOT, "figures", "fig_paired_contrast.pdf")


def main() -> None:
    d = json.load(open(COMMON, encoding="utf-8"))
    eligible = sorted(d["per_paper"]["Bstudy"])
    A = np.array([d["per_paper"]["A"][p] for p in eligible])
    B = np.array([d["per_paper"]["Bstudy"][p] for p in eligible])
    L = np.log(A / B)
    rows = np.array([d["meta"][p]["n_rows"] for p in eligible], float)
    donors = np.array([d["meta"][p]["whole_study_donors"] for p in eligible], float)

    plt.rcParams.update({
        "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 10,
        "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
        "pdf.fonttype": 42,
    })
    fig, axes = plt.subplots(1, 2, figsize=(6.6, 3.2), constrained_layout=True)

    ax = axes[0]
    donor_norm = Normalize(vmin=float(donors.min()), vmax=float(donors.max()))
    sc = ax.scatter(
        B, A, s=8 + 2.5 * rows, c=donors, cmap="viridis", norm=donor_norm,
        edgecolor="white", linewidth=0.3, alpha=0.9, zorder=3,
    )
    lo = max(min(A.min(), B.min()) * 0.8, 1e-3)
    hi = max(A.max(), B.max()) * 1.25
    ax.plot([lo, hi], [lo, hi], ls="--", lw=0.8, color="0.45", zorder=1)
    ax.axvline(np.median(B), ls=":", lw=0.8, color="0.25", zorder=2)
    ax.axhline(np.median(A), ls=":", lw=0.8, color="0.25", zorder=2)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lo, hi)
    ax.set_ylim(lo, hi)
    ax.set_xlabel("Whole-paper donor ratio $R_s^{\\mathrm{Bstudy}}$")
    ax.set_ylabel("Row-count ratio $R_s^{\\mathrm{A}}$")
    ax.set_title("(a) Full-fit paper-unit control")
    ax.text(0.03, 0.96, f"above 1:1 line: {100*np.mean(A>B):.0f}%",
            transform=ax.transAxes, va="top", ha="left", fontsize=8)
    cbar = fig.colorbar(sc, ax=ax, fraction=0.045, pad=0.02)
    cbar.set_label("Bstudy donor count", fontsize=8)
    cbar.ax.tick_params(labelsize=7)

    ax = axes[1]
    strata = [
        ("2–5", (rows >= 2) & (rows <= 5), "#55a868", False),
        ("6–10", (rows >= 6) & (rows <= 10), "#c44e52", False),
        ("≥11", rows >= 11, "#8172b3", True),
    ]
    rng = np.random.default_rng(20261128)
    for label, mask, color, secondary in strata:
        x = rows[mask] + rng.uniform(-0.12, 0.12, mask.sum())
        if secondary:
            ax.scatter(x, L[mask], s=14, facecolors="none", edgecolors=color,
                       linewidths=0.7, alpha=0.65, label=label, zorder=3)
        else:
            ax.scatter(x, L[mask], s=14, color=color, alpha=0.55,
                       edgecolor="none", label=label, zorder=3)
        med = float(np.median(L[mask]))
        ax.hlines(med, rows[mask].min() - 0.25, rows[mask].max() + 0.25,
                  color=color, lw=1.4 if secondary else 2.0,
                  linestyle="--" if secondary else "-",
                  alpha=0.65 if secondary else 1.0, zorder=4)

    mask12 = rows == 12
    ax.scatter(rows[mask12], L[mask12], marker="D", s=18, facecolors="white",
               edgecolors="0.25", linewidths=0.7, label="12-row (exact)", zorder=5)
    med12 = float(np.median(L[mask12]))
    ax.hlines(med12, 11.65, 12.35, color="0.25", lw=1.4, linestyle=":", zorder=4)

    ax.axhline(0.0, ls="--", lw=0.8, color="0.35")
    ax.set_xlabel("Focal rows per paper $n_s$")
    ax.set_ylabel("$\\log(R_s^{\\mathrm{A}}/R_s^{\\mathrm{Bstudy}})$")
    ax.set_title("(b) Log control ratio by block size")
    ax.set_xticks(sorted(set(rows.astype(int))))
    ax.legend(title="Rows", frameon=False, loc="upper left", ncol=1, fontsize=7)
    low, high = float(L.min()), float(L.max())
    pad = 0.08 * (high - low if high > low else 1.0)
    ax.set_ylim(low - pad, high + pad)

    for paper, xytext, ha in (
        ("B002", (15.2, 1.55), "right"),
        ("B128", (15.2, -0.55), "right"),
    ):
        i = eligible.index(paper)
        donor_count = int(d["meta"][paper]["whole_study_donors"])
        ax.annotate(
            f"{paper}\n18 rows, {donor_count} donor\n$L$ = {L[i]:.3f}",
            xy=(rows[i], L[i]), xytext=xytext, ha=ha, va="center", fontsize=7,
            arrowprops={"arrowstyle": "-", "color": "0.35", "lw": 0.7},
            zorder=6,
        )

    fig.savefig(OUT, bbox_inches="tight", metadata={
        "Title": "Fixed-evaluation whole-paper log control ratio",
        "Subject": (
            f"Primary corpus; {len(eligible)} eligible single-configuration papers; "
            f"{d['design']['draws']} donor draws; primary log contrast; "
            "raw ratio difference secondary"
        ),
        "Keywords": "primary log contrast, secondary raw difference, Bstudy, block size",
    })
    print("wrote", OUT)


if __name__ == "__main__":
    main()
