"""
QuantForge SMT Divergence Engine v0.1

Compares two synchronised instruments.

Same-direction relationship:
- Bearish SMT: one instrument breaks its previous swing high,
  while the other does not.
- Bullish SMT: one instrument breaks its previous swing low,
  while the other does not.

SMT is confluence, never an automatic trade entry.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


def load_data(path: Path) -> pd.DataFrame:
    if path.suffix.lower() == ".parquet":
        df = pd.read_parquet(path)
    else:
        df = pd.read_csv(path)

    df.columns = [str(c).lower() for c in df.columns]

    if "timestamp_utc" in df.columns:
        df["timestamp_utc"] = pd.to_datetime(
            df["timestamp_utc"], utc=True
        )
        df = df.set_index("timestamp_utc")

    if not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError(f"{path}: requires timestamp_utc column")

    if df.index.tz is None:
        raise ValueError(f"{path}: timestamps must be timezone-aware")

    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError(f"{path}: duplicate timestamps")

    for col in ("high", "low"):
        if col not in df.columns:
            raise ValueError(f"{path}: missing {col}")
        df[col] = pd.to_numeric(df[col], errors="coerce")

    if df[["high", "low"]].isna().any().any():
        raise ValueError(f"{path}: invalid high/low values")

    if (df["high"] < df["low"]).any():
        raise ValueError(f"{path}: high below low")

    return df[["high", "low"]]


def confirmed_swings(
    df: pd.DataFrame,
    left: int = 2,
    right: int = 2,
) -> pd.DataFrame:

    if left < 1 or right < 1:
        raise ValueError("Swing parameters must be positive")

    width = left + right + 1

    rolling_high = df["high"].rolling(
        width, center=True, min_periods=width
    ).max()

    rolling_low = df["low"].rolling(
        width, center=True, min_periods=width
    ).min()

    pivot_high = df["high"].shift(right)
    pivot_low = df["low"].shift(right)

    return pd.DataFrame(
        {
            "confirmed_high": pivot_high.where(
                pivot_high.eq(rolling_high.shift(right))
            ),
            "confirmed_low": pivot_low.where(
                pivot_low.eq(rolling_low.shift(right))
            ),
        },
        index=df.index,
    )


def detect_smt(
    primary: pd.DataFrame,
    comparison: pd.DataFrame,
    primary_name: str = "PRIMARY",
    comparison_name: str = "COMPARISON",
    left: int = 2,
    right: int = 2,
) -> pd.DataFrame:

    # Only timestamps available in BOTH instruments are compared.
    common = primary.join(
        comparison,
        how="inner",
        lsuffix="_primary",
        rsuffix="_comparison",
    )

    if common.empty:
        raise ValueError("No matching timestamps between instruments")

    p = common[["high_primary", "low_primary"]].rename(
        columns={"high_primary": "high", "low_primary": "low"}
    )
    c = common[["high_comparison", "low_comparison"]].rename(
        columns={"high_comparison": "high", "low_comparison": "low"}
    )

    p_swings = confirmed_swings(p, left, right)
    c_swings = confirmed_swings(c, left, right)

    out = common.copy()

    # Previous confirmed swing levels.
    # Shift(1) prevents using a swing confirmed on the current bar.
    out["primary_previous_swing_high"] = (
        p_swings["confirmed_high"].ffill().shift(1)
    )
    out["primary_previous_swing_low"] = (
        p_swings["confirmed_low"].ffill().shift(1)
    )

    out["comparison_previous_swing_high"] = (
        c_swings["confirmed_high"].ffill().shift(1)
    )
    out["comparison_previous_swing_low"] = (
        c_swings["confirmed_low"].ffill().shift(1)
    )

    p_hh = (
        out["high_primary"] > out["primary_previous_swing_high"]
    )
    c_hh = (
        out["high_comparison"] > out["comparison_previous_swing_high"]
    )

    p_ll = (
        out["low_primary"] < out["primary_previous_swing_low"]
    )
    c_ll = (
        out["low_comparison"] < out["comparison_previous_swing_low"]
    )

    valid_highs = (
        out["primary_previous_swing_high"].notna()
        & out["comparison_previous_swing_high"].notna()
    )
    valid_lows = (
        out["primary_previous_swing_low"].notna()
        & out["comparison_previous_swing_low"].notna()
    )

    # One market makes a new high while the other fails to do so.
    out["bearish_smt"] = valid_highs & (p_hh != c_hh)

    # One market makes a new low while the other fails to do so.
    out["bullish_smt"] = valid_lows & (p_ll != c_ll)

    out["smt_direction"] = np.select(
        [
            out["bullish_smt"] & ~out["bearish_smt"],
            out["bearish_smt"] & ~out["bullish_smt"],
            out["bullish_smt"] & out["bearish_smt"],
        ],
        [
            "bullish",
            "bearish",
            "conflicting",
        ],
        default="none",
    )

    out["primary_instrument"] = primary_name
    out["comparison_instrument"] = comparison_name
    out["smt_engine_version"] = "0.1.0"

    return out


def self_test():
    index = pd.date_range(
        "2025-01-01", periods=300, freq="5min", tz="UTC"
    )

    rng = np.random.default_rng(42)
    base = 1.10 + np.cumsum(rng.normal(0, 0.0002, 300))

    primary = pd.DataFrame(
        {
            "high": base + 0.0001,
            "low": base - 0.0001,
        },
        index=index,
    )

    comparison = pd.DataFrame(
        {
            "high": base * 1.05 + 0.0001,
            "low": base * 1.05 - 0.0001,
        },
        index=index,
    )

    result = detect_smt(primary, comparison)

    assert len(result) == 300
    assert result["bullish_smt"].dtype == bool
    assert result["bearish_smt"].dtype == bool
    assert result["smt_direction"].notna().all()

    # A synthetic divergence: primary makes a new high,
    # comparison does not.
    primary_test = primary.copy()
    comparison_test = comparison.copy()

    primary_test.iloc[250, primary_test.columns.get_loc("high")] += 0.01
    result_test = detect_smt(primary_test, comparison_test)

    assert result_test["bearish_smt"].any()

    print("SMT Engine v0.1 self-test: PASSED")
    print(f"Common candles: {len(result):,}")
    print(f"Synthetic bearish divergence detected: YES")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--primary", type=Path)
    parser.add_argument("--comparison", type=Path)
    parser.add_argument("--primary-name", default="PRIMARY")
    parser.add_argument("--comparison-name", default="COMPARISON")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--left", type=int, default=2)
    parser.add_argument("--right", type=int, default=2)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if not all([args.primary, args.comparison, args.output]):
        parser.error(
            "Provide --primary, --comparison and --output"
        )

    primary = load_data(args.primary)
    comparison = load_data(args.comparison)

    result = detect_smt(
        primary,
        comparison,
        args.primary_name,
        args.comparison_name,
        args.left,
        args.right,
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.output.suffix.lower() == ".parquet":
        result.to_parquet(args.output)
    else:
        result.to_csv(args.output)

    print("SMT analysis complete")
    print(f"Common candles: {len(result):,}")
    print(f"Bullish SMT: {result['bullish_smt'].sum():,}")
    print(f"Bearish SMT: {result['bearish_smt'].sum():,}")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
