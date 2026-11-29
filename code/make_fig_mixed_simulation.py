#!/usr/bin/env python3
"""Plot mixed-block-size simulation contrasts."""
from __future__ import annotations

import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCE = os.path.join(ROOT, "results", "post_audit", "simulation_mixed.json")
OUT = os.path.join(ROOT, "figures", "fig_mixed_simulation.pdf")


def main() -> None:
    data = json.load(open(SOURCE, encoding="utf-8"))
    sizes = np.asarray(data["design"]["block_sizes"], dtype=float)
    series = [
        ("coherent_single_configuration", "Coherent A–Bstudy", "#c44e52", "o"),
        ("independent_rows", "Independent A–Bpaper", "#55a868", "s"),
        ("multi_configuration", "Multi-configuration A–Bblock", "#4c72b0", "^"),
    ]
    plt.rcParams.update({"font.size": 9, "axes.labelsize": 9, "axes.titlesize": 10,
                         "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
                         "pdf.fonttype": 42})
    fig, ax = plt.subplots(figsize=(6.4, 3.5), constrained_layout=True)
    for scenario, label, color, marker in series:
        summary = data["scenarios"][scenario]["summary"]["by_block_size"]
        med = np.asarray([summary[str(int(s))]["paired_log_median_of_corpora"] for s in sizes])
        lo = np.asarray([summary[str(int(s))]["paired_log_q025"] for s in sizes])
        hi = np.asarray([summary[str(int(s))]["paired_log_q975"] for s in sizes])
        ax.errorbar(sizes, med, yerr=np.vstack([med - lo, hi - med]), fmt=marker + "-",
                    color=color, lw=1.4, ms=5, capsize=3, label=label)
    ax.axhline(0, color="0.4", ls="--", lw=0.8)
    ax.set_xlabel("Focal block size (rows)")
    ax.set_ylabel("Paired log control contrast")
    ax.set_xticks(sizes)
    ax.set_title("Mixed-block-size mechanism benchmark")
    ax.legend(frameon=False, loc="upper left")
    fig.savefig(OUT, bbox_inches="tight", metadata={
        "Title": "Mixed-block-size deletion-control simulation",
        "Subject": f"{data['design']['replicates']} corpora per scenario; points are median paired log contrasts; bars are 2.5–97.5% across corpora",
        "Keywords": "block size, coherent repetition, independent rows, Bstudy, Bpaper, Bblock",
    })
    print("wrote", OUT)


if __name__ == "__main__":
    main()
