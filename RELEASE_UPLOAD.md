# Release record — v1.14.0-2026-11-29

Status: Q1 positioning and mechanism release `v1.14.0-2026-11-29` on
`revision/q1-scope`. The preceding `v1.13.2-2026-11-29` tag remains immutable.
No Zenodo version is required because the deposited numeric data files did not
change.

## Additions

- Reframed primary quantity as control-benchmark sensitivity rather than
  focal-paper influence.
- Added mixed-block-size simulation (`simulation_mixed.py`) with coherent,
  independent-row, and multi-configuration scenarios.
- Added Figure 2 and SI Table S4 Panel B for the mixed-size mechanism benchmark.
- Added A–Bstudy ranking diagnostics (`summarize_rankings.py`): Spearman 0.825,
  top-5 overlap 1/5, top-10 overlap 5/10.
- Moved forensic paper-level details from main Discussion to SI Table S6 Panel H.
- Added small-block control-drift explanation and marginal-versus-paired median
  clarification.
- Reran 3-D PCA and RMS at 1,000 draws; Jaccard PCoA 1,000-draw run included.
- Consolidated disclaimers and rewrote abstract, cover letter, Discussion, and
  Conclusion around transferable contribution.

## Verification sequence

```bash
python3 code/unit_revision_fixed.py --draws 1000 --dims 3 --out results/unit_revision_fixed/fixed3d_contrast_1000.json
python3 code/pcoa_fixed.py --draws 1000 --out results/unit_revision_fixed/pcoa_contrast_1000.json
python3 code/unit_revision_fixed.py --draws 1000 --drift-summary rms --out results/unit_revision_fixed/rms_sensitivity_1000.json
python3 code/simulation_mixed.py --replicates 100 --draws 30
python3 code/simulation_mixed.py --replicates 100 --draws 100 --out results/post_audit/simulation_mixed_100draw.json
python3 code/make_fig_mixed_simulation.py
python3 code/summarize_rankings.py
python3 code/summarize_log_contrasts.py
python3 code/render_fixed_values.py
python3 code/refresh_release_hashes.py
python3 code/check_release_consistency.py --require-manuscript
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

## Release actions

```bash
git add -A
git commit -m "Release v1.14.0-2026-11-29: Q1 positioning and mixed-block-size mechanism"
git tag -a v1.14.0-2026-11-29 -m "Q1 positioning and mixed-block-size mechanism"
git push origin revision/q1-scope
git push origin v1.14.0-2026-11-29
```

The manuscript data-availability link points to this immutable code-release
tag. The Zenodo DOI remains the separate restricted numeric-data deposit.
