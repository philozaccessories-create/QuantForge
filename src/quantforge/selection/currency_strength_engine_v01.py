"""
QuantForge Currency Strength and Pair Selection Engine v0.1

Source provenance:
    #36 - EURGBP for Relative Strength (EU vs GU)
    #37 - Using Currency Futures to Choose the Right Forex Pair
    #86 - Relative Strength & Weakness + SMT Divergence

Purpose:
    1. Estimate individual currency strength from FX pairs.
    2. Optionally incorporate currency futures/index proxies.
    3. Rank currencies.
    4. Rank possible FX pairs by strongest-versus-weakest separation.

This module does not generate entries or execute trades.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
import pandas as pd


VERSION = "0.1.0"


@dataclass(frozen=True)
class CurrencyStrengthConfig:
    lookback: int = 20
    minimum_pair_observations: int = 2
    minimum_currency_coverage: int = 1
    minimum_strength_difference: float = 0.0

    def validate(self):
        if self.lookback < 2:
            raise ValueError("lookback must be at least 2")
        if self.minimum_pair_observations < 1:
            raise ValueError("minimum_pair_observations must be positive")
        if self.minimum_currency_coverage < 1:
            raise ValueError("minimum_currency_coverage must be positive")
        if self.minimum_strength_difference < 0:
            raise ValueError("minimum_strength_difference cannot be negative")


def validate_close(name: str, frame: pd.DataFrame) -> pd.Series:
    if not isinstance(frame, pd.DataFrame):
        raise TypeError(f"{name}: expected a DataFrame")

    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError(f"{name}: expected a DatetimeIndex")

    if frame.index.tz is None:
        raise ValueError(f"{name}: timestamps must be timezone-aware")

    if frame.index.has_duplicates:
        raise ValueError(f"{name}: duplicate timestamps")

    if "close" not in frame.columns:
        raise ValueError(f"{name}: missing close column")

    close = pd.to_numeric(frame["close"], errors="coerce").copy()
    close.index = close.index.tz_convert("UTC")
    close = close.sort_index()

    if close.isna().any() or not np.isfinite(close.to_numpy()).all():
        raise ValueError(f"{name}: invalid close prices")

    if (close <= 0).any():
        raise ValueError(f"{name}: prices must be positive")

    return close


def normalised_momentum(
    close: pd.Series,
    lookback: int,
) -> pd.Series:
    """
    Calculate log return divided by rolling return volatility.

    This makes the movement of different instruments more comparable.
    """

    log_return = np.log(close).diff()

    volatility = log_return.rolling(
        lookback,
        min_periods=lookback,
    ).std(ddof=0)

    momentum = (
        log_return.rolling(lookback, min_periods=lookback).sum()
        / (volatility * np.sqrt(lookback)).replace(0, np.nan)
    )

    return momentum.replace([np.inf, -np.inf], np.nan)


def calculate_currency_strength(
    fx_pairs: Mapping[str, tuple[str, str, pd.DataFrame]],
    config: CurrencyStrengthConfig | None = None,
    currency_proxies: Mapping[str, tuple[pd.DataFrame, float]] | None = None,
) -> pd.DataFrame:
    """
    Calculate currency strength.

    fx_pairs format:
        {
            "EURUSD": ("EUR", "USD", eurusd_dataframe),
            "GBPUSD": ("GBP", "USD", gbpusd_dataframe),
        }

    A positive pair return means the BASE currency is strengthening
    relative to the QUOTE currency.

    currency_proxies format:
        {
            "USD": (dxy_dataframe, +1.0),
            "EUR": (eur_future_dataframe, +1.0),
        }

    Proxy sign:
        +1 = rising proxy price means currency strength.
        -1 = rising proxy price means currency weakness.

    IMPORTANT:
        Supply the correct sign for each futures contract.
        Contract quotation conventions differ.
    """

    config = config or CurrencyStrengthConfig()
    config.validate()

    if not fx_pairs:
        raise ValueError("At least one FX pair is required")

    observations = {}
    currencies = set()
    indexes = []

    for symbol, definition in fx_pairs.items():
        if len(definition) != 3:
            raise ValueError(
                f"{symbol}: expected (base, quote, dataframe)"
            )

        base, quote, frame = definition
        base = str(base).upper()
        quote = str(quote).upper()

        if not base or not quote or base == quote:
            raise ValueError(f"{symbol}: invalid currency definitions")

        currencies.update([base, quote])

        close = validate_close(symbol, frame)
        momentum = normalised_momentum(close, config.lookback)

        # Pair rising: base stronger, quote weaker.
        observations[(base, quote, symbol)] = momentum
        indexes.append(momentum.index)

    proxy_observations = {}

    for currency, definition in (currency_proxies or {}).items():
        currency = currency.upper()
        frame, sign = definition

        if sign not in (-1, 1, -1.0, 1.0):
            raise ValueError(
                f"{currency}: proxy sign must be +1 or -1"
            )

        close = validate_close(f"{currency}_PROXY", frame)
        momentum = normalised_momentum(close, config.lookback)

        proxy_observations[currency] = momentum * float(sign)
        currencies.add(currency)
        indexes.append(momentum.index)

    index = indexes[0]
    for idx in indexes[1:]:
        index = index.union(idx)
    index = index.sort_values()

    strength_sum = pd.DataFrame(
        0.0, index=index, columns=sorted(currencies)
    )
    observation_count = pd.DataFrame(
        0, index=index, columns=sorted(currencies)
    )

    # Each FX pair contributes opposite evidence to its two currencies.
    for (base, quote, symbol), momentum in observations.items():
        aligned = momentum.reindex(index)

        valid = aligned.notna()
        strength_sum.loc[valid, base] += aligned.loc[valid]
        strength_sum.loc[valid, quote] -= aligned.loc[valid]

        observation_count.loc[valid, base] += 1
        observation_count.loc[valid, quote] += 1

    # Optional futures/index proxy evidence.
    for currency, momentum in proxy_observations.items():
        aligned = momentum.reindex(index)
        valid = aligned.notna()

        strength_sum.loc[valid, currency] += aligned.loc[valid]
        observation_count.loc[valid, currency] += 1

    strength = strength_sum.div(
        observation_count.replace(0, np.nan)
    )

    # Convert raw currency scores into a comparable cross-sectional rank.
    ranks = strength.rank(
        axis=1,
        ascending=False,
        method="average",
    )

    percentile = strength.rank(
        axis=1,
        ascending=True,
        pct=True,
        method="average",
    )

    rows = []

    for timestamp in index:
        for currency in sorted(currencies):
            rows.append(
                {
                    "timestamp_utc": timestamp,
                    "currency": currency,
                    "currency_strength": strength.at[timestamp, currency],
                    "currency_rank": ranks.at[timestamp, currency],
                    "currency_percentile": percentile.at[
                        timestamp, currency
                    ],
                    "observation_count": int(
                        observation_count.at[timestamp, currency]
                    ),
                    "engine_version": VERSION,
                    "source_ids": "36,37,86",
                }
            )

    return pd.DataFrame(rows)


def select_currency_pairs(
    currency_strength: pd.DataFrame,
    candidate_pairs: Mapping[str, tuple[str, str]],
    config: CurrencyStrengthConfig | None = None,
) -> pd.DataFrame:
    """
    Rank candidate FX pairs using their base-versus-quote strength gap.

    Positive gap:
        Base currency stronger -> bullish pair bias.

    Negative gap:
        Quote currency stronger -> bearish pair bias.

    This is a selection preference, not an entry signal.
    """

    config = config or CurrencyStrengthConfig()
    config.validate()

    required = {
        "timestamp_utc",
        "currency",
        "currency_strength",
        "currency_rank",
        "observation_count",
    }

    missing = required - set(currency_strength.columns)
    if missing:
        raise ValueError(f"Missing strength columns: {sorted(missing)}")

    if not candidate_pairs:
        raise ValueError("At least one candidate pair is required")

    indexed = currency_strength.set_index(
        ["timestamp_utc", "currency"]
    )

    rows = []

    for timestamp in currency_strength["timestamp_utc"].drop_duplicates():
        for symbol, (base, quote) in candidate_pairs.items():
            base = base.upper()
            quote = quote.upper()

            if base == quote:
                raise ValueError(f"{symbol}: base and quote cannot match")

            base_key = (timestamp, base)
            quote_key = (timestamp, quote)

            if base_key not in indexed.index or quote_key not in indexed.index:
                continue

            base_row = indexed.loc[base_key]
            quote_row = indexed.loc[quote_key]

            base_score = base_row["currency_strength"]
            quote_score = quote_row["currency_strength"]

            coverage = min(
                int(base_row["observation_count"]),
                int(quote_row["observation_count"]),
            )

            valid = (
                pd.notna(base_score)
                and pd.notna(quote_score)
                and coverage >= config.minimum_currency_coverage
            )

            if not valid:
                continue

            gap = float(base_score - quote_score)

            if gap > 0:
                direction = "LONG"
                stronger = base
                weaker = quote
            elif gap < 0:
                direction = "SHORT"
                stronger = quote
                weaker = base
            else:
                direction = "NEUTRAL"
                stronger = None
                weaker = None

            rows.append(
                {
                    "timestamp_utc": timestamp,
                    "pair": symbol,
                    "base_currency": base,
                    "quote_currency": quote,
                    "base_strength": float(base_score),
                    "quote_strength": float(quote_score),
                    "strength_difference": gap,
                    "preferred_direction": direction,
                    "stronger_currency": stronger,
                    "weaker_currency": weaker,
                    "coverage": coverage,
                    "selection_eligible": (
                        abs(gap) >= config.minimum_strength_difference
                        and direction != "NEUTRAL"
                    ),
                    "is_trade_signal": False,
                    "engine_version": VERSION,
                    "source_ids": "36,37,86",
                }
            )

    result = pd.DataFrame(rows)

    if result.empty:
        return result

    result["selection_rank"] = (
        result.groupby("timestamp_utc")["strength_difference"]
        .transform(lambda x: x.abs().rank(ascending=False, method="min"))
    )

    result = result.sort_values(
        ["timestamp_utc", "selection_eligible", "selection_rank"],
        ascending=[True, False, True],
    )

    return result.reset_index(drop=True)


def main():
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(
        description="QuantForge Currency Strength Engine v0.1"
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        required=True,
        help="Folder containing pair CSVs named EURUSD.csv, GBPUSD.csv etc.",
    )
    parser.add_argument(
        "--pairs",
        required=True,
        help="Comma-separated pairs, e.g. EURUSD,GBPUSD,EURGBP",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("reports/currency_strength_v01"),
    )
    parser.add_argument("--lookback", type=int, default=20)
    args = parser.parse_args()

    fx_pairs = {}
    candidate_pairs = {}

    for symbol in args.pairs.upper().split(","):
        symbol = symbol.strip()

        if len(symbol) != 6:
            raise ValueError(
                f"{symbol}: expected a six-letter FX symbol such as EURUSD"
            )

        path = args.input_dir / f"{symbol}.csv"

        if not path.exists():
            raise FileNotFoundError(path)

        frame = pd.read_csv(path)

        if "timestamp_utc" not in frame.columns:
            raise ValueError(f"{path}: missing timestamp_utc")

        frame["timestamp_utc"] = pd.to_datetime(
            frame["timestamp_utc"], utc=True
        )
        frame = frame.set_index("timestamp_utc")

        base, quote = symbol[:3], symbol[3:]
        fx_pairs[symbol] = (base, quote, frame)
        candidate_pairs[symbol] = (base, quote)

    config = CurrencyStrengthConfig(lookback=args.lookback)

    strength = calculate_currency_strength(
        fx_pairs,
        config=config,
    )

    selection = select_currency_pairs(
        strength,
        candidate_pairs,
        config=config,
    )

    args.output_dir.mkdir(parents=True, exist_ok=True)

    strength.to_csv(
        args.output_dir / "currency_strength.csv",
        index=False,
    )
    selection.to_csv(
        args.output_dir / "pair_selection.csv",
        index=False,
    )

    print("QUANTFORGE CURRENCY STRENGTH ENGINE")
    print(f"Pairs analysed: {len(fx_pairs)}")
    print(f"Currencies ranked: {strength['currency'].nunique()}")
    print(f"Selection rows: {len(selection):,}")
    print(f"Saved to: {args.output_dir}")


if __name__ == "__main__":
    main()
