"""
QuantForge Standard Deviation Projection Engine v0.1

Projects configurable standard-deviation distances from a
user-supplied reference price.

This is a mathematical target calculator, not a trade signal.
The measured leg and reference price must come from confirmed
market structure or a separately defined event.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd


DEFAULT_MULTIPLIERS = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)


def project_standard_deviation(
    df: pd.DataFrame,
    multipliers: tuple[float, ...] = DEFAULT_MULTIPLIERS,
) -> pd.DataFrame:

    data = df.copy()
    data.columns = [str(c).lower() for c in data.columns]

    required = {"reference_price", "measured_move", "direction"}
    missing = required - set(data.columns)

    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")

    if not multipliers or any(
        not np.isfinite(x) or x <= 0 for x in multipliers
    ):
        raise ValueError("Multipliers must be positive finite numbers")

    for col in ("reference_price", "measured_move"):
        data[col] = pd.to_numeric(data[col], errors="coerce")

    if data[["reference_price", "measured_move"]].isna().any().any():
        raise ValueError("Invalid reference price or measured move")

    if (data["measured_move"] <= 0).any():
        raise ValueError("Measured move must be positive")

    direction = data["direction"].astype(str).str.lower()

    if not direction.isin(["bullish", "bearish"]).all():
        raise ValueError("Direction must be bullish or bearish")

    sign = np.where(direction == "bullish", 1.0, -1.0)

    for multiplier in multipliers:
        label = str(multiplier).replace(".", "_")
        data[f"sd_{label}"] = (
            data["reference_price"]
            + sign * data["measured_move"] * multiplier
        )

    data["projection_method"] = "measured_move_standard_deviation"
    data["projection_engine_version"] = "0.1.0"

    return data


def self_test():
    sample = pd.DataFrame({
        "reference_price": [100.0, 200.0],
        "measured_move": [10.0, 20.0],
        "direction": ["bullish", "bearish"],
    })

    result = project_standard_deviation(sample)

    assert np.isclose(result.loc[0, "sd_1_0"], 110.0)
    assert np.isclose(result.loc[0, "sd_2_0"], 120.0)
    assert np.isclose(result.loc[1, "sd_1_0"], 180.0)
    assert np.isclose(result.loc[1, "sd_2_0"], 160.0)

    print("Standard Deviation Projection Engine v0.1: PASSED")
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

    result = project_standard_deviation(frame)

    args.output.parent.mkdir(parents=True, exist_ok=True)

    if args.output.suffix.lower() == ".parquet":
        result.to_parquet(args.output, index=False)
    else:
        result.to_csv(args.output, index=False)

    print(f"Processed {len(result):,} projections")
    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
