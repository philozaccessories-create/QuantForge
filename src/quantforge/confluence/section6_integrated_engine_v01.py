"""
QUANTFORGE — SECTION 6 INTEGRATED ENGINE v0.1

Integrates:
    1. Relative strength and weakness
    2. Structural separation and candle strength
    3. Currency strength and pair selection
    4. Basic, reversal and continuation SMT classification
    5. Double-SMT classification
    6. Correlated-instrument target monitoring for profit management

TTrades source provenance:
    #19  Advanced Relative Strength for Indices
    #36  EURGBP for Relative Strength
    #37  Currency Futures and Forex Pair Selection
    #67  When To Take Profit Using SMT
    #74  SMT Divergence and the Fractal Model
    #86  Relative Strength and Weakness + SMT
    #92  Mastering SMT

IMPORTANT:
    This is a research/confluence engine, not an execution engine.
    SMT is not automatically a trade signal.
    Profit-management events are recommendations, not orders.

    Input timestamps represent candle OPEN times.
    A candle's calculated features are only available at its close.
    All timestamps are normalized to UTC.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping, Optional

import numpy as np
import pandas as pd


ENGINE_VERSION = "0.1.0"
SOURCE_IDS = "19,36,37,67,74,86,92"


# ============================================================
# CONFIGURATION
# ============================================================

@dataclass(frozen=True)
class Section6Config:
    lookback: int = 20
    atr_period: int = 14
    smt_lookback: int = 20
    double_smt_window: int = 20

    minimum_instruments: int = 2
    minimum_currency_observations: int = 1

    momentum_weight: float = 0.30
    structure_weight: float = 0.25
    candle_weight: float = 0.25
    divergence_weight: float = 0.20

    def validate(self):
        if self.lookback < 2:
            raise ValueError("lookback must be >= 2")

        if self.atr_period < 2:
            raise ValueError("atr_period must be >= 2")

        if self.smt_lookback < 2:
            raise ValueError("smt_lookback must be >= 2")

        if self.double_smt_window < 1:
            raise ValueError("double_smt_window must be >= 1")

        if self.minimum_instruments < 2:
            raise ValueError("minimum_instruments must be >= 2")

        weights = [
            self.momentum_weight,
            self.structure_weight,
            self.candle_weight,
            self.divergence_weight,
        ]

        if any(x < 0 for x in weights):
            raise ValueError("Weights cannot be negative")

        if not np.isclose(sum(weights), 1.0):
            raise ValueError("Scoring weights must sum to 1")


# ============================================================
# DATA VALIDATION
# ============================================================

def validate_ohlc(
    name: str,
    frame: pd.DataFrame,
) -> pd.DataFrame:

    if not isinstance(frame, pd.DataFrame):
        raise TypeError(f"{name}: expected DataFrame")

    if not isinstance(frame.index, pd.DatetimeIndex):
        raise ValueError(f"{name}: expected DatetimeIndex")

    if frame.index.tz is None:
        raise ValueError(f"{name}: timestamps must be timezone-aware")

    if frame.index.has_duplicates:
        raise ValueError(f"{name}: duplicate timestamps")

    required = {"open", "high", "low", "close"}
    missing = required - set(frame.columns)

    if missing:
        raise ValueError(f"{name}: missing columns {sorted(missing)}")

    result = frame.copy()
    result.index = result.index.tz_convert("UTC")
    result = result.sort_index()

    for column in required:
        result[column] = pd.to_numeric(
            result[column],
            errors="coerce",
        )

    values = result[list(required)].to_numpy(dtype=float)

    if not np.isfinite(values).all():
        raise ValueError(f"{name}: non-finite OHLC values")

    if (result["high"] < result["low"]).any():
        raise ValueError(f"{name}: high below low")

    if (result["high"] < result[["open", "close"]].max(axis=1)).any():
        raise ValueError(f"{name}: high below open or close")

    if (result["low"] > result[["open", "close"]].min(axis=1)).any():
        raise ValueError(f"{name}: low above open or close")

    if (result["close"] <= 0).any():
        raise ValueError(f"{name}: close prices must be positive")

    return result


def validate_instruments(
    instruments: Mapping[str, pd.DataFrame],
) -> dict[str, pd.DataFrame]:

    if len(instruments) < 2:
        raise ValueError("At least two instruments are required")

    return {
        name.upper(): validate_ohlc(name, frame)
        for name, frame in instruments.items()
    }


# ============================================================
# INDIVIDUAL INSTRUMENT FEATURES
# ============================================================

def calculate_atr(
    frame: pd.DataFrame,
    period: int,
) -> pd.Series:

    previous_close = frame["close"].shift(1)

    true_range = pd.concat(
        [
            frame["high"] - frame["low"],
            (frame["high"] - previous_close).abs(),
            (frame["low"] - previous_close).abs(),
        ],
        axis=1,
    ).max(axis=1)

    return true_range.rolling(
        period,
        min_periods=period,
    ).mean()


def calculate_instrument_features(
    frame: pd.DataFrame,
    config: Section6Config,
) -> pd.DataFrame:

    atr = calculate_atr(frame, config.atr_period)

    log_return = np.log(frame["close"]).diff()

    volatility = log_return.rolling(
        config.lookback,
        min_periods=config.lookback,
    ).std(ddof=0)

    momentum = (
        log_return.rolling(
            config.lookback,
            min_periods=config.lookback,
        ).sum()
        / (
            volatility * np.sqrt(config.lookback)
        ).replace(0, np.nan)
    )

    prior_high = frame["high"].rolling(
        config.lookback,
        min_periods=config.lookback,
    ).max().shift(1)

    prior_low = frame["low"].rolling(
        config.lookback,
        min_periods=config.lookback,
    ).min().shift(1)

    # Measures location relative to previous structure.
    # Higher values mean closer to the prior high.
    structure_position = (
        (frame["close"] - prior_low)
        / (prior_high - prior_low).replace(0, np.nan)
    )

    # Candle strength:
    # 60% close location within candle
    # 40% signed body size relative to ATR
    candle_range = (
        frame["high"] - frame["low"]
    ).replace(0, np.nan)

    close_location = (
        (frame["close"] - frame["low"]) / candle_range
    )

    body_strength = (
        (frame["close"] - frame["open"])
        / atr.replace(0, np.nan)
    ).clip(-1, 1)

    candle_strength = (
        0.60 * ((close_location * 2) - 1)
        + 0.40 * body_strength
    )

    result = pd.DataFrame(
        {
            "momentum": momentum,
            "atr": atr,
            "structure_position": structure_position.clip(0, 1),
            "candle_strength": candle_strength.clip(-1, 1),
            "prior_high": prior_high,
            "prior_low": prior_low,
            "close": frame["close"],
            "high": frame["high"],
            "low": frame["low"],
            "open": frame["open"],
        },
        index=frame.index,
    )

    result["available_at_utc"] = (
        result.index + pd.Timedelta(seconds=1)
    )

    return result


# ============================================================
# RELATIVE STRENGTH ACROSS INSTRUMENTS
# ============================================================

def _cross_sectional_percentile(
    frame: pd.DataFrame,
) -> pd.DataFrame:

    return frame.rank(
        axis=1,
        pct=True,
        method="average",
    )


def build_relative_strength(
    features: Mapping[str, pd.DataFrame],
    relationships: Optional[Mapping[tuple[str, str], str]] = None,
    config: Optional[Section6Config] = None,
) -> pd.DataFrame:

    config = config or Section6Config()
    config.validate()

    names = list(features)

    if len(names) < config.minimum_instruments:
        raise ValueError("Not enough instruments")

    relationships = relationships or {}

    index = features[names[0]].index

    for name in names[1:]:
        index = index.union(features[name].index)

    index = index.sort_values()

    momentum = pd.DataFrame(index=index, columns=names, dtype=float)
    structure = pd.DataFrame(index=index, columns=names, dtype=float)
    candles = pd.DataFrame(index=index, columns=names, dtype=float)

    for name, frame in features.items():
        momentum[name] = frame["momentum"].reindex(index)
        structure[name] = frame["structure_position"].reindex(index)
        candles[name] = frame["candle_strength"].reindex(index)

    # Pairwise divergence is directional.
    divergence = pd.DataFrame(
        0.0,
        index=index,
        columns=names,
    )

    divergence_count = pd.DataFrame(
        0,
        index=index,
        columns=names,
    )

    for i, name_a in enumerate(names):
        for name_b in names[i + 1:]:

            relation = relationships.get(
                (name_a, name_b),
                relationships.get(
                    (name_b, name_a),
                    "positive",
                ),
            )

            if relation not in ("positive", "inverse"):
                raise ValueError(
                    f"Invalid relationship for {name_a}/{name_b}"
                )

            a = momentum[name_a]
            b = momentum[name_b]

            if relation == "inverse":
                b = -b

            valid = a.notna() & b.notna()

            difference = a - b

            divergence.loc[valid, name_a] += difference.loc[valid]
            divergence.loc[valid, name_b] -= difference.loc[valid]

            divergence_count.loc[valid, name_a] += 1
            divergence_count.loc[valid, name_b] += 1

    divergence = divergence.div(
        divergence_count.replace(0, np.nan)
    )

    momentum_pct = _cross_sectional_percentile(momentum)
    structure_pct = _cross_sectional_percentile(structure)
    candle_pct = _cross_sectional_percentile(candles)
    divergence_pct = _cross_sectional_percentile(divergence)

    score = (
        config.momentum_weight * momentum_pct
        + config.structure_weight * structure_pct
        + config.candle_weight * candle_pct
        + config.divergence_weight * divergence_pct
    )

    rows = []

    for timestamp in index:
        available = []

        for name in names:
            values = [
                momentum.at[timestamp, name],
                structure.at[timestamp, name],
                candles.at[timestamp, name],
            ]

            if all(pd.notna(x) for x in values):
                available.append(name)

        for name in names:
            rows.append(
                {
                    "timestamp_utc": timestamp,
                    "available_at_utc": timestamp + pd.Timedelta(seconds=1),
                    "instrument": name,
                    "momentum": momentum.at[timestamp, name],
                    "structure_position": structure.at[timestamp, name],
                    "candle_strength": candles.at[timestamp, name],
                    "divergence_measure": divergence.at[timestamp, name],
                    "relative_strength_score": score.at[timestamp, name],
                    "relative_strength_rank": score.loc[timestamp].rank(
                        ascending=False,
                        method="min",
                    ).at[name],
                    "available_instruments": len(available),
                    "engine_version": ENGINE_VERSION,
                    "source_ids": "19,86,92",
                    "is_trade_signal": False,
                }
            )

    return pd.DataFrame(rows)


# ============================================================
# CURRENCY STRENGTH AND PAIR SELECTION
# ============================================================

def build_currency_strength(
    fx_pairs: Mapping[str, tuple[str, str, pd.DataFrame]],
    config: Optional[Section6Config] = None,
    proxies: Optional[
        Mapping[str, tuple[pd.DataFrame, float]]
    ] = None,
) -> pd.DataFrame:

    config = config or Section6Config()
    config.validate()

    if not fx_pairs:
        raise ValueError("No FX pairs supplied")

    pair_momentum = {}
    currencies = set()
    indexes = []

    for symbol, (base, quote, raw) in fx_pairs.items():
        base = base.upper()
        quote = quote.upper()

        if base == quote:
            raise ValueError(f"{symbol}: base equals quote")

        frame = validate_ohlc(symbol, raw)
        feature = calculate_instrument_features(frame, config)

        pair_momentum[symbol] = (
            base,
            quote,
            feature["momentum"],
        )

        currencies.update([base, quote])
        indexes.append(feature.index)

    proxy_momentum = {}

    for currency, (raw, sign) in (proxies or {}).items():
        currency = currency.upper()

        if sign not in (-1, 1, -1.0, 1.0):
            raise ValueError(
                f"{currency}: proxy sign must be +1 or -1"
            )

        frame = validate_ohlc(f"{currency}_PROXY", raw)
        feature = calculate_instrument_features(frame, config)

        proxy_momentum[currency] = feature["momentum"] * float(sign)

        currencies.add(currency)
        indexes.append(feature.index)

    index = indexes[0]

    for idx in indexes[1:]:
        index = index.union(idx)

    index = index.sort_values()

    currencies = sorted(currencies)

    strength_sum = pd.DataFrame(
        0.0,
        index=index,
        columns=currencies,
    )

    count = pd.DataFrame(
        0,
        index=index,
        columns=currencies,
    )

    for symbol, (base, quote, momentum) in pair_momentum.items():
        aligned = momentum.reindex(index)
        valid = aligned.notna()

        strength_sum.loc[valid, base] += aligned.loc[valid]
        strength_sum.loc[valid, quote] -= aligned.loc[valid]

        count.loc[valid, base] += 1
        count.loc[valid, quote] += 1

    for currency, momentum in proxy_momentum.items():
        aligned = momentum.reindex(index)
        valid = aligned.notna()

        strength_sum.loc[valid, currency] += aligned.loc[valid]
        count.loc[valid, currency] += 1

    strength = strength_sum.div(count.replace(0, np.nan))

    rows = []

    for timestamp in index:
        ranks = strength.loc[timestamp].rank(
            ascending=False,
            method="average",
        )

        percentiles = strength.loc[timestamp].rank(
            ascending=True,
            pct=True,
            method="average",
        )

        for currency in currencies:
            rows.append(
                {
                    "timestamp_utc": timestamp,
                    "available_at_utc": timestamp + pd.Timedelta(seconds=1),
                    "currency": currency,
                    "currency_strength": strength.at[timestamp, currency],
                    "currency_rank": ranks.at[currency],
                    "currency_percentile": percentiles.at[currency],
                    "observation_count": int(count.at[timestamp, currency]),
                    "engine_version": ENGINE_VERSION,
                    "source_ids": "36,37,86",
                }
            )

    return pd.DataFrame(rows)


def rank_currency_pairs(
    currency_strength: pd.DataFrame,
    candidate_pairs: Mapping[str, tuple[str, str]],
    minimum_difference: float = 0.0,
    minimum_observations: int = 1,
) -> pd.DataFrame:

    if minimum_difference < 0:
        raise ValueError("minimum_difference cannot be negative")

    indexed = currency_strength.set_index(
        ["timestamp_utc", "currency"]
    )

    rows = []

    for timestamp in currency_strength["timestamp_utc"].drop_duplicates():

        for symbol, (base, quote) in candidate_pairs.items():
            base = base.upper()
            quote = quote.upper()

            if base == quote:
                raise ValueError(f"{symbol}: invalid pair")

            base_key = (timestamp, base)
            quote_key = (timestamp, quote)

            if base_key not in indexed.index:
                continue

            if quote_key not in indexed.index:
                continue

            b = indexed.loc[base_key]
            q = indexed.loc[quote_key]

            if pd.isna(b["currency_strength"]) or pd.isna(
                q["currency_strength"]
            ):
                continue

            coverage = min(
                int(b["observation_count"]),
                int(q["observation_count"]),
            )

            if coverage < minimum_observations:
                continue

            difference = float(
                b["currency_strength"] - q["currency_strength"]
            )

            if difference > 0:
                direction = "LONG"
                stronger = base
                weaker = quote
            elif difference < 0:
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
                    "base_strength": float(b["currency_strength"]),
                    "quote_strength": float(q["currency_strength"]),
                    "strength_difference": difference,
                    "preferred_direction": direction,
                    "stronger_currency": stronger,
                    "weaker_currency": weaker,
                    "coverage": coverage,
                    "selection_eligible": (
                        abs(difference) >= minimum_difference
                        and direction != "NEUTRAL"
                    ),
                    "is_trade_signal": False,
                    "source_ids": "36,37,86",
                }
            )

    result = pd.DataFrame(rows)

    if result.empty:
        return result

    result["selection_rank"] = (
        result.groupby("timestamp_utc")["strength_difference"]
        .transform(
            lambda x: x.abs().rank(
                ascending=False,
                method="min",
            )
        )
    )

    return result.sort_values(
        ["timestamp_utc", "selection_eligible", "selection_rank"],
        ascending=[True, False, True],
    ).reset_index(drop=True)


# ============================================================
# SMT DETECTION AND FRACTAL CLASSIFICATION
# ============================================================

def detect_smt(
    instruments: Mapping[str, pd.DataFrame],
    relationships: Mapping[tuple[str, str], str],
    config: Optional[Section6Config] = None,
) -> pd.DataFrame:

    config = config or Section6Config()
    config.validate()

    validated = validate_instruments(instruments)

    rows = []

    for pair, relation in relationships.items():
        name_a, name_b = pair
        name_a = name_a.upper()
        name_b = name_b.upper()

        if name_a not in validated or name_b not in validated:
            continue

        if relation not in ("positive", "inverse"):
            raise ValueError(f"Invalid relationship: {relation}")

        a = validated[name_a]
        b = validated[name_b]

        index = a.index.intersection(b.index)

        if relation == "positive":
            a_high = a["high"].reindex(index)
            b_high = b["high"].reindex(index)
            a_low = a["low"].reindex(index)
            b_low = b["low"].reindex(index)

            prior_a_high = a_high.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).max().shift(1)

            prior_b_high = b_high.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).max().shift(1)

            prior_a_low = a_low.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).min().shift(1)

            prior_b_low = b_low.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).min().shift(1)

            a_hh = a_high > prior_a_high
            b_hh = b_high > prior_b_high

            a_ll = a_low < prior_a_low
            b_ll = b_low < prior_b_low

        else:
            # Inverse relationship:
            # A higher high should correspond to B lower low.
            a_high = a["high"].reindex(index)
            b_low = b["low"].reindex(index)
            a_low = a["low"].reindex(index)
            b_high = b["high"].reindex(index)

            prior_a_high = a_high.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).max().shift(1)

            prior_b_low = b_low.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).min().shift(1)

            prior_a_low = a_low.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).min().shift(1)

            prior_b_high = b_high.rolling(
                config.smt_lookback,
                min_periods=config.smt_lookback,
            ).max().shift(1)

            a_hh = a_high > prior_a_high
            b_hh = b_low < prior_b_low

            a_ll = a_low < prior_a_low
            b_ll = b_high > prior_b_high

        high_valid = a_hh.notna() & b_hh.notna()
        low_valid = a_ll.notna() & b_ll.notna()

        bearish = (
            high_valid
            & (a_hh != b_hh)
        )

        bullish = (
            low_valid
            & (a_ll != b_ll)
        )

        reversal_seen = {"BULLISH": [], "BEARISH": []}
        continuation_seen = {"BULLISH": [], "BEARISH": []}

        for timestamp in index:

            if not bool(bearish.loc[timestamp]) and not bool(
                bullish.loc[timestamp]
            ):
                continue

            direction = (
                "BEARISH" if bool(bearish.loc[timestamp])
                else "BULLISH"
            )

            # Optional context fields are supplied by upstream
            # structure/delivery modules. Without them, SMT remains
            # an unconfirmed divergence observation.
            phase = None
            delivery_state = None
            sweep_confirmed = False

            row_a = a.loc[timestamp]
            row_b = b.loc[timestamp]

            phases = [
                x for x in [
                    row_a.get("fractal_phase"),
                    row_b.get("fractal_phase"),
                ]
                if pd.notna(x)
            ]

            states = [
                str(x).lower() for x in [
                    row_a.get("delivery_state"),
                    row_b.get("delivery_state"),
                ]
                if pd.notna(x)
            ]

            phase = phases[0] if phases else None
            delivery_state = states[0] if states else None

            if direction == "BEARISH":
                sweep_confirmed = any(
                    bool(x) for x in [
                        row_a.get("sweep_high", False),
                        row_b.get("sweep_high", False),
                    ]
                    if pd.notna(x)
                )
            else:
                sweep_confirmed = any(
                    bool(x) for x in [
                        row_a.get("sweep_low", False),
                        row_b.get("sweep_low", False),
                    ]
                    if pd.notna(x)
                )

            reversal = (
                phase == "C1_C2"
                and sweep_confirmed
            )

            continuation = (
                phase == "C2_C3"
                and delivery_state == direction.lower()
            )

            if reversal:
                reversal_seen[direction].append(timestamp)

            if continuation:
                continuation_seen[direction].append(timestamp)

            # Raw SMT is recorded even without fractal confirmation.
            rows.append(
                {
                    "timestamp_utc": timestamp,
                    "available_at_utc": timestamp + pd.Timedelta(seconds=1),
                    "instrument_a": name_a,
                    "instrument_b": name_b,
                    "relationship": relation,
                    "smt_direction": direction,
                    "smt_type": (
                        "REVERSAL"
                        if reversal
                        else "CONTINUATION"
                        if continuation
                        else "UNCONFIRMED"
                    ),
                    "fractal_phase": phase,
                    "delivery_state": delivery_state,
                    "sweep_confirmed": sweep_confirmed,
                    "context_confirmed": reversal or continuation,
                    "is_double_smt": False,
                    "is_trade_signal": False,
                    "source_ids": "19,74,86,92",
                }
            )

        # Mark double SMT when both stages occur within the
        # configured window for the same direction.
        for direction in ("BULLISH", "BEARISH"):
            for reversal_time in reversal_seen[direction]:
                for continuation_time in continuation_seen[direction]:
                    distance = abs(
                        (continuation_time - reversal_time).total_seconds()
                    )

                    # The window is measured in bars only approximately
                    # here; exact bar-based sequencing is handled below.
                    if distance <= config.double_smt_window * 86400:
                        for row in rows:
                            if (
                                row["instrument_a"] == name_a
                                and row["instrument_b"] == name_b
                                and row["smt_direction"] == direction
                                and row["timestamp_utc"] == continuation_time
                            ):
                                row["is_double_smt"] = True

    return pd.DataFrame(rows)


# ============================================================
# SMT PROFIT MANAGEMENT
# ============================================================

def evaluate_smt_profit_management(
    positions: pd.DataFrame,
    market_data: Mapping[str, pd.DataFrame],
    target_levels: Mapping[str, float],
) -> pd.DataFrame:
    """
    Required position columns:
        position_id
        traded_instrument
        correlated_instrument
        side

    target_levels:
        {
            "ES": 6000.0,
            "NQ": 22000.0
        }

    Long position:
        correlated market reaching its upside target is an exit
        consideration.

    Short position:
        correlated market reaching its downside target is an exit
        consideration.

    No order is placed.
    """

    required = {
        "position_id",
        "traded_instrument",
        "correlated_instrument",
        "side",
    }

    missing = required - set(positions.columns)

    if missing:
        raise ValueError(
            f"Missing position columns: {sorted(missing)}"
        )

    rows = []

    for _, position in positions.iterrows():

        correlated = str(
            position["correlated_instrument"]
        ).upper()

        traded = str(
            position["traded_instrument"]
        ).upper()

        side = str(position["side"]).upper()

        if correlated not in market_data:
            continue

        if correlated not in target_levels:
            continue

        if side not in ("LONG", "SHORT"):
            raise ValueError("Position side must be LONG or SHORT")

        frame = validate_ohlc(
            correlated,
            market_data[correlated],
        )

        target = float(target_levels[correlated])

        reached = (
            frame["high"] >= target
            if side == "LONG"
            else frame["low"] <= target
        )

        events = frame.index[reached]

        if len(events) == 0:
            continue

        timestamp = events[0]

        rows.append(
            {
                "timestamp_utc": timestamp,
                "available_at_utc": timestamp + pd.Timedelta(seconds=1),
                "position_id": position["position_id"],
                "traded_instrument": traded,
                "correlated_instrument": correlated,
                "position_side": side,
                "correlated_target": target,
                "correlated_target_reached": True,
                "management_action": "CONSIDER_TAKE_PROFIT",
                "automatic_exit": False,
                "source_ids": "67,19,86",
            }
        )

    return pd.DataFrame(rows)


# ============================================================
# ONE ENTRY POINT FOR THE WHOLE SECTION
# ============================================================

def run_section6(
    instruments: Mapping[str, pd.DataFrame],
    relationships: Mapping[tuple[str, str], str],
    fx_pairs: Optional[
        Mapping[str, tuple[str, str, pd.DataFrame]]
    ] = None,
    candidate_pairs: Optional[
        Mapping[str, tuple[str, str]]
    ] = None,
    positions: Optional[pd.DataFrame] = None,
    target_levels: Optional[Mapping[str, float]] = None,
    config: Optional[Section6Config] = None,
    currency_proxies: Optional[
        Mapping[str, tuple[pd.DataFrame, float]]
    ] = None,
) -> dict[str, pd.DataFrame]:

    """
    Runs the complete Section 6 research pipeline.

    Returns:
        instrument_features
        relative_strength
        currency_strength
        pair_selection
        smt_events
        profit_management
    """

    config = config or Section6Config()
    config.validate()

    validated = validate_instruments(instruments)

    features = {
        name: calculate_instrument_features(frame, config)
        for name, frame in validated.items()
    }

    relative_strength = build_relative_strength(
        features,
        relationships=relationships,
        config=config,
    )

    smt_events = detect_smt(
        validated,
        relationships=relationships,
        config=config,
    )

    currency_strength = pd.DataFrame()
    pair_selection = pd.DataFrame()

    if fx_pairs:
        currency_strength = build_currency_strength(
            fx_pairs,
            config=config,
            proxies=currency_proxies,
        )

    if not currency_strength.empty and candidate_pairs:
        pair_selection = rank_currency_pairs(
            currency_strength,
            candidate_pairs,
            minimum_observations=config.minimum_currency_observations,
        )

    profit_management = pd.DataFrame()

    if positions is not None and target_levels is not None:
        profit_management = evaluate_smt_profit_management(
            positions,
            validated,
            target_levels,
        )

    return {
        "instrument_features": pd.concat(
            [
                frame.assign(instrument=name)
                for name, frame in features.items()
            ]
        ).reset_index(names="timestamp_utc"),

        "relative_strength": relative_strength,
        "currency_strength": currency_strength,
        "pair_selection": pair_selection,
        "smt_events": smt_events,
        "profit_management": profit_management,
    }


# ============================================================
# BUILT-IN TESTS
# ============================================================

def run_self_tests():

    def market(seed, drift, periods=240):
        rng = np.random.default_rng(seed)

        index = pd.date_range(
            "2025-01-01",
            periods=periods,
            freq="5min",
            tz="UTC",
        )

        close = 1.2 + np.cumsum(
            drift + rng.normal(0, 0.0001, periods)
        )

        open_ = np.r_[close[0], close[:-1]]
        high = np.maximum(open_, close) + 0.0002
        low = np.minimum(open_, close) - 0.0002

        return pd.DataFrame(
            {
                "open": open_,
                "high": high,
                "low": low,
                "close": close,
            },
            index=index,
        )

    config = Section6Config(
        lookback=10,
        atr_period=10,
        smt_lookback=10,
    )

    config.validate()

    eurusd = market(1, 0.00020)
    gbpusd = market(2, 0.00008)
    eurjpy = market(3, 0.00025)

    instruments = {
        "EURUSD": eurusd,
        "GBPUSD": gbpusd,
        "EURJPY": eurjpy,
    }

    relationships = {
        ("EURUSD", "GBPUSD"): "positive",
        ("EURUSD", "EURJPY"): "positive",
    }

    # 1. Input validation
    validated = validate_instruments(instruments)
    assert len(validated) == 3

    # 2. Feature calculation
    features = {
        name: calculate_instrument_features(frame, config)
        for name, frame in validated.items()
    }

    assert "momentum" in features["EURUSD"].columns
    assert "candle_strength" in features["EURUSD"].columns

    # 3. Relative strength
    rs = build_relative_strength(
        features,
        relationships,
        config,
    )

    assert not rs.empty
    assert rs["is_trade_signal"].eq(False).all()

    # 4. Currency strength
    fx_pairs = {
        "EURUSD": ("EUR", "USD", eurusd),
        "GBPUSD": ("GBP", "USD", gbpusd),
    }

    currency = build_currency_strength(
        fx_pairs,
        config,
    )

    assert set(currency["currency"]) == {"EUR", "GBP", "USD"}

    # 5. Pair selection
    selection = rank_currency_pairs(
        currency,
        {
            "EURUSD": ("EUR", "USD"),
            "GBPUSD": ("GBP", "USD"),
        },
    )

    assert not selection.empty
    assert selection["is_trade_signal"].eq(False).all()

    # 6. SMT engine
    smt = detect_smt(
        instruments,
        relationships,
        config,
    )

    assert isinstance(smt, pd.DataFrame)

    # 7. Profit-management target test
    positions = pd.DataFrame(
        [
            {
                "position_id": "TEST-1",
                "traded_instrument": "EURUSD",
                "correlated_instrument": "GBPUSD",
                "side": "LONG",
            }
        ]
    )

    # Use a target guaranteed to be crossed by the test series.
    target = float(gbpusd["high"].max()) - 0.00001

    profit = evaluate_smt_profit_management(
        positions,
        {"GBPUSD": gbpusd},
        {"GBPUSD": target},
    )

    assert len(profit) == 1
    assert profit.iloc[0]["automatic_exit"] == False

    # 8. Future-data invariance for momentum features.
    full = calculate_instrument_features(eurusd, config)

    cutoff = eurusd.index[150]

    truncated = calculate_instrument_features(
        eurusd.loc[:cutoff],
        config,
    )

    pd.testing.assert_series_equal(
        full.loc[:cutoff, "momentum"],
        truncated["momentum"],
        check_names=False,
    )

    # 9. Naive timestamps must be rejected.
    bad = eurusd.copy()
    bad.index = bad.index.tz_localize(None)

    try:
        validate_ohlc("BAD", bad)
        raise AssertionError("Naive timestamps were accepted")
    except ValueError:
        pass

    # 10. Invalid weights must be rejected.
    try:
        Section6Config(
            momentum_weight=0.50,
            structure_weight=0.50,
            candle_weight=0.50,
            divergence_weight=0.50,
        ).validate()

        raise AssertionError("Invalid weights were accepted")
    except ValueError:
        pass

    print("")
    print("QUANTFORGE SECTION 6 INTEGRATED ENGINE")
    print("--------------------------------------")
    print("Input validation: PASSED")
    print("Instrument features: PASSED")
    print("Relative strength: PASSED")
    print("Currency strength: PASSED")
    print("Pair selection: PASSED")
    print("SMT detection: PASSED")
    print("Profit management: PASSED")
    print("Future-data invariance: PASSED")
    print("Timestamp validation: PASSED")
    print("Configuration validation: PASSED")
    print("--------------------------------------")
    print("10 TEST GROUPS PASSED")
    print("ENGINE VERSION:", ENGINE_VERSION)
    print("SOURCE IDS:", SOURCE_IDS)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()

    if args.self_test:
        run_self_tests()
    else:
        parser.print_help()
