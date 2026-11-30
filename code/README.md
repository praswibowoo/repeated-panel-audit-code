# Code map

Release candidate: `v1.15.0-2026-11-30`. Run scripts from the repository root.

## Current primary analyses

The default corpus is the audited proof-of-concept primary matrix: 87 papers,
555 reporting rows, 93 within-study configurations, 81 single-configuration papers, and
42 populated parameters. Multi-configuration papers remain background only.
All current fixed audits use `R_s^k = delta_block,s^k / median(delta_control,s^k)`;
the primary reporting contrast is `L_s^ABstudy = log(R_s^A/R_s^Bstudy)`.
A and C are Monte Carlo controls; Bstudy and Bblock are exhaustive. Design H is
removed from current code and outputs.

| Script | Purpose | Output |
|---|---|---|
| `build_primary_corpus.py` | Rebuild primary matrix, manifest, exclusions, and coder-concordance summary | `data/coverage_matrix_primary.csv`, `data/primary_corpus_summary.json` |
| `audit_correction_impact.py` | Reverse approved corrections and quantify full-curated and primary-specific configuration/status/donor impact | `data/duplicate_pair_correction_impact_audit.json` |
| `unit_revision_fixed.py` | Primary/full-curated fixed-set PCA and 3-D/RMS sensitivities; A/B/C Monte Carlo, exhaustive Bstudy/Bblock, nested-pool diagnostics, strata, ratio-of-medians contrasts | `results/unit_revision_fixed/convergence_1000.json`, `sensitivity_full_curated_1000.json`, `fixed3d_contrast_1000.json`, `rms_sensitivity_1000.json` |
| `fixed3d_sensitivity.py` | 100-draw 3-D PCA convergence baseline; canonical 1,000-draw run uses `unit_revision_fixed.py --dims 3` | `results/unit_revision_fixed/fixed3d_contrast.json`, `fixed3d_contrast_1000.json` |
| `rms_fixed_sensitivity.py` | 100-draw RMS convergence baseline; canonical 1,000-draw run uses `unit_revision_fixed.py --drift-summary rms` | `results/unit_revision_fixed/rms_sensitivity.json`, `rms_sensitivity_1000.json` |
| `control_balance_fixed.py` | Primary Bstudy/Bblock balance, donor composition, and missing-donor summary | `results/unit_revision_fixed/control_balance.json` |
| `pcoa_fixed.py` | Primary fixed-set 2-D Jaccard PCoA with exhaustive Bstudy/Bblock; 100- and 1,000-draw outputs | `results/unit_revision_fixed/pcoa_contrast.json`, `pcoa_contrast_1000.json` |
| `simulation_fixed.py` | Fixed \(n_s=8\) synthetic benchmarks with frozen legacy corpora, independent per-paper A/C streams, 30-draw canonical output, and 100-draw Bblock/A/C convergence outputs | `results/post_audit/simulation_fixed.json`, `simulation_fixed_100bblock.json`, `simulation_fixed_100ac.json` |
| `simulation_mixed.py` | Mixed-block-size coherent A–Bstudy, independent-row A–Bpaper, and multi-configuration A–Bblock mechanism benchmarks, with 30/100-draw stability outputs | `results/post_audit/simulation_mixed.json`, `simulation_mixed_100draw.json` |
| `summarize_rankings.py` | A–Bstudy rank correlation, top-k overlap, and per-paper rank changes | `results/unit_revision_fixed/ranking_summary.json`, `ranking_by_paper.csv` |
| `summarize_log_contrasts.py` | Derive log control ratios, conditional/two-level ranges, exact paired and non-identical-pool contrasts, sign transitions/case diagnostics, sensitivity batch diagnostics, and convergence comparisons without rerunning analyses | `results/unit_revision_fixed/log_contrast_summary.json`, `log_contrast_summary.csv` |
| `summarize_absolute_drifts.py` | Summarize absolute focal-block and control median drifts by design and stratum | `results/unit_revision_fixed/absolute_drift_summary.json`, `absolute_drift_summary.csv` |
| `summarize_ordination_diagnostics.py` | Reproduce primary PCA/Jaccard spectra, size correlations, centroid distances, normalized radius, and exact-size cliques | `results/unit_revision_fixed/ordination_diagnostics.json` |
| `summarize_simulation_spectra.py` | Reproduce mixed-scenario spectral contribution and retained-plane energy diagnostics | `results/post_audit/simulation_spectral_diagnostics.json` |
| `render_fixed_values.py` | Render rounded values from current deposited JSONs | `results/unit_revision_fixed/manuscript_values.json` |
| `make_fig_paired_contrast.py` | Primary paired-contrast figure | `figures/fig_paired_contrast.pdf` |
| `make_fig_mixed_simulation.py` | Mixed-block-size simulation figure | `figures/fig_mixed_simulation.pdf` |
| `make_fig_prisma.py` | Corpus provenance through the primary set | `figures/figS1_prisma_flow.pdf` |
| `export_strata.py` | Flat exploratory-stratum and donor-pool exports, including shared-Bstudy-set A medians | `results/unit_revision_fixed/strata_sensitivity.csv`, `donor_pool_by_focal.csv` |
| `compare_convergence.py` | Compare 100- and 500-draw outputs | `results/unit_revision_fixed/convergence_100_vs_500.json` |
| `verify_package.py` | File inventory, corpus/loader checks, and numerical self-check | console |
| `check_release_consistency.py` | Standalone release/canonical/CSV checks plus optional manuscript-tree audit | console |

