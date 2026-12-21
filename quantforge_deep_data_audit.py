import csv
import json
import re
import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from collections import defaultdict

ROOT = Path.home()
MT5 = ROOT / "Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5/Files/mt5_collector"
PARQUET = ROOT / "eurusd_adaptive_bot/data"
OUT = ROOT / "QuantForge/reports/data_audit"
OUT.mkdir(parents=True, exist_ok=True)

PAIRS = {
    "AUDCAD","AUDJPY","AUDNZD","AUDUSD","CADJPY","EURAUD",
    "EURCAD","EURCHF","EURGBP","EURJPY","EURUSD","GBPAUD",
    "GBPJPY","GBPUSD","NZDJPY","NZDUSD","USDCAD","USDCHF","USDJPY"
}

def get_symbol(path):
    parts = [path.stem.upper()] + [p.upper() for p in path.parts]
    for part in parts:
        match = re.search(r'(?<![A-Z])(' + '|'.join(sorted(PAIRS, key=len, reverse=True)) + r')(?![A-Z])', part)
        if match:
            return match.group(1)
    return "UNKNOWN"

def parse_timestamp(value):
    if not value:
        return None
    value = value.strip().replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(value)
        if dt.tzinfo is None:
            return None
        return dt.astimezone(timezone.utc).timestamp()
    except Exception:
        return None

def inspect_csv(path):
    result = {
        "file": str(path), "symbol": get_symbol(path),
        "format": "CSV", "rows": 0, "bad_timestamps": 0,
        "out_of_order": 0, "duplicates": 0,
        "invalid_ohlc": 0, "zero_prices": 0,
        "first_utc": None, "last_utc": None,
        "sorted_gap_count": None, "largest_gap_minutes": None,
        "columns": ""
    }

    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE ts (t REAL PRIMARY KEY)")
    previous = None
    min_ts = None
    max_ts = None

    try:
        with path.open("r", newline="", encoding="utf-8-sig", errors="replace") as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames:
                result["error"] = "No CSV headers"
                return result

            result["columns"] = ",".join(reader.fieldnames)
            fields = {x.lower().strip(): x for x in reader.fieldnames}

            time_col = fields.get("timestamp_utc") or fields.get("timestamp") or fields.get("time")
            date_col = fields.get("date")

            o = fields.get("open")
            h = fields.get("high")
            l = fields.get("low")
            c = fields.get("close")

            if not time_col:
                result["error"] = "No recognized timestamp column"
                return result

            if not all([o,h,l,c]):
                result["error"] = "No complete OHLC columns"
                return result

            for row in reader:
                result["rows"] += 1

                raw = row.get(time_col, "")
                if date_col and time_col.lower() == "time":
                    raw = str(row.get(date_col, "")) + " " + str(raw)

                ts = parse_timestamp(raw)
                if ts is None:
                    result["bad_timestamps"] += 1
                    continue

                if previous is not None and ts < previous:
                    result["out_of_order"] += 1
                previous = ts

                min_ts = ts if min_ts is None else min(min_ts, ts)
                max_ts = ts if max_ts is None else max(max_ts, ts)

                try:
                    op, hi, lo, cl = [float(row[x]) for x in [o,h,l,c]]
                    if min(op,hi,lo,cl) <= 0:
                        result["zero_prices"] += 1
                    if hi < max(op,cl,lo) or lo > min(op,cl,hi):
                        result["invalid_ohlc"] += 1
                except Exception:
                    result["invalid_ohlc"] += 1

                try:
                    db.execute("INSERT INTO ts VALUES (?)", (ts,))
                except sqlite3.IntegrityError:
                    result["duplicates"] += 1

        result["first_utc"] = datetime.fromtimestamp(min_ts, timezone.utc).isoformat() if min_ts else None
        result["last_utc"] = datetime.fromtimestamp(max_ts, timezone.utc).isoformat() if max_ts else None

        ordered = db.execute("SELECT t FROM ts ORDER BY t")
        previous = None
        gaps = 0
        largest = 0

        for (ts,) in ordered:
            if previous is not None:
                delta = (ts - previous) / 60
                if delta > 1.01:
                    gaps += 1
                    largest = max(largest, delta)
            previous = ts

        result["sorted_gap_count"] = gaps
        result["largest_gap_minutes"] = round(largest, 2)

    except Exception as e:
        result["error"] = str(e)
    finally:
        db.close()

    return result

