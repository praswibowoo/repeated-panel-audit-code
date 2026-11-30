# v1.15.0 methodological and reporting audit — 2026-11-30

## Status

Working-tree release candidate `v1.15.0-2026-11-30` on `revision/q1-scope`.
Branch commit and push are authorized after the final audit. Tagging and
Zenodo deposition are not authorized. The existing `v1.14.0-2026-11-29` tag
remains immutable. The restricted numeric-data record `10.5281/zenodo.23973301`
is unchanged; a separate code/coverage DOI is pending.

The generative-AI declaration remains explicitly pending author confirmation of
provider, exact model/version, dates/settings, and task-specific roles for any
writing or code assistance.

## Code and simulation corrections

- `simulation_fixed.py` seeds Bblock independently across corpora while using
  common donor-index streams across scenarios within a corpus:
  `BBLOCK_SEED + 1009 * replicate`.
- Froze the legacy corpus sequence by replaying the historical 30-draw A/C RNG
  consumption without refitting ordinations. Each paper now receives an
  independent A/C RNG stream, so 30- and 100-draw runs use identical corpora and
  nested donor draws.
- Added `--bblock-draws` and `--ac-draws`; deposited
  `simulation_fixed_100bblock.json` and `simulation_fixed_100ac.json`.
- Corrected fixed \(n_s=8\) repeated-row values:
  - Bblock median: `0.984573` (`0.874449–1.065348`)
  - paired log A–Bblock median: `0.469173` (`0.291872–0.614678`)
  - positive paired corpora: `100/100`
  - mean paper-positive percentage: `98.3333%`
- Bblock convergence:
  - repeated-row paired-log shift, 30 versus 100 draws: `0.002757`
  - largest Bblock median shift across repeated/planted scenarios: `0.012818`
  - conclusions unchanged
- The refactored 30-draw run reproduced all canonical repeated/planted/IID
  summaries exactly. The nested 100-draw A/C run gave maximum scenario-median
  shifts of `0.016139` for A and `0.007333` for C; the repeated-row paired-log
  median shifted by `0.005190`, with conclusions unchanged.
- `summarize_log_contrasts.py` batch diagnostics now use the canonical
  ratio-of-medians estimator rather than the median of per-draw ratios.
- Added direct numerical covariance-identity checks to `verify_package.py`.
- Repaired previously unreachable CSV donor-pool and batch-diagnostic checks in
  `check_release_consistency.py`.

## Reproducible ordination and simulation diagnostics

- `summarize_ordination_diagnostics.py` deposits PCA/Jaccard spectra, size and
  centroid-distance correlations, normalized radius, exact-size cliques, and the
  combined 8/10-row clique.
- PCA eigenvalues: `0.693494, 0.527565, 0.447322, 0.333382`.
- PCA eigengaps: `0.165929, 0.080243, 0.113941`.
- Paper-mean Spearman correlations with density: PC1 `0.376974`, PC2 `0.667023`.
- Row-count correlations: log A–Bstudy `0.597735`, density `0.153451`, centroid
  distance `0.112385`.
- Unit-Frobenius RMS radius for 92 configurations: `0.104257`; median focal
  drift/radius: `0.010040`.
- Exact-size 6/7/8/10-row medians: `0.755140`, `0.746129`, `0.597623`,
  `0.980035`; combined 8/10-row median: `0.952664`.
- Jaccard negative-eigenvalue count below `-1e-10`: `52`; minimum `-0.930286`.
- `summarize_simulation_spectra.py` deposits coherent/independent PCA spectra,
  retained-plane energy fractions, and large-block top-two variance contributions
  from 100 corpora per scenario.
- Coherent retained-plane energy fraction rises from `0.078` at two rows to
  `0.278` at 16 rows; independent rows remain `0.095–0.098`.
- Coherent versus independent 12/16-row contribution to retained top-two
  variance: `0.747` versus `0.583`.

## Manuscript and SI reporting

- Corrected the exact-size clique sentence in the main text and estimate log.
- Added the planted all-parameter row and explicit two-stage summary rule to SI
  Table S4 Panel A.
- Replaced stale fixed-benchmark wording with repeated/planted labels and nested
  A/C convergence reporting.
- Synchronized all sensitivity batch ranges, including the exact full-curated
  canonical gap range `-0.0444 to -0.0037`.
- Corrected Procrustes wording: both clouds are pre-normalized to unit Frobenius
  norm and `scipy.spatial.procrustes` estimates only the orthogonal map; no
  additional dilation is estimated.
- Clarified that the Procrustes boundary gap is relevant but not the sole
  determinant of two-dimensional drift.
- Corrected the Frobenius fluctuation order to `O(nP^2)` for expected squared
  fluctuation and `O(sqrt(n)/N)` for fixed-dimensional RMS magnitude.
- Replaced the guaranteed-small median claim with the bounded direct rank effect
  plus empirical reduced-fit effect.
- Clarified normalized-radius wording, singleton/one-donor cases, raw-Jaccard
  tolerance, AI/human provenance, and configuration-level simulation scope.
- Updated release identity to `v1.15.0-2026-11-30`; manuscript links target the
  live `revision/q1-scope` branch because the tag is not yet authorized.
- Added explicit pending text for the code/coverage DOI and AI technical details.

## Verification

- `compileall`: PASS.
- Release consistency with manuscript tree: PASS.
- Package verification: PASS — 331 manifest files and 149 unique required
  analysis files.
- SHA256SUMS: PASS.
- Direct general and identical-copy covariance identities: PASS.
- Exact simulation, Bblock convergence, A/C nested convergence, ordination,
  spectral, and batch-estimator audits: PASS.
- Main PDF: 29 pages; SI PDF: 15 pages; cover letter: 1 page; title page: 1 page.
- No overfull boxes, undefined references, fatal LaTeX errors, or unclosed-group
  warnings.
- Rendered-PDF phrase and stale-release audits: PASS.
- `PRIMARY_ESTIMATES.md` audit: PASS.
- `git diff --check`: PASS in both repositories.
- No tag or Zenodo record created.

## Remaining limitations outside this revision

- No independent human second coder or stratified independent double-coding.
- No density/content-matched empirical control or current all-122 fixed audit.
- Fixed-evaluation in-fit/out-of-fit asymmetry is disclosed but not fully
  equalized in a separate sensitivity analysis.
- No external corpus or latent-factor simulation.
- AI technical declaration and code/coverage DOI remain author-dependent.
- Raw retrieval exports and external source-text files remain outside the local
  release or in a separate repository.
