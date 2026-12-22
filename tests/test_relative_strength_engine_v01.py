"""Tests for QuantForge Relative Strength Engine v0.1."""

import numpy as np
import pandas as pd

from src.quantforge.confluence.relative_strength_engine_v01 import (
    RelativeStrengthConfig,
    build_relative_strength,
    validate_ohlc,
)


def make_market(seed, drift, periods=180):
    rng = np.random.default_rng(seed)
    index = pd.date_range(
        "2025-01-01", periods=periods, freq="5min", tz="UTC"
    )

    returns = drift + rng.normal(0, 0.0003, periods)
    close = 1.10 + np.cumsum(returns)
    open_ = np.r_[close[0], close[:-1]]

    spread = rng.uniform(0.0001, 0.0004, periods)
    high = np.maximum(open_, close) + spread
    low = np.minimum(open_, close) - spread

    return pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
        },
        index=index,
    )


def run_tests():
    # 1. Basic output and ranking.
    strong = make_market(1, 0.00015)
    weak = make_market(2, -0.00010)
    middle = make_market(3, 0.00002)

    result = build_relative_strength(
        {"STRONG": strong, "WEAK": weak, "MIDDLE": middle}
    )

    assert not result.empty
    assert set(result["instrument"]) == {
        "STRONG", "WEAK", "MIDDLE"
    }
    assert result["is_trade_signal"].eq(False).all()
    assert result["engine_version"].eq("0.1.0").all()

    # 2. Output timestamps remain UTC.
    assert str(result["timestamp_utc"].dt.tz) == "UTC"

    # 3. Future-data invariance:
    # Appending future candles must not alter earlier results.
    full = build_relative_strength(
        {"STRONG": strong, "WEAK": weak, "MIDDLE": middle}
    )

    cutoff = strong.index[130]
    truncated = build_relative_strength(
        {
            "STRONG": strong.loc[:cutoff],
            "WEAK": weak.loc[:cutoff],
            "MIDDLE": middle.loc[:cutoff],
        }
    )

    cols = [
        "timestamp_utc",
        "instrument",
        "relative_strength_score",
        "relative_strength_rank",
    ]

    a = full.loc[full["timestamp_utc"] <= cutoff, cols].reset_index(drop=True)
    b = truncated[cols].reset_index(drop=True)

    pd.testing.assert_frame_equal(a, b)

    # 4. Missing candles are retained as missing, not fabricated.
    missing = weak.drop(weak.index[90])
    result_missing = build_relative_strength(
        {"STRONG": strong, "WEAK": missing, "MIDDLE": middle}
    )
    assert result_missing["timestamp_utc"].nunique() == len(strong.index)

    # 5. Naive timestamps must be rejected.
    bad = strong.copy()
    bad.index = bad.index.tz_localize(None)

    try:
        validate_ohlc("BAD", bad)
        raise AssertionError("Naive timestamps were not rejected")
    except ValueError:
        pass

    # 6. Invalid candle geometry must be rejected.
    bad = strong.copy()
    bad.iloc[20, bad.columns.get_loc("high")] = 0.5

    try:
        validate_ohlc("BAD", bad)
        raise AssertionError("Invalid OHLC was not rejected")
    except ValueError:
        pass

    # 7. Duplicate timestamps must be rejected.
    bad = pd.concat([strong, strong.iloc[[0]]]).sort_index()

    try:
        validate_ohlc("BAD", bad)
        raise AssertionError("Duplicate timestamps were not rejected")
    except ValueError:
        pass

    # 8. Configuration validation.
    try:
        RelativeStrengthConfig(weights=(1, 1, 1)).validate()
        raise AssertionError("Invalid weights were not rejected")
    except ValueError:
        pass

    print("RELATIVE STRENGTH ENGINE v0.1")
    print("8 test groups passed.")
    print("Future-data invariance: PASSED")
    print("Missing-candle handling: PASSED")
    print("Timestamp and OHLC validation: PASSED")


if __name__ == "__main__":
    run_tests()
