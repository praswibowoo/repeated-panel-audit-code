# Release record — v1.12.1-2026-11-29

Status: corrective release `v1.12.1-2026-11-29` on `revision/q1-scope`.
The preceding `v1.12.0-2026-11-29` tag remains immutable. No new Zenodo version
is required because the deposited numeric data files did not change.

## Corrections

- Canonical 1,000-draw correlations replace stale 100-draw values in the manuscript.
- `log_contrast_summary.csv` records canonical method/draw provenance and all three draw-count comparisons.
- `control_balance.json` is regenerated from `convergence_1000.json`.
- Current-output documentation identifies `convergence_1000.json` as canonical and `common_contrast.json` as the 100-draw baseline.
- The release checker supports isolated code clones and optional two-repository manuscript checks.
- Package verification checks SHA256SUMS, canonical design/raw values, CSV provenance, control-balance source, and strata provenance.
- Figure metadata, SI raw-panel wording, floating-point tolerance wording, and negative-zero reporting are corrected.

## Verification sequence

```bash
python3 code/build_primary_corpus.py
python3 code/audit_correction_impact.py
python3 code/unit_revision_fixed.py --draws 1000 --out results/unit_revision_fixed/convergence_1000.json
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

The 1,000-draw primary run is canonical. The 100- and 500-draw runs are
convergence checks. Metric and full-curated sensitivities remain 100-draw checks.

## Release actions

```bash
git add -A
git commit -m "Release v1.12.1-2026-11-29: canonical provenance and manuscript consistency corrections"
git tag -a v1.12.1-2026-11-29 -m "Canonical provenance and manuscript consistency corrections"
git push origin revision/q1-scope
git push origin v1.12.1-2026-11-29
```

The manuscript data-availability link points to this immutable code-release
tag. The Zenodo DOI remains the separate restricted numeric-data deposit.
