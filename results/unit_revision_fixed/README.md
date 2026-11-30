# Current fixed-evaluation audit outputs

Release candidate: `v1.15.0-2026-11-30`.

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
- `log_contrast_summary.json` and `.csv`: canonical log contrasts, conditional/two-level ranges, donor-count strata, exact paired Bstudy–Bblock contrasts, sensitivity batch diagnostics, and draw-count comparisons.
- `absolute_drift_summary.json` and `.csv`: absolute focal-block and control median drifts on the shared Bstudy-eligible set.
- `fixed3d_contrast_1000.json`: canonical 1,000-draw fixed-set 3-D PCA sensitivity.
- `pcoa_contrast_1000.json`: canonical 1,000-draw fixed-set Jaccard PCoA sensitivity.
- `rms_sensitivity_1000.json`: canonical 1,000-draw fixed-set RMS sensitivity.
- `fixed3d_contrast.json`, `pcoa_contrast.json`, `rms_sensitivity.json`: 100-draw convergence baselines.
- `ranking_summary.json` and `ranking_by_paper.csv`: A–Bstudy rank correlation, top-k overlap, and per-paper rank changes.
- `ordination_diagnostics.json`: primary PCA/Jaccard spectra, size correlations, centroid distances, normalized radius, exact-size cliques, and the combined 8/10-row clique.
- `control_balance.json`: current Bstudy/Bblock balance and donor composition, sourced from `convergence_1000.json`.
- `sensitivity_full_curated_1000.json`: canonical 1,000-draw full-curated 117-paper sensitivity.
- `sensitivity_full_curated.json`: 100-draw full-curated convergence baseline.
- `manuscript_values.json`: rounded values rendered from current outputs.
- `strata_sensitivity.csv`: flat exploratory block-size results with per-row source, draw count, dimension, and drift-summary provenance.
- `donor_pool_by_focal.csv`: per-focal Bstudy/Bblock pool sizes and nesting.
- `convergence_100_vs_500.json` and `.csv`: legacy 100-versus-500 comparison summary.
- `sensitivity_no_B208.json`, `sensitivity_no_unsure_substitutes.json`: legacy full-curated exclusion outputs; provenance only, not current primary results.

Primary and full-curated 2-D PCA use canonical 1,000-draw runs. The 100- and
500-draw primary runs and the 100-draw full-curated run are convergence
baselines. The 3-D, PCoA, and RMS sensitivities use canonical 1,000-draw runs;
their 100-draw files are convergence baselines. Exact paired donor-pool contrasts use zero tolerance
`1e-12`; primary signs are 28/16/30 and full-curated signs are 7/37/48
(positive/negative/zero). Non-identical-pool medians are 0.0166 (primary, n=50)
and −0.0205 (full-curated, n=64); shared-paper sign transitions and B169/B128/B052
case diagnostics are deposited in `log_contrast_summary.json`.
