# Current fixed-evaluation audit outputs

Release: `v1.12.1-2026-11-29`.

Generated from `data/coverage_matrix_primary.csv` unless a file is explicitly
labeled full-curated. Primary focal claims use single-configuration studies
only; multi-configuration studies are background.

## Evaluation and estimator

For each focal study, every nonfocal matrix-defined within-study configuration
is evaluated. The set is fixed before control draws. Configurations deleted by
a control are projected into the reduced solution.

Every design uses `R_s = block_drift_s / median(control_drifts_s)`. Raw block
drifts and control-drift lists are deposited alongside per-study estimates.

## Designs

- **A:** full-fit row-count control; 1,000 canonical Monte Carlo draws.
- **Bstudy:** full-fit exact-size whole single-configuration donor studies; exhaustive and primary on eligible single-configuration foci.
- **Bblock:** full-fit exact-size donor configurations; exhaustive and nested around Bstudy.
- **C:** collapsed-fit configuration-count control; 1,000 canonical Monte Carlo draws.
- **B:** archived greedy exact-volume whole-configuration matcher; Monte Carlo provenance sensitivity.
- **H:** removed from current code and outputs.

## Files

- `convergence_1000.json`: canonical 1,000-draw primary 2-D audit, including contrasts, strata, donor-pool diagnostics, per-study medians, block drifts, and control-drift lists.
- `common_contrast.json`: 100-draw convergence baseline retained for provenance and draw-count comparisons.
- `convergence_500.json`: separate 500-draw convergence run.
- `log_contrast_summary.json` and `.csv`: canonical log contrasts, conditional/two-level ranges, donor-count strata, and 100-vs-500, 100-vs-1,000, and 500-vs-1,000 comparisons.
- `absolute_drift_summary.json` and `.csv`: absolute focal-block and control median drifts on the shared Bstudy-eligible set.
- `fixed3d_contrast.json`: current fixed-set 3-D PCA sensitivity (100 draws).
- `pcoa_contrast.json`: current fixed-set two-dimensional Jaccard PCoA sensitivity (100 draws).
- `rms_sensitivity.json`: current fixed-set PCA sensitivity using RMS event drift (100 draws).
- `control_balance.json`: current Bstudy/Bblock balance and donor composition, sourced from `convergence_1000.json`.
- `sensitivity_full_curated.json`: current estimator applied to the full 117-paper curated sensitivity corpus (100 draws).
- `manuscript_values.json`: rounded values rendered from current outputs.
- `strata_sensitivity.csv`: flat exploratory block-size results with per-row source, draw count, dimension, and drift-summary provenance.
- `donor_pool_by_focal.csv`: per-focal Bstudy/Bblock pool sizes and nesting.
- `convergence_100_vs_500.json` and `.csv`: legacy 100-versus-500 comparison summary.
- `sensitivity_no_B208.json`, `sensitivity_no_unsure_substitutes.json`: legacy full-curated exclusion outputs; provenance only, not current primary results.

The 1,000-draw run is canonical. The 100- and 500-draw runs are convergence
checks. Metric and full-curated sensitivities remain 100-draw checks and are
labeled explicitly.