def inspect_parquet(path):
    result = {
        "file": str(path), "symbol": get_symbol(path),
        "format": "PARQUET"
    }
    try:
        import pandas as pd
        df = pd.read_parquet(path)
        result["rows"] = len(df)
        result["columns"] = ",".join(map(str, df.columns))
        result["error"] = None

        lower = {str(c).lower(): c for c in df.columns}
        time_col = next((lower[x] for x in ["timestamp_utc","timestamp","time","datetime"] if x in lower), None)

        if time_col is not None:
            times = pd.to_datetime(df[time_col], utc=True, errors="coerce")
            valid = times.dropna()
            result["bad_timestamps"] = int(times.isna().sum())
            result["first_utc"] = str(valid.min()) if len(valid) else None
            result["last_utc"] = str(valid.max()) if len(valid) else None
            result["out_of_order"] = int((times.diff().dt.total_seconds() < 0).sum())
            result["duplicates"] = int(times.duplicated().sum())
            sorted_times = valid.sort_values()
            diffs = sorted_times.diff().dt.total_seconds().div(60)
            gaps = diffs[diffs > 1.01]
            result["sorted_gap_count"] = int(len(gaps))
            result["largest_gap_minutes"] = round(float(gaps.max()), 2) if len(gaps) else 0

        cols = ["open","high","low","close"]
        if all(x in lower for x in cols):
            op, hi, lo, cl = [pd.to_numeric(df[lower[x]], errors="coerce") for x in cols]
            result["invalid_ohlc"] = int(((hi < pd.concat([op,cl,lo],axis=1).max(axis=1)) | (lo > pd.concat([op,cl,hi],axis=1).min(axis=1))).sum())
            result["zero_prices"] = int(((op <= 0)|(hi <= 0)|(lo <= 0)|(cl <= 0)).sum())
        else:
            result["invalid_ohlc"] = "OHLC columns not found"

    except ImportError:
        result["error"] = "Pandas/Parquet engine unavailable. Install with: python3 -m pip install pandas pyarrow"
    except Exception as e:
        result["error"] = str(e)

    return result

results = []

print("Inspecting MT5 CSV files...")
for path in sorted(MT5.glob("*/m1_bars.csv")):
    print("CSV:", path.parent.name)
    results.append(inspect_csv(path))

print("\nInspecting Parquet files...")
for path in sorted(PARQUET.glob("*.parquet")):
    print("PARQUET:", path.name)
    results.append(inspect_parquet(path))

report = OUT / "quantforge_deep_data_audit.json"
report.write_text(json.dumps(results, indent=2, default=str))

csv_report = OUT / "quantforge_deep_data_audit.csv"
if results:
    with csv_report.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in results for k in r)))
        writer.writeheader()
        writer.writerows(results)

print("\n========== DEEP AUDIT SUMMARY ==========")
print("Datasets inspected:", len(results))
for r in results:
    print(
        r.get("symbol"), r.get("format"),
        "rows:", r.get("rows"),
        "out-of-order:", r.get("out_of_order"),
        "duplicates:", r.get("duplicates"),
        "invalid OHLC:", r.get("invalid_ohlc"),
        "gaps:", r.get("sorted_gap_count"),
        "coverage:", r.get("first_utc"), "to", r.get("last_utc"),
        "error:", r.get("error")
    )

print("\nReports saved:")
print(report)
print(csv_report)
print("\nOriginal datasets were not modified.")
