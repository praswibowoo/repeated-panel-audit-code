#!/usr/bin/env python3
"""verify_package.py — self-check for the P2 check package.

Verifies required files, primary/full-curated corpus structure, active-parameter
loaders, release identifiers, current fixed-audit estimator identities,
exhaustive nested donor pools, removed Design H, and deposited summaries.
Legacy own-row checks remain provenance checks; manuscript-tree checks are not
performed by this standalone package.

This is not a substitute for rerunning the analyses; it is the fast check a
reader can run before doing so.

Run: python3 code/verify_package.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import sys
import zipfile
import xml.etree.ElementTree as ET

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import data_dir, load_curated, load_primary  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = data_dir()
POST = os.path.join(ROOT, "results", "post_audit")

FILES = [
    "coverage_matrix_primary.csv",
    "corpus_manifest_primary.csv",
    "corpus_manifest_audit.csv",
    "primary_corpus_exclusions.csv",
    "primary_corpus_summary.json",
    "parameter_dictionary.csv",
    "substitute_intake_log.csv",
    "coverage_matrix.csv",
    "coverage_matrix_all_paper.csv",
    "coverage_matrix_full_extraction.csv",
    "corpus_manifest.csv",
    "baseline_block.csv",
    "baseline_matched.csv",
    "collapsed_block.csv",
    "collapsed_matched.csv",
    "weighted_matched_block.csv",
    "weighted_matched_matched.csv",
    "composition_matched_control.csv",
    "core.json",
    "core_checks.json",
    "extra.json",
    "water_only_check.json",
    "summary_excluded_check.json",
    "coverage_matrix_types.csv",
    "pcoa_summary.json",
    "pcoa_collapsed_summary.json",
    "coverage_3d_model.csv",
    "coverage_3d_models.csv",
    "p0_composition_percentile.csv",
    "presence_misclassification_summary.csv",
    "presence_misclassification_upper.csv",
    "presence_misclassification_direction.json",
    "common_evaluation_set.json",
    "weighted_matched_summary.json",
    "preprocessing_block_factor.csv",
    "composition_matched_summary.csv",
    "composition_vs_density.csv",
    "composition_exact_subset.csv",
    "coverage_volume_bins.csv",
    "row_count_sensitivity.csv",
    "review_findings.json",
    "coverage_events.csv",
    "calibration_direction.csv",
    "calibration_size_direction.csv",
    "sim_calibration_summary.csv",
    "sim_calibration_extended_summary.csv",
    "study_level_model.json",
    "flagged_studies.csv",
    "balance_diagnostics.csv",
    "dimension_sweep.csv",
    "flagged_study_cis.csv",
    "two_level_delta.json",
    "balance_complete_partial.json",
    "cell_level_sample.csv",
    "cell_level_coded.csv",
    "cell_level_triage.csv",
    "duplicate_pair_audit_frame.csv",
    "duplicate_pair_source_review.csv",
    "duplicate_pair_source_review_summary.json",
    "prior_human_cell_corrections.csv",
    "prior_human_pair_evidence.csv",
    "prior_human_cell_corrections_status.csv",
    "duplicate_pair_adjudication_manifest.json",
    "HUMAN_ADJUDICATION_README.md",
    "duplicate_pair_human_adjudication_primary_blind.csv",
    "duplicate_pair_human_adjudication_primary_simple.csv",
    "duplicate_pair_human_adjudication_second_blind.csv",
    "duplicate_pair_human_adjudication_coordinator_key.csv",
    "duplicate_pair_human_adjudication_coder.xlsx",
    "duplicate_pair_human_adjudication_primary_only.xlsx",
    "duplicate_pair_human_adjudication_primary_simple.xlsx",
    "duplicate_pair_human_adjudication_second_only.xlsx",
    "duplicate_pair_human_adjudication_coordinator.xlsx",
    "duplicate_pair_human_adjudication_primary_completed_partial_2026-11-26.csv",
    "duplicate_pair_human_adjudication_partial_results_2026-11-26.csv",
    "duplicate_pair_human_adjudication_partial_summary_2026-11-26.json",
    "duplicate_pair_human_adjudication_partial_review_flags_2026-11-26.csv",
    "duplicate_pair_human_adjudication_partial_coordinator_notes_2026-11-26.md",
    "duplicate_pair_human_adjudication_primary_completed_2026-11-27.csv",
    "duplicate_pair_human_adjudication_results_2026-11-27.csv",
    "duplicate_pair_human_adjudication_summary_2026-11-27.json",
    "duplicate_pair_human_adjudication_processing_report_2026-11-27.csv",
    "duplicate_pair_human_adjudication_review_flags_2026-11-27.csv",
    "duplicate_pair_human_adjudication_coordinator_notes_2026-11-27.md",
    "duplicate_pair_coordinator_resolution_template_2026-11-27.csv",
    "duplicate_pair_coordinator_source_review_2026-11-27.csv",
    "duplicate_pair_coordinator_blind_audit_2026-11-27.csv",
    "duplicate_pair_coordinator_resolution_proposed_2026-11-27.csv",
    "duplicate_pair_proposed_cell_corrections_2026-11-27.csv",
    "duplicate_pair_configuration_impact_proposed_2026-11-27.csv",
    "duplicate_pair_coordinator_review_memo_2026-11-27.md",
    "duplicate_pair_approved_cell_corrections_2026-11-27.csv",
    "duplicate_pair_coordinator_resolution_approved_2026-11-27.csv",
    "duplicate_pair_cell_correction_application_audit_2026-11-27.json",
    "duplicate_pair_correction_impact_audit.json",
    "duplicate_pair_human_adjudication_results_approved_2026-11-27.csv",
    "duplicate_pair_human_adjudication_summary_approved_2026-11-27.json",
    "duplicate_pair_audit_frame_human_approved_2026-11-27.csv",
    "duplicate_pair_coordinator_review_memo_approved_2026-11-27.md",
]

POST_FILES = [
    "all_paper_audit.json",
    "panel_decomposition.json",
    "panel_decomposition_draws.json",
    "pc2_density_check.json",
    "simulation_validation.json",
    "simulation_fixed.json",
    "simulation_fixed_100bblock.json",
    "simulation_fixed_100ac.json",
    "simulation_spectral_diagnostics.json",
    "simulation_mixed.json",
    "simulation_mixed_100draw.json",
    "simulation_iid_null.json",
    "multiconfig_sensitivity.json",
    "multiconfig_h1.json",
    "tail_audit.json",
    "tail_decomposition.csv",
    "three_d_models.json",
    "coherence_control.json",
    "tail_null.json",
    "table_checks.json",
    "procrustes_holdout.json",
    "dimension_sweep.json",
    "leave_flagged_out.json",
    "flagged_study_cis.json",
    "tail_global_test.json",
    "tail_global_null.npz",
    "hamming_collapse_review.json",
]

FIXED_FILES = [
    "common_contrast.json",
    "fixed3d_contrast.json",
    "fixed3d_contrast_1000.json",
    "control_balance.json",
    "pcoa_contrast.json",
    "pcoa_contrast_1000.json",
    "rms_sensitivity.json",
    "rms_sensitivity_1000.json",
    "ranking_summary.json",
    "ranking_by_paper.csv",
    "manuscript_values.json",
    "log_contrast_summary.json",
    "log_contrast_summary.csv",
    "absolute_drift_summary.json",
    "absolute_drift_summary.csv",
    "ordination_diagnostics.json",
    "sensitivity_full_curated.json",
    "sensitivity_full_curated_1000.json",
    "convergence_500.json",
    "convergence_1000.json",
    "convergence_100_vs_500.json",
    "strata_sensitivity.csv",
    "donor_pool_by_focal.csv",
]

EXCLUDED = ("B175", "B111", "B095", "B182", "B239")

failures: list[str] = []


def check(name: str, got, want, tol=5e-3) -> None:
    ok = (abs(float(got) - float(want)) <= tol) if isinstance(want, (int, float)) else (got == want)
    if not ok:
        failures.append(f"{name}: got {got!r}, expected {want!r}")


def load_json(path: str) -> dict:
    with open(os.path.join(DATA, path), encoding="utf-8") as fh:
        return json.load(fh)


def verify_fixed_audit(name: str, obj: dict, expected: dict) -> None:
    design = obj["design"]
    check(f"{name} corpus", design["corpus"], expected["corpus"])
    check(f"{name} rows", design["rows"], expected["rows"], 0)
    check(f"{name} papers", design["studies"], expected["papers"], 0)
    check(f"{name} configurations", design["configurations"], expected["configurations"], 0)
    check(f"{name} single", design["single_configuration_studies"], expected["single"], 0)
    check(f"{name} active parameters", design["n_active_parameters"], 42, 0)
    check(f"{name} estimator", obj["estimator"]["name"], "ratio_of_medians")
    check(f"{name} primary population", design["primary_focal_population"], "single_configuration_studies_only")
    check(f"{name} multi role", design["multi_configuration_role"], "background_only")
    check(f"{name} removes H design", "H" in obj["designs"] or "H" in obj["per_paper"], False)
    check(f"{name} removes CminusH", "CminusH" in obj["contrasts"] or "CminusH" in obj["per_paper"], False)

    for key, values in obj["per_paper"].items():
        if key in obj["designs"]:
            check(f"{name} {key} median", obj["designs"][key]["median"], float(np.median(list(values.values()))), 1e-12)
    for key in ("Bstudy", "Bblock"):
        if key not in obj["per_paper"]:
            continue
        check(f"{name} {key} exhaustive metadata", obj["designs"][key]["enumeration"], "exhaustive")
        check(f"{name} {key} fixed bootstrap median", obj["designs"][key]["two_level"]["resamples_control_drifts"], False)
        for p, value in obj["per_paper"][key].items():
            drifts = obj["per_paper_control_drifts"][key][p]
            block = obj["per_paper_block_drift"][key][p]
            check(f"{name} {key} ratio identity {p}", value, block / float(np.median(drifts)), 1e-12)
            count_key = "whole_study_donors" if key == "Bstudy" else "exact_block_donors"
            check(f"{name} {key} enumerated count {p}", len(drifts), obj["meta"][p][count_key], 0)
    for key in ("A", "C"):
        check(f"{name} {key} Monte Carlo metadata", obj["designs"][key]["enumeration"], "monte_carlo")
        check(f"{name} {key} drift bootstrap", obj["designs"][key]["two_level"]["resamples_control_drifts"], True)
        for p, value in obj["per_paper"][key].items():
            drifts = obj["per_paper_control_drifts"][key][p]
            block = obj["per_paper_block_drift"][key][p]
            check(f"{name} {key} ratio identity {p}", value, block / float(np.median(drifts)), 1e-12)
            check(f"{name} {key} draw count {p}", len(drifts), design["draws"], 0)

    for contrast, (left, right) in {
        "AB": ("A", "B"), "AC": ("A", "C"), "BC": ("B", "C"),
        "ABblock": ("A", "Bblock"), "ABstudy": ("A", "Bstudy"),
        "ACsingle": ("A", "C"), "ACmulti": ("A", "C"),
    }.items():
        if contrast not in obj["per_paper"]:
            continue
        errors = [
            abs(obj["per_paper"][contrast][p]
                - (obj["per_paper"][left][p] - obj["per_paper"][right][p]))
            for p in obj["per_paper"][contrast]
        ]
        check(f"{name} {contrast} paired identity", max(errors), 0.0, 1e-12)
        check(f"{name} {contrast} median", obj["contrasts"][contrast]["median"], float(np.median(list(obj["per_paper"][contrast].values()))), 1e-12)

    check(f"{name} nested pools", obj["donor_pool_nesting"]["all_nested"], True)
    check(f"{name} nested violations", obj["donor_pool_nesting"]["violations"], [])
    strata_single = sum(v["n_single_configuration"] for v in obj["block_size_strata"].values())
    one_row_boundary = sum(
        1 for meta in obj["meta"].values()
        if meta["n_configs"] == 1 and meta["n_rows"] < 2
    )
    check(f"{name} strata single total", strata_single + one_row_boundary, expected["single"], 0)
    check(f"{name} Bstudy single only", all(obj["meta"][p]["n_configs"] == 1 for p in obj["per_paper"].get("Bstudy", {})), True)
    check(f"{name} ABblock single only", all(obj["meta"][p]["n_configs"] == 1 for p in obj["per_paper"].get("ABblock", {})), True)


def main() -> int:
    missing = [f for f in FILES if not os.path.exists(os.path.join(DATA, f))]
    missing += [f"results/post_audit/{f}" for f in POST_FILES
                if not os.path.exists(os.path.join(POST, f))]
    fixed_dir = os.path.join(ROOT, "results", "unit_revision_fixed")
    fixed_path = os.path.join(fixed_dir, "common_contrast.json")
    for name in FIXED_FILES:
        if not os.path.exists(os.path.join(fixed_dir, name)):
            missing.append(f"results/unit_revision_fixed/{name}")
    if missing:
        print("MISSING:", ", ".join(missing))
        return 1

    # --- release identity ------------------------------------------------
    manifest = json.load(open(os.path.join(ROOT, "MANIFEST.json"), encoding="utf-8"))
    release_id = open(os.path.join(ROOT, "RELEASE_ID.txt"), encoding="utf-8").read().strip()
    cff = open(os.path.join(ROOT, "CITATION.cff"), encoding="utf-8").read()
    cff_version = re.search(r"^version:\s*(.+)$", cff, re.M).group(1).strip()
    cff_date = re.search(r'^date-released:\s*"([^"]+)"', cff, re.M).group(1)
    release_match = re.fullmatch(r"v(\d+\.\d+\.\d+)-(\d{4}-\d{2}-\d{2})", release_id)
    if release_match is None:
        failures.append(f"release ID format: {release_id!r}")
        release_version, release_date = release_id, ""
    else:
        release_version, release_date = release_match.groups()
    check("manifest release", manifest["release"], release_id)
    check("manifest date", manifest["date"], release_date)
    check("citation version", cff_version, release_version)
    check("citation date", cff_date, release_date)
    for item in manifest["files"]:
        path = os.path.join(ROOT, item["path"])
        if not os.path.exists(path):
            failures.append(f"manifest file missing: {item['path']}")
            continue
        payload = open(path, "rb").read()
        check(f"manifest bytes {item['path']}", len(payload), item["bytes"], 0)
        check(
            f"manifest sha256 {item['path']}",
            hashlib.sha256(payload).hexdigest(),
            item["sha256"],
        )

    sums_path = os.path.join(ROOT, "SHA256SUMS")
    if not os.path.exists(sums_path):
        failures.append("SHA256SUMS missing")
    else:
        with open(sums_path, encoding="utf-8") as fh:
            sum_lines = [line.strip() for line in fh if line.strip()]
        for line in sum_lines:
            digest, relpath = line.split("  ", 1)
            path = os.path.join(ROOT, relpath)
            if not os.path.exists(path):
                failures.append(f"SHA256SUMS file missing: {relpath}")
                continue
            with open(path, "rb") as fh:
                actual = hashlib.sha256(fh.read()).hexdigest()
            check(f"SHA256SUMS {relpath}", actual, digest)
        check("SHA256SUMS entry count", len(sum_lines), len(manifest["files"]), 0)

    # Direct numerical validation of the covariance deletion identities.
    rng = np.random.default_rng(20261130)
    Xtest = rng.integers(0, 2, size=(24, 7)).astype(float)
    n_test = 5
    drop = rng.choice(len(Xtest), size=n_test, replace=False)
    keep = np.ones(len(Xtest), bool)
    keep[drop] = False
    mu = Xtest.mean(axis=0)
    C = (Xtest - mu).T @ (Xtest - mu) / len(Xtest)
    direct = (Xtest[keep] - Xtest[keep].mean(axis=0)).T @ (Xtest[keep] - Xtest[keep].mean(axis=0)) / keep.sum()
    a = (Xtest[drop] - mu).T @ (Xtest[drop] - mu)
    S = (Xtest[drop] - mu).sum(axis=0)
    formula = C + n_test / (len(Xtest) - n_test) * C - a / (len(Xtest) - n_test) - np.outer(S, S) / (len(Xtest) - n_test) ** 2
    check("covariance general downdate identity", float(np.max(np.abs(direct - formula))), 0.0, 1e-12)
    Xidentical = Xtest.copy()
    u = rng.integers(0, 2, size=Xtest.shape[1]).astype(float)
    Xidentical[drop] = u
    mu_identical = Xidentical.mean(axis=0)
    C_identical = (Xidentical - mu_identical).T @ (Xidentical - mu_identical) / len(Xidentical)
    Ccopy = (Xidentical[keep] - Xidentical[keep].mean(axis=0)).T @ (Xidentical[keep] - Xidentical[keep].mean(axis=0)) / keep.sum()
    formula_copy = len(Xidentical) / (len(Xidentical) - n_test) * C_identical - len(Xidentical) * n_test / (len(Xidentical) - n_test) ** 2 * np.outer(u - mu_identical, u - mu_identical)
    check("covariance identical-copy downdate identity", float(np.max(np.abs(Ccopy - formula_copy))), 0.0, 1e-12)

    params = lambda df: [c for c in df.columns if c not in ("paper", "row", "rho")]

    # --- corpus and panel structure -------------------------------------
    cur = pd.read_csv(os.path.join(DATA, "coverage_matrix.csv"))
    allp = pd.read_csv(os.path.join(DATA, "coverage_matrix_all_paper.csv"))
    full = pd.read_csv(os.path.join(DATA, "coverage_matrix_full_extraction.csv"))
    man = pd.read_csv(os.path.join(DATA, "corpus_manifest.csv"))

    check("curated rows", len(cur), 716)
    check("curated papers", cur.paper.nunique(), 117)
    check("all-paper rows", len(allp), 730)
    check("all-paper papers", allp.paper.nunique(), 122)
    check("full rows", len(full), 764)
    check("full papers", full.paper.nunique(), 122)
    check("manifest papers", len(man), 138)
    check("manifest data rows", int(man["data_rows"].sum()), 764)

    p = params(cur)
    check("coverage columns", len(p), 44)
    check("empty columns", sum(1 for c in p if cur[c].sum() == 0), 2)

    patterns = cur[p].astype(int).astype(str).agg("".join, axis=1)
    per_paper = cur.assign(pat=patterns).groupby("paper")["pat"].nunique()
    check("unique configurations", int(per_paper.sum()), 145)
    check("single-config papers", int((per_paper == 1).sum()), 98)
    check("multi-config papers", int((per_paper > 1).sum()), 19)
    check("global distinct patterns", int(patterns.nunique()), 131)
    check("duplicate rows", len(cur) - int(per_paper.sum()), 571)

    rebuilt = allp[~allp.paper.isin(EXCLUDED)].reset_index(drop=True)
    check("curated = all-paper minus five papers (papers)",
          list(rebuilt.paper) == list(cur.paper), True)
    check("curated = all-paper minus five papers (cells)",
          bool((rebuilt[p].values == cur[p].values).all()), True)

    # --- eligibility-qualified primary corpus and active parameters ----
    primary = pd.read_csv(os.path.join(DATA, "coverage_matrix_primary.csv"))
    loaded_primary = load_primary(return_metadata=True)
    loaded_curated = load_curated(return_metadata=True)
    check("primary rows", len(primary), 555, 0)
    check("primary papers", primary.paper.nunique(), 87, 0)
    check("primary active parameters", len(loaded_primary.parameters), 42, 0)
    check("primary empty parameters", list(loaded_primary.empty_parameters), ["SAR", "Al (µg/L)"])
    check("primary rho recomputed", bool(np.allclose(loaded_primary.rho, loaded_primary.X.mean(axis=1))), True)
    check("primary stored rho uses active columns", bool(np.allclose(primary.rho, loaded_primary.X.mean(axis=1), atol=1e-6)), True)
    check("curated active parameters", len(loaded_curated.parameters), 42, 0)
    check("curated rho recomputed", bool(np.allclose(loaded_curated.rho, loaded_curated.X.mean(axis=1))), True)
    check("curated stored rho uses active columns", bool(np.allclose(cur.rho, loaded_curated.X.mean(axis=1), atol=1e-6)), True)
    primary_patterns = pd.DataFrame(loaded_primary.X.astype(int).astype(str)).agg("".join, axis=1)
    primary_configs = pd.DataFrame({"paper": loaded_primary.paper, "pattern": primary_patterns}).groupby("paper")["pattern"].nunique()
    check("primary configurations", int(primary_configs.sum()), 93, 0)
    check("primary single-config papers", int((primary_configs == 1).sum()), 81, 0)
    check("primary multi-config papers", int((primary_configs > 1).sum()), 6, 0)
    primary_summary = load_json("primary_corpus_summary.json")
    check("primary summary papers", primary_summary["primary"]["papers"], 87, 0)
    check("primary summary rows", primary_summary["primary"]["rows"], 555, 0)
    check("primary summary configurations", primary_summary["primary"]["configurations"], 93, 0)
    check("primary exclusion count", len(primary_summary["excluded"]["papers"]), 30, 0)

    # --- primary audit from the event tables ----------------------------
    bb = pd.read_csv(os.path.join(DATA, "baseline_block.csv"))
    bm = pd.read_csv(os.path.join(DATA, "baseline_matched.csv"))
    cb = pd.read_csv(os.path.join(DATA, "collapsed_block.csv"))
    cm = pd.read_csv(os.path.join(DATA, "collapsed_matched.csv"))

    def ratio(block, matched):
        b = block[block.arm == "block"].set_index("paper")["med_drift"]
        m = matched[matched.arm == "matched"].groupby("paper")["med_drift"].median()
        return (b / m).dropna()

    rf = ratio(bb, bm)
    rc = ratio(cb, cm)
    match_full = bm[bm.arm == "matched"].groupby("paper")["med_drift"].median()
    check("full paired ratio", rf.median(), 1.3628, 1e-3)
    check("collapsed paired ratio", rc.median(), 1.0390, 1e-3)
    check("ratio of per-study medians",
          bb[bb.arm == "block"]["med_drift"].median()
          / match_full.median(), 1.143, 5e-3)
    check("PC1 class change", bb[bb.arm == "block"]["pc1_flip"].median(), 3.37, 5e-3)
    check("PC2 class change", bb[bb.arm == "block"]["pc2_flip"].median(), 2.10, 5e-3)

    # --- committed summaries --------------------------------------------
    core = load_json("core.json")
    check("core full ratio", core["baseline"]["audit"]["baseline_ratio"]["median"], 1.3628, 1e-3)
    check("core block factor", core["baseline"]["model"]["block"]["factor"], 1.3868, 1e-3)
    check("core collapsed ratio", core["collapsed"]["audit"]["collapsed_ratio"]["median"], 1.0390, 1e-3)
    check("core collapsed block factor", core["collapsed"]["model"]["block"]["factor"], 1.0122, 1e-3)
    tn = json.load(open(os.path.join(POST, "tail_null.json"), encoding="utf-8"))
    check("tail-null single q95", tn["groups"]["single"]["q95"], 4.28, 6e-3)
    check("tail-null multi q95", tn["groups"]["multi"]["q95"], 2.71, 6e-3)
    check("tail-null single observed >2", tn["groups"]["single"]["observed"]["2"]["n"], 16, 0)
    check("tail-null multi observed >4", tn["groups"]["multi"]["observed"]["4"]["n"], 3, 0)
    tc = json.load(open(os.path.join(POST, "table_checks.json"), encoding="utf-8"))
    check("exact block factor", tc["exact_subset_block_factor"]["median"], 0.879, 2e-3)
    check("top-25 difference", tc["pc1_top25"]["median_diff"], -0.0056, 2e-3)
    check("pc2 row-level mean", tc["pc2_rowlevel_collapsed"]["mean"], 1.44, 1e-2)
    ver = os.path.join(DATA, "verification")
    if not os.path.isdir(ver):
        ver = os.path.join(ROOT, "docs", "verification")
    pc = json.load(open(os.path.join(ver, "stageA_postcorrection_summary.json"), encoding="utf-8"))
    check("re-audit papers", pc["papers"], 25, 0)
    check("re-audit claims", pc["claims"], 30, 0)
    check("re-audit passed", pc["passed"], 30, 0)

    cc = load_json("core_checks.json")
    check("exact subset n", cc["exact"]["n"], 21)
    check("exact volume", cc["exact"]["volume_all"]["median"], 0.8291, 1e-3)
    check("coarsened control", cc["coarsened"]["all"]["median"], 1.1427, 1e-3)

    dec = json.load(open(os.path.join(POST, "panel_decomposition.json"), encoding="utf-8"))
    d = dec["decomposition"]
    check("decomposition full/all", d["full_all"]["median"], 1.3942, 5e-3)
    check("decomposition full/unique", d["full_unique"]["median"], 1.4166, 1e-3)
    check("decomposition weighted/unique", d["weighted_unique"]["median"], 1.4795, 1e-3)
    check("decomposition collapsed", d["collapsed_unique"]["median"], 0.9775, 1e-3)
    check("density-matched", dec["density_matched_collapsed"]["median"], 0.9673, 1e-3)

    pc2 = json.load(open(os.path.join(POST, "pc2_density_check.json"), encoding="utf-8"))
    check("PC2 density-matched p", pc2["pc2"]["wilcoxon_p"], 0.3564, 1e-3)
    check("PC2 positive share", pc2["pc2"]["pct_positive"], 40.17, 5e-2)

    sim = json.load(open(os.path.join(POST, "simulation_validation.json"), encoding="utf-8"))
    check("H0 full", sim["H0_repeated_panels_only"]["full_ratio"]["median"], 1.5813, 1e-3)
    check("H0 collapsed", sim["H0_repeated_panels_only"]["collapsed_ratio"]["median"], 0.9955, 1e-3)
    check("H1 planted", sim["H1_planted_study"]["planted_collapsed_ratio"]["median"], 4.6591, 1e-3)
    check("H1 above 2", sim["H1_planted_study"]["planted_above_2x_pct"], 90.0)

    mc = json.load(open(os.path.join(POST, "multiconfig_sensitivity.json"), encoding="utf-8"))
    check("flip 1%", mc["flip_0.01"]["H0_repeated_panels_only"]["collapsed_ratio"]["median"], 0.9589, 1e-3)
    check("flip 5%", mc["flip_0.05"]["H0_repeated_panels_only"]["collapsed_ratio"]["median"], 1.3375, 1e-3)

    ap = json.load(open(os.path.join(POST, "all_paper_audit.json"), encoding="utf-8"))
    check("all-paper ratio", ap["paired_ratio"]["median"], 1.4015, 1e-3)
    check("all-paper CI low", ap["paired_ratio"]["ci_lo"], 1.1374, 5e-3)
    check("all-paper CI high", ap["paired_ratio"]["ci_hi"], 1.5831, 5e-3)

    water = load_json("water_only_check.json")
    check("water full", water["full"]["median"], 1.3825, 1e-3)
    check("water collapsed", water["collapsed"]["median"], 0.9442, 1e-3)

    pcoa = load_json("pcoa_summary.json")
    pcoa_c = load_json("pcoa_collapsed_summary.json")
    check("PCoA full", pcoa["audit"]["pcoa_ratio"]["median"], 1.3874, 1e-3)
    check("PCoA collapsed", pcoa_c["audit"]["pcoa_ratio"]["median"], 0.9940, 1e-3)

    pct = pd.read_csv(os.path.join(DATA, "p0_composition_percentile.csv")).iloc[0]
    check("block percentile", float(pct["median_percentile"]), 76.0, 1e-6)
    check("above 95th", float(pct["above95_pct"]), 29.06, 5e-2)
    check("below 5th", float(pct["below5_pct"]), 5.98, 5e-2)

    # --- tail / coherence checks ---------------------------------------
    tail = json.load(open(os.path.join(POST, "tail_audit.json"), encoding="utf-8"))
    ps = tail["panel_structure"]
    check("tail papers", ps["n_papers"], 117)
    check("tail rows", ps["n_rows"], 716)
    check("tail unique configs", ps["n_unique_configs"], 145)
    check("tail single-config", ps["n_single_config_papers"], 98)
    check("tail multi-config", ps["n_multi_config_papers"], 19)

    ham = tail["hamming"]
    check("hamming pairs", ham["pairs"], 41)
    check("hamming one-bit", ham["distribution"]["1"], 12)
    check("hamming two-bit", ham["distribution"]["2"], 7)
    check("hamming three-bit", ham["distribution"]["3"], 4)
    check("hamming le 3", ham["pairs_le_3"], 23)

    check("collapsed >2", tail["tail"]["collapsed"][">2.0"]["n"], 20)
    check("two-level collapsed median", tail["two_level_bootstrap"]["collapsed"]["median"], 0.9767, 1e-3)
    draws = json.load(open(os.path.join(POST, "panel_decomposition_draws.json"), encoding="utf-8"))
    check("draws collapsed papers", len(draws["collapsed_unique"]), 117)
    check("draws density papers", len(draws["density_matched"]), 117)
    check("two-level common-evaluation median",
          tail["two_level_bootstrap"]["common_evaluation"]["median"], 0.9748, 1e-3)
    check("two-level density median",
          tail["two_level_bootstrap"]["density_matched"]["median"], 0.9673, 1e-3)
    check("density-matched >2", tail["tail"]["density_matched"][">2.0"]["n"], 17)
    check("multi-config median", tail["subgroup"]["multi_config"]["median"], 1.2736, 1e-3)
    check("one-config median", tail["subgroup"]["one_config"]["median"], 0.8968, 1e-3)
    check("exact mean rows", tail["exact_subset"]["exact"]["mean_rows"], 4.5238, 1e-3)
    check("other mean rows", tail["exact_subset"]["other"]["mean_rows"], 6.4688, 1e-3)
    check("exact mean duplicate fraction",
          tail["exact_subset"]["exact"]["mean_duplicate_fraction"], 0.6543, 1e-3)
    check("other mean duplicate fraction",
          tail["exact_subset"]["other"]["mean_duplicate_fraction"], 0.7390, 1e-3)
    check("block percentile q25", tail["block_percentile"]["q25"], 29.0, 0.5)
    check("block percentile q75", tail["block_percentile"]["q75"], 98.0, 0.5)
    check("study-level curated", tail["study_level_model"]["curated"]["median"],
          1.4148, 1e-3)
    check("study-level all-paper", tail["study_level_model"]["all_paper"]["median"],
          1.4189, 1e-3)

    pc2 = json.load(open(os.path.join(POST, "pc2_density_check.json"), encoding="utf-8"))
    check("PC2 density mean", pc2["pc2"]["mean_diff"], 0.7999, 1e-3)
    check("PC2 density mean CI lo", pc2["pc2"]["mean_ci_lo"], 0.1753, 1e-3)
    check("PC2 density mean CI hi", pc2["pc2"]["mean_ci_hi"], 1.5228, 1e-3)

    ho = json.load(open(os.path.join(POST, "procrustes_holdout.json"), encoding="utf-8"))
    check("held-out full", ho["full"]["median"], 1.3579, 1e-3)
    check("held-out collapsed", ho["collapsed"]["median"], 0.9749, 1e-3)

    ds = json.load(open(os.path.join(POST, "dimension_sweep.json"), encoding="utf-8"))
    check("dimension 2-D full", ds["full"]["2"]["median"], 1.4020, 1e-3)
    check("dimension 3-D full", ds["full"]["3"]["median"], 1.1293, 1e-3)
    check("dimension 4-D full", ds["full"]["4"]["median"], 1.2836, 1e-3)
    check("dimension 5-D full", ds["full"]["5"]["median"], 1.2535, 1e-3)
    check("dimension 2-D collapsed", ds["collapsed"]["2"]["median"], 0.9674, 1e-3)

    leave = json.load(open(os.path.join(POST, "leave_flagged_out.json"), encoding="utf-8"))
    check("leave-six-out full", leave["full"]["median"], 1.2665, 1e-3)
    check("leave-six-out collapsed", leave["collapsed"]["median"], 1.0327, 1e-3)

    fcis = json.load(open(os.path.join(POST, "flagged_study_cis.json"), encoding="utf-8"))
    check("flagged B063 collapsed", fcis["rows"][0]["collapsed_ratio"], 6.566, 1e-3)
    check("flagged B102 collapsed", fcis["rows"][-1]["collapsed_ratio"], 4.144, 1e-3)

    tg = json.load(open(os.path.join(POST, "tail_global_test.json"), encoding="utf-8"))
    check("tail global permutations", tg["n_permutations"], 200)
    tn = np.load(os.path.join(POST, "tail_global_null.npz"))
    check("tail null shape", tn["null"].shape, (200, 117))

    coh = json.load(open(os.path.join(POST, "coherence_control.json"), encoding="utf-8"))
    check("coherence n", coh["n_papers"], 19)
    check("coherence median", coh["median"], 1.0849, 1e-3)
    check("coherence B063", coh["per_paper"]["B063"]["coherence_ratio"], 6.7845, 1e-3)
    check("coherence B166 removed after correction", "B166" in coh["per_paper"], False)
    check("coherence B201", coh["per_paper"]["B201"]["coherence_ratio"], 3.7444, 1e-3)

    three = pd.read_csv(os.path.join(DATA, "coverage_3d_models.csv"))
    check("3-D curated", float(three.loc[three.set == "curated", "block_at_mean_volume"].iloc[0]),
          1.1512, 1e-3)
    check("3-D all-paper", float(three.loc[three.set == "all_paper", "block_at_mean_volume"].iloc[0]),
          1.1657, 1e-3)
    check("3-D include-standard",
          float(three.loc[three.set == "include_standard", "block_at_mean_volume"].iloc[0]),
          1.0878, 1e-3)

    # Current fixed-evaluation audits.
    expected_primary = {
        "corpus": "primary", "rows": 555, "papers": 87,
        "configurations": 93, "single": 81,
    }
    expected_full = {
        "corpus": "full_curated", "rows": 716, "papers": 117,
        "configurations": 145, "single": 98,
    }
    fixed = json.load(open(fixed_path, encoding="utf-8"))
    canonical = json.load(open(os.path.join(fixed_dir, "convergence_1000.json"), encoding="utf-8"))
    full1000 = json.load(open(os.path.join(fixed_dir, "sensitivity_full_curated_1000.json"), encoding="utf-8"))
    check("100-draw baseline draws", fixed["design"]["draws"], 100, 0)
    check("canonical draws", canonical["design"]["draws"], 1000, 0)
    check("canonical dimensions", canonical["design"]["dimensions"], 2, 0)
    check("canonical drift summary", canonical["design"]["drift_summary"], "median")
    check("canonical matrix", canonical["design"]["matrix_path"], "data/coverage_matrix_primary.csv")
    check("canonical A median", canonical["designs"]["A"]["median"], 1.3634946101935284, 1e-12)
    check("canonical ABstudy raw median", canonical["contrasts"]["ABstudy"]["median"], 0.14179499579707416, 1e-12)
    verify_fixed_audit("fixed", fixed, expected_primary)
    verify_fixed_audit("canonical", canonical, expected_primary)
    balance = json.load(open(os.path.join(fixed_dir, "control_balance.json"), encoding="utf-8"))
    check("balance corpus", balance["design"]["corpus"], "primary")
    check("balance active parameters", balance["design"]["n_active_parameters"], 42, 0)
    check("balance draws", balance["design"].get("draws"), 1000, 0)
    check("balance source", balance["design"].get("source"), "results/unit_revision_fixed/convergence_1000.json")
    for group in ("bblock_missing_single", "bstudy_missing_single"):
        for rec in balance[group]:
            p = rec["paper"]
            check(f"balance {group} {p} rows", rec["rows"], canonical["meta"][p]["n_rows"], 0)
            check(f"balance {group} {p} A", rec["A"], canonical["per_paper"]["A"][p], 1e-9)
            check(f"balance {group} {p} C", rec["C"], canonical["per_paper"]["C"][p], 1e-9)
            check(f"balance {group} {p} AC", rec["AC"], canonical["per_paper"]["AC"][p], 1e-9)
            if rec.get("Bblock") is not None:
                check(f"balance {group} {p} Bblock", rec["Bblock"], canonical["per_paper"]["Bblock"][p], 1e-9)

    rendered = json.load(open(os.path.join(fixed_dir, "manuscript_values.json"), encoding="utf-8"))
    for key, want in {
        "PRIMARY_PAPERS": "87", "PRIMARY_ROWS": "555",
        "PRIMARY_CONFIGURATIONS": "93", "ACTIVE_PARAMETERS": "42",
        "SINGLE_CONFIG_N": "81", "MULTI_CONFIG_BACKGROUND_N": "6",
        "ESTIMATOR": "ratio_of_medians",
    }.items():
        check(f"rendered {key}", rendered.get(key), want)
    check("rendered removes H", any(k.startswith("H_") or k == "H_MULTI" for k in rendered), False)
    for label, stratum_key in (("2_5", "2-5"), ("6_10", "6-10"), ("11_PLUS", ">=11")):
        x = canonical["block_size_strata"][stratum_key]["contrasts"]["ABstudy"]
        prefix = f"ABSTUDY_BLOCK_{label}"
        for suffix, want in (
            ("", f"{x['median']:.2f}"), ("_LO", f"{x['ci_lo']:.2f}"),
            ("_HI", f"{x['ci_hi']:.2f}"), ("_N", str(x["n"])),
            ("_SINGLE_TOTAL_N", str(canonical["block_size_strata"][stratum_key]["n_single_configuration"])),
        ):
            check(f"rendered {prefix}{suffix}", rendered.get(prefix + suffix), want)
    log_summary = json.load(
        open(os.path.join(fixed_dir, "log_contrast_summary.json"), encoding="utf-8")
    )["methods"]["primary_2d_pca_1000"]["sets"]["all_bstudy_eligible"]["ABstudy"]
    check("rendered ABstudy log", rendered.get("ABSTUDY_LOG"), f"{log_summary['log_median']:.2f}")
    check("rendered ABstudy log low", rendered.get("ABSTUDY_LOG_LO"), f"{log_summary['log_bootstrap_lo']:.2f}")
    check("rendered ABstudy log high", rendered.get("ABSTUDY_LOG_HI"), f"{log_summary['log_bootstrap_hi']:.2f}")
    if fixed["per_paper"].get("ABstudy_log"):
        log_errors = [
            abs(fixed["per_paper"]["ABstudy_log"][p]
                - np.log(fixed["per_paper"]["A"][p] / fixed["per_paper"]["Bstudy"][p]))
            for p in fixed["per_paper"]["ABstudy_log"]
        ]
        check("fixed ABstudy log per-study identity", max(log_errors), 0.0, 1e-12)
    else:
        failures.append("fixed ABstudy per-study log values missing")

    derived = json.load(open(os.path.join(fixed_dir, "log_contrast_summary.json"), encoding="utf-8"))
    check("derived log schema", derived["schema_version"], 5)
    check("derived canonical method", derived["canonical_method"], "primary_2d_pca_1000")
    check("derived canonical draws", derived["canonical_draws"], 1000, 0)
    primary_log = derived["methods"]["primary_2d_pca_1000"]["sets"]
    check("derived primary log median", primary_log["all_bstudy_eligible"]["ABstudy"]["log_median"], 0.16870181402655787, 1e-12)
    check("derived primary log low", primary_log["all_bstudy_eligible"]["ABstudy"]["log_bootstrap_lo"], 0.042681496176933266, 1e-12)
    check("derived primary log high", primary_log["all_bstudy_eligible"]["ABstudy"]["log_bootstrap_hi"], 0.3730055622216331, 1e-12)
    check("derived Bblock log median", primary_log["all_bstudy_eligible"]["ABblock"]["log_median"], 0.08702859072457919, 1e-12)
    check("derived 6-10 log median", primary_log["rows_6_10"]["ABstudy"]["log_median"], 0.7595974988338472, 1e-12)
    check("derived 12-row log median", primary_log["rows_12_exact"]["ABstudy"]["log_median"], 1.1134821899729725, 1e-12)
    check("derived 18-row B002 log", derived["methods"]["primary_2d_pca_1000"]["per_paper_log"]["ABstudy"]["B002"], 2.022148969856354, 1e-12)
    check("derived 18-row B128 log", derived["methods"]["primary_2d_pca_1000"]["per_paper_log"]["ABstudy"]["B128"], -0.9402585111714812, 1e-12)
    check("derived 6-10 500 log median", derived["primary_100_vs_500"]["sets"]["rows_6_10"]["ABstudy"]["log_median_500"], 0.7625364784938925, 1e-12)
    check("derived two-level Bstudy log median", derived["primary_two_level_log"]["ABstudy"]["log_median"], 0.17103748150285508, 1e-12)
    check("derived two-level Bblock log median", derived["primary_two_level_log"]["ABblock"]["log_median"], 0.08191018348127509, 1e-12)
    check("derived 500-vs-1000 log delta", derived["primary_100_vs_500"]["comparison"]["500_vs_1000"]["sets"]["all_bstudy_eligible"]["ABstudy"]["delta_log_median"], -0.005183276190376396, 1e-12)
    check("derived conditional positive unit", primary_log["all_bstudy_eligible"]["ABstudy"]["positive_unit"], "papers")
    check("derived two-level positive unit", derived["primary_two_level_log"]["ABstudy"]["positive_unit"], "bootstrap_replicates")
    full_log = derived["methods"]["full_curated_2d_pca_1000"]["sets"]["all_bstudy_eligible"]
    check("derived full canonical method", derived["full_curated_canonical_method"], "full_curated_2d_pca_1000")
    check("derived full canonical draws", derived["full_curated_canonical_draws"], 1000, 0)
    full_papers = sorted(set(full1000["per_paper"]["Bstudy"]) & set(full1000["per_paper"]["Bblock"]))
    full_study_values = [
        np.log(full1000["per_paper"]["A"][p] / full1000["per_paper"]["Bstudy"][p])
        for p in full_papers
    ]
    full_block_values = [
        np.log(full1000["per_paper"]["A"][p] / full1000["per_paper"]["Bblock"][p])
        for p in full_papers
    ]
    check("derived full shared Bstudy log", full_log["ABstudy"]["log_median"], float(np.median(full_study_values)), 1e-12)
    check("derived full shared Bblock log", full_log["ABblock"]["log_median"], float(np.median(full_block_values)), 1e-12)
    primary_dp = derived["primary_donor_pool_contrast"]["all_bstudy_eligible"]
    full_dp = derived["full_curated_donor_pool_contrast"]["all_bstudy_eligible"]
    full_dp_values = [
        np.log(full1000["per_paper"]["Bblock"][p] / full1000["per_paper"]["Bstudy"][p])
        for p in full_papers
    ]
    check("primary paired donor median", primary_dp["median"], 0.0, 1e-12)
    check("full paired donor median", full_dp["median"], 0.0, 1e-12)
    check("primary paired donor mean", primary_dp["mean"], 0.052243115578528024, 1e-12)
    check("full paired donor mean", full_dp["mean"], float(np.mean(full_dp_values)), 1e-12)
    check("primary paired donor zero tolerance", primary_dp["zero_tolerance"], 1e-12, 0)
    check("full paired donor zero tolerance", full_dp["zero_tolerance"], 1e-12, 0)
    check("primary paired donor signs", (primary_dp["positive_n"], primary_dp["negative_n"], primary_dp["zero_n"]), (28, 16, 30))
    check("full paired donor signs", (full_dp["positive_n"], full_dp["negative_n"], full_dp["zero_n"]), (7, 37, 48))
    primary_ni = derived["primary_nonidentical_pool_contrast"]["all_bstudy_eligible"]
    full_ni = derived["full_curated_nonidentical_pool_contrast"]["all_bstudy_eligible"]
    check("primary nonidentical pool n", primary_ni["pool_difference_n"], 50, 0)
    check("full nonidentical pool n", full_ni["pool_difference_n"], 64, 0)
    check("primary nonidentical median", primary_ni["median"], 0.016598228815239223, 1e-12)
    check("full nonidentical median", full_ni["median"], -0.02051572877636139, 1e-12)
    transitions = derived["primary_full_sign_transitions"]
    check("shared sign transition n", transitions["shared_n"], 74, 0)
    check("positive-to-negative transitions", transitions["transitions"].get("positive_to_negative"), 13, 0)
    check("positive-to-zero transitions", transitions["transitions"].get("positive_to_zero"), 12, 0)
    check("B169 primary donors", (derived["case_diagnostics"]["B169"]["primary"]["bstudy_donors"], derived["case_diagnostics"]["B169"]["primary"]["bblock_donors"]), (2, 3))
    check("B169 full donors", (derived["case_diagnostics"]["B169"]["full_curated"]["bstudy_donors"], derived["case_diagnostics"]["B169"]["full_curated"]["bblock_donors"]), (4, 5))
    check("B002 paired zero", derived["case_diagnostics"]["B002"]["primary"]["paired_log_Bstudy_over_Bblock"], 0.0, 1e-12)
    check("batch diagnostics methods", set(derived["batch_diagnostics"]), set(derived["methods"]))
    for key, want in {
        "ABSTUDY_LOG_ALL": "0.1687",
        "ABBLOCK_LOG_ALL": "0.0870",
        "ABSTUDY_LOG_BLOCK_6_10": "0.7596",
        "FULL_SHARED_ABSTUDY_LOG": "0.1820",
        "FULL_SHARED_ABBLOCK_LOG": "0.2021",
        "PRIMARY_DONOR_POOL_PAIRED_MEDIAN": "0.0000",
        "PRIMARY_DONOR_POOL_PAIRED_MEAN": "0.0522",
        "FULL_DONOR_POOL_PAIRED_MEDIAN": "0.0000",
        "FULL_DONOR_POOL_PAIRED_MEAN": "0.0082",
        "PRIMARY_DONOR_POOL_PAIRED_POSITIVE_N": "28",
        "PRIMARY_DONOR_POOL_PAIRED_NEGATIVE_N": "16",
        "PRIMARY_DONOR_POOL_PAIRED_ZERO_N": "30",
        "FULL_DONOR_POOL_PAIRED_POSITIVE_N": "7",
        "FULL_DONOR_POOL_PAIRED_NEGATIVE_N": "37",
        "FULL_DONOR_POOL_PAIRED_ZERO_N": "48",
        "PRIMARY_DONOR_POOL_NONIDENTICAL_POOL_N": "50",
        "PRIMARY_DONOR_POOL_NONIDENTICAL_POOL_MEDIAN": "0.0166",
        "FULL_DONOR_POOL_NONIDENTICAL_POOL_N": "64",
        "FULL_DONOR_POOL_NONIDENTICAL_POOL_MEDIAN": "-0.0205",
        "RANK_ABSTUDY_SPEARMAN": "0.8254",
        "RANK_ABSTUDY_TOP5_OVERLAP": "1",
        "RANK_ABSTUDY_TOP10_OVERLAP": "5",
        "SIMMIX_COHERENT_N16_MEDIAN": "0.9136",
        "SIMMIX_INDEPENDENT_N16_MEDIAN": "0.0053",
        "SIMMIX_MULTI_N16_MEDIAN": "0.9515",
        "ABSTUDY_LOG_TWO_LEVEL": "0.1710",
        "ABBLOCK_LOG_TWO_LEVEL": "0.0819",
    }.items():
        check(f"rendered {key}", rendered.get(key), want)

    with open(os.path.join(fixed_dir, "log_contrast_summary.csv"), newline="", encoding="utf-8") as fh:
        log_csv = list(csv.DictReader(fh))
    for row in log_csv:
        if row["record_type"] in {"donor_conditional", "two_level"}:
            check(
                f"CSV canonical provenance {row['record_type']} {row['set']} {row['contrast']}",
                (row["method"], int(row["draws"])),
                ("primary_2d_pca_1000", 1000),
            )
        if row["record_type"] == "donor_pool_paired" and row["method"] in {
            "primary_2d_pca_1000", "full_curated_2d_pca_1000"
        }:
            check(
                f"CSV donor-pool provenance {row['method']} {row['set']}",
                int(row["draws"]),
                1000,
            )
        if row["record_type"] == "batch_diagnostic":
            check(
                f"CSV batch count {row['method']} {row['set']} {row['contrast']}",
                int(row["n_batches"]) > 0,
                True,
            )
        if row["n"] == "0" and row["record_type"] in {"conditional", "donor_conditional", "two_level"}:
            check(
                f"CSV empty bootstrap {row['record_type']} {row['set']} {row['contrast']}",
                row.get("n_boot"),
                "0",
            )
    convergence_labels = {
        row.get("comparison_label", "")
        for row in log_csv if row["record_type"] == "convergence"
    }
    check(
        "CSV convergence labels",
        convergence_labels,
        {"100_vs_500", "100_vs_1000", "500_vs_1000"},
    )
    check(
        "CSV full-curated convergence rows",
        sum(1 for row in log_csv if row["record_type"] == "convergence" and row["corpus"] == "full_curated"),
        12,
    )
    strata_csv = pd.read_csv(os.path.join(fixed_dir, "strata_sensitivity.csv"))
    for column in ("source", "draws", "dimensions", "drift_summary"):
        check(f"strata CSV provenance column {column}", column in strata_csv.columns, True)
    primary_strata = strata_csv[strata_csv.method == "primary_2d_pca"]
    check("strata CSV canonical draws", set(primary_strata.draws.astype(int)), {1000})

    absolute = json.load(open(os.path.join(fixed_dir, "absolute_drift_summary.json"), encoding="utf-8"))
    check("absolute drift source", absolute["source"], "results/unit_revision_fixed/convergence_1000.json")
    check("absolute drift draws", absolute["draws"], 1000, 0)
    check("absolute drift shared-set label", absolute["sets"]["all"]["label"], "Shared Bstudy-eligible focal papers")
    all_abs = absolute["sets"]["all"]["designs"]
    for design in ("A", "Bstudy", "Bblock", "C"):
        check(f"absolute drift {design} n", all_abs[design]["block_drift"]["n"], 74, 0)
    check("absolute drift A block median", all_abs["A"]["block_drift"]["median"], 0.0010467825205053094, 1e-12)
    check("absolute drift A control median", all_abs["A"]["control_median_drift"]["median"], 0.0008237354461283338, 1e-12)
    check("absolute drift Bstudy control median", all_abs["Bstudy"]["control_median_drift"]["median"], 0.0007737832047468246, 1e-12)
    check("absolute drift C block median", all_abs["C"]["block_drift"]["median"], 0.0026041429574177825, 1e-12)

    for name, filename in (
        ("pcoa", "pcoa_contrast.json"),
        ("rms", "rms_sensitivity.json"),
        ("fixed3d", "fixed3d_contrast.json"),
    ):
        obj = json.load(open(os.path.join(fixed_dir, filename), encoding="utf-8"))
        verify_fixed_audit(name, obj, expected_primary)
    for name, filename in (
        ("fixed3d_1000", "fixed3d_contrast_1000.json"),
        ("pcoa_1000", "pcoa_contrast_1000.json"),
        ("rms_1000", "rms_sensitivity_1000.json"),
    ):
        obj = json.load(open(os.path.join(fixed_dir, filename), encoding="utf-8"))
        verify_fixed_audit(name, obj, expected_primary)
        check(f"{name} draws", obj["design"]["draws"], 1000, 0)
    check("fixed3d_1000 dimensions", json.load(open(os.path.join(fixed_dir, "fixed3d_contrast_1000.json"), encoding="utf-8"))["design"]["dimensions"], 3, 0)
    check("rms_1000 drift summary", json.load(open(os.path.join(fixed_dir, "rms_sensitivity_1000.json"), encoding="utf-8"))["design"]["drift_summary"], "rms")
    check("pcoa_1000 dimensions", json.load(open(os.path.join(fixed_dir, "pcoa_contrast_1000.json"), encoding="utf-8"))["design"]["dimensions"], 2, 0)
    check("pcoa_1000 drift summary", json.load(open(os.path.join(fixed_dir, "pcoa_contrast_1000.json"), encoding="utf-8"))["design"]["drift_summary"], "median")

    full = json.load(open(os.path.join(fixed_dir, "sensitivity_full_curated.json"), encoding="utf-8"))
    verify_fixed_audit("full_curated_100", full, expected_full)
    verify_fixed_audit("full_curated_1000", full1000, expected_full)
    check("full-curated 100 draws", full["design"]["draws"], 100, 0)
    check("full-curated canonical draws", full1000["design"]["draws"], 1000, 0)

    sim_fixed = json.load(open(os.path.join(POST, "simulation_fixed.json"), encoding="utf-8"))
    check("fixed synthetic corpora", sim_fixed["design"]["replicates"], 100)
    if "estimator" in sim_fixed["design"]:
        check("fixed synthetic estimator", sim_fixed["design"]["estimator"], "ratio_of_medians")
        check("fixed synthetic Bblock label", sim_fixed["design"]["simulation_bblock_enumeration"], "sampled_with_replacement")
        check("fixed synthetic Bblock seed", sim_fixed["design"]["simulation_bblock_seed"], 20261126, 0)
        check("fixed synthetic all-zero repair disclosed", "all-zero repeated base patterns" in sim_fixed["design"].get("all_zero_repair", ""), True)
        check("fixed synthetic paired log median", sim_fixed["H0_repeated"]["paired_log_A_Bblock"]["median"], 0.46917328994941226, 1e-12)
        check("fixed synthetic paired log low", sim_fixed["H0_repeated"]["paired_log_A_Bblock"]["q025"], 0.29187217464643683, 1e-12)
        check("fixed synthetic paired log high", sim_fixed["H0_repeated"]["paired_log_A_Bblock"]["q975"], 0.6146782222723168, 1e-12)
        check("fixed synthetic paired positive corpora", sim_fixed["H0_repeated"]["paired_log_A_Bblock_positive_corpora"], 100, 0)
        check("fixed synthetic mean paper-positive", sim_fixed["H0_repeated"]["paired_log_A_Bblock_mean_paper_positive_pct"], 98.33333333333334, 1e-9)
        check("fixed synthetic per-corpus H0", len(sim_fixed["per_corpus"]["H0_repeated"]), 100, 0)
        check("fixed synthetic Bblock draws", sim_fixed["design"]["simulation_bblock_draws"], 30, 0)
        check("fixed synthetic A/C draws", sim_fixed["design"]["draws"], 30, 0)
        check("fixed synthetic planted paired median", sim_fixed["H1_planted"]["paired_log_A_Bblock"]["median"], 0.4297817001126232, 1e-12)
        check("fixed synthetic planted C median", sim_fixed["H1_planted"]["planted_collapsed_ratio"]["median"], 3.9488147237639133, 1e-12)
        check("fixed synthetic planted top1 pct", sim_fixed["H1_planted"]["planted_top1_pct"], 47.0, 1e-12)
        check("fixed synthetic planted above 2x pct", sim_fixed["H1_planted"]["planted_above_2x_pct"], 90.0, 1e-12)
        sim_fixed_100 = json.load(open(os.path.join(POST, "simulation_fixed_100bblock.json"), encoding="utf-8"))
        check("fixed synthetic Bblock convergence draws", sim_fixed_100["design"]["simulation_bblock_draws"], 100, 0)
        check("fixed synthetic Bblock convergence corpus rule", "identical across A/C draw counts" in sim_fixed_100["design"].get("corpus_rule", ""), True)
        check("fixed synthetic H0 paired 30-vs-100 shift", abs(sim_fixed_100["H0_repeated"]["paired_log_A_Bblock"]["median"] - sim_fixed["H0_repeated"]["paired_log_A_Bblock"]["median"]), 0.0027573056406273166, 1e-12)
        sim_ac100 = json.load(open(os.path.join(POST, "simulation_fixed_100ac.json"), encoding="utf-8"))
        check("fixed synthetic A/C convergence draws", sim_ac100["design"]["draws"], 100, 0)
        check("fixed synthetic A/C convergence Bblock draws", sim_ac100["design"]["simulation_bblock_draws"], 30, 0)
        check("fixed synthetic nested corpus rule", "identical across A/C draw counts" in sim_ac100["design"].get("corpus_rule", ""), True)
        for scenario in ("H0_repeated", "H1_planted", "IID_rows"):
            for design in ("full_ratio", "collapsed_ratio"):
                check(f"fixed synthetic nested {scenario} {design}", sim_ac100["ac30"][scenario][design]["median"], sim_fixed[scenario][design]["median"], 1e-12)
        max_ac_shift = max(
            abs(sim_ac100[scenario][design]["median"] - sim_fixed[scenario][design]["median"])
            for scenario in ("H0_repeated", "H1_planted", "IID_rows")
            for design in ("full_ratio", "collapsed_ratio")
        )
        check("fixed synthetic A/C maximum median shift", max_ac_shift < 0.025, True)
        ord_data = json.load(open(os.path.join(fixed_dir, "ordination_diagnostics.json"), encoding="utf-8"))
        check("primary PC2-density correlation", ord_data["paper_mean_spearman"]["pc2_vs_density"]["rho"], 0.6670234337618143, 1e-12)
        check("ordination row/log correlation", ord_data["size_diagnostics"]["rows_vs_log_ABstudy"]["rho"], 0.5977345813854054, 1e-12)
        check("ordination row/density correlation", ord_data["size_diagnostics"]["rows_vs_density"]["rho"], 0.15345129405161947, 1e-12)
        check("ordination row/centroid correlation", ord_data["size_diagnostics"]["rows_vs_centroid_distance"]["rho"], 0.11238538483451828, 1e-12)
        check("ordination RMS radius", ord_data["coordinate_radius"]["unit_frobenius_rms_radius"], 1 / (92 ** 0.5), 1e-12)
        check("ordination Jaccard tolerance", ord_data["jaccard_pcoa"]["eigenvalue_tolerance"], 1e-10, 0)
        check("ordination Jaccard negative count", ord_data["jaccard_pcoa"]["negative_eigenvalue_count"], 52, 0)
        check("ordination combined 8/10 clique", ord_data["combined_exact_size_cliques"][0]["log_median"], 0.9526638529701887, 1e-12)
        spectra = json.load(open(os.path.join(POST, "simulation_spectral_diagnostics.json"), encoding="utf-8"))
        check("simulation spectral replicates", spectra["design"]["replicates"], 100, 0)
        check("coherent large-block top2 fraction", spectra["scenarios"]["coherent_single_configuration"]["mean_top2_variance_fraction_from_12_16_row_blocks"], 0.7467232758118894, 1e-12)
        check("independent large-block top2 fraction", spectra["scenarios"]["independent_rows"]["mean_top2_variance_fraction_from_12_16_row_blocks"], 0.5833140394996916, 1e-12)

    sim_mixed = json.load(open(os.path.join(POST, "simulation_mixed.json"), encoding="utf-8"))
    check("mixed simulation replicates", sim_mixed["design"]["replicates"], 100, 0)
    check("mixed simulation block sizes", sim_mixed["design"]["block_sizes"], [2, 4, 6, 8, 12, 16])
    check("mixed simulation estimator", sim_mixed["design"].get("estimator"), "ratio_of_medians")
    for scenario in sim_mixed["design"]["scenarios"]:
        check(f"mixed simulation {scenario} corpora", len(sim_mixed["scenarios"][scenario]["per_corpus"]), 100, 0)
        check(f"mixed simulation {scenario} paper records", len(sim_mixed["scenarios"][scenario]["per_paper"]), 6000, 0)
    mixed = sim_mixed["scenarios"]["coherent_single_configuration"]["summary"]["by_block_size"]
    check("mixed coherent n=2 median", mixed["2"]["paired_log_median_of_corpora"], -0.446424, 1e-6)
    check("mixed coherent n=16 median", mixed["16"]["paired_log_median_of_corpora"], 0.913620, 1e-6)
    ind = sim_mixed["scenarios"]["independent_rows"]["summary"]["by_block_size"]
    check("mixed independent n=16 median", ind["16"]["paired_log_median_of_corpora"], 0.005298, 1e-6)
    sim_mixed_100 = json.load(open(os.path.join(POST, "simulation_mixed_100draw.json"), encoding="utf-8"))
    check("mixed 100-draw stability draws", sim_mixed_100["design"]["draws"], 100, 0)
    for scenario in sim_mixed["design"]["scenarios"]:
        a = sim_mixed["scenarios"][scenario]["summary"]["by_block_size"]
        b = sim_mixed_100["scenarios"][scenario]["summary"]["by_block_size"]
        max_shift = max(abs(a[size]["paired_log_median_of_corpora"] - b[size]["paired_log_median_of_corpora"]) for size in a)
        check(f"mixed 30-vs-100 stability {scenario}", max_shift < 0.025, True)

    ranking = json.load(open(os.path.join(fixed_dir, "ranking_summary.json"), encoding="utf-8"))
    check("ranking n", ranking["overall"]["n"], 74, 0)
    check("ranking Spearman A-Bstudy", ranking["overall"]["spearman_A_Bstudy"], 0.8253980007404663, 1e-12)
    check("ranking top5 overlap", ranking["overall"]["top5_overlap"], 1, 0)
    check("ranking top10 overlap", ranking["overall"]["top10_overlap"], 5, 0)

    iid = json.load(open(os.path.join(POST, "simulation_iid_null.json"), encoding="utf-8"))
    check("IID row-count median", iid["row_count_ratio"]["median"], 1.0008, 1e-3)

    dup = load_json("duplicate_pair_source_review_summary.json")
    dup_frame = pd.read_csv(os.path.join(DATA, "duplicate_pair_audit_frame.csv"))
    dup_ordered = dup_frame.assign(
        row_lo=dup_frame[["row_a", "row_b"]].min(axis=1),
        row_hi=dup_frame[["row_a", "row_b"]].max(axis=1),
    ).drop_duplicates(["paper", "row_lo", "row_hi"])
    dup_resolved = dup_ordered.dropna(subset=["human_relation"])
    check("duplicate approved records", int(dup_frame.human_relation.notna().sum()), 61, 0)
    check("duplicate approved unique pairs", len(dup_resolved), 56, 0)
    check("duplicate approved same", int(dup_resolved.human_relation.eq("same").sum()), 53, 0)
    check("duplicate approved undecidable", int(dup_resolved.human_relation.eq("undecidable").sum()), 3, 0)
    check("duplicate source-review pairs", dup["total_pairs"], 83, 0)
    check("duplicate source-review same", dup["counts_by_relation"]["same"], 53, 0)
    check("duplicate matrix identical", dup["matrix_comparison"]["matrix_identical_n"], 55, 0)
    check("duplicate matrix distinct", dup["matrix_comparison"]["matrix_distinct_n"], 28, 0)
    check("duplicate source-review false-distinct", len(dup["matrix_comparison"]["false_distinct_pairs"]), 0, 0)
    check("duplicate source-review false-identical", dup["matrix_comparison"]["false_identical_pairs"], ["B222_702_700"])
    check("duplicate prior-human conflicts", len(dup["matrix_comparison"]["prior_human_evidence_conflict_pairs"]), 8, 0)
    adjud = json.load(open(os.path.join(DATA, "duplicate_pair_adjudication_manifest.json"), encoding="utf-8"))
    check("adjudication all pairs", adjud["counts"]["all_pairs"], 83, 0)
    check("adjudication primary pairs", adjud["counts"]["primary_required"], 56, 0)
    check("adjudication second-coder pairs", adjud["counts"]["second_coder_required"], 62, 0)
    check("adjudication prior-human conflicts", adjud["counts"]["prior_evidence_conflicts_with_ai_same"], 8, 0)
    partial = json.load(open(os.path.join(DATA, "duplicate_pair_human_adjudication_partial_summary_2026-11-26.json"), encoding="utf-8"))
    check("partial primary completed", partial["primary_rows"], 31, 0)
    check("partial primary pending", partial["pending_primary_pairs"], 25, 0)
    check("partial prior-human conflicts", partial["prior_evidence_conflicts"], 5, 0)
    current = json.load(open(os.path.join(DATA, "duplicate_pair_human_adjudication_summary_2026-11-27.json"), encoding="utf-8"))
    check("current primary completed", current["primary_rows"], 56, 0)
    check("current primary pending", current["pending_primary_pairs"], 0, 0)
    check("current pending pair", current["pending_primary_pair_ids"], [])
    check("current completed same", current["completed_relation_counts"]["same"], 34, 0)
    check("current completed different", current["completed_relation_counts"]["different"], 7, 0)
    check("current completed undecidable", current["completed_relation_counts"]["undecidable"], 15, 0)
    check("current evidence missing", current["evidence_missing"], 0, 0)
    check("current metadata missing", current["coder_metadata_missing"], 0, 0)
    check("current correction warnings", current["correction_format_warnings"], 17, 0)
    check("current matrix disagreements", current["matrix_disagreements"], 16, 0)
    check("current AI disagreements", current["ai_disagreements"], 19, 0)
    check("current strict import ready", current["ready_for_strict_import"], True)
    submission = pd.read_csv(os.path.join(DATA, "duplicate_pair_human_adjudication_primary_completed_2026-11-27.csv")).fillna("")
    check("current submission rows", len(submission), 56, 0)
    check("current submission blank relations", submission.loc[submission.relation.eq(""), "pair_id"].tolist(), [])
    check("current submission coder", sorted(submission.coder.unique()), ["A"])
    check("current submission date", sorted(submission.date.unique()), ["2026-11-27"])
    processing = pd.read_csv(os.path.join(DATA, "duplicate_pair_human_adjudication_processing_report_2026-11-27.csv")).fillna("")
    check("current processing rows", len(processing), 56, 0)
    check("current processing finalized", bool(processing.finalized.astype(str).str.lower().eq("true").any()), False)
    check("current processing incomplete relation", int(processing.processing_status.eq("incomplete_relation").sum()), 0, 0)
    check("current processing incomplete submission", int(processing.processing_status.eq("incomplete_submission").sum()), 0, 0)
    check("current processing coordinator review", int(processing.processing_status.eq("coordinator_review").sum()), 39, 0)
    check("current processing provisional no flag", int(processing.processing_status.eq("provisional_no_flag").sum()), 17, 0)
    source_review = pd.read_csv(os.path.join(DATA, "duplicate_pair_coordinator_source_review_2026-11-27.csv")).fillna("")
    check("proposed source-review rows", len(source_review), 56, 0)
    check("proposed source-review same", int(source_review.proposed_relation.eq("same").sum()), 53, 0)
    check("proposed source-review undecidable", int(source_review.proposed_relation.eq("undecidable").sum()), 3, 0)
    proposed = pd.read_csv(os.path.join(DATA, "duplicate_pair_coordinator_resolution_proposed_2026-11-27.csv")).fillna("")
    check("proposed resolution rows", len(proposed), 56, 0)
    check("proposed resolution same", int(proposed.resolved_relation.eq("same").sum()), 53, 0)
    check("proposed resolution undecidable", int(proposed.resolved_relation.eq("undecidable").sum()), 3, 0)
    check("proposed changed from primary", int(proposed.changed_from_primary.astype(str).str.lower().eq("true").sum()), 19, 0)
    check("proposed prior-correction conflict rows", int(proposed.prior_accepted_correction_conflict.astype(str).str.lower().eq("true").sum()), 6, 0)
    blind = pd.read_csv(os.path.join(DATA, "duplicate_pair_coordinator_blind_audit_2026-11-27.csv")).fillna("")
    check("proposed blind-audit rows", len(blind), 19, 0)
    check("proposed blind-audit agreement", bool(blind.blind_audit_agrees.astype(str).str.lower().eq("true").all()), True)
    corrections = pd.read_csv(os.path.join(DATA, "duplicate_pair_proposed_cell_corrections_2026-11-27.csv")).fillna("")
    check("proposed cell-correction rows", len(corrections), 42, 0)
    check("proposed cell-correction unique", len(corrections.drop_duplicates(["paper", "row", "parameter"])), 42, 0)
    check("proposed cell corrections pending", bool(corrections.coordinator_approval.eq("pending").all()), True)
    check("proposed prior-correction conflict cells", int(corrections.prior_accepted_correction_conflict.astype(str).str.lower().eq("true").sum()), 4, 0)
    impact = pd.read_csv(os.path.join(DATA, "duplicate_pair_configuration_impact_proposed_2026-11-27.csv"))
    check("proposed impact papers", len(impact), 15, 0)
    check("proposed impact net change", int((impact.configuration_count_after - impact.configuration_count_before).sum()), -6, 0)
    approved_corrections = pd.read_csv(os.path.join(DATA, "duplicate_pair_approved_cell_corrections_2026-11-27.csv")).fillna("")
    check("approved cell-correction rows", len(approved_corrections), 42, 0)
    check("approved cell corrections approved", bool(approved_corrections.coordinator_approval.eq("approved").all()), True)
    check("approved cell corrections applied", bool(approved_corrections.application_status.eq("applied").all()), True)
    application = load_json("duplicate_pair_cell_correction_application_audit_2026-11-27.json")
    check("applied cell count", application["cells_applied"], 42, 0)
    check("applied configuration count", application["configuration_count_after"], 145, 0)
    correction_impact = load_json("duplicate_pair_correction_impact_audit.json")
    primary_impact = correction_impact["primary_impact"]
    check("primary correction cells", primary_impact["cells_applied"], 28, 0)
    check("primary correction papers", primary_impact["papers_changed"], 8, 0)
    check("primary configurations before", primary_impact["configurations_before"], 96, 0)
    check("primary configurations after", primary_impact["configurations_after"], 93, 0)
    check("primary persistent single papers", primary_impact["persistent_single_configuration_papers"], 77, 0)
    check("primary papers with donor-count change", primary_impact["papers_with_any_donor_count_change"], 36, 0)
    check(
        "primary donor availability change",
        [(x["paper"], x["donor_type"], x["before"], x["after"]) for x in primary_impact["availability_changes_among_papers_single_before_and_after"]],
        [("B052", "bstudy_donors", 1, 0), ("B052", "bblock_donors", 1, 0)],
    )
    from audit_correction_impact import configuration_meta  # noqa: E402
    _, full_current_eligibility = configuration_meta(cur, params(cur))
    _, primary_current_eligibility = configuration_meta(primary, params(primary))
    full_fixed = json.load(open(
        os.path.join(ROOT, "results", "unit_revision_fixed", "sensitivity_full_curated.json"),
        encoding="utf-8",
    ))
    for label, eligibility, canonical in (
        ("full", full_current_eligibility, full_fixed),
        ("primary", primary_current_eligibility, fixed),
    ):
        for paper, item in eligibility.items():
            meta = canonical["meta"][paper]
            check(f"{label} {paper} Bstudy count", item["bstudy_donors"], meta["whole_study_donors"], 0)
            check(f"{label} {paper} Bblock count", item["bblock_donors"], meta["exact_block_donors"], 0)
    approved_summary = load_json("duplicate_pair_human_adjudication_summary_approved_2026-11-27.json")
    check("approved resolved pairs", approved_summary["resolved_coordinator"], 56, 0)
    check("approved resolved same", approved_summary["resolved_relation_counts"]["same"], 53, 0)
    check("approved resolved undecidable", approved_summary["resolved_relation_counts"]["undecidable"], 3, 0)
    check("approved matrix matches", approved_summary["matrix_match_counts"]["yes"], 53, 0)
    for blind_name in ("duplicate_pair_human_adjudication_primary_blind.csv",
                       "duplicate_pair_human_adjudication_second_blind.csv"):
        blind = pd.read_csv(os.path.join(DATA, blind_name))
        forbidden = {"audit_stratum", "matrix_hamming", "reviewer_relation", "priority_tier", "priority_reason"}
        check(f"{blind_name} blind columns", bool(forbidden.isdisjoint(blind.columns)), True)
    simple = pd.read_csv(os.path.join(DATA, "duplicate_pair_human_adjudication_primary_simple.csv"))
    check("simple primary columns", list(simple.columns) == [
        "pair_id", "scenario_a", "scenario_b", "relation", "evidence", "correction", "coder", "date"
    ], True)
    check("simple primary rows", len(simple), 56, 0)
    for coder_name, expected_sheets in (
        ("duplicate_pair_human_adjudication_coder.xlsx", {"Instructions", "Primary", "Second"}),
        ("duplicate_pair_human_adjudication_primary_only.xlsx", {"Instructions", "Primary"}),
        ("duplicate_pair_human_adjudication_primary_simple.xlsx", {"Instructions", "Primary"}),
        ("duplicate_pair_human_adjudication_second_only.xlsx", {"Instructions", "Second"}),
    ):
        coder_book = os.path.join(DATA, coder_name)
        with zipfile.ZipFile(coder_book) as zf:
            payload = b" ".join(zf.read(name) for name in zf.namelist() if name.endswith(".xml"))
            workbook_xml = ET.fromstring(zf.read("xl/workbook.xml"))
            sheet_names = {node.attrib["name"] for node in workbook_xml.findall(".//{http://schemas.openxmlformats.org/spreadsheetml/2006/main}sheet")}
            check(f"{coder_name} sheets", sheet_names == expected_sheets, True)
        for token in (b"matrix_identical", b"matrix_distinct", b"reviewer_relation", b"priority_tier", b"conflicts_with_ai_same"):
            check(f"{coder_name} excludes {token.decode()}", token not in payload, True)

    # The fresh core-revision output must agree with the deposited copy.
    fresh_path = os.path.join(ROOT, "results", "core_revision", "core_checks.json")
    if os.path.exists(fresh_path):
        fresh = json.load(open(fresh_path, encoding="utf-8"))
        check("fresh core exact n", fresh["exact"]["n"], cc["exact"]["n"])
        check("fresh core exact volume", fresh["exact"]["volume_all"]["median"],
              cc["exact"]["volume_all"]["median"], 1e-9)
        check("fresh core coarsened", fresh["coarsened"]["all"]["median"],
              cc["coarsened"]["all"]["median"], 1e-9)

    if failures:
        print("FAIL — %d mismatch(es):" % len(failures))
        for f in failures:
            print("  -", f)
        return 1

    required_count = len(set(FILES + POST_FILES + FIXED_FILES))
    print(f"PASS — {len(manifest['files'])} manifest files and "
          f"{required_count} unique required analysis files present; "
          "release identity, manifest/SHA256 hashes, canonical provenance, panel structure, "
          "event-table ratios, and summaries match")
    return 0


if __name__ == "__main__":
    sys.exit(main())
