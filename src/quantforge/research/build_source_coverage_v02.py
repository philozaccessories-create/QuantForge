from pathlib import Path
import json
import csv
from datetime import datetime, timezone

ROOT = Path.home() / "QuantForge"

REGISTRY = ROOT / "configs/source_registry_v01.json"
RULES = ROOT / "configs/source_rules_v01.json"

OUT = ROOT / "reports/source_research/source_coverage_v02"
OUT.mkdir(parents=True, exist_ok=True)

def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"Required file missing: {path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

registry = load_json(REGISTRY)
rules = load_json(RULES)

def find_records(obj, results=None):
    """Find source-like records without assuming a fixed JSON layout."""
    if results is None:
        results = []

    if isinstance(obj, dict):
        keys = {str(k).lower() for k in obj.keys()}

        if keys.intersection({
            "source_id", "source_name", "document",
            "title", "filename", "file_name"
        }):
            results.append(obj)

        for value in obj.values():
            find_records(value, results)

    elif isinstance(obj, list):
        for value in obj:
            find_records(value, results)

    return results

def first_value(record, names):
    for name in names:
        for key, value in record.items():
            if key.lower() == name.lower() and value not in (None, ""):
                return value
    return ""

raw_records = find_records(registry)

sources = {}
for record in raw_records:
    name = first_value(
        record,
        ["source_name", "title", "document", "filename", "file_name"]
    )
    source_id = first_value(record, ["source_id", "id"])

    if not name and not source_id:
        continue

    key = str(source_id or name)
    sources[key] = {
        "source_id": source_id,
        "source_name": str(name or source_id),
        "review_status": "INHERITED_FROM_V01_NOT_REVERIFIED",
        "evidence_summary": "",
        "page_reference": "",
        "reinforces": "",
        "conflicts_with": "",
        "component": "",
        "confidence": "",
        "review_notes": ""
    }

coverage_path = OUT / "source_coverage_v02.csv"

fields = [
    "source_id",
    "source_name",
    "review_status",
    "evidence_summary",
    "page_reference",
    "reinforces",
    "conflicts_with",
    "component",
    "confidence",
    "review_notes"
]

with coverage_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(sources.values())

# Extract existing rule records for a separate audit file.
rule_records = find_records(rules)

rule_path = OUT / "rule_evidence_audit_v02.csv"

rule_fields = [
    "rule_id",
    "rule_name",
    "source_reference",
    "rule_text",
    "component",
    "verification_status"
]

with rule_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rule_fields)
    writer.writeheader()

    for i, record in enumerate(rule_records, start=1):
        writer.writerow({
            "rule_id": first_value(record, ["rule_id", "id"]) or f"RULE_{i:04d}",
            "rule_name": first_value(record, ["rule_name", "name", "title"]),
            "source_reference": first_value(
                record, ["source_reference", "source_id", "source"]
            ),
            "rule_text": first_value(
                record, ["rule_text", "rule", "description", "definition"]
            ),
            "component": first_value(record, ["component", "category"]),
            "verification_status": "INHERITED_NOT_REVERIFIED"
        })

# Explicit conflict register. Nothing is assumed to be resolved.
conflict_path = OUT / "source_conflicts_v02.csv"

with conflict_path.open("w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "conflict_id",
        "topic",
        "source_a",
        "source_b",
        "difference",
        "resolution",
        "status"
    ])

# Research summary.
summary = {
    "version": "0.2",
    "created_utc": datetime.now(timezone.utc).isoformat(),
    "registry_file": str(REGISTRY),
    "rules_file": str(RULES),
    "inherited_source_records": len(sources),
    "inherited_rule_records": len(rule_records),
    "source_review_status": "NOT_REVERIFIED",
    "dropbox_inventory_target": 122,
    "dropbox_full_review_completed": False,
    "important": (
        "This is a tracking framework. Inherited records are not evidence "
        "that all Dropbox documents have been read or verified."
    ),
    "outputs": [
        str(coverage_path),
        str(rule_path),
        str(conflict_path)
    ]
}

summary_path = OUT / "source_coverage_summary_v02.json"
summary_path.write_text(
    json.dumps(summary, indent=2),
    encoding="utf-8"
)

print("\nSOURCE COVERAGE TRACKER v0.2")
print("=" * 45)
print(f"Existing source records: {len(sources)}")
print(f"Existing rule records:   {len(rule_records)}")
print(f"Dropbox inventory goal:  122")
print("\nCreated:")
print(coverage_path)
print(rule_path)
print(conflict_path)
print(summary_path)
print("\nNo Dropbox files or trading engines were modified.")
