# Release record — v1.13.2-2026-11-29

Status: reporting-enhancement release `v1.13.2-2026-11-29` on
`revision/q1-scope`. The preceding `v1.13.1-2026-11-29` tag remains immutable.
No Zenodo version is required because the deposited numeric data files did not
change.

## Additions

- Non-identical donor-pool subset contrasts: primary n=50, median 0.0166,
  IQR −0.0058–0.1524; full-curated n=64, median −0.0205,
  IQR −0.0713–0.0000.
- Shared-paper sign transitions and added-paper sign counts are deposited.
- B169/B128/B052 case diagnostics are deposited, including row/configuration
  counts, donor counts, and paired contrasts.
- Section 4.1 explains non-identical-pool results, sign redistribution, B169
  donor expansion, and B128's tied one-donor pools.
- SI Table S6 adds Panel C2 for non-identical pools.
- SI Table S2 adds Panel F listing all 13 upper-tail papers, donor counts, A
  ratios, and focal drifts; six have no exact-size donor.
- SI Table S1 adds the duplicate-pair confusion matrix.
- Main text adds SI S3/S7 cross-references, 5,000 two-level resamples,
  deposited-500 wording, upper-tail truncation, practical weighting guidance,
  and the targeted cell-triage caveat.
- Ten 10-draw batch ranges are described as small-batch variability, not formal
  confidence or upper bounds.

## Verification sequence

```bash
python3 code/summarize_log_contrasts.py
python3 code/render_fixed_values.py
python3 code/refresh_release_hashes.py
python3 code/check_release_consistency.py --require-manuscript
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

No 1,000-draw analysis or synthetic simulation was rerun. Canonical JSON result
files were unchanged; derived diagnostics, manuscript/SI content, and release
metadata were updated.

## Release actions

```bash
git add -A
git commit -m "Release v1.13.2-2026-11-29: donor-pool diagnostics and reporting enhancements"
git tag -a v1.13.2-2026-11-29 -m "Donor-pool diagnostics and reporting enhancements"
git push origin revision/q1-scope
git push origin v1.13.2-2026-11-29
```

The manuscript data-availability link points to this immutable code-release
tag. The Zenodo DOI remains the separate restricted numeric-data deposit.
