"""
QuantForge Fibonacci Projection Engine v0.1

Calculates bullish and bearish Fibonacci expansion targets.

Provisional geometry:
- Bullish: project the measured leg above its high.
- Bearish: project the measured leg below its low.

This is a target calculator, NOT an entry signal.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


DEFAULT_RATIOS = (1.0, 1.272, 1.414, 1.618, 2.0, 2.618)


def project_fibonacci(
    df: pd.DataFrame,
    ratios: tuple[float, ...] = DEFAULT_RATIOS,
) -> pd.DataFrame:

    data = df.copy()
    data.columns = [str(c).lower() for c in data.columns]

    required = {"leg_low", "leg_high", "direction"}
    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if not ratios or any(not np.isfinite(r) or r <= 0 for r in ratios):
        raise ValueError("Projection ratios must be positive finite numbers")

    data["leg_low"] = pd.to_numeric(data["leg_low"], errors="coerce")
    data["leg_high"] = pd.to_numeric(data["leg_high"], errors="coerce")

    if data[["leg_low", "leg_high"]].isna().any().any():
        raise ValueError("Leg prices contain missing or invalid values")

    if (data["leg_high"] <= data["leg_low"]).any():
        raise ValueError("Each leg_high must exceed leg_low")

    direction = data["direction"].astype(str).str.lower()

    invalid = ~direction.isin(["bullish", "bearish"])
    if invalid.any():
        raise ValueError("direction must be bullish or bearish")

    data["leg_size"] = data["leg_high"] - data["leg_low"]

    for ratio in ratios:
        label = str(ratio).replace(".", "_")

        bullish_target = data["leg_high"] + data["leg_size"] * (ratio - 1)
        bearish_target = data["leg_low"] - data["leg_size"] * (ratio - 1)

        data[f"fib_{label}"] = np.where(
            direction == "bullish",
            bullish_target,
            bearish_target,
        )

    data["projection_method"] = "measured_leg_expansion"
    data["projection_engine_version"] = "0.1.0"

    return data


def self_test():
    sample = pd.DataFrame({
        "leg_low": [100.0, 200.0],
        "leg_high": [110.0, 220.0],
        "direction": ["bullish", "bearish"],
    })

    result = project_fibonacci(sample)

    assert np.isclose(result.loc[0, "fib_1_0"], 110.0)
    assert np.isclose(result.loc[0, "fib_1_618"], 116.18)
    assert np.isclose(result.loc[1, "fib_1_0"], 200.0)
    assert np.isclose(result.loc[1, "fib_1_618"], 187.64)

    print("Fibonacci Projection Engine v0.1: PASSED")
    print(result.to_string(index=False))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        self_test()
        return

    if args.input is None or args.output is None:
        parser.error("Provide --input and --output, or use --self-test")

    if args.input.suffix.lower() == ".parquet":
        frame = pd.read_parquet(args.input)
    else:
        frame = pd.read_csv(args.input)

    result = project_fibonacci(frame)

    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.output.suffix.lower() == ".parquet":
        result.to_parquet(args.output, index=False)
    else:
        result.to_csv(args.output, index=False)

    print(f"Processed {len(result):,} legs")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
