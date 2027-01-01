from dataclasses import dataclass
from typing import Dict, Optional

import pandas as pd


# ============================================================
# QUANTFORGE — FRACTAL MODEL & TIMEFRAME ARCHITECTURE
# ============================================================

NY_TZ = "America/New_York"
UTC_TZ = "UTC"

# FX trading day convention: 5:00 PM New York to 5:00 PM NY.
# This automatically follows New York daylight-saving changes.
SESSION_ANCHOR_HOUR = 17

REQUIRED_COLUMNS = ["open", "high", "low", "close"]


# ------------------------------------------------------------
# 1. TIMEFRAME PROFILES
# ------------------------------------------------------------

@dataclass(frozen=True)
class TimeframeProfile:
    name: str
    bias: str
    structure: str
    entry: str


TIMEFRAME_PROFILES = {
    "standard_intraday": TimeframeProfile(
        "standard_intraday", "1D", "1h", "5min"
    ),
    "expansion_intraday": TimeframeProfile(
        "expansion_intraday", "1D", "4h", "15min"
    ),
    "scalping": TimeframeProfile(
        "scalping", "1h", "15min", "1min"
    ),
    "swing": TimeframeProfile(
        "swing", "1W", "1D", "4h"
    ),
    "position": TimeframeProfile(
        "position", "1M", "1W", "1D"
    ),
}


SUPPORTED_TIMEFRAMES = {
    "1min": "1min",
    "5min": "5min",
    "15min": "15min",
    "1h": "1h",
    "4h": "4h",
    "1D": "1D",
    "1W": "W-SUN",
}


# ------------------------------------------------------------
# 2. DATA VALIDATION
# ------------------------------------------------------------

def validate_ohlcv(data: pd.DataFrame) -> pd.DataFrame:
    """
    Validate and standardise source OHLCV data.

    Expected:
      - DatetimeIndex
      - Timezone-aware timestamps
      - OHLC columns
      - Optional volume column

    Timestamps represent candle OPEN times.
    """

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    missing = [c for c in REQUIRED_COLUMNS if c not in data.columns]

    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")

    if not isinstance(data.index, pd.DatetimeIndex):
        raise TypeError("Data must have a DatetimeIndex.")

    if data.index.tz is None:
        raise ValueError(
            "Timestamps must be timezone-aware. "
            "Do not silently assume a timezone."
        )

    df = data.copy()
    df.index = df.index.tz_convert(UTC_TZ)
    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError("Duplicate candle timestamps detected.")

    numeric_columns = REQUIRED_COLUMNS.copy()

    if "volume" in df.columns:
        numeric_columns.append("volume")

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    if df[numeric_columns].isna().any().any():
        raise ValueError("Missing or non-numeric OHLCV values detected.")

    invalid = (
        (df["high"] < df[["open", "close", "low"]].max(axis=1))
        | (df["low"] > df[["open", "close", "high"]].min(axis=1))
        | (df["high"] < df["low"])
    )

    if invalid.any():
        raise ValueError(
            f"Invalid OHLC relationships found in {int(invalid.sum())} rows."
        )

    if "volume" in df.columns and (df["volume"] < 0).any():
        raise ValueError("Negative volume detected.")

    return df


# ------------------------------------------------------------
# 3. TIMEFRAME RESAMPLING
# ------------------------------------------------------------

def _infer_base_interval(data: pd.DataFrame) -> pd.Timedelta:
    differences = data.index.to_series().diff().dropna()

    if differences.empty:
        raise ValueError("Not enough candles to infer source interval.")

    return differences.median()


def resample_ohlcv(
    data: pd.DataFrame,
    timeframe: str,
    drop_incomplete: bool = True,
) -> pd.DataFrame:
    """
    Resample lower-timeframe OHLCV into a higher timeframe.

    Session alignment:
      New York 5 PM for intraday and daily bars.

    Only completed candles are returned by default.
    """

    if timeframe not in SUPPORTED_TIMEFRAMES:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    df = validate_ohlcv(data)
    local = df.tz_convert(NY_TZ)

    rule = SUPPORTED_TIMEFRAMES[timeframe]

    aggregation = {
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last",
    }

    if "volume" in local.columns:
        aggregation["volume"] = "sum"

    if timeframe == "1W":
        # Sunday-ending weekly bars.
        result = local.resample(
            rule,
            label="left",
            closed="left",
            origin="start_day",
        ).agg(aggregation)
    else:
        result = local.resample(
            rule,
            label="left",
            closed="left",
            origin="start_day",
            offset=f"{SESSION_ANCHOR_HOUR}h",
        ).agg(aggregation)

    result = result.dropna(subset=REQUIRED_COLUMNS)

    if drop_incomplete and not result.empty:
        base_interval = _infer_base_interval(local)
        latest_available_time = local.index[-1] + base_interval

        if timeframe == "1W":
            duration = pd.Timedelta(days=7)
        else:
            duration = pd.Timedelta(rule)

        completed = result.index + duration <= latest_available_time
        result = result.loc[completed]

    result.index = result.index.tz_convert(UTC_TZ)
    result.index.name = "timestamp_utc"

    return result


