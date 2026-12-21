import os
import re
import csv
import zipfile
import hashlib
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

ROOT = Path.home()
PROJECT = ROOT / "QuantForge"
REPORTS = PROJECT / "reports" / "data_audit"
REPORTS.mkdir(parents=True, exist_ok=True)

STAMP = datetime.now().strftime("%Y%m%d_%H%M%S")
INVENTORY = REPORTS / f"market_data_inventory_{STAMP}.csv"
REPORT = REPORTS / f"market_data_audit_{STAMP}.md"

SKIP_DIRS = {
    ".git", ".cache", ".npm", ".Trash", "__pycache__",
    "node_modules", ".conda", "venv", ".venv"
}

# Include normal user folders and the MT5 Wine installation.
SCAN_ROOTS = [
    ROOT / "Desktop",
    ROOT / "Documents",
    ROOT / "Downloads",
    ROOT / "eurusd_adaptive_bot",
    ROOT / "Library" / "Application Support" /
    "net.metaquotes.wine.metatrader5" / "drive_c" /
    "Program Files" / "MetaTrader 5" / "MQL5" / "Files",
    Path("/Volumes")
]

EXTENSIONS = {
    ".csv", ".txt", ".parquet", ".hst", ".hcc",
    ".zip", ".7z", ".rar"
}

PAIRS = set("""
AUDCAD AUDCHF AUDJPY AUDNZD AUDUSD
CADCHF CADJPY CHFJPY
EURAUD EURCAD EURCHF EURGBP EURJPY EURUSD
GBPAUD GBPCAD GBPCHF GBPJPY GBPNZD GBPUSD
NZDCAD NZDCHF NZDJPY NZDUSD
USDCAD USDCHF USDJPY
""".split())

# Common non-FX instruments.
OTHER_SYMBOLS = set("""
XAUUSD XAGUSD US30 US100 NAS100 USTEC
SPX500 US500 GER40 DE40 UK100 JP225
BTCUSD ETHUSD
""".split())

FIELDS = [
    "path", "extension", "size_mb", "category",
    "symbol", "timeframe", "rows", "first_timestamp",
    "last_timestamp", "timestamp_format", "columns",
    "duplicate_timestamps", "missing_minute_gaps",
    "invalid_ohlc_rows", "zero_real_volume_rows",
    "archive_member", "notes"
]

records = []
errors = []
archives = []
seen_paths = set()


def identify_symbol(path, text=""):
    combined = (str(path) + " " + text).upper()
    tokens = re.findall(r"(?<![A-Z0-9])([A-Z]{6})(?![A-Z0-9])", combined)
    for token in tokens:
        if token in PAIRS:
            return token
    tokens = re.findall(r"(?<![A-Z0-9])([A-Z0-9]{3,12})(?![A-Z0-9])", combined)
    for token in tokens:
        if token in OTHER_SYMBOLS:
            return token
    return ""


def classify(path, header="", member=""):
    p = str(path).lower()
    h = header.lower()
    if "symbol_specs" in p or "symbol_specs" in member.lower():
        return "symbol specifications"
    if "tick" in p or "tick" in member.lower() or "bid" in h and "ask" in h:
        return "tick data"
    if "m1_bars" in p or "m1_bars" in member.lower():
        return "M1 OHLC price data"
    if any(x in p for x in ["paper_trade", "tournament", "filter_rejection",
                             "trade_log", "journal", "coverage"]):
        return "trading log / results"
    if any(x in h for x in ["open", "high", "low", "close"]):
        return "possible OHLC price data"
    return "unclassified data"


def timeframe(path, header=""):
    s = (str(path) + " " + header).lower()
    patterns = [
        (r"(?<![a-z0-9])m1(?![a-z0-9])", "M1"),
        (r"(?<![a-z0-9])m5(?![a-z0-9])", "M5"),
        (r"(?<![a-z0-9])m15(?![a-z0-9])", "M15"),
        (r"(?<![a-z0-9])m30(?![a-z0-9])", "M30"),
        (r"(?<![a-z0-9])h1(?![a-z0-9])", "H1"),
        (r"(?<![a-z0-9])h4(?![a-z0-9])", "H4"),
        (r"(?<![a-z0-9])d1(?![a-z0-9])", "D1"),
        (r"(?<![a-z0-9])w1(?![a-z0-9])", "W1"),
    ]
    for pattern, label in patterns:
        if re.search(pattern, s):
            return label
    return ""


def parse_time(row, header):
    lower = {k.lower().strip(): v for k, v in row.items() if k}
    for key in ("timestamp_utc", "timestamp", "datetime", "time"):
        value = lower.get(key)
        if value:
            return value.strip()
    date = lower.get("date", "")
    time = lower.get("time", "")
    if date:
        return (date + " " + time).strip()
    return ""


