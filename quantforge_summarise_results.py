from pathlib import Path
import json
import csv
import zipfile
from datetime import datetime

ROOT = Path.cwd()

# Find the newest results folder containing summary.json
matches = list(ROOT.rglob("summary.json"))
if not matches:
    raise SystemExit(
        "No summary.json found. Run the backtest first, then run this script again."
    )

summary_file = max(matches, key=lambda p: p.stat().st_mtime)
RESULTS = summary_file.parent

def read_json(path):
    try:
        return json.loads(path.read_text())
    except Exception:
        return {}

def read_csv(path):
    try:
        with path.open(newline="", encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    except Exception:
        return []

def find_values(obj, prefix=""):
    found = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            name = f"{prefix}.{k}" if prefix else k
            if isinstance(v, (int, float, str, bool)) or v is None:
                found.append((name, v))
            else:
                found.extend(find_values(v, name))
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:20]):
            found.extend(find_values(v, f"{prefix}[{i}]"))
    return found

def table_from_csv(path, limit=30):
    rows = read_csv(path)
    if not rows:
        return f"\n### {path.name}\nNo readable rows found.\n"

    headers = list(rows[0].keys())
    selected = rows[:limit]

    lines = [
        f"\n### {path.name} ({len(rows)} rows)",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]

    for row in selected:
        values = [str(row.get(h, "")).replace("|", "/").replace("\n", " ") for h in headers]
        lines.append("| " + " | ".join(values) + " |")

    if len(rows) > limit:
        lines.append(f"\nShowing first {limit} rows only.")

    return "\n".join(lines) + "\n"

summary = read_json(summary_file)
report = []

report.append("# QUANTFORGE — BACKTEST RESULTS")
report.append("")
report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
report.append(f"Results folder: `{RESULTS}`")
report.append("")
report.append("## 1. Overall results")
report.append("")

values = find_values(summary)
if values:
    for key, value in values:
        report.append(f"- **{key}:** {value}")
else:
    report.append("The summary file was empty or could not be interpreted.")

report.append("")
report.append("## 2. Pair rankings and selection")
report.append("")

for filename in ["pair_ranking.csv", "selected_five_pairs.csv"]:
    path = RESULTS / filename
    if path.exists():
        report.append(table_from_csv(path))

report.append("")
report.append("## 3. Rule-based versus machine-learning results")
report.append("")

for filename in ["oos_rule_trades.csv", "oos_ml_trades.csv"]:
    path = RESULTS / filename
    if path.exists():
        rows = read_csv(path)
        report.append(f"**{filename}:** {len(rows)} recorded trades.")
        if rows:
            report.append("Available columns: " + ", ".join(rows[0].keys()))
        report.append("")

report.append("## 4. Stress tests")
report.append("")

stress = RESULTS / "stress_tests.csv"
if stress.exists():
    report.append(table_from_csv(stress, limit=100))
else:
    report.append("No stress_tests.csv was found.")

report.append("")
report.append("## 5. Important limitations")
report.append("")
report.append(
    "- These results are only as reliable as the historical price data and "
    "backtest assumptions used."
)
report.append(
    "- Historical results do not guarantee future performance."
)
report.append(
    "- The five selected pairs must pass further validation before live trading."
)
report.append(
    "- Check data coverage, trading costs, execution assumptions, and possible "
    "look-ahead bias before treating the results as reliable."
)

report_text = "\n".join(report)
report_path = RESULTS / "SHAREABLE_RESULTS_SUMMARY.md"
report_path.write_text(report_text, encoding="utf-8")

# Build one shareable package. Excludes the potentially huge all-trades file.
include = [
    "SHAREABLE_RESULTS_SUMMARY.md",
    "summary.json",
    "pair_ranking.csv",
    "selected_five_pairs.csv",
    "stress_tests.csv",
    "oos_rule_trades.csv",
    "oos_ml_trades.csv",
]

zip_path = RESULTS / "QUANTFORGE_RESULTS_TO_SHARE.zip"

with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
    for filename in include:
        path = RESULTS / filename
        if path.exists():
            z.write(path, arcname=filename)

print("\nRESULTS SUMMARY CREATED")
print("-----------------------")
print(f"Results folder: {RESULTS}")
print(f"Readable report: {report_path}")
print(f"Shareable ZIP: {zip_path}")
print("\nSend me the ZIP file.")
