# Data provenance — manuscript map

**Manuscript:** *Row-count versus whole-paper controls for repeated binary coverage blocks*

**Release candidate:** `v1.15.0-2026-11-30`.

This file maps manuscript items to current code and deposited outputs. Legacy files are identified explicitly and are not current primary evidence.

## Main manuscript

| Item | Content | Primary scripts / files |
|---|---|---|
| Table 1 | Audited proof-of-concept primary corpus and full-curated sensitivity corpus | `code/build_primary_corpus.py`, `data/coverage_matrix_primary.csv`, `data/primary_corpus_summary.json`, `data/coverage_matrix.csv` |
| Table 2 | Co-primary log control ratio `log(R_A/R_Bstudy)` and secondary raw A−Bstudy difference by focal-row stratum | `code/summarize_log_contrasts.py`, `results/unit_revision_fixed/convergence_1000.json`, `results/unit_revision_fixed/log_contrast_summary.json`, `results/unit_revision_fixed/log_contrast_summary.csv`, `results/unit_revision_fixed/strata_sensitivity.csv` |
| Table 3 | Three-factor framework: fit weighting × deletion unit × donor-sampling distribution | Current Table 2 and SI Tables S2–S5 |
| Fig. 1 | A versus exhaustive Bstudy on 74 eligible papers; primary log control ratio by focal-row count, exact 12-row median, and one-donor 18-row annotations | `code/make_fig_paired_contrast.py`, `results/unit_revision_fixed/convergence_1000.json` |
| Fig. 2 | Mixed-block-size mechanism benchmark across coherent, independent-row, and multi-configuration scenarios | `code/simulation_mixed.py`, `code/make_fig_mixed_simulation.py`, `results/post_audit/simulation_mixed.json` |
| Ranking analysis | A versus Bstudy rank correlation, top-k overlap, and per-paper rank changes | `code/summarize_rankings.py`, `results/unit_revision_fixed/ranking_summary.json`, `ranking_by_paper.csv` |

## Supplementary information

| SI item | Content | Primary scripts / files |
|---|---|---|
| Figure S1 | Provenance through the 87-paper primary corpus | `code/make_fig_prisma.py`, `data/primary_corpus_summary.json` |
| Table S1 | Eligibility, exclusions, verification, and coder concordance | `code/build_primary_corpus.py`, `data/corpus_manifest_audit.csv`, `data/primary_corpus_exclusions.csv`, `data/primary_corpus_summary.json` |
| Table S2/S2b | Fixed designs, primary log and secondary raw contrasts, donor availability, pool sizes, two-level sensitivity, absolute drift summaries, and upper-tail eligibility/drifts | `code/unit_revision_fixed.py`, `code/summarize_log_contrasts.py`, `code/summarize_absolute_drifts.py`, `results/unit_revision_fixed/convergence_1000.json`, `results/unit_revision_fixed/log_contrast_summary.json`, `results/unit_revision_fixed/absolute_drift_summary.json` |
| Table S3 | Bstudy/Bblock balance and donor composition | `code/control_balance_fixed.py`, `results/unit_revision_fixed/control_balance.json` |
| Table S4 | Mixed-block-size mechanism benchmark, 30-versus-100-draw stability check, fixed \(n_s=8\) secondary benchmark with Bblock convergence, and spectral diagnostics | `code/simulation_mixed.py`, `results/post_audit/simulation_mixed.json`, `simulation_mixed_100draw.json`, `code/simulation_fixed.py`, `results/post_audit/simulation_fixed.json`, `simulation_fixed_100bblock.json`, `simulation_fixed_100ac.json`, `code/summarize_simulation_spectra.py`, `results/post_audit/simulation_spectral_diagnostics.json` |
| Table S5 | Canonical 1,000-draw 3-D PCA, Jaccard PCoA, and RMS sensitivities in primary-log and secondary-raw panels | `code/unit_revision_fixed.py`, `code/pcoa_fixed.py`, `code/summarize_log_contrasts.py`, `results/unit_revision_fixed/fixed3d_contrast_1000.json`, `pcoa_contrast_1000.json`, `rms_sensitivity_1000.json`, `log_contrast_summary.json` |
| Table S6 | Full-curated corpus sensitivity, exact paired donor-pool contrast, non-identical-pool subset, sensitivity batch diagnostics, and draw convergence | `results/unit_revision_fixed/sensitivity_full_curated_1000.json`, `results/unit_revision_fixed/sensitivity_full_curated.json`, `results/unit_revision_fixed/convergence_1000.json`, `results/unit_revision_fixed/convergence_100_vs_500.json`, `code/summarize_log_contrasts.py`, `results/unit_revision_fixed/log_contrast_summary.json` |
| Table S7 | Parameter dictionary and scenario-coding rules | `data/parameter_dictionary.csv`, `docs/scenario_coding_rules.md`, `docs/primary_corpus.md` |

## Current corpus and estimator facts

