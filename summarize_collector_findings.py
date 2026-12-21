from pathlib import Path
import json
import re

REPORT_DIR = Path.home() / "QuantForge/reports/data_audit"
JSON_FILE = REPORT_DIR / "collector_source_audit.json"
MD_FILE = REPORT_DIR / "collector_source_audit.md"
OUTPUT_FILE = REPORT_DIR / "collector_findings_summary.txt"

KEYWORDS = [
    "FileOpen", "FileWrite", "FileFlush", "FileSeek", "FileSize",
    "CopyRates", "CopyTicks", "CopyTicksRange", "MqlRates",
    "TimeCurrent", "TimeTradeServer", "TimeGMT",
    "OnTimer", "EventSetTimer", "OnTick", "OnCalculate",
    "GlobalVariableSet", "datetime", "timestamp",
    "duplicate", "history", "m1_bars.csv", "ticks.csv"
]

output = []

def add(text=""):
    output.append(str(text))

add("=" * 65)
add("QUANTFORGE — COLLECTOR SOURCE AUDIT SUMMARY")
add("=" * 65)

# 1. Summarise the JSON report
if JSON_FILE.exists():
    add("\n1. JSON REPORT")
    try:
        data = json.loads(JSON_FILE.read_text(errors="replace"))
        add(f"Top-level structure: {type(data).__name__}")

        if isinstance(data, dict):
            add(f"Top-level sections: {', '.join(map(str, data.keys()))}")

        # Collect source files and useful matching information.
        files = set()
        matches = []

        def scan(obj, location="root"):
            if isinstance(obj, dict):
                for key, value in obj.items():
                    key_text = str(key)
                    if isinstance(value, str):
                        if value.lower().endswith((".mq5", ".mqh")):
                            files.add(value)
                        if any(k.lower() in key_text.lower() for k in
                               ["file", "path", "category", "pattern", "match"]):
                            if len(value) < 500:
                                matches.append(f"{key_text}: {value}")
                    scan(value, f"{location}.{key_text}")

            elif isinstance(obj, list):
                for item in obj:
                    scan(item, location)

        scan(data)

        add(f"\nMQL5 source files identified: {len(files)}")
        for f in sorted(files):
            add(f"  - {f}")

        add(f"\nUseful report entries found: {len(matches)}")
        for item in matches[:100]:
            add(f"  - {item}")

        if len(matches) > 100:
            add(f"  ... plus {len(matches) - 100} more entries.")

    except Exception as e:
        add(f"Could not interpret JSON report: {e}")
else:
    add("\nJSON report not found.")

# 2. Extract relevant sections from the Markdown report
if MD_FILE.exists():
    add("\n\n2. MARKDOWN REPORT — RELEVANT FINDINGS")
    lines = MD_FILE.read_text(errors="replace").splitlines()

    selected = []
    for line in lines:
        if line.startswith("#"):
            selected.append(line)
        elif any(k.lower() in line.lower() for k in KEYWORDS):
            selected.append(line)

    # Remove duplicate lines while preserving order.
    selected = list(dict.fromkeys(selected))

    add(f"Relevant lines extracted: {len(selected)}")
    for line in selected[:160]:
        add(line)

    if len(selected) > 160:
        add(f"... {len(selected) - 160} additional lines omitted.")
else:
    add("\nMarkdown report not found.")

add("\n" + "=" * 65)
add("END OF SUMMARY")
add("=" * 65)

OUTPUT_FILE.write_text("\n".join(output))

print("\nSUMMARY CREATED:")
print(OUTPUT_FILE)
print("\n" + "\n".join(output[:35]))
print("\nOpen the summary file and paste its contents into ChatGPT.")