# ------------------------------------------------------------
# 4. PREVIOUS-DAY REFERENCE LEVELS
# ------------------------------------------------------------

def add_previous_day_levels(
    intraday: pd.DataFrame,
    daily: pd.DataFrame,
) -> pd.DataFrame:
    """
    Add previous completed trading-day high, low and equilibrium.

    EQ = (previous high + previous low) / 2

    Uses only the previous completed daily candle.
    """

    intraday = validate_ohlcv(intraday)
    daily = validate_ohlcv(daily)

    if daily.empty:
        raise ValueError("Daily data is empty.")

    daily_local = daily.tz_convert(NY_TZ)
    intraday_local = intraday.tz_convert(NY_TZ)

    daily_reference = daily_local[["high", "low"]].copy()

    # Shift by one completed daily candle.
    daily_reference["previous_day_high"] = (
        daily_reference["high"].shift(1)
    )
    daily_reference["previous_day_low"] = (
        daily_reference["low"].shift(1)
    )

    daily_reference["previous_day_eq"] = (
        daily_reference["previous_day_high"]
        + daily_reference["previous_day_low"]
    ) / 2

    # Map each intraday candle to its New York trading session.
    daily_keys = (
        daily_reference.index - pd.Timedelta(hours=SESSION_ANCHOR_HOUR)
    ).date

    intraday_keys = (
        intraday_local.index - pd.Timedelta(hours=SESSION_ANCHOR_HOUR)
    ).date

    lookup = daily_reference.copy()
    lookup.index = daily_keys

    result = intraday.copy()

    for column in [
        "previous_day_high",
        "previous_day_low",
        "previous_day_eq",
    ]:
        result[column] = [
            lookup[column].get(key, float("nan"))
            for key in intraday_keys
        ]

    result["previous_day_location"] = "UNKNOWN"

    valid = result["previous_day_eq"].notna()

    result.loc[
        valid & (result["close"] > result["previous_day_eq"]),
        "previous_day_location"
    ] = "PREMIUM"

    result.loc[
        valid & (result["close"] < result["previous_day_eq"]),
        "previous_day_location"
    ] = "DISCOUNT"

    result.loc[
        valid & (result["close"] == result["previous_day_eq"]),
        "previous_day_location"
    ] = "AT_EQ"

    return result


# ------------------------------------------------------------
# 5. FRACTAL CANDLE CLOSURE DETECTION
# ------------------------------------------------------------

def detect_fractal_closures(
    data: pd.DataFrame,
    poi_confirmed: Optional[pd.Series] = None,
) -> pd.DataFrame:
    """
    Detect Candle 2 and Candle 3 closure patterns.

    Candle 2:
      - Sweeps previous candle high or low.
      - Closes back inside previous candle range.

    Candle 3:
      - Does not sweep previous candle high or low.
      - Closes beyond the previous candle BODY.

    A valid swing also requires a confirmed higher-timeframe POI.

    This identifies closure candidates, not complete trade entries.
    """

    df = validate_ohlcv(data).copy()

    previous_high = df["high"].shift(1)
    previous_low = df["low"].shift(1)
    previous_open = df["open"].shift(1)
    previous_close = df["close"].shift(1)

    previous_body_high = pd.concat(
        [previous_open, previous_close], axis=1
    ).max(axis=1)

    previous_body_low = pd.concat(
        [previous_open, previous_close], axis=1
    ).min(axis=1)

    swept_high = df["high"] > previous_high
    swept_low = df["low"] < previous_low

    close_inside_previous_range = (
        (df["close"] <= previous_high)
        & (df["close"] >= previous_low)
    )

    bullish_c2 = swept_low & close_inside_previous_range
    bearish_c2 = swept_high & close_inside_previous_range

    # A two-sided sweep is ambiguous.
    two_sided_sweep = swept_high & swept_low

    bullish_c2 = bullish_c2 & ~two_sided_sweep
    bearish_c2 = bearish_c2 & ~two_sided_sweep

    no_sweep = ~swept_high & ~swept_low

    bullish_c3 = (
        no_sweep
        & (df["close"] > previous_body_high)
    )

    bearish_c3 = (
        no_sweep
        & (df["close"] < previous_body_low)
    )

    df["swept_previous_high"] = swept_high
    df["swept_previous_low"] = swept_low
    df["two_sided_sweep"] = two_sided_sweep

    df["bullish_candle_2"] = bullish_c2
    df["bearish_candle_2"] = bearish_c2

    df["bullish_candle_3"] = bullish_c3
    df["bearish_candle_3"] = bearish_c3

    df["closure_type"] = "NONE"

    df.loc[bullish_c2, "closure_type"] = "BULLISH_CANDLE_2"
    df.loc[bearish_c2, "closure_type"] = "BEARISH_CANDLE_2"
    df.loc[bullish_c3, "closure_type"] = "BULLISH_CANDLE_3"
    df.loc[bearish_c3, "closure_type"] = "BEARISH_CANDLE_3"
    df.loc[two_sided_sweep, "closure_type"] = "AMBIGUOUS_SWEEP"

    if poi_confirmed is None:
        df["poi_confirmed"] = False
    else:
        aligned_poi = poi_confirmed.reindex(df.index).fillna(False)
        df["poi_confirmed"] = aligned_poi.astype(bool)

    df["valid_bullish_swing"] = (
        (bullish_c2 | bullish_c3) & df["poi_confirmed"]
    )

    df["valid_bearish_swing"] = (
        (bearish_c2 | bearish_c3) & df["poi_confirmed"]
    )

    return df


