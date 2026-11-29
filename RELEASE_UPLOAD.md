# Release preparation — v1.11.0-2026-11-29

Status: working release candidate on `revision/q1-scope`; commit, annotated tag, and push remain pending author approval. No new DOI is required for the code package.

## Verification before tagging

```bash
python3 code/build_primary_corpus.py
python3 code/audit_correction_impact.py
python3 code/unit_revision_fixed.py --draws 100
python3 code/fixed3d_sensitivity.py
python3 code/pcoa_fixed.py --draws 100
python3 code/rms_fixed_sensitivity.py
python3 code/control_balance_fixed.py
python3 code/summarize_log_contrasts.py
python3 code/render_fixed_values.py
python3 code/make_fig_paired_contrast.py
python3 code/make_fig_prisma.py
python3 code/export_strata.py
python3 code/compare_convergence.py
python3 code/refresh_release_hashes.py
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

`code/summarize_log_contrasts.py` is a derived reporting layer: it reads stored ratios and A-control drifts without rerunning ordinations or simulations. The 500-draw run is optional for routine reproduction and is deposited as `results/unit_revision_fixed/convergence_500.json`.

## Author-approved release actions

Only after the working tree and final audit are approved:

```bash
git add .
git commit -m "Release v1.11.0-2026-11-29: co-primary log control contrasts and scoped manuscript revision"
git tag -a v1.11.0-2026-11-29 -m "Co-primary log deletion-control audit"
git push origin HEAD
git push origin v1.11.0-2026-11-29
```

Then verify the raw GitHub URLs for `code/summarize_log_contrasts.py`, `data/coverage_matrix_primary.csv`, and `results/unit_revision_fixed/log_contrast_summary.json`.

## Manuscript package

Upload `main.pdf`, `main_supplementary.pdf`, `cover_letter.pdf`, corresponding LaTeX sources, figures, and style files. The manuscript links to the planned immutable `v1.11.0-2026-11-29` code-release tag; the link becomes live only after tagging and pushing.
