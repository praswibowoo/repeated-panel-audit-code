# p2-deletion-audit-code

Code, data, and result archive for:

> **Row-count versus whole-paper controls for repeated binary coverage blocks**
>
> Wibowo, P., Veesommai Sillberg, C., & Kiyoki, Y. (2026).
>
> *Environmental and Ecological Statistics*.

Release candidate: `v1.15.0-2026-11-30` on `revision/q1-scope`. The default `main` branch is historical; the release tag is not yet created.

## Current corpus and estimator

- **Primary corpus:** 87 eligibility-qualified papers, 555 rows, 93 matrix-defined configurations; 81 single-configuration papers and six background multi-configuration papers.
- **Active parameters:** 42 populated columns. All-zero `SAR` and `Al (µg/L)` columns are dropped by the loaders; `rho` is recomputed over active columns.
- **Sensitivity corpus:** `data/coverage_matrix.csv` remains the full curated 117-paper / 716-row matrix.
- **Estimator:** `R_s^k = block_drift_s^k / median(control_drifts_s^k)`; primary A/C use 1,000 canonical draws. The 100- and 500-draw runs are convergence checks.
- **Primary reporting:** the natural-log control ratio `L_s = log(R_s^A / R_s^Bstudy)` is primary; the raw difference `R_s^A - R_s^Bstudy` is secondary. The Bblock log contrast uses the shared Bstudy/Bblock focal set.
- **Controls:** A and C remain Monte Carlo; Bstudy and Bblock enumerate every eligible donor. Bstudy is nested within Bblock.
- **Scope:** primary focal claims use single-configuration studies only. Multi-configuration studies are background. Design H is removed from current code and outputs.

## Contents

| Path | Purpose |
|---|---|
| `code/` | Current analysis and figure scripts; legacy scripts remain labeled |
| `data/` | Primary/full-curated matrices, manifests, exclusions, event tables, audit frames, and provenance |
| `results/unit_revision_fixed/` | Current primary fixed-set PCA, RMS, PCoA, balance, strata, and full-curated sensitivity |
| `results/post_audit/` | Current fixed simulation and labeled legacy/own-row sensitivities |
| `docs/` | Corpus provenance, screening, verification, and revision audit |
| `figures/` | Generated main and SI figure PDFs |
| `DATA_PROVENANCE.md` | Manuscript-to-source map |

The numeric water-quality value layer is restricted and is not included. All binary coverage matrices and code needed for the reported checks are present.

## Quick start

```bash
conda env create -f environment.yml
conda activate p2-deletion-audit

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

Full-curated sensitivity:

```bash
python3 code/unit_revision_fixed.py --draws 100 \
  --matrix data/coverage_matrix.csv \
  --out results/unit_revision_fixed/sensitivity_full_curated.json
