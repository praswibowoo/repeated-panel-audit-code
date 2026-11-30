#!/usr/bin/env python3
"""run_all.py — one command for the whole package.

Examples
--------
    python3 code/run_all.py                  # every analysis (~45 minutes)
    python3 code/run_all.py --quick          # fast check (~2 minutes)
    python3 code/run_all.py --only panel,pc2
    python3 code/run_all.py --list

Each analysis writes its summary under ``results/`` or the deposited reproducibility
folder. The final steps run the manuscript/number checks when available, the
release-consistency check, and the package self-check.

The long steps are the synthetic validation (~6 min), the multi-configuration
sensitivity (~12 min, which runs the synthetic validation twice), the
multi-configuration stress test (~4 min), the upper-bound perturbation (~6 min),
the coherence control (~1 min), the three-set 3-D models (~7 min), and the tail
checks (~2 min).  ``--quick`` runs the synthetic validation with two replicates
and skips the multi-configuration, perturbation, coherence, 3-D, and tail steps,
so it does not overwrite their published summaries.
"""
from __future__ import annotations

import argparse
import importlib
import importlib.util
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "code"))

STEPS: dict[str, tuple[str, str, str]] = {
    "primarycorpus": ("build_primary_corpus", "build eligibility-qualified 87-paper primary corpus", "~2 s"),
    "correctionimpact": ("audit_correction_impact", "audit approved cell-correction impact", "~2 s"),
    "fixed": ("unit_revision_fixed", "primary fixed-evaluation ratio-of-medians audit", "~10 min"),
    "fixedfull": ("unit_revision_fixed", "full-curated 117-paper sensitivity audit", "~12 min"),
    "fixed3d": ("fixed3d_sensitivity", "fixed-evaluation 3-D PCA sensitivity", "~10 min"),
    "fixed3d1000": ("unit_revision_fixed", "1,000-draw fixed-evaluation 3-D PCA sensitivity", "~100 min"),
    "rmsfixed": ("rms_fixed_sensitivity", "fixed-evaluation RMS drift sensitivity", "~8 min"),
    "rms1000": ("unit_revision_fixed", "1,000-draw fixed-evaluation RMS sensitivity", "~80 min"),
    "balancefixed": ("control_balance_fixed", "fixed-control balance and donor availability", "~2 s"),
    "pcoafixed": ("pcoa_fixed", "fixed-evaluation Jaccard PCoA sensitivity", "~35 min"),
    "pcoa1000": ("pcoa_fixed", "1,000-draw fixed-evaluation Jaccard PCoA sensitivity", "~6 h"),
    "figfixed": ("make_fig_paired_contrast", "fixed-evaluation primary figure", "~2 s"),
    "figmixed": ("make_fig_mixed_simulation", "mixed-block-size simulation figure", "~2 s"),
    "figprisma": ("make_fig_prisma", "corpus provenance figure", "~2 s"),
    "convergence1000": ("unit_revision_fixed", "1,000-draw canonical primary run", "~100 min"),
    "fullcurated1000": ("unit_revision_fixed", "1,000-draw canonical full-curated run", "~120 min"),
    "convergence500": ("unit_revision_fixed", "500-draw convergence run", "~50 min"),
    "strataexport": ("export_strata", "flat stratum and donor-pool exports", "~2 s"),
    "convergencecompare": ("compare_convergence", "100-versus-500 draw comparison", "~2 s"),
    "logsummary": ("summarize_log_contrasts", "derive log control-ratio summaries", "~5 s"),
    "absdrift": ("summarize_absolute_drifts", "summarize absolute block and control drifts", "~2 s"),
    "ordination": ("summarize_ordination_diagnostics", "primary PCA/Jaccard spectra, size, radius, and clique diagnostics", "~2 s"),
    "simspectra": ("summarize_simulation_spectra", "mixed-scenario spectral contribution and retained-plane diagnostics", "~5 s"),
    "dupaudit": ("duplicate_pair_audit", "verify frozen duplicate-pair audit frame", "~2 s"),
    "adjudicationprep": ("prepare_duplicate_adjudication", "prepare blind human-adjudication workbooks", "~3 s"),
    "types": ("build_matrix_types", "matrix-type map for the coverage rows", "~2 s"),
    "water": ("water_only_check", "water-only counts and audit", "~30 s"),
    "typesens": ("matrix_type_sensitivity", "summary-row exclusion sensitivity", "~1 min"),
    "panel": ("panel_decomposition", "2x2 decomposition and density control", "~4 min"),
    "evalset": ("evaluation_set_diagnostic", "common evaluation-set size diagnostic", "~1 min"),
    "weighted": ("weighted_matched_summary", "weight-matched control summary", "~10 s"),
    "pc2": ("pc2_density_check", "PC2 density-matched class check", "~15 s"),
    "core": ("core_revision_checks", "coarsened control and exact-subset CIs", "~60 s"),
    "allpaper": ("all_paper_audit", "all-paper 730/122 audit", "~2 min"),
    "simulation": ("simulation_validation", "legacy own-row synthetic validation", "~6 min"),
    "simfixed": ("simulation_fixed", "fixed-set clustered and independent-row benchmarks", "~25 min"),
    "simfixed100bblock": ("simulation_fixed", "fixed-set Bblock 100-draw convergence check", "~60 min"),
    "simfixed100ac": ("simulation_fixed", "fixed-set A/C 100-draw nested convergence check", "~60 min"),
    "simmixed": ("simulation_mixed", "mixed-block-size mechanism benchmarks", "~90 min"),
    "simmixed100": ("simulation_mixed", "100-draw mixed-block-size stability check", "~4 h"),
    "rankings": ("summarize_rankings", "A-versus-Bstudy ranking diagnostics", "~2 s"),
    "renderfixed": ("render_fixed_values", "render rounded manuscript values", "~2 s"),
    "iidnull": ("simulation_iid_null", "legacy own-row independent-row null", "~6 min"),
    "multiconfig": ("multiconfig_sensitivity", "1% and 5% within-study flips", "~12 min"),
    "perturb": ("perturbation_upper", "upper-bound extraction perturbation", "~2 min"),
    "pertclust": ("perturbation_clustered", "study-clustered extraction perturbation", "~5 min"),
    "pertdir": ("perturbation_direction", "direction-resolved extraction perturbation", "~5 min"),
    "coherence": ("coherence_control", "nearest-Hamming donor control", "~1 min"),
    "threed": ("three_d_models", "three-component models for the three coverage sets", "~7 min"),
    "tail": ("supplementary_checks", "Hamming, tail, subgroup, and study-level checks", "~2 min"),
    "balance": ("balance_diagnostics", "legacy balance diagnostics", "~5 s"),
    "flagged": ("flagged_studies", "legacy flagged-study descriptors", "~5 s"),
    "tailperm": ("tail_permutation", "independent label permutation null for the collapsed ratio", "~3 min"),
    "tailglobal": ("tail_global_test", "global permutation Cramér--von Mises test (LOO)", "~8 min"),
    "q95corpus": ("q95_corpus", "corpus exceedance at the permutation q95", "~5 s"),
    "leverage": ("leverage_check", "leverage correlations and log models", "~10 s"),
    "q95cal": ("q95_calibration", "synthetic flag rates at >2 and q95", "~6 min"),
    "holdout": ("procrustes_holdout", "held-out Procrustes sensitivity", "~1 min"),
    "dimsweep": ("dimension_sweep", "2--5 component sweep", "~1 min"),
    "ca": ("ca_sensitivity", "correspondence-analysis sensitivity", "~1 min"),
    "cmnull": ("q95_count_matched", "count-matched null for a 3-configuration study", "~3 min"),
    "pcurve": ("q95_power_curve", "power curve for the single-configuration flag", "~10 min"),
    "leave": ("leave_flagged_out", "leave-six-out venue sensitivity", "~15 s"),
    "flagcis": ("flagged_study_cis", "matched-draw CIs for flagged studies", "~5 s"),
    "table": ("table_checks", "legacy table-level summaries", "~10 s"),
    "rebuild": ("rebuild_events", "regenerate the primary event tables from the matrix", "~20 s"),
    "check": ("check_ees", "manuscript and number checks", "~5 s"),
    "consistency": ("check_release_consistency", "release and canonical-value consistency check", "~2 s"),
    "verify": ("verify_package", "package self-check", "~10 s"),
}

