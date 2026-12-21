"""
QuantForge TTrades Data Runner v0.1

Combines:
1. Market Context Engine
2. PO3 / AMD Engine

Preserves original OHLC data.
Does not generate trade entries.
Does not modify source datasets.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from quantforge.market_context.market_context_engine_v01 import (
    build_market_context,
)

from quantforge.market_context.po3_engine_v01 import (
    detect_po3,
)


def load_dataset(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(path)

    if path.suffix.lower() == ".parquet":
        df = pd.read_parquet(path)
    elif path.suffix.lower() == ".csv":
        df = pd.read_csv(path)
    else:
        raise ValueError("Input must be CSV or Parquet")

    df.columns = [str(c).lower() for c in df.columns]

    if "timestamp_utc" in df.columns:
        df["timestamp_utc"] = pd.to_datetime(
            df["timestamp_utc"], utc=True, errors="raise"
        )
        df = df.set_index("timestamp_utc")

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("Dataset requires timestamp_utc or DatetimeIndex")

    if df.index.tz is None:
        raise ValueError("Dataset timestamps must be timezone-aware")

    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError("Duplicate timestamps detected")

    required = {"open", "high", "low", "close"}
    missing = required - set(df.columns)

    if missing:
        raise ValueError(f"Missing OHLC columns: {sorted(missing)}")

    return df


def run_pipeline(
    source: pd.DataFrame,
    dealing_range_bars: int = 20,
) -> pd.DataFrame:

    print("Building Market Context features...")

    context = build_market_context(
        source,
        dealing_range_bars=dealing_range_bars,
    )

    print("Building PO3 / AMD features...")

    po3 = detect_po3(source)

    # Keep only newly generated PO3 columns.
    po3_columns = [
        col for col in po3.columns
        if col not in source.columns
    ]

    result = context.join(po3[po3_columns], how="left")

    if len(result) != len(source):
        raise RuntimeError("Output row count differs from input")

    if not result.index.equals(source.index):
        raise RuntimeError("Output timestamps differ from input")

    result["ttrades_pipeline_version"] = "0.1.0"

    return result


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)

    parser.add_argument(
        "--dealing-range-bars",
        type=int,
        default=20,
    )

    args = parser.parse_args()

    print(f"Loading: {args.input}")

    source = load_dataset(args.input)

    print(f"Input candles: {len(source):,}")
    print(f"First timestamp: {source.index.min()}")
    print(f"Last timestamp: {source.index.max()}")

    result = run_pipeline(
        source,
        dealing_range_bars=args.dealing_range_bars,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.output.suffix.lower() == ".parquet":
        result.to_parquet(args.output)
    elif args.output.suffix.lower() == ".csv":
        result.to_csv(args.output)
    else:
        raise ValueError("Output must be CSV or Parquet")

    print("\nPIPELINE COMPLETE")
    print(f"Rows: {len(result):,}")
    print(f"Features: {len(result.columns)}")
    print(f"Saved: {args.output}")

    print("\nMarket context distribution:")
    print(result["market_context"].value_counts().to_string())

    print("\nPO3 state distribution:")
    print(result["po3_state"].value_counts().to_string())


if __name__ == "__main__":
    main()
