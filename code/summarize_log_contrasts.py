#!/usr/bin/env python3
"""Derive log control-ratio reports from stored fixed-audit outputs.

No ordination, simulation, or analysis result is recomputed. For each focal
paper, this script transforms the stored ratios to
``L_s = log(R_s^A / R_s^B)`` and summarizes those derived values.
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
FIXED = ROOT / "results" / "unit_revision_fixed"
OUT_JSON = FIXED / "log_contrast_summary.json"
OUT_CSV = FIXED / "log_contrast_summary.csv"

SOURCE_SPECS = [
    ("primary_2d_pca", "common_contrast.json"),
    ("primary_3d_pca", "fixed3d_contrast.json"),
    ("primary_jaccard_pcoa", "pcoa_contrast.json"),
    ("primary_rms", "rms_sensitivity.json"),
    ("full_curated_2d_pca", "sensitivity_full_curated.json"),
    ("primary_2d_pca_500", "convergence_500.json"),
    ("primary_2d_pca_1000", "convergence_1000.json"),
]
CANONICAL = "primary_2d_pca_1000"
CONTRAST_CONTROLS = {"ABstudy": "Bstudy", "ABblock": "Bblock"}
ROW_SETS = [
    ("all_bstudy_eligible", "All Bstudy-eligible papers", None, None),
    ("rows_2_5", "2-5 focal rows", 2, 5),
    ("rows_6_10", "6-10 focal rows", 6, 10),
    ("rows_11_plus", ">=11 focal rows", 11, None),
    ("rows_12_exact", "Exactly 12 focal rows", 12, 12),
    ("rows_18_exact", "Exactly 18 focal rows", 18, 18),
]
DONOR_GROUPS = [
    ("1-2", 1, 2),
    ("3-5", 3, 5),
    ("6+", 6, None),
]
CONDITIONAL_BOOTSTRAPS = 10_000
TWO_LEVEL_BOOTSTRAPS = 5_000
SEED = 42


def eligible_papers(data: dict, contrast: str) -> list[str]:
    """Return Bstudy papers, or the shared Bstudy/Bblock focal set."""
    bstudy = sorted(data["per_paper"].get("Bstudy", {}))
    if contrast == "ABstudy":
        return bstudy
    return sorted(set(bstudy).intersection(data["per_paper"].get("Bblock", {})))


def row_subset(data: dict, papers: list[str], low: int | None, high: int | None) -> list[str]:
    if low is None:
        return list(papers)
    return [
        paper for paper in papers
        if data["meta"][paper]["n_rows"] >= low
        and (high is None or data["meta"][paper]["n_rows"] <= high)
    ]


def paired_values(data: dict, papers: list[str], control: str) -> tuple[np.ndarray, np.ndarray]:
    ratios_a = np.asarray([data["per_paper"]["A"][p] for p in papers], dtype=float)
    ratios_b = np.asarray([data["per_paper"][control][p] for p in papers], dtype=float)
    if not np.all(np.isfinite(ratios_a)) or not np.all(np.isfinite(ratios_b)):
        raise ValueError(f"non-finite stored ratio for {control}")
    if np.any(ratios_a <= 0) or np.any(ratios_b <= 0):
        raise ValueError(f"non-positive stored ratio for {control}")
    return ratios_a - ratios_b, np.log(ratios_a / ratios_b)


def empty_summary(papers: list[str] | None = None) -> dict:
    return {
        "n": 0,
        "papers": papers or [],
        "raw_median": None,
        "raw_iqr_lo": None,
        "raw_iqr_hi": None,
        "log_median": None,
        "log_bootstrap_lo": None,
        "log_bootstrap_hi": None,
        "log_iqr_lo": None,
        "log_iqr_hi": None,
        "log_min": None,
        "log_max": None,
        "positive_n": 0,
        "positive_fraction": None,
        "positive_unit": "papers",
        "iqr_unit": "per_paper_log_values",
        "n_boot": 0,
        "seed": None,
    }


def conditional_summary(data: dict, papers: list[str], control: str) -> dict:
    """Point summaries plus a conditional paper bootstrap of the log median."""
    if not papers:
        return empty_summary(papers)
    raw, log_values = paired_values(data, papers, control)
    rng = np.random.default_rng(SEED)
    indices = rng.integers(
        0, len(log_values), size=(CONDITIONAL_BOOTSTRAPS, len(log_values))
    )
    boot = np.median(log_values[indices], axis=1)
    return {
        "n": int(len(papers)),
        "papers": list(papers),
        "raw_median": float(np.median(raw)),
        "raw_iqr_lo": float(np.quantile(raw, 0.25)),
        "raw_iqr_hi": float(np.quantile(raw, 0.75)),
        "log_median": float(np.median(log_values)),
        "log_bootstrap_lo": float(np.quantile(boot, 0.025)),
        "log_bootstrap_hi": float(np.quantile(boot, 0.975)),
        "log_iqr_lo": float(np.quantile(log_values, 0.25)),
        "log_iqr_hi": float(np.quantile(log_values, 0.75)),
        "log_min": float(np.min(log_values)),
        "log_max": float(np.max(log_values)),
        "positive_n": int(np.sum(log_values > 0)),
        "positive_fraction": float(np.mean(log_values > 0)),
        "positive_unit": "papers",
        "iqr_unit": "per_paper_log_values",
        "n_boot": CONDITIONAL_BOOTSTRAPS,
        "seed": SEED,
    }


def two_level_log_bootstrap(
    data: dict,
    papers: list[str],
    control: str,
    rng: np.random.Generator,
) -> dict:
    """Resample papers and stored A drifts; keep the exhaustive B median fixed."""
    if not papers:
        result = empty_summary(papers)
        result.update({
            "n_boot": 0,
            "resamples_control_drifts": True,
            "fixed_control_medians": [control],
            "positive_unit": "bootstrap_replicates",
            "iqr_unit": "bootstrap_replicates",
        })
        return result

    drifts = {p: np.asarray(data["per_paper_control_drifts"]["A"][p], dtype=float) for p in papers}
    block_drifts = {p: float(data["per_paper_block_drift"]["A"][p]) for p in papers}
    control_ratios = {p: float(data["per_paper"][control][p]) for p in papers}
    boot = np.empty(TWO_LEVEL_BOOTSTRAPS, dtype=float)
    n = len(papers)
    for b in range(TWO_LEVEL_BOOTSTRAPS):
        selected = rng.integers(0, n, n)
        values = []
        for i in selected:
            paper = papers[i]
            sampled = rng.choice(drifts[paper], size=len(drifts[paper]), replace=True)
            control_median = float(np.median(sampled))
            if control_median <= 0:
                raise ValueError(f"non-positive resampled A control median for {paper}")
            ratio_a = block_drifts[paper] / control_median
            values.append(float(np.log(ratio_a / control_ratios[paper])))
        boot[b] = np.median(values)

    return {
        "n": n,
        "papers": list(papers),
        "log_median": float(np.median(boot)),
        "log_bootstrap_lo": float(np.quantile(boot, 0.025)),
        "log_bootstrap_hi": float(np.quantile(boot, 0.975)),
        "log_iqr_lo": float(np.quantile(boot, 0.25)),
        "log_iqr_hi": float(np.quantile(boot, 0.75)),
        "log_min": float(np.min(boot)),
        "log_max": float(np.max(boot)),
        "positive_n": int(np.sum(boot > 0)),
        "positive_fraction": float(np.mean(boot > 0)),
        "positive_unit": "bootstrap_replicates",
        "iqr_unit": "bootstrap_replicates",
        "n_boot": TWO_LEVEL_BOOTSTRAPS,
        "seed": SEED,
        "resamples_control_drifts": True,
        "fixed_control_medians": [control],
    }


def build_method(method: str, filename: str, data: dict) -> dict:
    per_paper_log = {}
    for contrast, control in CONTRAST_CONTROLS.items():
        papers = eligible_papers(data, contrast)
        _, values = paired_values(data, papers, control)
        per_paper_log[contrast] = {paper: float(value) for paper, value in zip(papers, values)}

    result = {
        "source": f"results/unit_revision_fixed/{filename}",
        "corpus": data["design"]["corpus"],
        "draws": int(data["design"]["draws"]),
        "dimensions": data["design"].get("dimensions"),
        "drift_summary": data["design"].get("drift_summary"),
        "n_bstudy_eligible": len(eligible_papers(data, "ABstudy")),
        "n_shared_bstudy_bblock": len(eligible_papers(data, "ABblock")),
        "per_paper_log": per_paper_log,
        "sets": {},
    }
    for set_id, _label, low, high in ROW_SETS:
        result["sets"][set_id] = {}
        for contrast, control in CONTRAST_CONTROLS.items():
            papers = row_subset(data, eligible_papers(data, contrast), low, high)
            result["sets"][set_id][contrast] = conditional_summary(data, papers, control)
    return result


def build_donor_strata(data: dict, methods: dict) -> dict:
    primary = methods[CANONICAL]
    result = {}
    for contrast, control in CONTRAST_CONTROLS.items():
        donor_field = "whole_study_donors" if control == "Bstudy" else "exact_block_donors"
        result[contrast] = {
            "donor_count_field": donor_field,
            "strata": {},
        }
        for set_id, _label, low, high in ROW_SETS:
            focal = row_subset(data, primary["sets"][set_id][contrast]["papers"], low, high)
            groups = {}
            for group, donor_low, donor_high in DONOR_GROUPS:
                papers = [
                    p for p in focal
                    if data["meta"][p][donor_field] >= donor_low
                    and (donor_high is None or data["meta"][p][donor_field] <= donor_high)
                ]
                groups[group] = conditional_summary(data, papers, control)
            result[contrast]["strata"][set_id] = groups
    return result


def compare_draw_counts(base: dict, extended: dict) -> dict:
    """Compare stored per-paper log contrasts across two draw counts."""
    sets = {}
    for set_id, _label, _low, _high in ROW_SETS:
        sets[set_id] = {}
        for contrast in CONTRAST_CONTROLS:
            papers = sorted(
                set(base["per_paper_log"][contrast])
                .intersection(extended["per_paper_log"][contrast])
                .intersection(base["sets"][set_id][contrast]["papers"])
            )
            x = np.asarray(
                [base["per_paper_log"][contrast][p] for p in papers], float
            )
            y = np.asarray(
                [extended["per_paper_log"][contrast][p] for p in papers], float
            )
            delta = y - x
            sets[set_id][contrast] = {
                "n": int(len(papers)),
                "base_draws": base["draws"],
                "extended_draws": extended["draws"],
                "log_median_base": (
                    float(np.median(x)) if len(x) else None
                ),
                "log_median_extended": (
                    float(np.median(y)) if len(y) else None
                ),
                "delta_log_median": (
                    float(np.median(y) - np.median(x)) if len(x) else None
                ),
                "median_absolute_per_paper_shift": (
                    float(np.median(np.abs(delta))) if len(delta) else None
                ),
                "maximum_absolute_per_paper_shift": (
                    float(np.max(np.abs(delta))) if len(delta) else None
                ),
                "median_signed_per_paper_shift": (
                    float(np.median(delta)) if len(delta) else None
                ),
                "positive_n_base": int(np.sum(x > 0)) if len(x) else 0,
                "positive_n_extended": int(np.sum(y > 0)) if len(y) else 0,
            }
    return {
        "base_source": base["source"],
        "extended_source": extended["source"],
        "sets": sets,
    }


def build_convergence(methods: dict) -> dict:
    base = methods["primary_2d_pca"]
    mid = methods["primary_2d_pca_500"]
    canonical = methods[CANONICAL]
    old = compare_draw_counts(base, mid)
    comparison = {
        "100_vs_500": old,
        "100_vs_1000": compare_draw_counts(base, canonical),
        "500_vs_1000": compare_draw_counts(mid, canonical),
        "canonical": CANONICAL,
        "canonical_draws": canonical["draws"],
    }
    legacy_sets = {}
    for set_id, contrasts in old["sets"].items():
        legacy_sets[set_id] = {}
        for contrast, values in contrasts.items():
            legacy_sets[set_id][contrast] = {
                "n_100": values["n"],
                "n_500": values["n"],
                "log_median_100": values["log_median_base"],
                "log_median_500": values["log_median_extended"],
                "delta_log_median_500_minus_100": values["delta_log_median"],
                "positive_n_100": values["positive_n_base"],
                "positive_n_500": values["positive_n_extended"],
                "positive_fraction_100": (
                    values["positive_n_base"] / values["n"] if values["n"] else None
                ),
                "positive_fraction_500": (
                    values["positive_n_extended"] / values["n"] if values["n"] else None
                ),
            }
    return {
        "base_source": base["source"],
        "extended_source": mid["source"],
        "sets": legacy_sets,
        "comparison": comparison,
    }


def flatten_summary(summary: dict) -> dict:
    keys = (
        "n", "raw_median", "raw_iqr_lo", "raw_iqr_hi", "log_median",
        "log_bootstrap_lo", "log_bootstrap_hi", "log_iqr_lo", "log_iqr_hi",
        "log_min", "log_max", "positive_n", "positive_fraction",
        "positive_unit", "iqr_unit", "n_boot", "seed", "resamples_control_drifts",
    )
    return {key: summary.get(key) for key in keys}


def csv_rows(summary: dict) -> tuple[list[dict], list[str]]:
    rows = []
    for method, item in summary["methods"].items():
        for set_id, contrasts in item["sets"].items():
            for contrast, values in contrasts.items():
                row = {
                    "record_type": "conditional",
                    "method": method,
                    "corpus": item["corpus"],
                    "draws": item["draws"],
                    "set": set_id,
                    "contrast": contrast,
                    "donor_count_stratum": "",
                    "donor_count_field": "",
                    "summary_statistic": "observed_median",
                }
                row.update(flatten_summary(values))
                rows.append(row)

    canonical = summary["methods"][summary["canonical_method"]]
    for contrast, item in summary["primary_donor_count"].items():
        for set_id, groups in item["strata"].items():
            for donor_group, values in groups.items():
                row = {
                    "record_type": "donor_conditional",
                    "method": summary["canonical_method"],
                    "corpus": canonical["corpus"],
                    "draws": canonical["draws"],
                    "set": set_id,
                    "contrast": contrast,
                    "donor_count_stratum": donor_group,
                    "donor_count_field": item["donor_count_field"],
                    "summary_statistic": "observed_median",
                }
                row.update(flatten_summary(values))
                rows.append(row)

    for contrast, values in summary["primary_two_level_log"].items():
        row = {
            "record_type": "two_level",
            "method": summary["canonical_method"],
            "corpus": canonical["corpus"],
            "draws": canonical["draws"],
            "set": "all_bstudy_eligible",
            "contrast": contrast,
            "donor_count_stratum": "",
            "donor_count_field": "",
            "summary_statistic": "bootstrap_median",
        }
        row.update(flatten_summary(values))
        rows.append(row)

    comparisons = summary["primary_100_vs_500"]["comparison"]
    for comparison_label, comparison in comparisons.items():
        if comparison_label in {"canonical", "canonical_draws"}:
            continue
        for set_id, contrasts in comparison["sets"].items():
            for contrast, values in contrasts.items():
                rows.append({
                    "record_type": "convergence",
                    "method": "primary_2d_pca",
                    "corpus": "primary",
                    "draws": values["base_draws"],
                    "set": set_id,
                    "contrast": contrast,
                    "donor_count_stratum": "",
                    "donor_count_field": "",
                    "summary_statistic": "observed_median_comparison",
                    "n": values["n"],
                    "log_median": values["log_median_base"],
                    "positive_n": values["positive_n_base"],
                    "positive_fraction": (
                        values["positive_n_base"] / values["n"] if values["n"] else None
                    ),
                    "comparison_label": comparison_label,
                    "comparison_draws": values["extended_draws"],
                    "comparison_n": values["n"],
                    "comparison_log_median": values["log_median_extended"],
                    "comparison_positive_n": values["positive_n_extended"],
                    "comparison_positive_fraction": (
                        values["positive_n_extended"] / values["n"] if values["n"] else None
                    ),
                    "delta_log_median": values["delta_log_median"],
                    "median_absolute_per_paper_shift": values["median_absolute_per_paper_shift"],
                    "maximum_absolute_per_paper_shift": values["maximum_absolute_per_paper_shift"],
                    "median_signed_per_paper_shift": values["median_signed_per_paper_shift"],
                    "delta_log_median_500_minus_100": (
                        values["delta_log_median"] if comparison_label == "100_vs_500" else None
                    ),
                })

    preferred = [
        "record_type", "method", "corpus", "draws", "set", "contrast",
        "donor_count_stratum", "donor_count_field", "summary_statistic", "n",
        "raw_median", "raw_iqr_lo", "raw_iqr_hi", "log_median",
        "log_bootstrap_lo", "log_bootstrap_hi", "log_iqr_lo", "log_iqr_hi",
        "log_min", "log_max", "positive_n", "positive_fraction",
        "positive_unit", "iqr_unit", "n_boot", "seed", "resamples_control_drifts",
        "comparison_label", "comparison_draws", "comparison_n",
        "comparison_log_median", "comparison_positive_n",
        "comparison_positive_fraction", "delta_log_median",
        "median_absolute_per_paper_shift", "maximum_absolute_per_paper_shift",
        "median_signed_per_paper_shift", "delta_log_median_500_minus_100",
    ]
    present = set().union(*(row.keys() for row in rows))
    fields = [key for key in preferred if key in present]
    fields += sorted(present.difference(fields))
    return rows, fields


def main() -> int:
    loaded = {}
    methods = {}
    for method, filename in SOURCE_SPECS:
        path = FIXED / filename
        data = json.loads(path.read_text(encoding="utf-8"))
        loaded[filename] = data
        methods[method] = build_method(method, filename, data)

    canonical_data = loaded["convergence_1000.json"]
    # One seed-42 stream is consumed in the documented Bstudy-then-Bblock order.
    rng = np.random.default_rng(SEED)
    two_level = {}
    for contrast, control in CONTRAST_CONTROLS.items():
        papers = eligible_papers(canonical_data, contrast)
        two_level[contrast] = two_level_log_bootstrap(canonical_data, papers, control, rng)

    summary = {
        "schema_version": 2,
        "derived_from": [f"results/unit_revision_fixed/{name}" for _method, name in SOURCE_SPECS],
        "estimand": {
            "primary": "L_s = log(R_s^A / R_s^Bstudy)",
            "secondary_shared_control": "L_s = log(R_s^A / R_s^Bblock)",
            "raw_secondary": "R_s^A - R_s^Bstudy",
            "positive_rule": "L_s > 0",
        },
        "set_definitions": {
            set_id: {
                "label": label,
                "focal_rows": (
                    "all" if low is None
                    else f">={low}" if high is None
                    else str(low) if high == low
                    else f"{low}-{high}"
                ),
                "ABblock_focal_set": "intersection of Bstudy-eligible and Bblock-eligible papers",
            }
            for set_id, label, low, high in ROW_SETS
        },
        "bootstrap": {
            "conditional": {
                "unit": "paper",
                "statistic": "median of per-paper log ratios",
                "interval": "2.5th-97.5th percentile range",
                "n_boot": CONDITIONAL_BOOTSTRAPS,
                "seed": SEED,
            },
            "two_level": {
                "units": "papers and stored A control drifts",
                "statistic": "median of per-paper log ratios",
                "fixed_control_medians": ["Bstudy", "Bblock"],
                "n_boot": TWO_LEVEL_BOOTSTRAPS,
                "seed": SEED,
                "random_stream_order": ["ABstudy", "ABblock"],
            },
        },
        "canonical_method": CANONICAL,
        "canonical_source": methods[CANONICAL]["source"],
        "canonical_draws": methods[CANONICAL]["draws"],
        "methods": methods,
        "primary_donor_count": build_donor_strata(canonical_data, methods),
        "primary_two_level_log": two_level,
        "primary_100_vs_500": build_convergence(methods),
    }

    OUT_JSON.write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    rows, fields = csv_rows(summary)
    with OUT_CSV.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    overall = methods[CANONICAL]["sets"]["all_bstudy_eligible"]["ABstudy"]
    print(f"wrote {OUT_JSON}")
    print(f"wrote {OUT_CSV} ({len(rows)} rows)")
    print(
        "primary ABstudy log median "
        f"{overall['log_median']:.4f} "
        f"({overall['log_bootstrap_lo']:.4f}, {overall['log_bootstrap_hi']:.4f})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
