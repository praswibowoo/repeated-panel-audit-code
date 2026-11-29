# Release preparation — v1.12.0-2026-11-29

Status: working release candidate on `revision/q1-scope`; commit, annotated tag, and push remain pending author approval. No new DOI is required because the deposited data files did not change.

## Verification before tagging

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
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

The 1,000-draw primary run is canonical. The 100- and 500-draw runs are convergence checks. Metric and full-curated sensitivities remain 100-draw checks and are labeled as such.

## Author-approved release actions

Only after the working tree and final audit are approved:

```bash
git add .
git commit -m "Release v1.12.0-2026-11-29: 1000-draw canonical controls, log contrasts, and paired synthetic validation"
git tag -a v1.12.0-2026-11-29 -m "1,000-draw canonical deletion-control audit"
git push origin HEAD
git push origin v1.12.0-2026-11-29
```

Then verify the raw GitHub URLs for `code/summarize_log_contrasts.py`, `code/summarize_absolute_drifts.py`, and `results/unit_revision_fixed/convergence_1000.json`.

## Manuscript package

Upload `main.pdf`, `main_supplementary.pdf`, `cover_letter.pdf`, corresponding LaTeX sources, figures, and style files. The manuscript links to the planned immutable `v1.12.0-2026-11-29` code-release tag; the link becomes live only after tagging and pushing. The Zenodo DOI remains the separate restricted numeric-data deposit and does not require a new version.
