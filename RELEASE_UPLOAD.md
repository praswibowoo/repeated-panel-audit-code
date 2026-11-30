# Release record — v1.15.0-2026-11-30

Status: local release candidate on `revision/q1-scope`; branch commit and push
are authorized after the final audit. Tagging and deposition are not authorized.
The preceding `v1.14.0-2026-11-29` tag remains immutable. The restricted numeric-data record `10.5281/zenodo.23973301` is
unchanged. A separate Zenodo DOI for code, binary coverage matrices, and
coverage/diagnostic outputs is reserved but not yet minted.

## Additions and corrections

- Corrected fixed-benchmark Bblock random streams: independent across corpora,
  common across scenarios within each corpus.
- Added `--bblock-draws` and `simulation_fixed_100bblock.json`; the repeated-row
  paired-log median shifted by 0.0028 between 30 and 100 Bblock draws.
- Added `--ac-draws`, frozen legacy corpora, and independent per-paper audit RNG
  streams so 30- and 100-draw A/C runs use identical corpora and nested donor
  draws. Deposited `simulation_fixed_100ac.json` as the A/C convergence check;
  maximum scenario-median shifts were 0.0161 for A and 0.0073 for C, and the
  repeated-row paired-log median shifted by 0.0052.
- Added the planted all-parameter scenario to SI Table S4 Panel A and made the
  two-stage corpus/paper summary rule explicit.
- Corrected fixed-benchmark repeated-row values and added repeated/planted
  convergence wording.
- Corrected batch diagnostics to use the canonical ratio-of-medians estimator.
- Added `summarize_ordination_diagnostics.py` with PCA/Jaccard spectra, size and
  centroid-distance correlations, normalized radius, exact-size cliques, and an
  explicit negative-eigenvalue tolerance of `-1e-10`.
- Added `summarize_simulation_spectra.py` and
  `simulation_spectral_diagnostics.json` for retained-plane energy and large-block
  spectral contribution.
- Added direct numerical covariance-identity checks to `verify_package.py`.
- Synchronized exact-size clique values, batch ranges, Procrustes normalization,
  median robustness, fixed-evaluation projection asymmetry, AI/human provenance,
  and release limitations across manuscript, SI, and estimate documentation.

## Verification sequence

```bash
python3 code/simulation_fixed.py --replicates 100
python3 code/simulation_fixed.py --replicates 100 --bblock-draws 100 --out results/post_audit/simulation_fixed_100bblock.json
python3 code/simulation_fixed.py --replicates 100 --ac-draws 100 --bblock-draws 30 --out results/post_audit/simulation_fixed_100ac.json
python3 code/simulation_mixed.py --replicates 100 --draws 30
python3 code/simulation_mixed.py --replicates 100 --draws 100 --out results/post_audit/simulation_mixed_100draw.json
python3 code/summarize_simulation_spectra.py --replicates 100
python3 code/summarize_rankings.py
python3 code/summarize_log_contrasts.py
python3 code/summarize_absolute_drifts.py
python3 code/summarize_ordination_diagnostics.py
python3 code/render_fixed_values.py
python3 code/refresh_release_hashes.py
python3 code/check_release_consistency.py --require-manuscript
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

## Release actions — branch commit/push authorized; tag pending

```bash
git add -A
git commit -m "Release v1.15.0-2026-11-30: audit corrections and deposited diagnostics"
git push origin revision/q1-scope
```

Do not create or push `v1.15.0-2026-11-30` until explicitly authorized. After a
future tag is approved and live, create the separate code/coverage Zenodo record
and replace the pending code-DOI text in the manuscript and release metadata. Do
not reuse or version the restricted numeric-data DOI for this code release.

## Author-dependent items still pending

- Generative-AI declaration: provider, exact model/version, dates/settings, and
  task-specific roles for screening, extraction, source review, writing, and code
  assistance.
- Reserved Zenodo code DOI and final archival metadata.
- Explicit approval to tag and publish. Branch commit/push only is authorized.
