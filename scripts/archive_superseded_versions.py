#!/usr/bin/env python3
"""Safely move superseded QuantForge source versions into archive/.

Default mode is dry-run. Use --apply to perform git mv operations.
The script refuses to move a candidate referenced by any non-archived,
non-candidate tracked code/configuration file. Git history remains intact because files are
moved with git mv rather than deleted.
"""
from __future__ import annotations
import argparse
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Candidate -> active replacement. These are version-lineage moves, not
# deletion of research evidence or timestamped reports.
CANDIDATES = {
    "liquidity_dealing_range_engine_pre_hrlr_ob_fix.py": "liquidity_dealing_range_engine.py",
    "src/quantforge/features/fvg_poi_engine_v01.py": "src/quantforge/features/fvg_poi_engine_v02.py",
    "src/quantforge/features/validate_fvg_output_v01.py": "src/quantforge/features/validate_fvg_output_v02.py",
    "src/quantforge/features/behaviour_validation_engine_v01.py": "src/quantforge/features/behaviour_validation_engine_v02.py",
    "src/quantforge/features/multi_timeframe_structure_engine_v01.py": "src/quantforge/features/multi_timeframe_structure_engine_v03.py",
    "src/quantforge/features/multi_timeframe_structure_engine_v01_1.py": "src/quantforge/features/multi_timeframe_structure_engine_v03.py",
    "src/quantforge/features/multi_timeframe_structure_engine_v02.py": "src/quantforge/features/multi_timeframe_structure_engine_v03.py",
    "src/quantforge/features/protected_swing_engine_v01.py": "src/quantforge/features/protected_swing_engine_v04.py",
    "src/quantforge/features/protected_swing_engine_v02.py": "src/quantforge/features/protected_swing_engine_v04.py",
    "src/quantforge/features/protected_swing_engine_v03.py": "src/quantforge/features/protected_swing_engine_v04.py",
    "src/quantforge/features/structure_hierarchy_engine_v01.py": "src/quantforge/features/structure_hierarchy_engine_v02.py",
    "src/quantforge/risk/adaptive_risk_engine_v01.py": "src/quantforge/risk/adaptive_risk_engine_v02.py",
    "src/quantforge/confluence/section6_integrated_engine_v01.py": "src/quantforge/confluence/section6_integrated_engine_v02.py",
}


def git(*args):
    return subprocess.run(
        ["git", *args], cwd=ROOT, text=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
    ).stdout.strip()


def tracked_code_files():
    paths = [p for p in git("ls-files").splitlines() if p]
    suffixes = {".py", ".sh", ".bash", ".zsh", ".toml", ".yaml", ".yml", ".json", ".ini", ".cfg", ".ipynb"}
    return [
        p for p in paths
        if Path(p).suffix.lower() in suffixes
        and not p.startswith(("docs/", "reports/", "archive/"))
    ]


def references_to(candidate: str, code_files: list[str]) -> list[str]:
    module = Path(candidate).stem
    pattern = re.compile(rf"\b{re.escape(module)}\b|{re.escape(candidate)}")
    hits = []
    candidate_paths = set(CANDIDATES)
    for source in code_files:
        # References originating inside files that are themselves moving
        # are historical-only once the complete archive batch is applied.
        if source in candidate_paths or source == "scripts/archive_superseded_versions.py":
            continue
        try:
            content = (ROOT / source).read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        if pattern.search(content):
            hits.append(source)
    return hits


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true",
                        help="perform git mv; without this flag only preview")
    args = parser.parse_args()

    current_branch = git("branch", "--show-current")
    code_files = tracked_code_files()
    eligible, blocked, missing = [], [], []

    for old, replacement in CANDIDATES.items():
        source = ROOT / old
        if not source.exists():
            missing.append(old)
            continue
        if not (ROOT / replacement).exists():
            blocked.append((old, [f"replacement missing: {replacement}"]))
            continue
        refs = references_to(old, code_files)
        if refs:
            blocked.append((old, refs))
        else:
            eligible.append((old, f"archive/superseded/{old}", replacement))

    print(f"Branch: {current_branch}")
    print(f"Candidates: {len(CANDIDATES)} | eligible: {len(eligible)} | blocked: {len(blocked)} | missing: {len(missing)}")
    print("\nELIGIBLE MOVES")
    for old, destination, replacement in eligible:
        print(f"  {old} -> {destination}  [replacement: {replacement}]")
    if blocked:
        print("\nBLOCKED — active code/config references or missing replacement")
        for old, refs in blocked:
            print(f"  {old}")
            for ref in refs:
                print(f"    referenced by: {ref}")
    if missing:
        print("\nNOT PRESENT (skipped)")
        for path in missing:
            print(f"  {path}")

    if not args.apply:
        print("\nDRY RUN ONLY. Review the list, then rerun with --apply to move eligible files.")
        return

    if blocked:
        print("\nNo files moved because at least one candidate is blocked. Resolve references and rerun.")
        raise SystemExit(2)

    for old, destination, _replacement in eligible:
        target = ROOT / destination
        target.parent.mkdir(parents=True, exist_ok=True)
        git("mv", old, destination)

    print(f"\nMoved {len(eligible)} files with git mv. Review with: git status --short")
    print("Commit the archive move separately after running the test suite.")


if __name__ == "__main__":
    main()
