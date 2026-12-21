from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import os
import re
import sys

try:
    from pypdf import PdfReader
except ImportError:
    print("Installing PDF reader...")
    os.system(f'"{sys.executable}" -m pip install pypdf')
    from pypdf import PdfReader


# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

DROPBOX_ROOT = Path(
    os.environ.get(
        "DROPBOX_LOCAL_ROOT",
        str(Path.home() / "Library/CloudStorage/Dropbox")
    )
).expanduser()

OUTPUT = (
    Path.home()
    / "QuantForge/reports/source_research/dropbox_full_audit_v01"
)

TEXT_DIR = OUTPUT / "extracted_text"
OUTPUT.mkdir(parents=True, exist_ok=True)
TEXT_DIR.mkdir(parents=True, exist_ok=True)

KEYWORDS = [
    "protected swing",
    "protected high",
    "protected low",
    "precision swing point",
    "PSP",
    "intracandle CISD",
    "CISD",
    "change in state of delivery",
    "candle 2",
    "candle 3",
    "candle 4",
    "point of interest",
    "opposing candle",
    "fair value gap",
    "inversion fair value gap",
    "liquidity sweep",
    "swing high",
    "swing low",
    "invalidation",
    "stop loss",
    "opposing run",
    "equilibrium",
    "continuation",
    "reversal",
    "SMT",
    "timeframe alignment",
    "displacement",
    "breaker block",
    "order block",
]

SUPPORTED_TEXT = {
    ".txt", ".md", ".mq5", ".mqh", ".py",
    ".json", ".yaml", ".yml", ".csv"
}


# --------------------------------------------------
# FIND SOURCE FOLDERS
# --------------------------------------------------

if not DROPBOX_ROOT.exists():
    print("Dropbox local folder not found:")
    print(DROPBOX_ROOT)
    print()
    print("Set DROPBOX_LOCAL_ROOT to your actual Dropbox folder.")
    sys.exit(1)

search_roots = []

for folder in DROPBOX_ROOT.rglob("*"):
    if not folder.is_dir():
        continue

    if folder.name.lower() == "ttrades":
        search_roots.append(folder)

    if folder.name.lower() == "trade bot material x":
        search_roots.append(folder)

# Also support Dropbox root being supplied directly
if DROPBOX_ROOT.name.lower() == "ttrades":
    search_roots.append(DROPBOX_ROOT)

if not search_roots:
    print("Could not find TTrades or trade bot material x.")
    print("Dropbox root:", DROPBOX_ROOT)
    print("Set DROPBOX_LOCAL_ROOT to the folder containing those sources.")
    sys.exit(1)

# Remove duplicate/overlapping roots
unique_roots = []
for root in search_roots:
    if not any(root == existing for existing in unique_roots):
        unique_roots.append(root)

files = {}
for root in unique_roots:
    for path in root.rglob("*"):
        if path.is_file():
            files[str(path.resolve())] = path

files = sorted(files.values(), key=lambda p: str(p).lower())

print("=" * 65)
print("QUANTFORGE — COMPLETE DROPBOX SOURCE AUDIT")
print("=" * 65)
print("Files discovered:", len(files))
print("Source roots:")
for root in unique_roots:
    print(" ", root)


# --------------------------------------------------
# HELPERS
# --------------------------------------------------

def sha256_file(path):
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def extract_pdf(path):
    reader = PdfReader(str(path))
    pages = []
    failed_pages = []

    for number, page in enumerate(reader.pages, start=1):
        try:
            content = page.extract_text() or ""
            pages.append(
                f"\n\n--- PAGE {number} ---\n{content}"
            )
        except Exception as exc:
            failed_pages.append(f"{number}: {exc}")

    return "\n".join(pages), len(reader.pages), failed_pages


def find_evidence(text):
    results = []
    lines = text.splitlines()

    for index, line in enumerate(lines):
        for keyword in KEYWORDS:
            if keyword.lower() in line.lower():
                start = max(0, index - 1)
                end = min(len(lines), index + 2)

                context = " ".join(
                    x.strip() for x in lines[start:end]
                    if x.strip()
                )

                results.append({
                    "keyword": keyword,
                    "line": index + 1,
                    "context": context[:1800],
                })

    return results


# --------------------------------------------------
# PROCESS EVERY FILE
# --------------------------------------------------

inventory = []
evidence_rows = []

