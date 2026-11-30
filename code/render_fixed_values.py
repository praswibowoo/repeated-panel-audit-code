#!/usr/bin/env python3
"""Render rounded fixed-evaluation values for manuscript checks."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED_CANONICAL = ROOT / "results" / "unit_revision_fixed" / "convergence_1000.json"
FIXED_FALLBACK = ROOT / "results" / "unit_revision_fixed" / "common_contrast.json"
FIXED = FIXED_CANONICAL if FIXED_CANONICAL.exists() else FIXED_FALLBACK
PCOA_1000 = ROOT / "results" / "unit_revision_fixed" / "pcoa_contrast_1000.json"
PCOA = PCOA_1000 if PCOA_1000.exists() else ROOT / "results" / "unit_revision_fixed" / "pcoa_contrast.json"
RMS_1000 = ROOT / "results" / "unit_revision_fixed" / "rms_sensitivity_1000.json"
RMS = RMS_1000 if RMS_1000.exists() else ROOT / "results" / "unit_revision_fixed" / "rms_sensitivity.json"
FIXED3D_1000 = ROOT / "results" / "unit_revision_fixed" / "fixed3d_contrast_1000.json"
FIXED3D = FIXED3D_1000 if FIXED3D_1000.exists() else ROOT / "results" / "unit_revision_fixed" / "fixed3d_contrast.json"
LOG_SUMMARY = ROOT / "results" / "unit_revision_fixed" / "log_contrast_summary.json"
SIM = ROOT / "results" / "post_audit" / "simulation_fixed.json"
SIM_BLOCK100 = ROOT / "results" / "post_audit" / "simulation_fixed_100bblock.json"
SIM_AC100 = ROOT / "results" / "post_audit" / "simulation_fixed_100ac.json"
SIM_SPECTRA = ROOT / "results" / "post_audit" / "simulation_spectral_diagnostics.json"
ORDINATION = ROOT / "results" / "unit_revision_fixed" / "ordination_diagnostics.json"


def pair(x: dict) -> str:
    return f"{x['median']:.2f} ({x['ci_lo']:.2f}--{x['ci_hi']:.2f})"


def parts(x: dict, prefix: str) -> dict[str, str]:
    if x.get("median") is None:
        return {prefix: "NA", prefix + "_LO": "NA", prefix + "_HI": "NA"}
    return {
        prefix: f"{x['median']:.2f}",
        prefix + "_LO": f"{x['ci_lo']:.2f}",
        prefix + "_HI": f"{x['ci_hi']:.2f}",
    }


def rep_parts(x: dict, prefix: str) -> dict[str, str]:
    return {
        prefix: f"{x['median']:.3f}",
        prefix + "_LO": f"{x['q025']:.3f}",
        prefix + "_HI": f"{x['q975']:.3f}",
    }


def log_parts(x: dict, prefix: str) -> dict[str, str]:
    """Render four-decimal log values; LO/HI are percentile bootstrap ranges."""
    positive_pct = (
        "NA" if x.get("positive_fraction") is None
        else f"{100 * x['positive_fraction']:.1f}"
    )
    if x.get("log_median") is None:
        return {
            prefix: "NA",
            prefix + "_LO": "NA",
            prefix + "_HI": "NA",
            prefix + "_IQR_LO": "NA",
            prefix + "_IQR_HI": "NA",
            prefix + "_N": str(x["n"]),
            prefix + "_POSITIVE_N": str(x["positive_n"]),
            prefix + "_POS_PCT": "NA",
        }
    return {
        prefix: f"{x['log_median']:.4f}",
        prefix + "_LO": f"{x['log_bootstrap_lo']:.4f}",
        prefix + "_HI": f"{x['log_bootstrap_hi']:.4f}",
        prefix + "_IQR_LO": f"{x['log_iqr_lo']:.4f}",
        prefix + "_IQR_HI": f"{x['log_iqr_hi']:.4f}",
        prefix + "_N": str(x["n"]),
        prefix + "_POSITIVE_N": str(x["positive_n"]),
        prefix + "_POS_PCT": positive_pct,
    }


def main() -> None:
    d = json.loads(FIXED.read_text())
    log_summary = json.loads(LOG_SUMMARY.read_text())
    log_methods = log_summary["methods"]
    canonical_method = log_summary.get("canonical_method", "primary_2d_pca")
    vals: dict[str, str] = {}
    vals["PRIMARY_PAPERS"] = str(d["design"]["studies"])
    vals["PRIMARY_ROWS"] = str(d["design"]["rows"])
    vals["PRIMARY_CONFIGURATIONS"] = str(d["design"]["configurations"])
    vals["ACTIVE_PARAMETERS"] = str(d["design"]["n_active_parameters"])
    vals["SINGLE_CONFIG_N"] = str(d["subgroups"]["single"]["n"])
    vals["MULTI_CONFIG_BACKGROUND_N"] = str(d["subgroups"]["multi"]["n"])
    vals["BSTUDY_ELIGIBLE_N"] = str(d["availability"]["single_has_whole_study_donor"]["n"])
    vals["BBLOCK_ELIGIBLE_N"] = str(d["availability"]["single_has_exact_donor"]["n"])
    vals["ESTIMATOR"] = d["estimator"]["name"]
    vals.update(parts(d["designs"]["A"], "A_ALL"))
    vals.update(parts(d["designs"]["Bblock"], "BLOCK_ALL"))
    vals.update(parts(d["designs"]["C"], "C_ALL"))
    vals.update(parts(d["contrasts"]["ABblock"], "AB_ALL"))
    vals.update(parts(d["contrasts"]["ABstudy"], "ABSTUDY_ALL"))
    primary_all = log_methods[canonical_method]["sets"]["all_bstudy_eligible"]
    vals.update(log_parts(primary_all["ABstudy"], "ABSTUDY_LOG_ALL"))
    vals.update(log_parts(primary_all["ABstudy"], "ABSTUDY_LOG"))
    # Keep the historical three-key rendering at its original precision.
    vals["ABSTUDY_LOG"] = f"{primary_all['ABstudy']['log_median']:.2f}"
    vals["ABSTUDY_LOG_LO"] = f"{primary_all['ABstudy']['log_bootstrap_lo']:.2f}"
    vals["ABSTUDY_LOG_HI"] = f"{primary_all['ABstudy']['log_bootstrap_hi']:.2f}"
    vals.update(log_parts(primary_all["ABblock"], "ABBLOCK_LOG_ALL"))
    vals.update(parts(d["contrasts"]["AC"], "AC_ALL"))
    vals["AB_ALL_POS"] = f"{100*d['contrasts']['ABblock']['frac_positive']:.0f}"
    vals["AC_POS"] = f"{100*d['contrasts']['AC']['frac_positive']:.0f}"

    s = d["subgroups"]["single"]
    vals.update(parts(s["designs"]["A"], "A_SINGLE"))
    vals.update(parts(s["designs"]["C"], "C_SINGLE"))
    vals.update(parts(s["designs"]["Bblock"], "BLOCK_SINGLE"))
    vals.update(parts(s["designs"]["Bstudy"], "STUDY_SINGLE"))
    vals.update(parts(s["contrasts"]["ABblock"], "AB_SINGLE"))
    vals.update(parts(s["contrasts"]["ABstudy"], "ABSTUDY_SINGLE"))
    vals.update(parts(s["contrasts"]["AC"], "AC_SINGLE"))
    vals["AB_SINGLE_POS"] = f"{100*s['contrasts']['ABblock']['frac_positive']:.0f}"
    vals["ABSTUDY_SINGLE_POS"] = f"{100*s['contrasts']['ABstudy']['frac_positive']:.0f}"
    vals["AC_SINGLE_POS"] = f"{100*s['contrasts']['AC']['frac_positive']:.0f}"

    m = d["subgroups"]["multi"]
    vals.update(parts(m["designs"]["A"], "A_MULTI"))
    vals.update(parts(m["designs"]["Bblock"], "BLOCK_MULTI"))
    vals.update(parts(m["designs"]["C"], "C_MULTI"))
    vals.update(parts(m["contrasts"]["ABblock"], "AB_MULTI"))
    vals.update(parts(m["contrasts"]["AC"], "AC_MULTI"))

    if "availability" in d:
        vals["ALL_HAS_DONOR_N"] = str(d["availability"]["all_has_exact_donor"]["n"])
        vals["SINGLE_HAS_DONOR_N"] = str(d["availability"]["single_has_exact_donor"]["n"])
        vals["SINGLE_NO_DONOR_N"] = str(d["availability"]["single_no_exact_donor"]["n"])
        vals["SINGLE_STUDY_DONOR_N"] = str(d["availability"]["single_has_whole_study_donor"]["n"])
        vals["SINGLE_NO_STUDY_DONOR_N"] = str(d["availability"]["single_no_whole_study_donor"]["n"])
        vals.update(parts(d["availability"]["single_has_whole_study_donor"]["designs"]["A"], "A_SINGLE_STUDY_DONOR"))
        vals.update(parts(d["availability"]["single_has_whole_study_donor"]["contrasts"]["ABstudy"], "ABSTUDY_SINGLE_DONOR"))
        vals.update(parts(d["availability"]["all_has_exact_donor"]["designs"]["A"], "A_HAS_DONOR"))
        vals.update(parts(d["availability"]["single_has_exact_donor"]["designs"]["A"], "A_SINGLE_HAS_DONOR"))

    for label, stratum_key, log_set in (
        ("2_5", "2-5", "rows_2_5"),
        ("6_10", "6-10", "rows_6_10"),
        ("11_PLUS", ">=11", "rows_11_plus"),
    ):
        stratum = d["block_size_strata"][stratum_key]
        x = stratum["contrasts"]["ABstudy"]
        prefix = f"ABSTUDY_BLOCK_{label}"
        vals.update(parts(x, prefix))
        vals[prefix + "_N"] = str(x["n"])
        vals[prefix + "_SINGLE_TOTAL_N"] = str(stratum["n_single_configuration"])
        block = stratum["contrasts"]["ABblock"]
        vals.update(parts(block, f"ABBLOCK_BLOCK_{label}"))
        vals[f"ABBLOCK_BLOCK_{label}_N"] = str(block["n"])
        log_set_values = log_methods[canonical_method]["sets"][log_set]
        vals.update(log_parts(log_set_values["ABstudy"], f"ABSTUDY_LOG_BLOCK_{label}"))
        vals.update(log_parts(log_set_values["ABblock"], f"ABBLOCK_LOG_BLOCK_{label}"))

    for label, log_set in (("12_EXACT", "rows_12_exact"), ("18_EXACT", "rows_18_exact")):
        log_set_values = log_methods[canonical_method]["sets"][log_set]
        for contrast, contrast_prefix in (("ABstudy", "ABSTUDY"), ("ABblock", "ABBLOCK")):
            prefix = f"{contrast_prefix}_LOG_BLOCK_{label}"
            vals.update(log_parts(log_set_values[contrast], prefix))
            vals[prefix + "_PAPERS"] = ", ".join(log_set_values[contrast]["papers"])
            for paper, value in log_methods[canonical_method]["per_paper_log"][contrast].items():
                if paper in log_set_values[contrast]["papers"]:
                    vals[f"{prefix}_{paper}"] = f"{value:.4f}"

    if PCOA.exists():
        p = json.loads(PCOA.read_text())
        vals.update(parts(p["designs"]["A"], "PCOA_A"))
        vals.update(parts(p["designs"]["Bblock"], "PCOA_B"))
        vals.update(parts(p["designs"]["Bstudy"], "PCOA_STUDY"))
        vals.update(parts(p["designs"]["C"], "PCOA_C"))
        vals.update(parts(p["contrasts"]["ABblock"], "PCOA_AB"))
        vals.update(parts(p["contrasts"]["ABstudy"], "PCOA_ABSTUDY"))
        vals.update(parts(p["contrasts"]["AC"], "PCOA_AC"))
        vals.update(parts(p["subgroups"]["single"]["contrasts"]["ABblock"], "PCOA_AB_SINGLE"))
        vals.update(parts(p["subgroups"]["single"]["contrasts"]["AC"], "PCOA_AC_SINGLE"))
        vals.update(parts(p["subgroups"]["multi"]["contrasts"]["ABblock"], "PCOA_AB_MULTI"))
        vals.update(parts(p["subgroups"]["multi"]["contrasts"]["AC"], "PCOA_AC_MULTI"))
        pcoa_all = log_methods.get("primary_jaccard_pcoa_1000", log_methods["primary_jaccard_pcoa"])["sets"]["all_bstudy_eligible"]
        vals.update(log_parts(pcoa_all["ABstudy"], "PCOA_ABSTUDY_LOG"))
        vals.update(log_parts(pcoa_all["ABblock"], "PCOA_ABBLOCK_LOG"))

    if RMS.exists():
        r = json.loads(RMS.read_text())
        vals.update(parts(r["designs"]["A"], "RMS_A"))
        vals.update(parts(r["designs"]["Bblock"], "RMS_B"))
        vals.update(parts(r["designs"]["Bstudy"], "RMS_STUDY"))
        vals.update(parts(r["designs"]["C"], "RMS_C"))
        vals.update(parts(r["contrasts"]["ABblock"], "RMS_AB"))
        vals.update(parts(r["contrasts"]["ABstudy"], "RMS_ABSTUDY"))
        vals.update(parts(r["contrasts"]["AC"], "RMS_AC"))
        vals.update(parts(r["subgroups"]["single"]["contrasts"]["ABblock"], "RMS_AB_SINGLE"))
        vals.update(parts(r["subgroups"]["multi"]["contrasts"]["ABblock"], "RMS_AB_MULTI"))
        rms_all = log_methods.get("primary_rms_1000", log_methods["primary_rms"])["sets"]["all_bstudy_eligible"]
        vals.update(log_parts(rms_all["ABstudy"], "RMS_ABSTUDY_LOG"))
        vals.update(log_parts(rms_all["ABblock"], "RMS_ABBLOCK_LOG"))

    if ORDINATION.exists():
        ord_data = json.loads(ORDINATION.read_text())
        for i, value in enumerate(ord_data["eigenvalues"][:4], start=1):
            vals[f"PCA_LAMBDA{i}"] = f"{value:.6f}"
        vals["PCA_PC1_DENSITY_RHO"] = f"{ord_data['paper_mean_spearman']['pc1_vs_density']['rho']:.5f}"
        vals["PCA_PC2_DENSITY_RHO"] = f"{ord_data['paper_mean_spearman']['pc2_vs_density']['rho']:.5f}"
        vals["PCA_LAMBDA2_MINUS_LAMBDA3"] = f"{ord_data['eigengaps']['lambda2_minus_lambda3']:.6f}"
        for key, value in ord_data["size_diagnostics"].items():
            if isinstance(value, dict):
                vals[f"ORD_SIZE_{key.upper()}_RHO"] = f"{value['rho']:.6f}"
                vals[f"ORD_SIZE_{key.upper()}_P"] = f"{value['p']:.6g}"
        vals["ORD_RMS_RADIUS"] = f"{ord_data['coordinate_radius']['unit_frobenius_rms_radius']:.6f}"
        vals["ORD_MEDIAN_DRIFT_OVER_RADIUS"] = f"{ord_data['coordinate_radius']['median_focal_drift_over_rms_radius']:.6f}"
        vals["ORD_JACCARD_NEGATIVE_COUNT"] = str(ord_data["jaccard_pcoa"]["negative_eigenvalue_count"])
        vals["ORD_JACCARD_MOST_NEGATIVE"] = f"{ord_data['jaccard_pcoa']['most_negative_eigenvalue']:.6f}"
        vals["ORD_JACCARD_LAMBDA1"] = f"{ord_data['jaccard_pcoa']['leading_positive_eigenvalues'][0]:.6f}"
        for clique in ord_data["exact_size_cliques"]:
            vals[f"ORD_CLIQUE_{clique['rows']}_MEDIAN"] = f"{clique['log_median']:.6f}"
            vals[f"ORD_CLIQUE_{clique['rows']}_IQR_LO"] = f"{clique['log_q25']:.6f}"
            vals[f"ORD_CLIQUE_{clique['rows']}_IQR_HI"] = f"{clique['log_q75']:.6f}"
        combined = ord_data["combined_exact_size_cliques"][0]
        vals["ORD_CLIQUE_8_10_MEDIAN"] = f"{combined['log_median']:.6f}"
        vals["ORD_CLIQUE_8_10_N"] = str(combined["n_papers"])

    if SIM.exists():
        sim = json.loads(SIM.read_text())
        vals.update(rep_parts(sim["H0_repeated"]["full_ratio"], "SIM_H0_A"))
        vals.update(rep_parts(sim["H0_repeated"]["whole_configuration_ratio"], "SIM_H0_B"))
        vals.update(rep_parts(sim["H0_repeated"]["collapsed_ratio"], "SIM_H0_C"))
        vals.update(rep_parts(sim["H0_repeated"]["paired_log_A_Bblock"], "SIM_H0_PAIR_LOG"))
        vals["SIM_H0_PAIR_POSITIVE_CORPORA"] = str(sim["H0_repeated"]["paired_log_A_Bblock_positive_corpora"])
        vals["SIM_H0_PAIR_MEAN_PAPER_POSITIVE_PCT"] = f"{sim['H0_repeated']['paired_log_A_Bblock_mean_paper_positive_pct']:.1f}"
        vals.update(rep_parts(sim["IID_rows"]["full_ratio"], "SIM_IID_A"))
        vals.update(rep_parts(sim["IID_rows"]["collapsed_ratio"], "SIM_IID_C"))
        vals.update(rep_parts(sim["H1_planted"]["full_ratio"], "SIM_H1_A"))
        vals.update(rep_parts(sim["H1_planted"]["whole_configuration_ratio"], "SIM_H1_B"))
        vals.update(rep_parts(sim["H1_planted"]["collapsed_ratio"], "SIM_H1_C"))
        vals.update(rep_parts(sim["H1_planted"]["paired_log_A_Bblock"], "SIM_H1_PAIR_LOG"))
        vals.update(rep_parts(sim["H1_planted"]["planted_collapsed_ratio"], "SIM_PLANTED"))
        vals["SIM_PLANTED_TOP1_PCT"] = f"{sim['H1_planted']['planted_top1_pct']:.1f}"
        vals["SIM_PLANTED_ABOVE_2X_PCT"] = f"{sim['H1_planted']['planted_above_2x_pct']:.1f}"

    if SIM_BLOCK100.exists():
        sim100 = json.loads(SIM_BLOCK100.read_text())
        vals["SIM_H0_B_100"] = f"{sim100['H0_repeated']['whole_configuration_ratio']['median']:.3f}"
        vals["SIM_H0_PAIR_LOG_100"] = f"{sim100['H0_repeated']['paired_log_A_Bblock']['median']:.3f}"
        vals["SIM_BLOCK_MAX_MEDIAN_SHIFT"] = f"{max(abs(sim100[s]['whole_configuration_ratio']['median'] - sim[s]['whole_configuration_ratio']['median']) for s in ('H0_repeated', 'H1_planted')):.4f}"
        vals["SIM_PAIR_LOG_MAX_MEDIAN_SHIFT"] = f"{abs(sim100['H0_repeated']['paired_log_A_Bblock']['median'] - sim['H0_repeated']['paired_log_A_Bblock']['median']):.4f}"

    if SIM_AC100.exists():
        sim_ac = json.loads(SIM_AC100.read_text())
        vals["SIM_AC_DRAWS"] = str(sim_ac["design"]["draws"])
        ac_shifts = {"A": [], "C": []}
        for scenario, prefix in (("H0_repeated", "SIM_H0"), ("H1_planted", "SIM_H1"), ("IID_rows", "SIM_IID")):
            for design in ("full_ratio", "collapsed_ratio"):
                key = "A" if design == "full_ratio" else "C"
                vals[f"{prefix}_{key}_100_MEDIAN"] = f"{sim_ac[scenario][design]['median']:.6f}"
                shift = abs(sim_ac[scenario][design]["median"] - sim[scenario][design]["median"])
                vals[f"{prefix}_{key}_MAX_MEDIAN_SHIFT"] = f"{shift:.6f}"
                ac_shifts[key].append(shift)
        vals["SIM_AC_MAX_A_MEDIAN_SHIFT"] = f"{max(ac_shifts['A']):.6f}"
        vals["SIM_AC_MAX_C_MEDIAN_SHIFT"] = f"{max(ac_shifts['C']):.6f}"
        vals["SIM_AC_MAX_MEDIAN_SHIFT"] = f"{max(ac_shifts['A'] + ac_shifts['C']):.6f}"
        pair_shifts = [
            abs(sim_ac[scenario]["paired_log_A_Bblock"]["median"] - sim[scenario]["paired_log_A_Bblock"]["median"])
            for scenario in ("H0_repeated", "H1_planted")
        ]
        vals["SIM_AC_MAX_PAIR_LOG_SHIFT"] = f"{max(pair_shifts):.6f}"

    if SIM_SPECTRA.exists():
        spectra = json.loads(SIM_SPECTRA.read_text())
        for scenario, prefix in (("coherent_single_configuration", "SPECTRA_COHERENT"), ("independent_rows", "SPECTRA_INDEPENDENT")):
            item = spectra["scenarios"][scenario]
            vals[f"{prefix}_LARGE_BLOCK_TOP2_FRACTION"] = f"{item['mean_top2_variance_fraction_from_12_16_row_blocks']:.6f}"
            for size in (2, 4, 6, 8, 12, 16):
                vals[f"{prefix}_N{size}_TOP2_ENERGY_FRACTION"] = f"{item['mean_top2_energy_fraction_by_size'][str(size)]:.6f}"
            for i, value in enumerate(item["mean_eigengaps"], start=1):
                vals[f"{prefix}_EIGENGAP{i}"] = f"{value:.6f}"

    for method, prefix in (
        ("primary_3d_pca", "BATCH_F3"),
        ("primary_jaccard_pcoa", "BATCH_PCOA"),
        ("primary_rms", "BATCH_RMS"),
        ("full_curated_2d_pca_100", "BATCH_FULL100"),
        ("full_curated_2d_pca_1000", "BATCH_FULL1000"),
    ):
        diagnostic = log_summary["batch_diagnostics"][method]["sets"]["all_bstudy_eligible"]
        abstudy = diagnostic["ABstudy"]
        gap = diagnostic["separate_median_gap"]
        vals[f"{prefix}_ABSTUDY_MEDIAN"] = f"{log_methods[method]['sets']['all_bstudy_eligible']['ABstudy']['log_median']:.3f}"
        vals[f"{prefix}_ABSTUDY_MIN"] = f"{abstudy['min']:.3f}"
        vals[f"{prefix}_ABSTUDY_MAX"] = f"{abstudy['max']:.3f}"
        vals[f"{prefix}_GAP_MIN"] = f"{gap['min']:.3f}"
        vals[f"{prefix}_GAP_MAX"] = f"{gap['max']:.3f}"
        if method == "full_curated_2d_pca_1000":
            vals["FULL_SHARED_BATCH_ABSTUDY_MIN"] = f"{abstudy['min']:.4f}"
            vals["FULL_SHARED_BATCH_ABSTUDY_MAX"] = f"{abstudy['max']:.4f}"
            vals["FULL_SHARED_BATCH_GAP_MIN"] = f"{gap['min']:.4f}"
            vals["FULL_SHARED_BATCH_GAP_MAX"] = f"{gap['max']:.4f}"

    if FIXED3D.exists():
        f3 = json.loads(FIXED3D.read_text())
        vals.update(parts(f3["designs"]["A"], "F3_A"))
        vals.update(parts(f3["designs"]["Bstudy"], "F3_STUDY"))
        vals.update(parts(f3["designs"]["Bblock"], "F3_BLOCK"))
        vals.update(parts(f3["contrasts"]["ABstudy"], "F3_ABSTUDY"))
        vals.update(parts(f3["contrasts"]["ABblock"], "F3_ABBLOCK"))
        vals.update(parts(f3["subgroups"]["single"]["contrasts"]["ABstudy"], "F3_ABSTUDY_SINGLE"))
        f3_all = log_methods.get("primary_3d_pca_1000", log_methods["primary_3d_pca"])["sets"]["all_bstudy_eligible"]
        vals.update(log_parts(f3_all["ABstudy"], "F3_ABSTUDY_LOG"))
        vals.update(log_parts(f3_all["ABblock"], "F3_ABBLOCK_LOG"))

    full_shared = log_methods["full_curated_2d_pca_1000"]["sets"]["all_bstudy_eligible"]
    vals.update(log_parts(full_shared["ABstudy"], "FULL_SHARED_ABSTUDY_LOG"))
    vals.update(log_parts(full_shared["ABblock"], "FULL_SHARED_ABBLOCK_LOG"))
    vals["FULL_SHARED_N"] = str(full_shared["ABstudy"]["n"])

    for method, prefix in (
        (canonical_method, "PRIMARY_DONOR_POOL"),
        ("full_curated_2d_pca_1000", "FULL_DONOR_POOL"),
    ):
        dp = log_methods[method]["donor_pool_contrast"]["all_bstudy_eligible"]
        vals[f"{prefix}_PAIRED_MEDIAN"] = f"{dp['median']:.4f}"
        vals[f"{prefix}_PAIRED_MEAN"] = f"{dp['mean']:.4f}"
        vals[f"{prefix}_PAIRED_IQR_LO"] = f"{dp['iqr_lo']:.4f}"
        vals[f"{prefix}_PAIRED_IQR_HI"] = f"{dp['iqr_hi']:.4f}"
        vals[f"{prefix}_PAIRED_POSITIVE_N"] = str(dp["positive_n"])
        vals[f"{prefix}_PAIRED_NEGATIVE_N"] = str(dp["negative_n"])
        vals[f"{prefix}_PAIRED_ZERO_N"] = str(dp["zero_n"])
        vals[f"{prefix}_PAIRED_N"] = str(dp["n"])
        ni = log_methods[method]["nonidentical_pool_contrast"]["all_bstudy_eligible"]
        vals[f"{prefix}_NONIDENTICAL_POOL_N"] = str(ni["pool_difference_n"])
        vals[f"{prefix}_NONIDENTICAL_POOL_MEDIAN"] = f"{ni['median']:.4f}"
        vals[f"{prefix}_NONIDENTICAL_POOL_IQR_LO"] = f"{ni['iqr_lo']:.4f}"
        vals[f"{prefix}_NONIDENTICAL_POOL_IQR_HI"] = f"{ni['iqr_hi']:.4f}"
        vals[f"{prefix}_NONIDENTICAL_POOL_NONZERO_MEDIAN"] = f"{ni['nonzero_median']:.4f}"

    for contrast, prefix in (("ABstudy", "ABSTUDY"), ("ABblock", "ABBLOCK")):
        vals.update(log_parts(log_summary["primary_two_level_log"][contrast], f"{prefix}_LOG_TWO_LEVEL"))
        vals[f"{prefix}_LOG_TWO_LEVEL_POSITIVE_BOOT_N"] = vals[f"{prefix}_LOG_TWO_LEVEL_POSITIVE_N"]
        vals[f"{prefix}_LOG_TWO_LEVEL_POS_BOOT_PCT"] = vals[f"{prefix}_LOG_TWO_LEVEL_POS_PCT"]
        vals[f"{prefix}_LOG_TWO_LEVEL_IQR_UNIT"] = "bootstrap_replicates"
        vals[f"{prefix}_LOG_TWO_LEVEL_BOOT_N"] = str(
            log_summary["bootstrap"]["two_level"]["n_boot"]
        )

    convergence_sets = log_summary["primary_100_vs_500"]["sets"]
    for log_set, label in (
        ("all_bstudy_eligible", "ALL"),
        ("rows_2_5", "BLOCK_2_5"),
        ("rows_6_10", "BLOCK_6_10"),
        ("rows_11_plus", "BLOCK_11_PLUS"),
        ("rows_12_exact", "BLOCK_12_EXACT"),
        ("rows_18_exact", "BLOCK_18_EXACT"),
    ):
        for contrast, contrast_prefix in (("ABstudy", "ABSTUDY"), ("ABblock", "ABBLOCK")):
            comparison = convergence_sets[log_set][contrast]
            prefix = f"{contrast_prefix}_LOG_{label}"
            vals[prefix + "_500"] = (
                "NA" if comparison["log_median_500"] is None
                else f"{comparison['log_median_500']:.4f}"
            )
            vals[prefix + "_DELTA_500_MINUS_100"] = (
                "NA" if comparison["delta_log_median_500_minus_100"] is None
                else f"{comparison['delta_log_median_500_minus_100']:.4f}"
            )
            vals[prefix + "_POS_PCT_500"] = (
                "NA" if comparison["positive_fraction_500"] is None
                else f"{100 * comparison['positive_fraction_500']:.1f}"
            )

    comparison_block = log_summary["primary_100_vs_500"].get("comparison", {})
    for pair_key in ("100_vs_1000", "500_vs_1000"):
        if pair_key not in comparison_block:
            continue
        pair_sets = comparison_block[pair_key]["sets"]
        for log_set, label in (
            ("all_bstudy_eligible", "ALL"),
            ("rows_2_5", "BLOCK_2_5"),
            ("rows_6_10", "BLOCK_6_10"),
            ("rows_11_plus", "BLOCK_11_PLUS"),
            ("rows_12_exact", "BLOCK_12_EXACT"),
            ("rows_18_exact", "BLOCK_18_EXACT"),
        ):
            for contrast, contrast_prefix in (("ABstudy", "ABSTUDY"), ("ABblock", "ABBLOCK")):
                values = pair_sets[log_set][contrast]
                prefix = f"{contrast_prefix}_LOG_{label}_{pair_key}"
                vals[prefix + "_MEDIAN_EXTENDED"] = (
                    "NA" if values["log_median_extended"] is None
                    else f"{values['log_median_extended']:.4f}"
                )
                vals[prefix + "_DELTA"] = (
                    "NA" if values["delta_log_median"] is None
                    else f"{values['delta_log_median']:.4f}"
                )
                vals[prefix + "_MEDIAN_ABS_SHIFT"] = (
                    "NA" if values["median_absolute_per_paper_shift"] is None
                    else f"{values['median_absolute_per_paper_shift']:.4f}"
                )
                vals[prefix + "_MAX_ABS_SHIFT"] = (
                    "NA" if values["maximum_absolute_per_paper_shift"] is None
                    else f"{values['maximum_absolute_per_paper_shift']:.4f}"
                )
                vals[prefix + "_POS_PCT_EXTENDED"] = (
                    "NA" if not values["n"]
                    else f"{100 * values['positive_n_extended'] / values['n']:.1f}"
                )

    mixed_path = ROOT / "results" / "post_audit" / "simulation_mixed.json"
    if mixed_path.exists():
        mixed = json.loads(mixed_path.read_text())
        for scenario, prefix in (
            ("coherent_single_configuration", "SIMMIX_COHERENT"),
            ("independent_rows", "SIMMIX_INDEPENDENT"),
            ("multi_configuration", "SIMMIX_MULTI"),
        ):
            by_size = mixed["scenarios"][scenario]["summary"]["by_block_size"]
            for size, values in by_size.items():
                vals[f"{prefix}_N{size}_MEDIAN"] = f"{values['paired_log_median_of_corpora']:.4f}"
                vals[f"{prefix}_N{size}_LO"] = f"{values['paired_log_q025']:.4f}"
                vals[f"{prefix}_N{size}_HI"] = f"{values['paired_log_q975']:.4f}"
                vals[f"{prefix}_N{size}_POSITIVE_CORPORA"] = str(values["positive_corpora"])

    ranking_path = ROOT / "results" / "unit_revision_fixed" / "ranking_summary.json"
    if ranking_path.exists():
        ranking = json.loads(ranking_path.read_text())["overall"]
        vals["RANK_ABSTUDY_SPEARMAN"] = f"{ranking['spearman_A_Bstudy']:.4f}"
        vals["RANK_ABSTUDY_TOP5_OVERLAP"] = str(ranking["top5_overlap"])
        vals["RANK_ABSTUDY_TOP10_OVERLAP"] = str(ranking["top10_overlap"])
        vals["RANK_ABSTUDY_TOP15_OVERLAP"] = str(ranking["top15_overlap"])

    # Preserve historical percentage keys and add explicit unit aliases.
    for key in list(vals):
        if key.endswith("_POS"):
            vals[key + "_PCT"] = vals[key]

    out = ROOT / "results" / "unit_revision_fixed" / "manuscript_values.json"
    out.write_text(json.dumps(vals, indent=2) + "\n")
    print(f"wrote {out}")
    for k in sorted(vals):
        print(f"{k}={vals[k]}")


if __name__ == "__main__":
    main()
