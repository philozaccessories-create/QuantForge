from pathlib import Path
from collections import Counter
import json

folder = Path.home() / "QuantForge/reports/data_foundation"

files = sorted(folder.glob("data_inventory_*.json"))
files = [p for p in files if "summary" not in p.name]

if not files:
    raise SystemExit("No inventory JSON found.")

source = files[-1]
records = json.loads(source.read_text())

ohlc_candidates = []
large_files = []
formats = Counter()
statuses = Counter()
directories = Counter()

for item in records:
    ext = item.get("extension", "unknown")
    formats[ext] += 1
    statuses[item.get("inspection", "UNKNOWN")] += 1

    path = Path(item["path"])
    directories[str(path.parent)] += 1

    columns = {
        c.strip().lower()
        for c in item.get("columns", "").split(",")
    }

    has_ohlc = {"open", "high", "low", "close"}.issubset(columns)
    has_time = bool(columns & {
        "time", "timestamp", "timestamp_utc",
        "datetime", "date", "time_utc"
    })

    if has_ohlc and has_time:
        ohlc_candidates.append(item)

    if (item.get("rows") or 0) >= 10000:
        large_files.append(item)

report = []
report.append("QUANTFORGE — DATASET CLASSIFICATION")
report.append("=" * 42)
report.append(f"Inventory: {source.name}")
report.append(f"Total candidate files: {len(records)}")

report.append("\nFILE FORMATS")
for key, value in formats.most_common():
    report.append(f"{key}: {value}")

report.append("\nINSPECTION STATUS")
for key, value in statuses.most_common():
    report.append(f"{key}: {value}")

report.append("\nPOTENTIAL OHLC DATASETS")
report.append(f"Candidates with time + OHLC columns: {len(ohlc_candidates)}")

for item in ohlc_candidates:
    report.append(
        f"\n{item['file']}\n"
        f"  Rows: {item.get('rows')}\n"
        f"  Format: {item.get('format')}\n"
        f"  Path: {item['path']}\n"
        f"  Columns: {item.get('columns')}"
    )

report.append("\nLARGER FILES (10,000+ ROWS)")
report.append(f"Count: {len(large_files)}")

for item in sorted(
    large_files,
    key=lambda x: x.get("rows") or 0,
    reverse=True
):
    report.append(
        f"{item['file']} | {item.get('rows')} rows | "
        f"{item.get('format')} | {item['path']}"
    )

report.append("\nFOLDERS CONTAINING CANDIDATES")
for path, count in directories.most_common():
    report.append(f"{count:3} files | {path}")

report.append("\nIMPORTANT")
report.append(
    "Column matching identifies candidates only. "
    "It does not certify data quality, provenance or suitability for backtesting."
)

output = folder / "dataset_classification.txt"
output.write_text("\n".join(report) + "\n")

print("\n".join(report))
print(f"\nSaved: {output}")
