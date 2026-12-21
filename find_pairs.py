from pathlib import Path
import re
import pandas as pd

SEARCH_ROOTS = [
    Path.home() / "eurusd_adaptive_bot",
    Path.cwd(),
    Path.home() / "Library/Application Support",  # Wine / MT5 prefixes if present
    Path.home() / "Desktop",
    Path.home() / "Documents",
    Path.home() / "Downloads",
]

PAIR_PATTERN = re.compile(
    r"\b(EURUSD|GBPUSD|AUDUSD|NZDUSD|USDCHF|USDCAD|USDJPY|EURGBP|GBPJPY|AUDJPY|EURJPY|EURAUD|EURCAD|CADJPY|NZDJPY|GBPCAD|XAUUSD|XAGUSD|BTCUSD)\b",
    re.IGNORECASE,
)

SYMBOL_COLS = ("symbol", "pair", "ticker", "instrument")
SKIP_DIRS = {".git", "node_modules", "__pycache__", "Library/Caches", "miniforge3"}


def should_skip(path: Path) -> bool:
    parts = set(path.parts)
    return bool(parts & SKIP_DIRS)


def extract_pairs_from_file(file_path: Path) -> set[str]:
    found = {m.upper() for m in PAIR_PATTERN.findall(file_path.stem)}
    suffix = file_path.suffix.lower()

    try:
        if suffix == ".parquet":
            import pyarrow.parquet as pq
            pf = pq.ParquetFile(file_path)
            cols = [c for c in pf.schema.names if c.lower() in SYMBOL_COLS]
            if cols:
                tbl = pf.read(columns=cols[:1])
                vals = tbl.to_pydict()[cols[0]]
                found.update(str(v).upper() for v in vals if v)
        elif suffix == ".csv":
            df = pd.read_csv(file_path, nrows=5000)
            for col in df.columns:
                if col.lower() in SYMBOL_COLS:
                    found.update(df[col].dropna().astype(str).str.upper().unique())
        elif suffix == ".feather":
            df = pd.read_feather(file_path)
            for col in df.columns:
                if col.lower() in SYMBOL_COLS:
                    found.update(df[col].dropna().astype(str).str.upper().unique())
    except Exception:
        pass

    return found


def main() -> None:
    pair_files: dict[str, list[Path]] = {}

    for root in SEARCH_ROOTS:
        if not root.exists():
            continue
        for path in root.rglob("*"):
            if not path.is_file() or should_skip(path):
                continue
            if path.suffix.lower() not in {".parquet", ".csv", ".feather"}:
                continue
            for pair in extract_pairs_from_file(path):
                pair_files.setdefault(pair, []).append(path)

    if not pair_files:
        print("No historical pair files found in the scanned directories.")
        return

    print(f"Found {len(pair_files)} pairs:\n")
    for pair in sorted(pair_files):
        files = sorted(set(pair_files[pair]))
        print(f"  {pair} ({len(files)} file(s))")
        for f in files[:3]:
            print(f"    - {f}")
        if len(files) > 3:
            print(f"    - ... +{len(files) - 3} more")


if __name__ == "__main__":
    main()