- Primary corpus: 87 papers, 555 rows, 93 configurations; 81 single-configuration focal papers and six background multi-configuration papers.
- Full-curated sensitivity corpus: 117 papers, 716 rows, 145 configurations.
- Both loaders drop all-zero `SAR` and `Al (µg/L)` columns, retain 42 active parameters, and recompute `rho` over active columns.
- Estimator: `R_s^k = delta_block,s^k / median(delta_control,s^k)`; the primary control-only contrast is `L_s^ABstudy = log(R_s^A/R_s^Bstudy)`.
- A and C use 1,000 canonical Monte Carlo draws; 100 and 500 draws are convergence checks. Bstudy and Bblock enumerate complete donor pools.
- On the shared 74-paper primary set, every Bstudy donor pool is nested within Bblock.
- The primary two-level log bootstrap resamples papers and stored A control drifts; exhaustive Bstudy/Bblock medians remain fixed within paper resamples.
- Primary focal claims use single-configuration papers only. Multi-configuration papers are background. Design H is removed.
- The log control ratio `log(R_A/R_Bstudy)` is primary; raw A−Bstudy difference is secondary. The Bblock log contrast uses the shared Bstudy/Bblock focal set.
- The 2–5/6–10/≥11 row strata and exact 12/18-row splits are descriptive; exploratory cut points were not prespecified. Donor-count categories (1–2, 3–5, 6+) are nested within row strata.
- Primary exclusions: unresolved duplicate pairs, decidable primary/coordinator disagreements, ambiguous scenario identity, unsure papers, retained substitutes, and B149.
- Blinded-primary/unblinded-coordinator concordance is 37/56 (66.1%; κ = 0.17). Among 41 decidable pairs, agreement is 34/41 but κ = 0 because the coordinator labeled all 41 `same`. No completed human second-coder file is available.
- Rows are source-defined reporting units, not independent samples. Matrix identity uses the selected 42-column dictionary; zero may reflect non-reporting or non-applicability.

## Current numerical source of truth

- `results/unit_revision_fixed/convergence_1000.json`: canonical primary 2-D estimates, strata, donor-pool distributions, nesting, per-paper ratios, block drifts, and control drifts.
- `results/unit_revision_fixed/common_contrast.json`: 100-draw convergence baseline retained for provenance and draw-count comparisons.
- `results/unit_revision_fixed/fixed3d_contrast_1000.json`, `pcoa_contrast_1000.json`, `rms_sensitivity_1000.json`: canonical 1,000-draw fixed sensitivities.
- `results/unit_revision_fixed/fixed3d_contrast.json`, `pcoa_contrast.json`, `rms_sensitivity.json`: 100-draw convergence baselines.
- `results/post_audit/simulation_mixed.json`: mixed-block-size mechanism benchmark with per-corpus and per-paper outputs.
- `results/post_audit/simulation_fixed.json`, `simulation_fixed_100bblock.json`, and `simulation_fixed_100ac.json`: fixed \(n_s=8\) benchmark with frozen legacy corpora, independent Bblock streams across corpora, independent per-paper A/C streams, and nested 100-draw Bblock/A/C convergence runs.
- `results/post_audit/simulation_spectral_diagnostics.json`: coherent/independent PCA spectra, retained-plane energy fractions, and large-block top-two variance contributions.
- `results/unit_revision_fixed/ordination_diagnostics.json`: primary PCA/Jaccard spectra, size correlations, centroid distances, normalized radius, exact-size cliques, and the combined 8/10-row clique.
- `results/unit_revision_fixed/ranking_summary.json` and `ranking_by_paper.csv`: A–Bstudy ranking diagnostics.
- `results/unit_revision_fixed/sensitivity_full_curated_1000.json`: canonical 1,000-draw full-curated sensitivity.
- `results/unit_revision_fixed/sensitivity_full_curated.json`: 100-draw full-curated convergence baseline.
- `results/unit_revision_fixed/convergence_500.json` and `convergence_100_vs_500.json`: draw-convergence check.
- `code/summarize_log_contrasts.py`: derived reporting layer only; reads stored ratios and A control drifts without rerunning ordinations or simulations.
- `results/unit_revision_fixed/log_contrast_summary.json` and `log_contrast_summary.csv`: per-paper log control ratios, conditional/two-level bootstrap ranges, row and donor-count strata, exact paired Bstudy–Bblock contrasts, sensitivity batch diagnostics, full shared set, and draw-count comparisons.
- `results/unit_revision_fixed/absolute_drift_summary.json` and `absolute_drift_summary.csv`: absolute focal-block and control median drifts by design and stratum.
- `results/unit_revision_fixed/strata_sensitivity.csv` and `donor_pool_by_focal.csv`: flat audit exports, including per-paper-derived log median/min/max/IQR/positive columns.
- `results/unit_revision_fixed/manuscript_values.json`: rounded renderings only.

## Legacy provenance

- `results/unit_revision/`: archived own-row/common-evaluation audit.
- `results/unit_revision_fixed/sensitivity_no_B208.json` and `sensitivity_no_unsure_substitutes.json`: historical full-curated exclusion runs.
- `results/post_audit/simulation_validation.json`, `simulation_iid_null.json`, and own-row sensitivity summaries: historical methods and corpora.
- `docs/archive/DATA_PROVENANCE_ARCHIVE.md`: archived manuscript map.

## Audit frames

- `data/cell_level_sample.csv`, `cell_level_coded.csv`, `cell_level_triage.csv`: 351-cell automated text-triage and targeted snippet-review audit; not 351 independent human page checks.
- `data/duplicate_pair_audit_frame.csv`: frozen 100 records representing 83 unique pairs; 56 priority pairs have coordinator dispositions.
- `data/duplicate_pair_source_review.csv`: AI-assisted blinded source-review labels; not human adjudication.
- `data/duplicate_pair_human_adjudication_results_approved_2026-11-27.csv`: primary and coordinator labels used for concordance and exclusions.
- `data/duplicate_pair_correction_impact_audit.json`: full-curated and primary-specific configuration, status, and donor-count impact of the 42 approved corrections.
- `data/corpus_manifest_audit.csv`: paper-level screening, substitution, eligibility, exclusion reasons, and pair IDs.
- `docs/ai/`: exact screening and extraction prompts used by the AI-assisted workflow.

The numeric water-quality value layer is restricted and was not analyzed here. All binary matrices and code needed for the reported checks are present.
