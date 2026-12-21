#!/usr/bin/env python3
"""QuantForge Trade Ledger v0.1"""

import argparse
import csv
import json
import math
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.home() / "QuantForge"
DEFAULT_LEDGER = ROOT / "data/backtesting/trade_ledger_v01.csv"

FIELDS = [
    "trade_id", "strategy_id", "symbol", "timeframe", "side",
    "entry_time_utc", "exit_time_utc", "entry_price", "exit_price",
    "quantity", "gross_pnl", "total_cost", "net_pnl",
    "initial_risk", "r_multiple", "status", "execution_source", "notes"
]

NUMERIC = [
    "entry_price", "exit_price", "quantity",
    "gross_pnl", "total_cost", "net_pnl", "initial_risk"
]


def parse_time(value):
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("Timestamp must include a timezone.")
    return dt.astimezone(timezone.utc)


def validate_row(row):
    errors = []

    for field in FIELDS:
        if field not in row:
            errors.append(f"Missing column: {field}")

    if errors:
        return errors

    for field in FIELDS:
        if row[field] is None:
            errors.append(f"Missing value: {field}")
        elif isinstance(row[field], str) and not row[field].strip():
            errors.append(f"Blank value: {field}")

    if errors:
        return errors

    if row["side"].upper() not in ("LONG", "SHORT"):
        errors.append("side must be LONG or SHORT")

    if row["status"].upper() != "CLOSED":
        errors.append("Only CLOSED trades belong in this ledger")

    try:
        entry_time = parse_time(row["entry_time_utc"])
        exit_time = parse_time(row["exit_time_utc"])
        if exit_time < entry_time:
            errors.append("Exit time is earlier than entry time")
    except Exception as exc:
        errors.append(f"Invalid timestamp: {exc}")

    values = {}
    for field in NUMERIC:
        try:
            value = float(row[field])
            if not math.isfinite(value):
                raise ValueError("not finite")
            values[field] = value
        except Exception:
            errors.append(f"{field} must be a finite number")

    if len(values) == len(NUMERIC):
        if values["entry_price"] <= 0 or values["exit_price"] <= 0:
            errors.append("Entry and exit prices must be positive")
        if values["quantity"] <= 0:
            errors.append("Quantity must be positive")
        if values["total_cost"] < 0:
            errors.append("total_cost cannot be negative")
        if values["initial_risk"] <= 0:
            errors.append("initial_risk must be positive")

        expected_net = values["gross_pnl"] - values["total_cost"]
        if not math.isclose(values["net_pnl"], expected_net,
                            rel_tol=1e-7, abs_tol=1e-7):
            errors.append(
                f"net_pnl mismatch: expected gross_pnl - total_cost "
                f"= {expected_net}"
            )

        calculated_r = values["net_pnl"] / values["initial_risk"]
        try:
            supplied_r = float(row["r_multiple"])
            if not math.isclose(supplied_r, calculated_r,
                                rel_tol=1e-6, abs_tol=1e-6):
                errors.append(
                    f"r_multiple mismatch: expected {calculated_r:.8f}"
                )
        except Exception:
            errors.append("r_multiple must be a finite number")

    return errors


def read_csv(path):
    with open(path, "r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError("CSV has no header")
        missing = [field for field in FIELDS if field not in reader.fieldnames]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        return list(reader)


def write_template(path):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()


def validate_file(path):
    rows = read_csv(path)
    seen = set()
    errors = []

    for number, row in enumerate(rows, start=2):
        row_errors = validate_row(row)
        trade_id = row.get("trade_id", "").strip()

        if trade_id in seen:
            row_errors.append(f"Duplicate trade_id: {trade_id}")
        seen.add(trade_id)

        for error in row_errors:
            errors.append({"row": number, "error": error})

    return rows, errors


def import_file(source, destination):
    incoming, errors = validate_file(source)
    if errors:
        raise ValueError(json.dumps(errors[:30], indent=2))

    destination.parent.mkdir(parents=True, exist_ok=True)

    existing = []
    if destination.exists():
        existing, existing_errors = validate_file(destination)
        if existing_errors:
            raise ValueError("Existing ledger has validation errors; import stopped.")

    existing_ids = {row["trade_id"] for row in existing}
    incoming_ids = [row["trade_id"] for row in incoming]

    if len(incoming_ids) != len(set(incoming_ids)):
        raise ValueError("Incoming file contains duplicate trade IDs.")

    duplicates = existing_ids.intersection(incoming_ids)
    if duplicates:
        raise ValueError(
            f"Import stopped: trade IDs already exist: {sorted(duplicates)[:10]}"
        )

    combined = existing + incoming
    temp_path = destination.with_suffix(".tmp")

    with open(temp_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(combined)

    temp_path.replace(destination)
    return len(incoming), len(combined)


def self_test():
    sample = {
        "trade_id": "TEST-001",
        "strategy_id": "TEST_STRATEGY",
        "symbol": "EURUSD",
        "timeframe": "M5",
        "side": "LONG",
        "entry_time_utc": "2026-12-21T10:00:00Z",
        "exit_time_utc": "2026-12-21T10:15:00Z",
        "entry_price": "1.10000",
        "exit_price": "1.10200",
        "quantity": "1",
        "gross_pnl": "100",
        "total_cost": "2",
        "net_pnl": "98",
        "initial_risk": "50",
        "r_multiple": "1.96",
        "status": "CLOSED",
        "execution_source": "SYNTHETIC_TEST",
        "notes": "Synthetic validation record only"
    }

    assert validate_row(sample) == []

    bad = dict(sample)
    bad["net_pnl"] = "99"
    assert validate_row(bad), "Incorrect net PnL was not rejected"

    bad = dict(sample)
    bad["entry_time_utc"] = "2026-12-21 10:00:00"
    assert validate_row(bad), "Timezone-naive timestamp was not rejected"

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "ledger.csv"
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerow(sample)

        rows, errors = validate_file(path)
        assert len(rows) == 1 and not errors

    print("SELF-TEST PASSED")
    print("Checks: schema, timezone, PnL reconciliation, R-multiple, duplicate handling")
    print("Synthetic record: +98 net PnL, +1.96R")
    print("No synthetic record was added to the real ledger.")


def main():
    parser = argparse.ArgumentParser(description="QuantForge Trade Ledger v0.1")
    parser.add_argument("command", choices=["init", "validate", "import", "test"])
    parser.add_argument("--input", help="Input trade CSV")
    parser.add_argument("--output", help="Destination ledger CSV")
    args = parser.parse_args()

    if args.command == "test":
        self_test()
    elif args.command == "init":
        path = Path(args.output).expanduser() if args.output else DEFAULT_LEDGER
        write_template(path)
        print(f"EMPTY LEDGER CREATED: {path}")
        print("Columns:", len(FIELDS))
    elif args.command == "validate":
        if not args.input:
            parser.error("validate requires --input")
        rows, errors = validate_file(Path(args.input).expanduser())
        print(f"Rows checked: {len(rows)}")
        print(f"Errors: {len(errors)}")
        if errors:
            print(json.dumps(errors[:30], indent=2))
            sys.exit(1)
        print("VALIDATION PASSED")
    elif args.command == "import":
        if not args.input:
            parser.error("import requires --input")
        destination = Path(args.output).expanduser() if args.output else DEFAULT_LEDGER
        added, total = import_file(Path(args.input).expanduser(), destination)
        print(f"IMPORTED: {added}")
        print(f"TOTAL LEDGER RECORDS: {total}")
        print(f"LEDGER: {destination}")


if __name__ == "__main__":
    main()
