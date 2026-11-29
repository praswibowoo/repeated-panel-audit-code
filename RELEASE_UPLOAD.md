# Release record — v1.13.0-2026-11-29

Status: precision-and-interpretation release `v1.13.0-2026-11-29` on
`revision/q1-scope`. The preceding `v1.12.1-2026-11-29` tag remains immutable.
No Zenodo version is required because the deposited numeric data files did not
change.

## Corrections

- Full-curated 2-D PCA now uses a canonical 1,000-draw run; the 100-draw file is
  retained as a convergence baseline.
- Exact paired donor-pool contrast `log(m_Bstudy/m_Bblock)` is reported for
  primary and full-curated corpora. Its median is zero in both; manuscript
  language no longer calls the ordering of separate medians a median reversal.
- 100-draw 3-D, PCoA, RMS, and full-curated sensitivity batch diagnostics are
  deposited in `log_contrast_summary.json/.csv`.
- Section 2.2 states the exact multiplicative meaning of `exp(L_ABstudy)` and
  the mechanical coupling of exhaustive within-stratum donor pools.
- Binary-PCA double-zero geometry, a concrete B004 repeated-row example, and
  fallback guidance for multi-configuration-heavy corpora are added.
- Revision-artifact prose is smoothed; B052 is correctly assigned to the 6–10-row
  stratum; coder roles are identified; Figure 1b uses `log`; Table S5 is
  reorganized into primary-log and secondary-raw panels.
- Figure S1 caption explicitly places the seven API page-overlap records within
  the duplicate-removal count.

## Verification sequence

```bash
python3 code/build_primary_corpus.py
python3 code/audit_correction_impact.py
python3 code/unit_revision_fixed.py --draws 1000 --out results/unit_revision_fixed/convergence_1000.json
python3 code/unit_revision_fixed.py --draws 1000 --matrix data/coverage_matrix.csv --out results/unit_revision_fixed/sensitivity_full_curated_1000.json
python3 code/unit_revision_fixed.py --draws 100
python3 code/unit_revision_fixed.py --draws 500 --out results/unit_revision_fixed/convergence_500.json
python3 code/fixed3d_sensitivity.py
python3 code/pcoa_fixed.py --draws 100
python3 code/rms_fixed_sensitivity.py
python3 code/control_balance_fixed.py
python3 code/simulation_fixed.py --replicates 100
python3 code/summarize_log_contrasts.py
python3 code/summarize_absolute_drifts.py
python3 code/render_fixed_values.py
python3 code/make_fig_paired_contrast.py
python3 code/make_fig_prisma.py
python3 code/export_strata.py
python3 code/compare_convergence.py
python3 code/refresh_release_hashes.py
python3 code/check_release_consistency.py --require-manuscript
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

Primary and full-curated 2-D PCA use 1,000 canonical draws. Primary 100/500 and
full-curated 100 draws are convergence baselines. The 3-D, PCoA, and RMS
sensitivities remain 100-draw checks with batch diagnostics.

## Release actions

```bash
git add -A
git commit -m "Release v1.13.0-2026-11-29: full-curated precision and donor-pool interpretation"
git tag -a v1.13.0-2026-11-29 -m "Full-curated precision and donor-pool interpretation"
git push origin revision/q1-scope
git push origin v1.13.0-2026-11-29
```

The manuscript data-availability link points to this immutable code-release
tag. The Zenodo DOI remains the separate restricted numeric-data deposit.
