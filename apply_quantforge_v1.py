#!/usr/bin/env python3
"""QuantForge Fractal Model v1 — safe preflight installer."""

from pathlib import Path
import ast
import subprocess
import sys
from datetime import datetime

ROOT = Path.cwd()

TARGETS = [
    Path("market_structure_confirmation_engine.py"),
    Path("quantforge_integrated_pd_array_engine.py"),
    Path("fractal_architecture.py"),
    Path("liquidity_dealing_range_engine.py"),
    Path("src/quantforge/risk/section7_integrated_engine.py"),
]

REQUIRED = {
    "market_structure_confirmation_engine.py": ["detect_cisd"],
    "quantforge_integrated_pd_array_engine.py": ["detect_cisd_events"],
    "fractal_architecture.py": ["detect_fractal_closures"],
    "liquidity_dealing_range_engine.py": ["calculate_candle_equilibrium"],
    "src/quantforge/risk/section7_integrated_engine.py": [
        "project_manipulation_leg"
    ],
}


def stop(message):
    raise SystemExit(f"\nSTOP: {message}")


def main():
    print("=" * 64)
    print("QUANTFORGE FRACTAL MODEL V1 — PREFLIGHT")
    print("=" * 64)

    if ROOT.name != "QuantForge":
        stop("Run this script from the QuantForge folder.")

    for path in TARGETS:
        if not path.is_file():
            stop(f"Missing source file: {path}")

    print("\n[1/5] Source files found.")

    for path in TARGETS:
        try:
            source = path.read_text()
            tree = ast.parse(source, filename=str(path))
        except Exception as exc:
            stop(f"Cannot parse {path}: {exc}")

        functions = {
            node.name for node in ast.walk(tree)
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }

        for function in REQUIRED[str(path)]:
            if function not in functions:
                stop(f"{path}: expected function {function} was not found.")

        print(f"  PASS: {path}")

    print("\n[2/5] Required function interfaces located.")

    backup = Path("backups") / (
        "fractal_v1_preflight_" + datetime.now().strftime("%Y%m%d_%H%M%S")
    )

    for path in TARGETS:
        destination = backup / path
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(path.read_bytes())

    print(f"\n[3/5] Backup created: {backup}")

    result = subprocess.run(
        [sys.executable, "-m", "py_compile", *map(str, TARGETS)],
        capture_output=True,
        text=True,
    )

    if result.returncode:
        stop("Source syntax check failed:\n" + result.stderr)

    print("\n[4/5] All five source files passed syntax checks.")

    print("\n[5/5] Git state:")
    subprocess.run(["git", "branch", "--show-current"], check=False)
    subprocess.run(["git", "log", "-1", "--oneline"], check=False)
    subprocess.run(["git", "status", "--short"], check=False)

    print("\n" + "=" * 64)
    print("PREFLIGHT PASSED")
    print("BACKUP CREATED")
    print("NO TRADING ENGINE FILES MODIFIED")
    print("NO COMMIT OR PUSH PERFORMED")
    print("=" * 64)


if __name__ == "__main__":
    main()