ORDER = ["primarycorpus", "correctionimpact", "fixed", "fixedfull", "fixed3d", "fixed3d1000", "rmsfixed", "rms1000", "balancefixed", "pcoafixed", "pcoa1000", "figfixed", "figprisma", "convergence1000", "fullcurated1000", "convergence500", "strataexport", "convergencecompare", "logsummary", "absdrift", "ordination", "simspectra", "dupaudit", "adjudicationprep", "types", "water", "typesens", "panel", "evalset", "weighted", "pc2", "core", "allpaper", "simulation", "simfixed", "simfixed100bblock", "simfixed100ac", "simmixed", "simmixed100", "figmixed", "rankings", "renderfixed",
         "multiconfig", "iidnull", "perturb", "pertclust", "pertdir", "coherence", "threed",
         "tail", "balance", "flagged", "tailperm", "tailglobal", "q95corpus", "leverage", "q95cal", "holdout",
         "dimsweep", "ca", "cmnull", "pcurve", "leave", "flagcis", "table", "rebuild", "check", "consistency", "verify"]


def run_step(name: str) -> None:
    module_name, title, estimate = STEPS[name]
    print(f"\n== {name}: {title} ({estimate}) ==", flush=True)
    started = time.time()
    module = importlib.import_module(module_name)
    saved_argv = sys.argv
    try:
        sys.argv = [saved_argv[0]]  # keep child parsers from seeing run_all flags
        if name == "fixedfull":
            sys.argv += [
                "--matrix", os.path.join(ROOT, "data", "coverage_matrix.csv"),
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed",
                    "sensitivity_full_curated.json",
                ),
            ]
        elif name == "convergence1000":
            sys.argv += [
                "--draws", "1000",
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed",
                    "convergence_1000.json",
                ),
            ]
        elif name == "simfixed100bblock":
            sys.argv += [
                "--replicates", "100", "--bblock-draws", "100",
                "--out", os.path.join(
                    ROOT, "results", "post_audit", "simulation_fixed_100bblock.json"
                ),
            ]
        elif name == "simfixed100ac":
            sys.argv += [
                "--replicates", "100", "--ac-draws", "100", "--bblock-draws", "30",
                "--out", os.path.join(
                    ROOT, "results", "post_audit", "simulation_fixed_100ac.json"
                ),
            ]
        elif name == "simmixed100":
            sys.argv += [
                "--replicates", "100", "--draws", "100",
                "--out", os.path.join(
                    ROOT, "results", "post_audit", "simulation_mixed_100draw.json"
                ),
            ]
        elif name == "pcoa1000":
            sys.argv += [
                "--draws", "1000",
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed", "pcoa_contrast_1000.json"
                ),
            ]
        elif name == "fixed3d1000":
            sys.argv += [
                "--draws", "1000", "--dims", "3",
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed", "fixed3d_contrast_1000.json"
                ),
            ]
        elif name == "rms1000":
            sys.argv += [
                "--draws", "1000", "--drift-summary", "rms",
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed", "rms_sensitivity_1000.json"
                ),
            ]
        elif name == "fullcurated1000":
            sys.argv += [
                "--draws", "1000",
                "--matrix", os.path.join(ROOT, "data", "coverage_matrix.csv"),
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed",
                    "sensitivity_full_curated_1000.json",
                ),
            ]
        elif name == "convergence500":
            sys.argv += [
                "--draws", "500",
                "--out", os.path.join(
                    ROOT, "results", "unit_revision_fixed",
                    "convergence_500.json",
                ),
            ]
        result = module.run() if name in {"fixed3d", "rmsfixed"} else module.main()
    finally:
        sys.argv = saved_argv
    if name in {"check", "consistency"} and result not in (None, 0):
        raise SystemExit(result)
    print(f"-- {name} done in {time.time() - started:.1f}s", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the P2 reproducibility package.")
    parser.add_argument("--only", help="comma-separated step names (see --list)")
    parser.add_argument("--quick", action="store_true",
                        help="two simulation replicates; skips the multi-configuration, coherence, 3-D, and tail steps")
    parser.add_argument("--list", action="store_true", help="show steps and exit")
    args = parser.parse_args()

    if args.list:
        for name in ORDER:
            _, title, estimate = STEPS[name]
            print(f"{name:12s} {estimate:8s} {title}")
        return 0

    if args.only:
        selected = [s.strip() for s in args.only.split(",") if s.strip()]
        unknown = [s for s in selected if s not in STEPS]
        if unknown:
            parser.error(f"unknown step(s): {', '.join(unknown)}")
        # keep the canonical order regardless of how the user listed them
        order = [s for s in ORDER if s in selected]
    elif args.quick:
        order = ["dupaudit", "adjudicationprep", "types", "panel", "pc2", "core", "allpaper", "simulation", "check", "consistency", "verify"]
    else:
        order = list(ORDER)

    # The manuscript checks (check_ees/check_numbers) live only in the
    # manuscript package, not in the standalone check repository.
    missing = [s for s in order if importlib.util.find_spec(STEPS[s][0]) is None]
    if missing:
        print(f"skipping unavailable step(s): {', '.join(missing)}", flush=True)
        order = [s for s in order if s not in missing]

    if args.quick:
        if "multiconfig" in order:
            parser.error("--quick and multiconfig cannot be combined: the "
                         "multi-configuration step would overwrite the published summary")
        os.environ["SIM_REPS"] = "2"
        os.environ["SIM_OUT"] = "simulation_validation_quick.json"

    started = time.time()
    for name in order:
        run_step(name)
    print(f"\nall done in {time.time() - started:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
