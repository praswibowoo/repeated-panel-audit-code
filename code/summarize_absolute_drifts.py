#!/usr/bin/env python3
"""Summarize absolute block and control drifts from stored fixed-audit outputs.

No ordination, simulation, or analysis result is recomputed. The script reports
medians and interquartile ranges of per-paper focal-block drifts and per-paper
median control drifts for designs A, Bstudy, Bblock, and C. The default input is
the canonical 1,000-draw run when present, otherwise the original 100-draw run.
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIXED = ROOT / "results" / "unit_revision_fixed"
CANONICAL = FIXED / "convergence_1000.json"
FALLBACK = FIXED / "common_contrast.json"
OUT_JSON = FIXED / "absolute_drift_summary.json"
OUT_CSV = FIXED / "absolute_drift_summary.csv"

DESIGNS = ("A", "Bstudy", "Bblock", "C")
ROW_SETS = (
    ("all", "Shared Bstudy-eligible focal papers", None, None),
    ("rows_2_5", "2-5 focal rows", 2, 5),
    ("rows_6_10", "6-10 focal rows", 6, 10),
    ("rows_11_plus", ">=11 focal rows", 11, None),
)


def describe(values) -> dict:
    x = np.asarray(values, float)
    if not len(x):
        return {
            "n": 0,
            "median": None,
            "iqr_lo": None,
            "iqr_hi": None,
            "min": None,
            "max": None,
        }
    q = np.quantile(x, [0.25, 0.5, 0.75])
    return {
        "n": int(len(x)),
        "median": float(q[1]),
        "iqr_lo": float(q[0]),
        "iqr_hi": float(q[2]),
        "min": float(np.min(x)),
        "max": float(np.max(x)),
    }


def subset(meta: dict, papers: list[str], low: int | None, high: int | None) -> list[str]:
    if low is None:
        return list(papers)
    return [
        p for p in papers
        if meta[p]["n_rows"] >= low
        and (high is None or meta[p]["n_rows"] <= high)
    ]


def build_summary(data: dict, source: Path) -> dict:
    meta = data["meta"]
    result = {
        "schema_version": 1,
        "source": str(source.relative_to(ROOT)),
        "corpus": data["design"]["corpus"],
        "draws": data["design"]["draws"],
        "dimensions": data["design"].get("dimensions"),
        "drift_summary": data["design"].get("drift_summary"),
        "estimator": data["estimator"]["name"],
        "sets": {},
    }
    for set_id, label, low, high in ROW_SETS:
        result["sets"][set_id] = {"label": label, "designs": {}}
        for design in DESIGNS:
            if design not in data["per_paper_block_drift"]:
                continue
            available = sorted(
                set(data["per_paper_block_drift"][design])
                .intersection(data["per_paper"]["Bstudy"])
            )
            papers = subset(meta, available, low, high)
            block = [data["per_paper_block_drift"][design][p] for p in papers]
            controls = [
                float(np.median(data["per_paper_control_drifts"][design][p]))
                for p in papers
            ]
            result["sets"][set_id]["designs"][design] = {
                "papers": papers,
                "block_drift": describe(block),
                "control_median_drift": describe(controls),
            }
    return result


def flatten(summary: dict) -> list[dict]:
    rows = []
    for set_id, set_data in summary["sets"].items():
        for design, values in set_data["designs"].items():
            rows.append({
                "set": set_id,
                "set_label": set_data["label"],
                "design": design,
                "n": values["block_drift"]["n"],
                "block_median": values["block_drift"]["median"],
                "block_iqr_lo": values["block_drift"]["iqr_lo"],
                "block_iqr_hi": values["block_drift"]["iqr_hi"],
                "block_min": values["block_drift"]["min"],
                "block_max": values["block_drift"]["max"],
                "control_median": values["control_median_drift"]["median"],
                "control_iqr_lo": values["control_median_drift"]["iqr_lo"],
                "control_iqr_hi": values["control_median_drift"]["iqr_hi"],
                "control_min": values["control_median_drift"]["min"],
                "control_max": values["control_median_drift"]["max"],
            })
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default=None)
    parser.add_argument("--out-json", default=str(OUT_JSON))
    parser.add_argument("--out-csv", default=str(OUT_CSV))
    args = parser.parse_args()

    source = Path(args.input) if args.input else (
        CANONICAL if CANONICAL.exists() else FALLBACK
    )
    if not source.is_absolute():
        source = ROOT / source
    data = json.loads(source.read_text(encoding="utf-8"))
    summary = build_summary(data, source)
    Path(args.out_json).write_text(
        json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    rows = flatten(summary)
    with Path(args.out_csv).open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"wrote {args.out_json}")
    print(f"wrote {args.out_csv} ({len(rows)} rows)")
    print(f"source: {summary['source']} ({summary['draws']} draws)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
