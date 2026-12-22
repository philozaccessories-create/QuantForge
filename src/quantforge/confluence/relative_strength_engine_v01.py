"""
QuantForge Relative Strength Engine v0.1

Source basis:
    #19 - Advanced Relative Strength for Indices
    #36 - EURGBP for Relative Strength
    #37 - Currency Futures to Choose the Right Forex Pair
    #86 - Relative Strength & Weakness + SMT Divergence
    #92 - Mastering SMT: Spot Divergences in Trading

Purpose:
    Compare instruments using:
      1. ATR-normalised price expansion.
      2. Structural position and separation.
      3. Candle strength.
      4. Pairwise relative-strength divergence votes.

This is an analysis/ranking engine, NOT a trading strategy.
It does not generate entries or execute trades.

All input timestamps must be timezone-aware.
Calculations use current and historical candles only.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
import pandas as pd


VERSION = "0.1.0"

SOURCE_PROVENANCE = {
    "atr_expansion": ["#19", "#86"],
    "structural_separation": ["#19", "#86"],
    "candle_strength": ["#19", "#86"],
    "pairwise_divergence": ["#74", "#86", "#92"],
    "currency_pair_selection_context": ["#36", "#37"],
}


@dataclass(frozen=True)
class RelativeStrengthConfig:
    lookback: int = 20
    atr_period: int = 14
    weights: tuple[float, float, float, float] = (
        0.30, 0.25, 0.25, 0.20
    )
    minimum_instruments: int = 2

    def validate(self):
        if self.lookback < 2:
            raise ValueError("lookback must be at least 2")
        if self.atr_period < 2:
            raise ValueError("atr_period must be at least 2")
        if len(self.weights) != 4:
            raise ValueError("Exactly four weights are required")
        if any(w < 0 for w in self.weights):
            raise ValueError("Weights cannot be negative")
        if sum(self.weights) <= 0:
            raise ValueError("At least one weight must be positive")
        if self.minimum_instruments < 2:
            raise ValueError("minimum_instruments must be at least 2")


def validate_ohlc(name: str, frame: pd.DataFrame) -> pd.DataFrame:
    required = ["open", "high", "low", "close"]

    if not isinstance(frame, pd.DataFrame):
        raise TypeError(f"{name}: input must be a DataFrame")

    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError(f"{name}: index must be a DatetimeIndex")

    if frame.index.tz is None:
        raise ValueError(f"{name}: timestamps must be timezone-aware")

    if frame.index.has_duplicates:
        raise ValueError(f"{name}: duplicate timestamps found")

    missing = [c for c in required if c not in frame.columns]
    if missing:
        raise ValueError(f"{name}: missing columns {missing}")

    out = frame[required].copy()
    out.columns = required
    out = out.sort_index()
    out.index = out.index.tz_convert("UTC")

    for col in required:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    if out[required].isna().any().any():
        raise ValueError(f"{name}: OHLC contains missing/non-numeric values")

    if not np.isfinite(out[required].to_numpy()).all():
        raise ValueError(f"{name}: OHLC contains infinite values")

    invalid = (
        (out["high"] < out["low"])
        | (out["high"] < out["open"])
        | (out["high"] < out["close"])
        | (out["low"] > out["open"])
        | (out["low"] > out["close"])
    )

    if invalid.any():
        raise ValueError(f"{name}: invalid OHLC candle relationships")

    return out


def calculate_instrument_features(
    frame: pd.DataFrame,
    config: RelativeStrengthConfig,
) -> pd.DataFrame:
    """Calculate causal strength features for one instrument."""

    high = frame["high"]
    low = frame["low"]
    open_ = frame["open"]
    close = frame["close"]

    previous_close = close.shift(1)

    true_range = pd.concat(
        [
            high - low,
            (high - previous_close).abs(),
            (low - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    atr = true_range.rolling(
        config.atr_period,
        min_periods=config.atr_period,
    ).mean()

    # Price expansion adjusted for the instrument's own volatility.
    expansion = (
        close - close.shift(config.lookback)
    ) / atr.replace(0, np.nan)

    # Structural position uses only candles before the current candle.
    prior_high = high.shift(1).rolling(
        config.lookback,
        min_periods=config.lookback,
    ).max()

    prior_low = low.shift(1).rolling(
        config.lookback,
        min_periods=config.lookback,
    ).min()

    prior_range = (prior_high - prior_low).replace(0, np.nan)

    structural_position = (
        (close - prior_low) / prior_range
    )

    # Positive means close is nearer the high; negative means nearer the low.
    candle_range = (high - low).replace(0, np.nan)

    close_location = (
        (2 * close - high - low) / candle_range
    )

    body_strength = (
        (close - open_) / atr.replace(0, np.nan)
    )

    candle_strength = (
        0.60 * close_location + 0.40 * body_strength
    )

    return pd.DataFrame(
        {
            "atr": atr,
            "expansion_score": expansion,
            "structural_position": structural_position,
            "candle_strength": candle_strength,
            "prior_swing_high": prior_high,
            "prior_swing_low": prior_low,
        },
        index=frame.index,
    )


def calculate_pairwise_divergence(
    prices: Mapping[str, pd.DataFrame],
    lookback: int,
) -> pd.DataFrame:
    """
    Calculate relative-strength votes between instruments.

    Same-direction relationship assumption:
      - New high in one instrument, not the other:
        the instrument making the high receives a positive vote.
      - New low in one instrument, not the other:
        the instrument holding above its prior low receives a positive vote.

    These are relative-strength observations, not automatic reversal signals.
    """

    names = list(prices)
    indexes = [prices[n].index for n in names]
    union_index = indexes[0]

    for idx in indexes[1:]:
        union_index = union_index.union(idx)

    votes = pd.DataFrame(
        0.0, index=union_index.sort_values(), columns=names
    )
    observations = pd.DataFrame(
        0.0, index=union_index.sort_values(), columns=names
    )

    for i, name_a in enumerate(names):
        a = prices[name_a].reindex(votes.index)

        a_prior_high = a["high"].shift(1).rolling(
            lookback, min_periods=lookback
        ).max()

        a_prior_low = a["low"].shift(1).rolling(
            lookback, min_periods=lookback
        ).min()

        for name_b in names[i + 1:]:
            b = prices[name_b].reindex(votes.index)

            b_prior_high = b["high"].shift(1).rolling(
                lookback, min_periods=lookback
            ).max()

            b_prior_low = b["low"].shift(1).rolling(
                lookback, min_periods=lookback
            ).min()

            valid = (
                a["high"].notna()
                & a["low"].notna()
                & b["high"].notna()
                & b["low"].notna()
                & a_prior_high.notna()
                & a_prior_low.notna()
                & b_prior_high.notna()
                & b_prior_low.notna()
            )

            a_new_high = a["high"] > a_prior_high
            b_new_high = b["high"] > b_prior_high
            a_new_low = a["low"] < a_prior_low
            b_new_low = b["low"] < b_prior_low

            # High breakout: the instrument breaking out is relatively stronger.
            high_divergence = valid & (a_new_high != b_new_high)
            votes.loc[high_divergence & a_new_high, name_a] += 1
            votes.loc[high_divergence & b_new_high, name_b] += 1

            # Low divergence: the instrument resisting a new low is stronger.
            low_divergence = valid & (a_new_low != b_new_low)
            votes.loc[low_divergence & ~a_new_low, name_a] += 1
            votes.loc[low_divergence & ~b_new_low, name_b] += 1

            pair_observation = valid.astype(float)
            observations[name_a] += pair_observation
            observations[name_b] += pair_observation

    return votes.div(observations.replace(0, np.nan)).fillna(0.0)


def _cross_sectional_percentile(
    frame: pd.DataFrame,
    higher_is_stronger: bool = True,
) -> pd.DataFrame:
    return frame.rank(
        axis=1,
        pct=True,
        ascending=not higher_is_stronger,
        method="average",
    )


def build_relative_strength(
    instruments: Mapping[str, pd.DataFrame],
    config: RelativeStrengthConfig | None = None,
) -> pd.DataFrame:
    """
    Build a timestamped relative-strength ranking.

    Parameters
    ----------
    instruments:
        Mapping of instrument name to OHLC DataFrame.
        Each DataFrame needs open/high/low/close and a timezone-aware
        DatetimeIndex.

    Returns
    -------
    Long-form DataFrame:
        timestamp_utc, instrument, feature values, component scores,
        total score, rank and source provenance.
    """

    config = config or RelativeStrengthConfig()
    config.validate()

    if len(instruments) < config.minimum_instruments:
        raise ValueError(
            f"At least {config.minimum_instruments} instruments required"
        )

    cleaned = {
        name: validate_ohlc(name, frame)
        for name, frame in instruments.items()
    }

    if len(cleaned) != len(set(cleaned)):
        raise ValueError("Instrument names must be unique")

    features = {
        name: calculate_instrument_features(frame, config)
        for name, frame in cleaned.items()
    }

    names = list(cleaned)

    # Outer alignment preserves available candles.
    index = features[names[0]].index
    for name in names[1:]:
        index = index.union(features[name].index)
    index = index.sort_values()

    def wide(column):
        return pd.DataFrame(
            {
                name: features[name][column].reindex(index)
                for name in names
            },
            index=index,
        )

    expansion = wide("expansion_score")
    structure = wide("structural_position")
    candle = wide("candle_strength")

    divergence = calculate_pairwise_divergence(
        cleaned, config.lookback
    ).reindex(index).fillna(0.0)

    # Convert each measurement into a cross-instrument percentile.
    expansion_rank = _cross_sectional_percentile(expansion)
    structure_rank = _cross_sectional_percentile(structure)
    candle_rank = _cross_sectional_percentile(candle)
    divergence_rank = _cross_sectional_percentile(divergence)

    w_exp, w_struct, w_candle, w_smt = config.weights
    total_weight = sum(config.weights)

    score = (
        expansion_rank * w_exp
        + structure_rank * w_struct
        + candle_rank * w_candle
        + divergence_rank * w_smt
    ) / total_weight

    available = expansion.notna() & structure.notna() & candle.notna()
    score = score.where(available)

    rank = score.rank(
        axis=1,
        ascending=False,
        method="min",
    )

    rows = []

    for name in names:
        frame = pd.DataFrame(
            {
                "timestamp_utc": index,
                "instrument": name,
                "atr_normalised_expansion": expansion[name].to_numpy(),
                "structural_position": structure[name].to_numpy(),
                "candle_strength": candle[name].to_numpy(),
                "pairwise_divergence_vote": divergence[name].to_numpy(),
                "expansion_percentile": expansion_rank[name].to_numpy(),
                "structure_percentile": structure_rank[name].to_numpy(),
                "candle_percentile": candle_rank[name].to_numpy(),
                "divergence_percentile": divergence_rank[name].to_numpy(),
                "relative_strength_score": score[name].to_numpy(),
                "relative_strength_rank": rank[name].to_numpy(),
                "available_instruments": available.sum(axis=1).to_numpy(),
            }
        )
        rows.append(frame)

    result = pd.concat(rows, ignore_index=True)

    result["engine_version"] = VERSION
    result["source_ids"] = "19,36,37,74,86,92"
    result["is_trade_signal"] = False

    return result.sort_values(
        ["timestamp_utc", "relative_strength_rank", "instrument"],
        na_position="last",
    ).reset_index(drop=True)


def main():
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="QuantForge Relative Strength Engine v0.1"
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        help="Directory containing one CSV per instrument",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/relative_strength_v01.csv"),
    )
    parser.add_argument("--lookback", type=int, default=20)
    parser.add_argument("--atr-period", type=int, default=14)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        from tests.test_relative_strength_engine_v01 import run_tests
        run_tests()
        return

    if not args.input_dir or not args.input_dir.exists():
        parser.error("--input-dir must point to an existing directory")

    instruments = {}

    for path in sorted(args.input_dir.glob("*.csv")):
        frame = pd.read_csv(path)
        if "timestamp_utc" not in frame.columns:
            raise ValueError(f"{path}: missing timestamp_utc column")
        frame["timestamp_utc"] = pd.to_datetime(
            frame["timestamp_utc"], utc=True
        )
        frame = frame.set_index("timestamp_utc")
        instruments[path.stem.upper()] = frame

    if len(instruments) < 2:
        parser.error("At least two instrument CSV files are required")

    result = build_relative_strength(
        instruments,
        RelativeStrengthConfig(
            lookback=args.lookback,
            atr_period=args.atr_period,
        ),
    )

    args.output.parent.mkdir(parents=True, exist_ok=True)
    result.to_csv(args.output, index=False)

    print("QUANTFORGE RELATIVE STRENGTH ENGINE")
    print(f"Version: {VERSION}")
    print(f"Instruments: {len(instruments)}")
    print(f"Rows: {len(result):,}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