# ------------------------------------------------------------
# 6. BUILD THE TIMEFRAME ARCHITECTURE
# ------------------------------------------------------------

def build_timeframe_architecture(
    base_data: pd.DataFrame,
    profile_name: str = "standard_intraday",
) -> Dict[str, pd.DataFrame]:
    """
    Build the selected timeframe hierarchy from base OHLCV data.

    Returns:
      bias
      structure
      entry
      entry_with_previous_day_levels
      fractal_structure
      fractal_entry
    """

    if profile_name not in TIMEFRAME_PROFILES:
        raise ValueError(
            f"Unknown profile: {profile_name}. "
            f"Available: {list(TIMEFRAME_PROFILES)}"
        )

    base = validate_ohlcv(base_data)
    profile = TIMEFRAME_PROFILES[profile_name]

    bias = resample_ohlcv(base, profile.bias)
    structure = resample_ohlcv(base, profile.structure)
    entry = resample_ohlcv(base, profile.entry)

    if bias.empty or structure.empty or entry.empty:
        raise ValueError(
            "Insufficient completed candles to build this profile."
        )

    entry_with_levels = add_previous_day_levels(
        entry,
        resample_ohlcv(base, "1D"),
    )

    fractal_structure = detect_fractal_closures(structure)
    fractal_entry = detect_fractal_closures(entry)

    return {
        "bias": bias,
        "structure": structure,
        "entry": entry,
        "entry_with_previous_day_levels": entry_with_levels,
        "fractal_structure": fractal_structure,
        "fractal_entry": fractal_entry,
    }


# ------------------------------------------------------------
# 7. AUTOMATIC SELF-CHECKS
# ------------------------------------------------------------

def run_self_checks():
    """
    Basic mechanical checks.
    These do not replace real-market backtesting.
    """

    index = pd.date_range(
        "2026-01-05",
        periods=24 * 12,
        freq="5min",
        tz=UTC_TZ,
    )

    sample = pd.DataFrame(
        {
            "open": 1.1000,
            "high": 1.1010,
            "low": 1.0990,
            "close": 1.1005,
            "volume": 100,
        },
        index=index,
    )

    validated = validate_ohlcv(sample)
    assert validated.index.tz is not None

    hourly = resample_ohlcv(sample, "1h")
    assert not hourly.empty

    daily = resample_ohlcv(sample, "1D")
    assert not daily.empty

    closures = detect_fractal_closures(hourly)
    assert "closure_type" in closures.columns
    assert "valid_bullish_swing" in closures.columns

    for profile in TIMEFRAME_PROFILES.values():
        assert profile.bias in SUPPORTED_TIMEFRAMES
        assert profile.structure in SUPPORTED_TIMEFRAMES
        assert profile.entry in SUPPORTED_TIMEFRAMES

    # Candle 2 example: sweep the previous low and close back inside.
    test = pd.DataFrame(
        {
            "open":  [100, 99],
            "high":  [102, 101],
            "low":   [98, 97],
            "close": [101, 100],
        },
        index=pd.date_range(
            "2026-01-01", periods=2, freq="1h", tz=UTC_TZ
        ),
    )

    detected = detect_fractal_closures(test)

    assert detected.iloc[-1]["bullish_candle_2"]

    print("QUANTFORGE FRACTAL ARCHITECTURE: SELF-CHECKS PASSED")


if __name__ == "__main__":
    run_self_checks()
