#!/usr/bin/env python3
"""Release consistency checker for the manuscript and code package.

The code-only checks run in an isolated clone. Manuscript checks run when a
sibling ``p2-deletion-audit`` tree exists or when ``--manuscript-root`` is given.
Use ``--require-manuscript`` in a two-repository release audit.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANUSCRIPT = ROOT.parent / "p2-deletion-audit" / "source" / "manuscript" / "ees"
RELEASE = "v1.15.0-2026-11-30"
CANONICAL_METHOD = "primary_2d_pca_1000"
CANONICAL_DRAWS = 1000

MANUSCRIPT_SOURCES = [
    "main.tex",
    "main_supplementary.tex",
    "si_1_corpus.tex",
    "si_consolidated.tex",
    "si_data_dictionary.tex",
    "title_page.tex",
    "cover_letter.md",
    "README.md",
    "SI_SOURCE_INDEX.md",
    "PRIMARY_ESTIMATES.md",
]

CODE_DOCS = [
    "README.md",
    "code/README.md",
    "DATA_PROVENANCE.md",
    "data/README.md",
    "results/unit_revision_fixed/README.md",
    "RELEASE_UPLOAD.md",
    "docs/audit/REVISION_2026-11-29_V1.14_AUDIT.md",
    "docs/audit/REVISION_2026-11-30_AUDIT.md",
]

REQUIRED_CANONICAL = [
    "1,000-draw run is canonical",
    "median log A$-$Bstudy contrast was 0.17",
    "0.76 (0.74",
    "1.85",
    "0.66 in the full-curated corpus",
    "remained positive across the sensitivity runs",
    "0.469",
    "Table S2b",
    "median zero in both corpora",
    "Panel G: sensitivity batch diagnostics",
    "canonical 1,000-draw full-curated",
    "28 / 16 / 30",
    "B169 (+0.953)",
    "blinded human primary coder",
    "All-paper",
    "non-identical-pool subset",
    "13 changed from positive to negative",
    "B169 has seven rows",
    "Confusion matrix",
    "Panel F: upper-tail eligibility",
    "5,000 resamples",
    "1,000-draw 3-D PCA and RMS sensitivities",
    "supportive rather than a fully isolated test of coherence",
    "Mixed-block-size simulations",
    "coherent single-configuration simulation",
    "Spearman correlation 0.825",
    "simulation-only exact-size whole-paper control",
    "Evaluation geometry differs",
    "average ranks for ties",
    "overall eligible-paper median",
    "Spearman $\\rho=0.33$",
    "Spearman correlation 0.70",
    "Spearman $\\rho=0.38$",
    "$\\rho=0.67$",
    "0.746",
    "0.953",
    "nested per-paper donor streams",
    "Pending author confirmation",
    "code and binary coverage archive is pending",
]

STALE_PATTERNS = [
    r"v1\.11\.0",
    r"v1\.14\.0-2026-11-29",
    r"100-draw run is canonical",
    r"100-draw outputs remain canonical",
    r"median was 0\.13",
    r"0\.75 \(0\.73",
    r"1\.77 for primary",
    r"48/74",
    r"0\.05--0\.29",
    r"positive in 48",
    r"Spearman \$\\rho=0\.34\$",
    r"Spearman correlation 0\.71",
    r"Spearman \$\\rho=0\.37\$",
    r"raw A\$-\$Bstudy and A\$-\$Bblock medians were 0\.17 and 0\.24",
    r"log medians were 0\.21 and 0\.23",
    r"direction reversed",
    r"full-curated direction reversal",
    r"0\.69 in the full-curated",
    r"31 / 19 / 24",
    r"31 positive versus 19 negative",
    r"means 0\.052 primary and 0\.008 full-curated",
    r"pdfkeywords=.*influence diagnostics",
    r"\\keywords\{.*influence diagnostics",
    r"100-draw sensitivity runs gave",
    r"there is no reversal in the median within-paper",
    r"whereas independent rows do not",
    r"configuration-level Bblock or protocol C",
    r"two designs weight strata differently",
    r"must not be subtracted",
    r"legacy 30-draw protocol",
    r"no separate A/C",
]

CODE_STALE_PATTERNS = [
    r"tag/push pending",
    r"final tag pending",
    r"commit, annotated tag, and push remain pending",
    r"planned immutable",
    r"becomes live only after tagging",
    r"100-draw outputs remain canonical",
    r"Working release candidate",
]

WHITELIST_TOKENS = (
    "convergence",
    "batch",
    "batches",
    "sensitivity",
    "Table S6",
    "500-draw",
    "100/500",
    "100- and 500",
    "100-draw checks",
    "100-draw run",
    "extended run",
)

failures: list[str] = []


def fail(message: str) -> None:
    failures.append(message)


def check_release_identity() -> None:
    for name, want in (
        ("RELEASE_ID.txt", RELEASE),
        ("CITATION.cff", "version: 1.15.0"),
        ("README.md", RELEASE),
        ("code/README.md", RELEASE),
        ("DATA_PROVENANCE.md", RELEASE),
        ("results/unit_revision_fixed/README.md", RELEASE),
        ("RELEASE_UPLOAD.md", RELEASE),
    ):
        path = ROOT / name
        if not path.exists():
            fail(f"missing release document {name}")
            continue
        if want not in path.read_text(encoding="utf-8"):
            fail(f"{name} missing release identity {want!r}")


def check_canonical_outputs() -> None:
    fixed = ROOT / "results" / "unit_revision_fixed"
    canonical = fixed / "convergence_1000.json"
    full_canonical = fixed / "sensitivity_full_curated_1000.json"
    summary = fixed / "log_contrast_summary.json"
    summary_csv = fixed / "log_contrast_summary.csv"
    balance = fixed / "control_balance.json"
    absolute = fixed / "absolute_drift_summary.json"
    simulation = ROOT / "results" / "post_audit" / "simulation_fixed.json"
    simulation_bblock100 = ROOT / "results" / "post_audit" / "simulation_fixed_100bblock.json"
    simulation_ac100 = ROOT / "results" / "post_audit" / "simulation_fixed_100ac.json"
    simulation_spectra = ROOT / "results" / "post_audit" / "simulation_spectral_diagnostics.json"
    ordination = fixed / "ordination_diagnostics.json"
    simulation_mixed = ROOT / "results" / "post_audit" / "simulation_mixed.json"
    simulation_mixed_100 = ROOT / "results" / "post_audit" / "simulation_mixed_100draw.json"
    ranking = fixed / "ranking_summary.json"
    sensitivity_1000 = [
        fixed / "fixed3d_contrast_1000.json",
        fixed / "pcoa_contrast_1000.json",
        fixed / "rms_sensitivity_1000.json",
    ]
    for path in (canonical, full_canonical, summary, summary_csv, balance, absolute, ordination, simulation, simulation_bblock100, simulation_ac100, simulation_spectra, simulation_mixed, simulation_mixed_100, ranking, *sensitivity_1000):
        if not path.exists():
            fail(f"missing canonical output {path.relative_to(ROOT)}")
    if failures:
        return

    data = json.loads(canonical.read_text(encoding="utf-8"))
    if data["design"]["draws"] != CANONICAL_DRAWS:
        fail("canonical convergence file is not 1,000 draws")
    if data["design"].get("dimensions") != 2:
        fail("canonical convergence file is not two-dimensional")
    full_data = json.loads(full_canonical.read_text(encoding="utf-8"))
    if full_data["design"]["draws"] != CANONICAL_DRAWS:
        fail("full-curated canonical file is not 1,000 draws")
    if full_data["design"]["corpus"] != "full_curated":
        fail("full-curated canonical corpus identity mismatch")
    for path in sensitivity_1000:
        obj = json.loads(path.read_text(encoding="utf-8"))
        if obj["design"]["draws"] != CANONICAL_DRAWS:
            fail(f"1,000-draw sensitivity mismatch: {path.name}")

    log = json.loads(summary.read_text(encoding="utf-8"))
    primary = log["methods"][CANONICAL_METHOD]["sets"]["all_bstudy_eligible"]["ABstudy"]
    if abs(primary["log_median"] - 0.1687) > 5e-4:
        fail(f"canonical log median mismatch: {primary['log_median']}")
    if log.get("canonical_method") != CANONICAL_METHOD or log.get("canonical_draws") != CANONICAL_DRAWS:
        fail("log summary canonical metadata mismatch")
    if log.get("full_curated_canonical_method") != "full_curated_2d_pca_1000" or log.get("full_curated_canonical_draws") != CANONICAL_DRAWS:
        fail("full-curated log summary canonical metadata mismatch")
    primary_dp = log["primary_donor_pool_contrast"]["all_bstudy_eligible"]
    full_dp = log["full_curated_donor_pool_contrast"]["all_bstudy_eligible"]
    if abs(primary_dp["median"]) > 1e-12 or abs(full_dp["median"]) > 1e-12:
        fail("exact paired donor contrast median is not zero")
    if primary_dp.get("zero_tolerance") != 1e-12 or full_dp.get("zero_tolerance") != 1e-12:
        fail("paired donor zero tolerance is not explicit")
    if (primary_dp["positive_n"], primary_dp["negative_n"], primary_dp["zero_n"]) != (28, 16, 30):
        fail("primary paired donor tolerance counts mismatch")
    if (full_dp["positive_n"], full_dp["negative_n"], full_dp["zero_n"]) != (7, 37, 48):
        fail("full-curated paired donor tolerance counts mismatch")
    primary_ni = log["primary_nonidentical_pool_contrast"]["all_bstudy_eligible"]
    full_ni = log["full_curated_nonidentical_pool_contrast"]["all_bstudy_eligible"]
    if primary_ni["pool_difference_n"] != 50 or full_ni["pool_difference_n"] != 64:
        fail("non-identical donor-pool counts mismatch")
    if abs(primary_ni["median"] - 0.016598228815239223) > 1e-12 or abs(full_ni["median"] + 0.02051572877636139) > 1e-12:
        fail("non-identical donor-pool medians mismatch")
    transitions = log["primary_full_sign_transitions"]
    if transitions["transitions"].get("positive_to_negative") != 13 or transitions["transitions"].get("positive_to_zero") != 12:
        fail("primary-to-full sign transitions mismatch")
    b169 = log["case_diagnostics"]["B169"]
    if (b169["primary"]["bstudy_donors"], b169["primary"]["bblock_donors"], b169["full_curated"]["bstudy_donors"], b169["full_curated"]["bblock_donors"]) != (2, 3, 4, 5):
        fail("B169 donor diagnostics mismatch")
    if set(log.get("batch_diagnostics", {})) != set(log["methods"]):
        fail("batch diagnostics do not cover every method")
    expected_batches = {
        "primary_3d_pca": (0.235, 0.360, 0.047, 0.167),
        "primary_jaccard_pcoa": (0.265, 0.420, -0.004, 0.082),
        "primary_rms": (0.224, 0.360, -0.016, 0.136),
        "full_curated_2d_pca_100": (0.151, 0.290, -0.051, 0.027),
        "full_curated_2d_pca_1000": (0.146, 0.207, -0.0444, -0.0037),
    }
    for method, expected in expected_batches.items():
        metrics = log["batch_diagnostics"][method]["sets"]["all_bstudy_eligible"]
        got = (
            metrics["ABstudy"]["min"], metrics["ABstudy"]["max"],
            metrics["separate_median_gap"]["min"], metrics["separate_median_gap"]["max"],
        )
        if any(abs(float(a) - float(b)) > 5e-4 for a, b in zip(got, expected)):
            fail(f"batch range mismatch for {method}: {got}")

    with summary_csv.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    canonical_rows = [
        row for row in rows
        if row["record_type"] in {"donor_conditional", "two_level"}
    ]
    for row in canonical_rows:
        if row["method"] != CANONICAL_METHOD or int(row["draws"]) != CANONICAL_DRAWS:
            fail(
                "CSV canonical provenance mismatch: "
                f"{row['record_type']} {row['set']} {row['contrast']} "
                f"{row['method']} draws={row['draws']}"
            )
    for row in rows:
        if row["record_type"] == "donor_pool_paired" and row["method"] in {
            CANONICAL_METHOD, "full_curated_2d_pca_1000"
        }:
            if int(row["draws"]) != CANONICAL_DRAWS:
                fail("CSV exact donor-pool contrast has wrong draw provenance")
        if row["record_type"] == "batch_diagnostic" and int(row["n_batches"]) <= 0:
            fail("CSV batch diagnostic has no batches")
        if row["n"] == "0" and row.get("n_boot") not in {"", "0"}:
            fail("empty CSV group claims bootstrap replicates")
    labels = {
        row.get("comparison_label", "")
        for row in rows if row["record_type"] == "convergence"
    }
    expected = {"100_vs_500", "100_vs_1000", "500_vs_1000"}
    if labels != expected:
        fail(f"CSV convergence labels mismatch: {sorted(labels)}")

    bal = json.loads(balance.read_text(encoding="utf-8"))
    if bal["design"].get("draws") != CANONICAL_DRAWS:
        fail("control balance is not canonical 1,000-draw output")
    if bal["design"].get("source") != "results/unit_revision_fixed/convergence_1000.json":
        fail("control balance source is not canonical")
    b032 = next(row for row in bal["bblock_missing_single"] if row["paper"] == "B032")
    if abs(b032["AC"] - data["per_paper"]["AC"]["B032"]) > 1e-12:
        fail("control balance B032 AC differs from canonical output")

    abs_summary = json.loads(absolute.read_text(encoding="utf-8"))
    if abs_summary["sets"]["all"]["label"] != "Shared Bstudy-eligible focal papers":
        fail("absolute-drift shared-set label is ambiguous")

    sim = json.loads(simulation.read_text(encoding="utf-8"))
    paired = sim.get("H0_repeated", {}).get("paired_log_A_Bblock")
    if not paired or abs(paired["median"] - 0.46917328994941226) > 5e-4:
        fail("synthetic paired log A-Bblock summary missing or shifted")
    if sim["design"].get("simulation_bblock_draws") != 30:
        fail("canonical fixed simulation does not use 30 Bblock draws")
    if "independent across corpora" not in sim["design"].get("simulation_bblock_seed_rule", ""):
        fail("fixed simulation Bblock corpus-seed rule missing")
    per_corpus = sim.get("per_corpus", {}).get("H0_repeated", [])
    if len(per_corpus) != 100:
        fail("synthetic H0 per-corpus output is not length 100")
    sim100 = json.loads(simulation_bblock100.read_text(encoding="utf-8"))
    if sim100["design"].get("simulation_bblock_draws") != 100:
        fail("fixed simulation Bblock convergence run is not 100 draws")
    if "identical across A/C draw counts" not in sim100["design"].get("corpus_rule", ""):
        fail("fixed simulation Bblock convergence corpus rule missing")
    sim_ac100 = json.loads(simulation_ac100.read_text(encoding="utf-8"))
    if sim_ac100["design"].get("draws") != 100 or sim_ac100["design"].get("simulation_bblock_draws") != 30:
        fail("fixed simulation A/C convergence design mismatch")
    if "identical across A/C draw counts" not in sim_ac100["design"].get("corpus_rule", ""):
        fail("fixed simulation A/C convergence corpus rule missing")
    for scenario in ("H0_repeated", "H1_planted", "IID_rows"):
        for design in ("full_ratio", "collapsed_ratio"):
            if abs(sim_ac100["ac30"][scenario][design]["median"] - sim[scenario][design]["median"]) > 1e-12:
                fail(f"fixed simulation nested 30-draw mismatch: {scenario} {design}")
    max_ac_shift = max(
        abs(sim_ac100[scenario][design]["median"] - sim[scenario][design]["median"])
        for scenario in ("H0_repeated", "H1_planted", "IID_rows")
        for design in ("full_ratio", "collapsed_ratio")
    )
    if max_ac_shift > 0.025:
        fail(f"fixed simulation A/C median shift too large: {max_ac_shift}")
    ord_data = json.loads(ordination.read_text(encoding="utf-8"))
    if abs(ord_data["paper_mean_spearman"]["pc2_vs_density"]["rho"] - 0.6670234337618143) > 1e-12:
        fail("primary PC2-density correlation mismatch")
    if abs(ord_data["size_diagnostics"]["rows_vs_log_ABstudy"]["rho"] - 0.5977345813854054) > 1e-12:
        fail("row-count/log-contrast correlation mismatch")
    if abs(ord_data["size_diagnostics"]["rows_vs_density"]["rho"] - 0.15345129405161947) > 1e-12:
        fail("row-count/density correlation mismatch")
    if abs(ord_data["size_diagnostics"]["rows_vs_centroid_distance"]["rho"] - 0.11238538483451828) > 1e-12:
        fail("row-count/centroid-distance correlation mismatch")
    if abs(ord_data["coordinate_radius"]["unit_frobenius_rms_radius"] - 1 / (92 ** 0.5)) > 1e-12:
        fail("unit-Frobenius RMS radius identity mismatch")
    if ord_data["jaccard_pcoa"].get("eigenvalue_tolerance") != 1e-10:
        fail("Jaccard negative-eigenvalue tolerance is not explicit")
    if ord_data["jaccard_pcoa"].get("negative_eigenvalue_count") != 52:
        fail("Jaccard negative-eigenvalue count mismatch")
    if abs(ord_data["combined_exact_size_cliques"][0]["log_median"] - 0.9526638529701887) > 1e-12:
        fail("combined 8/10-row clique median mismatch")
    spectra = json.loads(simulation_spectra.read_text(encoding="utf-8"))
    if spectra["design"].get("replicates") != 100:
        fail("simulation spectral diagnostics are not based on 100 replicates")
    coherent = spectra["scenarios"]["coherent_single_configuration"]
    independent = spectra["scenarios"]["independent_rows"]
    if coherent["mean_top2_energy_fraction_by_size"]["2"] >= coherent["mean_top2_energy_fraction_by_size"]["16"]:
        fail("coherent retained-plane energy does not increase with block size")
    if abs(coherent["mean_top2_variance_fraction_from_12_16_row_blocks"] - 0.7467232758118894) > 1e-12:
        fail("coherent large-block spectral contribution mismatch")
    if max(independent["mean_top2_energy_fraction_by_size"].values()) - min(independent["mean_top2_energy_fraction_by_size"].values()) > 0.01:
        fail("independent-row retained-plane energy is unexpectedly size-dependent")
    mixed = json.loads(simulation_mixed.read_text(encoding="utf-8"))
    if mixed["design"]["replicates"] != 100 or mixed["design"]["block_sizes"] != [2, 4, 6, 8, 12, 16]:
        fail("mixed-block-size simulation design mismatch")
    if mixed["design"].get("estimator") != "ratio_of_medians":
        fail("mixed-block-size simulation estimator mismatch")
    mixed100 = json.loads(simulation_mixed_100.read_text(encoding="utf-8"))
    if mixed100["design"]["draws"] != 100 or mixed100["design"]["replicates"] != 100:
        fail("mixed-block-size 100-draw stability design mismatch")
    rank = json.loads(ranking.read_text(encoding="utf-8"))
    if abs(rank["overall"]["spearman_A_Bstudy"] - 0.8253980007404663) > 1e-12:
        fail("A-Bstudy ranking correlation mismatch")
    if rank["overall"]["top5_overlap"] != 1 or rank["overall"]["top10_overlap"] != 5:
        fail("A-Bstudy top-rank overlap mismatch")


def scan_code_docs() -> None:
    for name in CODE_DOCS:
        path = ROOT / name
        if not path.exists():
            fail(f"missing code document {name}")
            continue
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for pattern in CODE_STALE_PATTERNS:
                if re.search(pattern, line, flags=re.IGNORECASE):
                    fail(f"{name}:{lineno}: stale release status {pattern!r}")


def scan_manuscript(manuscript: Path) -> None:
    corpus = []
    for name in MANUSCRIPT_SOURCES:
        path = manuscript / name
        if not path.exists():
            fail(f"missing manuscript source {name}")
            continue
        corpus.append((name, path.read_text(encoding="utf-8")))

    combined = "\n".join(text for _, text in corpus)
    for needle in REQUIRED_CANONICAL:
        if needle not in combined:
            fail(f"required canonical text missing: {needle!r}")

    for name, text in corpus:
        for lineno, line in enumerate(text.splitlines(), 1):
            for pattern in STALE_PATTERNS:
                if not re.search(pattern, line):
                    continue
                if any(token.lower() in line.lower() for token in WHITELIST_TOKENS):
                    continue
                fail(f"{name}:{lineno}: stale headline pattern {pattern!r}")
        if RELEASE not in text and name in {"main.tex", "title_page.tex", "cover_letter.md", "README.md", "SI_SOURCE_INDEX.md", "PRIMARY_ESTIMATES.md"}:
            fail(f"{name}: missing {RELEASE} release reference")
        if "v1.11.0" in text or "v1.12.0-2026-11-29" in text:
            fail(f"{name}: stale prior-release reference")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manuscript-root", type=Path, default=None)
    parser.add_argument("--require-manuscript", action="store_true")
    args = parser.parse_args(argv)
    failures.clear()

    check_release_identity()
    check_canonical_outputs()
    scan_code_docs()

    manuscript = args.manuscript_root or DEFAULT_MANUSCRIPT
    manuscript_checked = manuscript.is_dir()
    if manuscript_checked:
        scan_manuscript(manuscript)
    elif args.require_manuscript:
        fail(f"required manuscript tree not found: {manuscript}")

    if failures:
        print(f"FAIL — {len(failures)} release-consistency issue(s):")
        for item in failures:
            print(f"  - {item}")
        return 1
    suffix = "" if manuscript_checked else "; manuscript checks skipped (standalone code clone)"
    print(
        "PASS — release identity, primary/full-curated canonical outputs, exact donor-pool "
        "contrasts, CSV/batch provenance, control balance, code docs, and whitelisted "
        "convergence mentions consistent"
        + suffix
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
