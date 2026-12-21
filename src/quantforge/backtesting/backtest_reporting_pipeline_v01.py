#!/usr/bin/env python3

import argparse
import csv
import subprocess
import sys
from pathlib import Path

ROOT = Path.home() / "QuantForge"

LEDGER_VALIDATOR = ROOT / "src/quantforge/backtesting/trade_ledger_v01.py"
METRICS_ENGINE = ROOT / "src/quantforge/backtesting/performance_metrics_engine_v01.py"


def main():
    parser = argparse.ArgumentParser(
        description="QuantForge Backtest Reporting Pipeline v0.1"
    )
    parser.add_argument("--input", required=True, help="Closed-trade ledger CSV")
    parser.add_argument("--starting-equity", required=True, type=float)
    parser.add_argument("--output", help="Optional JSON report destination")
    args = parser.parse_args()

    source = Path(args.input).expanduser()

    if not source.exists():
        sys.exit(f"ERROR: Ledger not found: {source}")

    if args.starting_equity <= 0:
        sys.exit("ERROR: Starting equity must be positive.")

    print("\nSTEP 1 — VALIDATING TRADE LEDGER")

    validation = subprocess.run([
        sys.executable, str(LEDGER_VALIDATOR),
        "validate", "--input", str(source)
    ])

    if validation.returncode != 0:
        sys.exit("STOPPED: Ledger validation failed.")

    with open(source, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        sys.exit(
            "\nNO PERFORMANCE REPORT GENERATED.\n"
            "The ledger is valid but contains zero closed trades."
        )

    print(f"\nValidated closed trades: {len(rows)}")
    print("\nSTEP 2 — CALCULATING PERFORMANCE")

    command = [
        sys.executable,
        str(METRICS_ENGINE),
        "--input", str(source),
        "--starting-equity", str(args.starting_equity)
    ]

    if args.output:
        command.extend(["--output", str(Path(args.output).expanduser())])

    result = subprocess.run(command)

    if result.returncode != 0:
        sys.exit("ERROR: Performance calculation failed.")

    print("\nREPORTING PIPELINE COMPLETED.")
    print(f"Trades analyzed: {len(rows)}")


if __name__ == "__main__":
    main()