```

Use `python3 code/run_all.py --list` to inspect all available analyses. The
100- and 500-draw convergence runs are intentionally separate. Manuscript-specific
LaTeX checks are not part of this standalone repository; the release checker can
optionally audit a sibling manuscript tree.

## Primary outputs

| File | Role |
|---|---|
| `data/coverage_matrix_primary.csv` | Eligibility-qualified primary corpus |
| `data/primary_corpus_summary.json` | Counts, exclusion reasons, and coder concordance |
| `results/unit_revision_fixed/common_contrast.json` | 100-draw convergence baseline; retained for provenance and 100-vs-500/1,000 comparisons |
| `results/unit_revision_fixed/fixed3d_contrast_1000.json` | Canonical 1,000-draw fixed-set 3-D PCA sensitivity |
| `results/unit_revision_fixed/rms_sensitivity_1000.json` | Canonical 1,000-draw fixed-set RMS sensitivity |
| `results/unit_revision_fixed/pcoa_contrast_1000.json` | Canonical 1,000-draw fixed-set Jaccard PCoA |
| `results/unit_revision_fixed/fixed3d_contrast.json`, `rms_sensitivity.json`, `pcoa_contrast.json` | 100-draw convergence baselines |
| `results/unit_revision_fixed/control_balance.json` | Bstudy/Bblock balance and missing-donor studies |
| `results/unit_revision_fixed/sensitivity_full_curated_1000.json` | Canonical 1,000-draw full-curated 117-paper sensitivity |
| `results/unit_revision_fixed/sensitivity_full_curated.json` | 100-draw full-curated convergence baseline |
| `results/unit_revision_fixed/log_contrast_summary.json` | Derived log control ratios, conditional/two-level ranges, exact paired donor-pool contrasts, sensitivity batch diagnostics, and draw-count comparisons |
| `results/unit_revision_fixed/log_contrast_summary.csv` | Flat export of the derived log-contrast summaries |
| `results/unit_revision_fixed/absolute_drift_summary.json` | Absolute focal-block and control median drifts by design and stratum |
| `results/unit_revision_fixed/absolute_drift_summary.csv` | Flat absolute-drift summary |
| `results/unit_revision_fixed/ordination_diagnostics.json` | Primary PCA/Jaccard spectra, size correlations, centroid distances, normalized radius, and exact-size cliques |
| `results/post_audit/simulation_spectral_diagnostics.json` | Mixed-scenario spectral contribution and retained-plane energy diagnostics |
| `results/unit_revision_fixed/convergence_1000.json` | Canonical 1,000-draw primary run |
| `results/unit_revision_fixed/manuscript_values.json` | Rounded values rendered from current outputs |
| `results/unit_revision_fixed/strata_sensitivity.csv` | Flat block-size sensitivity export |
| `results/unit_revision_fixed/donor_pool_by_focal.csv` | Per-focal exhaustive donor-pool sizes |
| `results/unit_revision_fixed/convergence_100_vs_500.json` | Draw-convergence audit |
| `results/post_audit/simulation_fixed.json` | Fixed \(n_s=8\) secondary synthetic benchmark with independent Bblock streams across corpora |
| `results/post_audit/simulation_fixed_100bblock.json` | 100-draw Bblock convergence run for the fixed \(n_s=8\) benchmark |
| `results/post_audit/simulation_fixed_100ac.json` | 100-draw A/C convergence run using identical corpora and nested per-paper donor streams |
| `results/post_audit/simulation_mixed.json` | Mixed-block-size coherent, independent-row, and multi-configuration mechanism benchmark |
| `results/post_audit/simulation_mixed_100draw.json` | 100-draw Monte Carlo stability check for the mixed-block-size benchmark |
| `results/unit_revision_fixed/ranking_summary.json` | A–Bstudy rank correlation and top-k overlap |
| `results/unit_revision_fixed/ranking_by_paper.csv` | Per-paper A/Bstudy ratios and rank changes |
| `figures/fig_paired_contrast.pdf` | Primary paired-contrast figure |
| `figures/fig_mixed_simulation.pdf` | Mixed-block-size mechanism figure |

## Interpretation

- The primary estimand is control-benchmark sensitivity for a given block size, not focal-paper influence.
- The primary log control ratio is `L_s = log(R_s^A / R_s^Bstudy)`. `code/summarize_log_contrasts.py` derives it from stored per-paper ratios without rerunning any analysis; conditional 10,000-paper bootstrap ranges use seed 42.
- Raw `A−Bstudy` differences remain available as secondary estimates.
- Primary, full-curated, 3-D PCA, Jaccard PCoA, and RMS use canonical 1,000-draw runs. The 100- and 500-draw primary runs and the 100-draw full-curated/metric files are convergence baselines.
- The exact paired donor-pool contrast `log(m_Bstudy/m_Bblock)` uses zero tolerance `1e-12`. Its median is zero in both corpora, but nonzero signs shift from 28 positive/16 negative in the primary corpus to 7/37 in the full-curated corpus. Non-identical-pool medians are 0.0166 (primary, n=50) and −0.0205 (full-curated, n=64). The full-curated mean is outlier-sensitive; ordering of separate A-control medians is not an all-paper median donor-pool reversal; the non-identical-pool subset changes sign.
- Bstudy is the primary whole-paper control on donor-eligible single-configuration studies; every eligible whole-paper donor is enumerated.
- The Bblock log contrast is `log(R_s^A / R_s^Bblock)` on the shared Bstudy/Bblock focal set. A−Bblock remains the secondary configuration-donor contrast; every exact-size donor configuration is enumerated, including configurations embedded in multi-configuration studies.
- The 2–5, 6–10, and ≥11 row strata and exact 12/18-row splits are descriptive. The exploratory cut points were not prespecified. Primary donor-count categories (1–2, 3–5, 6+) are reported within each row stratum.
- The primary two-level log bootstrap (5,000 replicates, seed 42) resamples papers and stored A control drifts from the 1,000-draw run, then recomputes `R_s^A`; exhaustive Bstudy/Bblock medians stay fixed within paper resamples.
- Under these scenario constructions, mixed-block-size simulations show block-size-dependent A–Bstudy divergence for coherent repetition; independent rows remain near zero under their larger evaluation geometry, and multi-configuration A–Bblock contrasts remain informative.
- A–Bstudy ranking diagnostics show Spearman 0.825, top-5 overlap 1/5, and top-10 overlap 5/10.
- Fixed \(n_s=8\) synthetic output remains as a secondary benchmark with per-corpus paired log A−Bblock summaries.
- A−C is a protocol contrast that changes fit weighting, control geometry, reference ordination, and normalization.
- Per-study ratios are descriptive, not calibrated outlier scores.

## Legacy provenance

`results/unit_revision/`, `results/unit_revision_fixed/sensitivity_no_B208.json`,
`results/unit_revision_fixed/sensitivity_no_unsure_substitutes.json`, and
own-row scripts/results are retained for provenance only. They are not current
primary outputs and may use the full curated corpus, median-of-ratios, sampled
Bblock, or Design H.

## Manuscript map

The final manuscript has three main tables, two main figures, Figure S1, and SI Tables S1–S7 including S2b and expanded S4/S5/S6 panels. See `DATA_PROVENANCE.md` for the exact file/script mapping and `docs/audit/REVISION_2026-11-30_AUDIT.md` for the current post-release methodological and reporting audit. The v1.14.0, v1.13.2, v1.13.1, v1.13.0, v1.12.1, v1.12.0, 2026-11-28, and v1.11 audits remain historical provenance.