for number, path in enumerate(files, start=1):
    print(f"[{number}/{len(files)}] {path.name}")

    extension = path.suffix.lower()
    size = path.stat().st_size
    status = "NOT_EXTRACTED"
    page_count = ""
    errors = ""
    content = ""

    try:
        if extension == ".pdf":
            content, page_count, failed_pages = extract_pdf(path)

            status = (
                "EXTRACTED_WITH_PAGE_ERRORS"
                if failed_pages else
                "EXTRACTED"
            )

            if failed_pages:
                errors = "; ".join(failed_pages)

        elif extension in SUPPORTED_TEXT:
            content = path.read_text(
                encoding="utf-8",
                errors="replace"
            )
            status = "EXTRACTED"

        else:
            status = "UNSUPPORTED_FORMAT"

        # Save extracted content separately
        if content:
            relative = path.name
            safe_name = re.sub(
                r"[^A-Za-z0-9._-]+",
                "_",
                relative
            )

            text_path = TEXT_DIR / f"{number:04d}_{safe_name}.txt"
            text_path.write_text(
                content,
                encoding="utf-8"
            )

            if not content.strip():
                status = "EMPTY_OR_OCR_REQUIRED"

        elif extension == ".pdf" and status == "EXTRACTED":
            status = "EMPTY_OR_OCR_REQUIRED"

        # Build keyword evidence index
        matches = find_evidence(content)

        for match in matches:
            evidence_rows.append({
                "source_file": str(path),
                "keyword": match["keyword"],
                "line": match["line"],
                "context": match["context"],
            })

        inventory.append({
            "filename": path.name,
            "full_path": str(path),
            "extension": extension,
            "size_bytes": size,
            "sha256": sha256_file(path),
            "page_count": page_count,
            "extracted_characters": len(content),
            "keyword_matches": len(matches),
            "status": status,
            "errors": errors,
        })

    except Exception as exc:
        inventory.append({
            "filename": path.name,
            "full_path": str(path),
            "extension": extension,
            "size_bytes": size,
            "sha256": "",
            "page_count": page_count,
            "extracted_characters": len(content),
            "keyword_matches": 0,
            "status": "FAILED",
            "errors": str(exc),
        })


# --------------------------------------------------
# WRITE INVENTORY
# --------------------------------------------------

inventory_file = OUTPUT / "dropbox_complete_inventory_v01.csv"

with inventory_file.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=inventory[0].keys() if inventory else []
    )
    if inventory:
        writer.writeheader()
        writer.writerows(inventory)


# --------------------------------------------------
# WRITE EVIDENCE INDEX
# --------------------------------------------------

evidence_file = OUTPUT / "dropbox_keyword_evidence_v01.csv"

with evidence_file.open("w", newline="", encoding="utf-8") as f:
    fields = ["source_file", "keyword", "line", "context"]
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(evidence_rows)


# --------------------------------------------------
# COVERAGE REPORT
# --------------------------------------------------

counts = {}
for item in inventory:
    counts[item["status"]] = counts.get(item["status"], 0) + 1

report = [
    "# QuantForge Dropbox Source Audit v0.1",
    "",
    f"Generated: {datetime.now(timezone.utc).isoformat()}",
    "",
    f"Total files discovered: {len(inventory)}",
    f"Total keyword evidence records: {len(evidence_rows)}",
    "",
    "## Extraction status",
    "",
]

for status, count in sorted(counts.items()):
    report.append(f"- {status}: {count}")

report += [
    "",
    "## Files requiring additional inspection",
    "",
]

for item in inventory:
    if item["status"] not in ("EXTRACTED",):
        report.append(
            f"- {item['filename']} — {item['status']} "
            f"— {item['errors']}"
        )

report += [
    "",
    "## Important limitations",
    "",
    "- Keyword matches are discovery aids, not verified trading rules.",
    "- Files with unclear titles remain in the inventory.",
    "- Empty PDF extraction may require OCR or visual inspection.",
    "- Unsupported files require a suitable reader.",
    "- Original Dropbox files were not modified.",
    "- No rule should be implemented from keyword matches alone.",
]

report_file = OUTPUT / "dropbox_source_coverage_v01.md"
report_file.write_text("\n".join(report), encoding="utf-8")


# --------------------------------------------------
# FINAL
# --------------------------------------------------

print()
print("=" * 65)
print("AUDIT COMPLETE")
print("=" * 65)
print("Files:", len(inventory))
print("Evidence records:", len(evidence_rows))
print("Inventory:", inventory_file)
print("Evidence:", evidence_file)
print("Coverage:", report_file)
print("Extracted text:", TEXT_DIR)

for status, count in sorted(counts.items()):
    print(f"{status}: {count}")