def parse_datetime(value):
    if not value:
        return None
    value = value.strip().replace("Z", "+00:00")
    for fmt in (
        None,
        "%Y%m%d %H%M%S",
        "%Y%m%d %H%M",
        "%Y.%m.%d %H:%M",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%d %H:%M"
    ):
        try:
            if fmt is None:
                return datetime.fromisoformat(value)
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def inspect_csv(path, member=""):
    result = dict.fromkeys(FIELDS, "")
    result.update({
        "path": str(path),
        "archive_member": member,
        "extension": Path(member or path).suffix.lower(),
        "size_mb": round(Path(path).stat().st_size / 1048576, 3)
                    if not member else "",
        "duplicate_timestamps": 0,
        "missing_minute_gaps": 0,
        "invalid_ohlc_rows": 0,
        "zero_real_volume_rows": 0
    })

    try:
        if member:
            with zipfile.ZipFile(path) as z:
                raw = z.open(member)
                import io
                stream = io.TextIOWrapper(raw, encoding="utf-8-sig",
                                          errors="replace")
                first_line = stream.readline()
                stream.seek(0)
                sample = first_line
                reader = csv.DictReader(stream)
                result["columns"] = ",".join(reader.fieldnames or [])
                header = result["columns"]
                result["category"] = classify(path, header, member)
                result["symbol"] = identify_symbol(path, member)
                result["timeframe"] = timeframe(member, header)
                process_rows(reader, result)
        else:
            with open(path, "r", encoding="utf-8-sig",
                      errors="replace", newline="") as f:
                reader = csv.DictReader(f)
                result["columns"] = ",".join(reader.fieldnames or [])
                header = result["columns"]
                result["category"] = classify(path, header)
                result["symbol"] = identify_symbol(path)
                result["timeframe"] = timeframe(path, header)
                process_rows(reader, result)

    except Exception as e:
        result["notes"] = f"Inspection error: {e}"
        errors.append(f"{path}: {e}")

    return result


