# Q1 implementation audit — 2026-11-29

## Status

Targeted substantive revision implemented on `revision/q1-scope` in both repositories. No commit, tag, push, or new DOI was created. Planned code release: `v1.11.0-2026-11-29`.

No ordination, simulation, or core analysis result was rerun. The new log-contrast layer derives summaries from stored per-paper ratios and stored A-control drifts.

## Implemented scientific decisions

- Co-primary control-only contrast: `L_s^ABstudy = log(R_s^A/R_s^Bstudy)`.
- Secondary raw contrast: `D_s^ABstudy = R_s^A-R_s^Bstudy`.
- Design-specific numerator notation: `R_s^k = delta_block,s^k / median(delta_control,s^k)`.
- A-versus-Bstudy described as a joint protocol contrast, not an isolated deletion-unit effect.
- The exploratory 6–10-row pattern is the only block-size headline; the sparse ≥11-row stratum is demoted.
- Exact 12-row and 18-row results are reported separately. B002 and B128 are reciprocal sole donors.
- Donor-pool effects are reported as concentrated in small blocks and corpus-dependent.
- Corpus is described as an audited proof-of-concept, with post hoc corrections and coding uncertainty explicit.
- Rows are reporting units, not independent samples; matrix identity uses the selected 42-column dictionary.
- Zero may reflect non-reporting or non-applicability.
- Procrustes is described as similarity-normalized shape discrepancy, not rotation isolated from scale.
- Fixed evaluation is a comparability device, not an independent holdout.
- Conditional and two-level bootstrap quantities are labeled by statistic and resampling unit.

## Verified primary 2-D values

| Set | n | Log median | Conditional log range | Raw median |
|---|---:|---:|---:|---:|
| All Bstudy-eligible | 74 | 0.1289 | 0.0397–0.3766 | 0.1157 |
| 2–5 rows | 47 | −0.0214 | −0.0836–0.1002 | −0.0247 |
| 6–10 rows | 20 | 0.7521 | 0.7337–0.8947 | 1.0476 |
| Exact 12 rows | 5 | 1.1509 | 1.0702–1.2036 | 2.0908 |
| Exact 18 rows | 2 | 0.5653 | −0.9209–2.0515 | −5.9913 |

The 18-row individual log contrasts are B002 = 2.0515 and B128 = −0.9209.

Shared-set Bblock log median: 0.0877 (−0.0279–0.1699), n = 74.

Two-level log bootstrap medians: Bstudy = 0.1735 (0.0446–0.3916); Bblock = 0.0787 (−0.0066–0.1664).

## Verified donor-pool and corpus details

- Primary Bstudy/Bblock pools differ for 47/47 papers with 2–5 rows, 3/20 with 6–10 rows, and 0/7 with ≥11 rows.
- Bstudy/Bblock ratios coincide for 6/47, 17/20, and 7/7 papers, respectively.
- Shared full-curated 92-paper log medians: Bstudy = 0.2065; Bblock = 0.2274. The donor-pool direction reverses relative to the primary corpus.
- Overall duplicate-pair concordance: 37/56, κ = 0.17.
- Decidable-pair agreement: 34/41 = 82.9%, but κ = 0 because the coordinator labeled all 41 `same`.
- Primary corrections changed status in eight papers and donor counts for 36/77 persistent single-configuration papers.
- Fourteen primary papers contribute non-water rows; 17/18 non-water rows are matrix-identical to water rows in the same paper. B201's summary row is distinct.

## Verification passed

- `python3 code/build_primary_corpus.py` — matrices unchanged; summary JSON updated with decidable κ = 0.
- `python3 code/summarize_log_contrasts.py` — 122 CSV records; target values match direct computation.
- `python3 code/export_strata.py` — 15 method/stratum rows and 87 focal donor rows.
- `python3 code/render_fixed_values.py` — raw keys preserved; log keys added.
- `python3 code/make_fig_paired_contrast.py` and `make_fig_prisma.py` — regenerated.
- Figure PDFs are byte-identical between code and manuscript repositories.
- `python3 code/verify_package.py` — PASS, 301 manifest files and 122 required analysis files.
- `shasum -a 256 -c SHA256SUMS` — PASS.
- `python3 -m compileall -q code` — PASS.
- `git diff --check` — PASS in both repositories.
- Manuscript `make check` — PASS; no undefined references, citations, or overfull boxes.
- PDF pages: main 21; SI 10; title page 1; cover letter 1.
- Main Table 2, Figure 1, and SI Tables S2–S6 visually inspected after revision.

## Resolved false alarms

- SI Table S2 ≥11 donor range is 1–4, not 1–1.
- A−C upper bound 0.47 is not duplicated.
- SI Table S5 has separate `47 / 47` and `−0.02` columns.
- Manuscript and SI consistently use `PCoA`.
- Figure 1 extreme is −12.32, not −14; the axis extends below −13.
- B128's sole donor control drift is small (0.000652), not large.
- Theory does not predict a six-row threshold.
- The 100-draw analysis remains canonical; 500 draws are a convergence check.
- The synthetic between-paper heterogeneity wording is defensible and was retained.

## Deliberately not added

- P-values or hypothesis tests for exploratory strata.
- New ordination methods or factorial simulations.
- Multi-configuration focal controls.
- Near-size donor matching.
- Full hierarchical reconstruction of ordinations and donor pools.
- Independent human recoding of the corpus.

These remain optional only if authors broaden the inferential or corpus-general claims.

## Remaining limitations

- The corpus is purposive and post hoc, not a probability sample.
- No completed independent human second-coder file is available.
- The 27 unresolved nonpriority duplicate pairs remain excluded rather than adjudicated.
- The ≥11-row estimate is based on seven donor-eligible papers and is not a headline result.
- Routine LaTeX underfull-box warnings remain; they do not affect compilation or table readability.
