from pathlib import Path
import re
import json

HOME = Path.home()

SEARCH_ROOTS = [
    HOME / "QuantForge",
    HOME / "Desktop",
    HOME / "Documents",
    HOME / "Downloads",
    HOME / "Library/Application Support/net.metaquotes.wine.metatrader5/drive_c/Program Files/MetaTrader 5/MQL5"
]

EXTENSIONS = {".mq5", ".mqh"}
MAX_FILE_SIZE = 5 * 1024 * 1024

PATTERNS = {
    "CSV output": r"m1_bars\.csv|ticks\.csv",
    "File writing": r"\bFileOpen\b|\bFileWrite\b|\bFileWriteArray\b|\bFileFlush\b",
    "Price history": r"\bCopyRates\b|\bCopyTicks\b|\bCopyTicksRange\b|\bMqlRates\b",
    "Time handling": r"\bTimeCurrent\b|\bTimeTradeServer\b|\bTimeGMT\b|\bdatetime\b",
    "Duplicate prevention": r"\bFileSeek\b|\bFileTell\b|\bFileSize\b|\bHistorySelect\b",
    "Timer and repeated execution": r"\bOnTimer\b|\bEventSetTimer\b|\bOnTick\b|\bOnCalculate\b",
    "State tracking": r"\bGlobalVariableSet\b|\bstatic\b|\blast.*time\b|\blast.*bar\b"
}

compiled = {
    name: re.compile(pattern, re.IGNORECASE)
    for name, pattern in PATTERNS.items()
}

found = {}
errors = []

print("Searching for MQL5 collector source files...\n")

for root in SEARCH_ROOTS:
    if not root.exists():
        continue

    for path in root.rglob("*"):
        try:
            if not path.is_file() or path.suffix.lower() not in EXTENSIONS:
                continue

            if path.stat().st_size > MAX_FILE_SIZE:
                continue

            content = path.read_text(errors="replace")
            matches = {}

            for category, pattern in compiled.items():
                lines = [
                    (i + 1, line.strip())
                    for i, line in enumerate(content.splitlines())
                    if pattern.search(line)
                ]
                if lines:
                    matches[category] = lines

            if matches:
                found[str(path)] = matches

        except PermissionError:
            continue
        except Exception as e:
            errors.append(f"{path}: {e}")

report = []

for filename, categories in found.items():
    report.append({
        "file": filename,
        "matches": {
            category: [
                {"line": number, "text": text}
                for number, text in lines
            ]
            for category, lines in categories.items()
        }
    })

output = HOME / "QuantForge/reports/data_audit"
output.mkdir(parents=True, exist_ok=True)

json_path = output / "collector_source_audit.json"
json_path.write_text(json.dumps(report, indent=2))

md_path = output / "collector_source_audit.md"

with md_path.open("w") as f:
    f.write("# QuantForge Collector Source Audit\n\n")
    f.write(f"Source files identified: {len(found)}\n\n")

    for filename, categories in found.items():
        f.write(f"## {filename}\n\n")

        for category, lines in categories.items():
            f.write(f"### {category}\n\n")
            for number, line in lines:
                f.write(f"- Line {number}: `{line}`\n")
            f.write("\n")

    if errors:
        f.write("## Inspection errors\n\n")
        for error in errors:
            f.write(f"- {error}\n")

print("========== SOURCE AUDIT RESULTS ==========")
print("MQL5 source files identified:", len(found))

for filename, categories in found.items():
    print("\nFILE:", filename)
    for category, lines in categories.items():
        print(" ", category, "-", len(lines), "matching lines")
        for number, line in lines[:8]:
            print(f"    {number}: {line[:220]}")

print("\nREPORTS CREATED:")
print(json_path)
print(md_path)
print("\nNo source files were modified.")