def process_rows(reader, result):
    rows = 0
    first = last = ""
    previous = None
    duplicates = gaps = invalid = zero_volume = 0
    sorted_ok = True

    fields = {x.lower().strip() for x in (reader.fieldnames or [])}
    has_ohlc = {"open", "high", "low", "close"}.issubset(fields)

    for row in reader:
        rows += 1
        stamp = parse_time(row, reader.fieldnames)
        dt = parse_datetime(stamp)

        if stamp:
            if not first:
                first = stamp
            last = stamp

        if dt:
            if previous:
                seconds = (dt - previous).total_seconds()
                if seconds == 0:
                    duplicates += 1
                elif seconds < 0:
                    sorted_ok = False
                elif seconds > 60:
                    # For M1 data, count missing minute intervals.
                    if result["timeframe"] == "M1" or "m1_bars" in result["path"].lower():
                        gaps += max(0, int(seconds // 60) - 1)
            previous = dt

        if has_ohlc:
            try:
                o = float(row.get("open", "nan"))
                h = float(row.get("high", "nan"))
                l = float(row.get("low", "nan"))
                c = float(row.get("close", "nan"))
                if not all(map(lambda x: x == x and abs(x) != float("inf"),
                               [o, h, l, c])) or h < max(o, c, l) or l > min(o, c, h):
                    invalid += 1
            except Exception:
                invalid += 1

        if "real_volume" in fields:
            try:
                if float(row.get("real_volume", 0) or 0) == 0:
                    zero_volume += 1
            except Exception:
                pass

    result.update({
        "rows": rows,
        "first_timestamp": first,
        "last_timestamp": last,
        "duplicate_timestamps": duplicates,
        "missing_minute_gaps": gaps,
        "invalid_ohlc_rows": invalid,
        "zero_real_volume_rows": zero_volume,
        "timestamp_format": "UTC-labelled" if "utc" in result["columns"].lower()
                            else "needs timezone verification",
    })
    notes = []
    if not sorted_ok:
        notes.append("timestamps not sorted")
    if not has_ohlc:
        notes.append("no complete OHLC column set")
    if duplicates:
        notes.append("duplicate timestamps found")
    if invalid:
        notes.append("invalid OHLC rows found")
    result["notes"] = "; ".join(notes)


def scan_file(path):
    if path in seen_paths:
        return
    seen_paths.add(path)
    ext = path.suffix.lower()

    if ext in (".csv", ".txt"):
        records.append(inspect_csv(path))
    elif ext in (".parquet", ".hst", ".hcc"):
        records.append({
            "path": str(path), "extension": ext,
            "size_mb": round(path.stat().st_size / 1048576, 3),
            "category": "binary market data - format inspection required",
            "symbol": identify_symbol(path), "timeframe": timeframe(path),
            "notes": "Not parsed by this first-pass audit"
        })
    elif ext == ".zip":
        try:
            with zipfile.ZipFile(path) as z:
                members = z.namelist()
                relevant = [
                    m for m in members
                    if Path(m).suffix.lower() in
                    (".csv", ".txt", ".parquet", ".hst", ".hcc")
                ]
                archives.append((str(path), len(members), len(relevant)))
                for m in relevant:
                    if Path(m).suffix.lower() in (".csv", ".txt"):
                        records.append(inspect_csv(path, m))
                    else:
                        records.append({
                            "path": str(path), "archive_member": m,
                            "extension": Path(m).suffix.lower(),
                            "category": "binary data inside archive",
                            "symbol": identify_symbol(path, m),
                            "timeframe": timeframe(m),
                            "notes": "Archive member not parsed"
                        })
        except Exception as e:
            errors.append(f"Archive {path}: {e}")


print("\nQUANTFORGE DATA AUDIT")
print("=====================")
print("Scanning selected user folders and MT5 data directory...")

for root in SCAN_ROOTS:
    if not root.exists():
        continue
    if root.is_file():
        scan_file(root)
        continue
    for current, dirs, files in os.walk(root):
        dirs[:] = [
            d for d in dirs
            if d not in SKIP_DIRS and not d.startswith(".")
        ]
        for name in files:
            p = Path(current) / name
            if p.suffix.lower() in EXTENSIONS:
                try:
                    scan_file(p)
                except Exception as e:
                    errors.append(f"{p}: {e}")

# Write inventory.
with open(INVENTORY, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
    writer.writeheader()
    writer.writerows(records)

price_records = [
    r for r in records
    if r.get("category") in
    ("M1 OHLC price data", "possible OHLC price data")
    and r.get("symbol")
]
symbols = sorted({r["symbol"] for r in price_records if r["symbol"]})
all_symbols = sorted({r["symbol"] for r in records if r.get("symbol")})
categories = Counter(r.get("category", "") for r in records)

lines = [
    "# QuantForge Market Data Audit",
    "",
    f"Generated: {datetime.now(timezone.utc).isoformat()}",
    "",
    "## Summary",
    "",
    f"- Files and archive members inventoried: {len(records)}",
    f"- Instruments identified in filenames/paths: {len(all_symbols)}",
    f"- Instruments with possible OHLC price files: {len(symbols)}",
    f"- OHLC candidate symbols: {', '.join(symbols) or 'None identified'}",
    f"- Archives inspected: {len(archives)}",
    f"- Inspection errors: {len(errors)}",
    "",
    "## File categories",
    ""
]
for category, count in categories.most_common():
    lines.append(f"- {category}: {count}")

lines += ["", "## Price data candidates", "",
          "| Symbol | Category | Timeframe | Rows | First | Last | Gaps | Duplicates | Invalid OHLC |",
          "|---|---|---:|---:|---|---|---:|---:|---:|"]

for r in price_records:
    lines.append(
        f"| {r.get('symbol','')} | {r.get('category','')} | "
        f"{r.get('timeframe','')} | {r.get('rows','')} | "
        f"{r.get('first_timestamp','')} | {r.get('last_timestamp','')} | "
        f"{r.get('missing_minute_gaps','')} | "
        f"{r.get('duplicate_timestamps','')} | "
        f"{r.get('invalid_ohlc_rows','')} |"
    )

lines += ["", "## Archives", ""]
for path, total, relevant in archives:
    lines.append(f"- `{path}` — {total} members; {relevant} data-like files")

lines += ["", "## Inspection errors", ""]
lines += [f"- {e}" for e in errors] if errors else ["- None recorded"]

lines += [
    "",
    "## Important limitations",
    "",
    "- This is an inventory and first-pass audit, not a data merge.",
    "- Filename-based symbol identification can be imperfect.",
    "- A gap is not automatically bad data; weekends and market closures matter.",
    "- UTC is accepted only where the source labels it as UTC.",
    "- Tick volume is not centralized exchange volume.",
    "- Archive members are inspected without extracting or modifying archives.",
    "- Original files were not changed."
]

REPORT.write_text("\n".join(lines), encoding="utf-8")

print("\n========== AUDIT RESULTS ==========")
print(f"Files inventoried: {len(records)}")
print(f"Instruments with possible OHLC data: {len(symbols)}")
print("Symbols:", ", ".join(symbols) or "None identified")
print("Archives inspected:", len(archives))
print("Inspection errors:", len(errors))
print("\nCategory totals:")
for category, count in categories.most_common():
    print(f"  {category}: {count}")

print("\nREPORTS CREATED:")
print(INVENTORY)
print(REPORT)
print("\nOriginal market data was not modified.")