## Full-curated sensitivity

`data/coverage_matrix.csv` remains the full 117-paper / 716-row sensitivity
corpus. It is not the default primary corpus.

```bash
python3 code/unit_revision_fixed.py --draws 100 \
  --matrix data/coverage_matrix.csv \
  --out results/unit_revision_fixed/sensitivity_full_curated.json
```

## Current reproduction sequence

```bash
python3 code/build_primary_corpus.py
python3 code/audit_correction_impact.py
python3 code/unit_revision_fixed.py --draws 1000 --out results/unit_revision_fixed/convergence_1000.json
python3 code/unit_revision_fixed.py --draws 1000 --matrix data/coverage_matrix.csv --out results/unit_revision_fixed/sensitivity_full_curated_1000.json
python3 code/unit_revision_fixed.py --draws 1000 --dims 3 --out results/unit_revision_fixed/fixed3d_contrast_1000.json
python3 code/pcoa_fixed.py --draws 1000 --out results/unit_revision_fixed/pcoa_contrast_1000.json
python3 code/unit_revision_fixed.py --draws 1000 --drift-summary rms --out results/unit_revision_fixed/rms_sensitivity_1000.json
python3 code/control_balance_fixed.py
python3 code/simulation_fixed.py --replicates 100
python3 code/simulation_fixed.py --replicates 100 --bblock-draws 100 --out results/post_audit/simulation_fixed_100bblock.json
python3 code/simulation_fixed.py --replicates 100 --ac-draws 100 --bblock-draws 30 --out results/post_audit/simulation_fixed_100ac.json
python3 code/simulation_mixed.py --replicates 100 --draws 30
python3 code/simulation_mixed.py --replicates 100 --draws 100 --out results/post_audit/simulation_mixed_100draw.json
python3 code/summarize_log_contrasts.py
python3 code/summarize_absolute_drifts.py
python3 code/summarize_ordination_diagnostics.py
python3 code/summarize_simulation_spectra.py --replicates 100
python3 code/summarize_rankings.py
python3 code/render_fixed_values.py
python3 code/make_fig_paired_contrast.py
python3 code/make_fig_mixed_simulation.py
python3 code/export_strata.py
python3 code/check_release_consistency.py
python3 code/verify_package.py
```

`python3 code/run_all.py --list` includes `primarycorpus`, `fixed`, and
`fixedfull` steps. The 100- and 500-draw convergence runs are intentionally separate.
`check_release_consistency.py` runs code-only checks in an isolated clone; pass
`--manuscript-root PATH` (optionally with `--require-manuscript`) for the two-repository audit.

## Legacy provenance

The following remain deposited for provenance only and are not current primary
outputs: `results/unit_revision/`, `results/unit_revision_fixed/sensitivity_no_B208.json`,
`results/unit_revision_fixed/sensitivity_no_unsure_substitutes.json`, and own-row
scripts/results listed below. Legacy files may use the full curated corpus,
median-of-ratios, sampled Bblock, or Design H.

## Supporting and archived analyses

| Script | Purpose |
|---|---|
| `water_only_check.py` | Legacy water-only own-row sensitivity |
| `ca_sensitivity.py` | Legacy correspondence-analysis own-row sensitivity |
| `dimension_sweep.py` | Legacy own-row 2–5 component sweep |
| `procrustes_holdout.py` | Legacy own-row held-out alignment sensitivity |
| `revision/hamming_audit.py` | Legacy near-duplicate Hamming sensitivity |
| `panel_decomposition.py` | Archived fit/control decomposition and density-matched audit |
| `simulation_validation.py` | Archived own-row synthetic benchmark |
| `simulation_iid_null.py` | Archived own-row independent-row benchmark |
| `balance_diagnostics.py` | Archived own-row balance summary |
| `refresh_release_hashes.py` | Regenerate `MANIFEST.json` and `SHA256SUMS` for the current release |

Manuscript-specific LaTeX/package checks remain in the editable manuscript source tree and are not required to reproduce the analysis outputs in this repository.
