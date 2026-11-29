# Release record — v1.13.1-2026-11-29

Status: tolerance-and-framing cleanup `v1.13.1-2026-11-29` on
`revision/q1-scope`. The preceding `v1.13.0-2026-11-29` tag remains immutable.
No Zenodo version is required because the deposited numeric data files did not
change.

## Corrections

- Exact paired donor-pool zero counts now use an explicit `1e-12` tolerance:
  primary 28 positive/16 negative/30 zero; full-curated 7/37/48.
- Main text and SI now report the nonzero sign shift and the outlier-sensitive
  full-curated mean; B169 (+0.953) changes the full mean from +0.008 to −0.002
  when omitted.
- Section 2.4 identifies the blinded human primary coder and distinguishes the
  separate AI-assisted source review from human adjudication.
- Table 1 defines the 122-paper/730-row all-paper set and its five excluded
  papers (14 rows).
- Section 3.4 specifies ten 10-draw sensitivity batches.
- Section 3.2 labels unrounded exponent inputs; the 6–10-row translation remains
  `exp(0.760) ≈ 2.14`.
- Abstract Bblock wording, 12-row donor-clique reminder, pooled-median wording,
  and conceptual dash consistency are polished.
- Package versions and Zenodo DOI were rechecked against the execution
  environment and live record.

## Verification sequence

```bash
python3 code/summarize_log_contrasts.py
python3 code/render_fixed_values.py
python3 code/refresh_release_hashes.py
python3 code/check_release_consistency.py --require-manuscript
python3 code/verify_package.py
shasum -a 256 -c SHA256SUMS
```

No 1,000-draw analysis or synthetic simulation was rerun. Canonical JSON outputs
were unchanged; only derived summaries, manuscript wording, and release metadata
were updated.

## Release actions

```bash
git add -A
git commit -m "Release v1.13.1-2026-11-29: tolerance-consistent donor counts and transparent framing"
git tag -a v1.13.1-2026-11-29 -m "Tolerance-consistent donor counts and transparent framing"
git push origin revision/q1-scope
git push origin v1.13.1-2026-11-29
```

The manuscript data-availability link points to this immutable code-release
tag. The Zenodo DOI remains the separate restricted numeric-data deposit.
