#!/usr/bin/env python3
"""Release consistency checker for the v1.12 manuscript and code package.

Checks that the manuscript sources and code metadata point at the same immutable
release, that the canonical 1,000-draw outputs exist, and that stale 100-draw
headline claims are gone. Intentional convergence/sensitivity mentions of the
100- and 500-draw runs are whitelisted by context tokens.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANUSCRIPT = ROOT.parent / "p2-deletion-audit" / "source" / "manuscript" / "ees"

RELEASE = "v1.12.0-2026-11-29"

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

REQUIRED_CANONICAL = [
    "1,000-draw run is canonical",
    "median was 0.17",
    "0.76 (0.74",
    "1.85",
    "0.69",
    "1.06",
    "0.466",
    "Table S2b",
]

STALE_PATTERNS = [
    r"v1\.11\.0",
    r"100-draw run is canonical",
    r"median was 0\.13",
    r"0\.75 \(0\.73",
    r"1\.77 for primary",
    r"48/74",
    r"0\.05--0\.29",
    r"positive in 48",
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

CANONICAL_FILES = [
    ROOT / "results" / "unit_revision_fixed" / "convergence_1000.json",
    ROOT / "results" / "unit_revision_fixed" / "log_contrast_summary.json",
    ROOT / "results" / "unit_revision_fixed" / "absolute_drift_summary.json",
    ROOT / "results" / "unit_revision_fixed" / "absolute_drift_summary.csv",
    ROOT / "results" / "post_audit" / "simulation_fixed.json",
]

failures: list[str] = []


def fail(message: str) -> None:
    failures.append(message)


def check_release_identity() -> None:
    for name, want in (
        ("RELEASE_ID.txt", RELEASE),
        ("CITATION.cff", "version: 1.12.0"),
        ("README.md", RELEASE),
        ("DATA_PROVENANCE.md", RELEASE),
    ):
        path = ROOT / name
        text = path.read_text(encoding="utf-8")
        if want not in text:
            fail(f"{name} missing release identity {want!r}")


def check_canonical_files() -> None:
    for path in CANONICAL_FILES:
        if not path.exists():
            fail(f"missing canonical output {path.relative_to(ROOT)}")
    log = json.load(open(CANONICAL_FILES[1], encoding="utf-8"))
    primary = log["methods"]["primary_2d_pca_1000"]["sets"]["all_bstudy_eligible"]["ABstudy"]
    if abs(primary["log_median"] - 0.1687) > 5e-4:
        fail(f"canonical log median mismatch: {primary['log_median']}")
    sim = json.load(open(CANONICAL_FILES[4], encoding="utf-8"))
    paired = sim.get("H0_repeated", {}).get("paired_log_A_Bblock")
    if not paired or abs(paired["median"] - 0.4664) > 5e-4:
        fail("synthetic paired log A-Bblock summary missing or shifted")


def scan_manuscript() -> None:
    corpus = []
    for name in MANUSCRIPT_SOURCES:
        path = MANUSCRIPT / name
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

    for name, text in corpus:
        if "v1.11.0" in text:
            fail(f"{name}: stale v1.11.0 release reference")


def main() -> int:
    check_release_identity()
    check_canonical_files()
    scan_manuscript()
    if failures:
        print(f"FAIL — {len(failures)} release-consistency issue(s):")
        for item in failures:
            print(f"  - {item}")
        return 1
    print(
        "PASS — release identity, canonical 1,000-draw outputs, manuscript values, "
        "and whitelisted convergence mentions consistent"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
