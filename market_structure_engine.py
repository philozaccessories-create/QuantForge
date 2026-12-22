"""
QuantForge - Market Structure Engine
Sources:
#10 Relevant Swings
#56 Basic Market Structure
#71 Advanced Market Structure

Detects hierarchical swings and classifies market structure.
All pivots carry a confirmation timestamp to prevent look-ahead bias.
"""

from dataclasses import dataclass
import pandas as pd


@dataclass
class StructureConfig:
    short_left: int = 1
    short_right: int = 1
    equal_tolerance: float = 0.0


def validate_structure_data(data):
    required = ["open", "high", "low", "close"]

    if not isinstance(data, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")

    if not isinstance(data.index, pd.DatetimeIndex):
        raise ValueError("Data must have a DatetimeIndex.")

    if data.index.tz is None:
        raise ValueError("DatetimeIndex must be timezone-aware.")

    missing = [c for c in required if c not in data.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")

    df = data.copy()
    df.index = df.index.tz_convert("UTC")
    df = df.sort_index()

    if df.index.has_duplicates:
        raise ValueError("Duplicate timestamps found.")

    for col in required:
        df[col] = pd.to_numeric(df[col], errors="raise")

    if df[required].isna().any().any():
        raise ValueError("OHLC data contains missing values.")

    invalid = (
        (df["high"] < df[["open", "close", "low"]].max(axis=1))
        | (df["low"] > df[["open", "close", "high"]].min(axis=1))
    )

    if invalid.any():
        raise ValueError("Invalid OHLC relationships found.")

    return df


def detect_short_term_swings(data, config):
    """Detect confirmed local swing highs and lows."""

    left = config.short_left
    right = config.short_right

    if left < 1 or right < 1:
        raise ValueError("Swing windows must be at least 1.")

    records = []

    for i in range(left, len(data) - right):
        window = data.iloc[i-left:i+right+1]
        candle = data.iloc[i]

        previous_highs = data["high"].iloc[i-left:i]
        following_highs = data["high"].iloc[i+1:i+right+1]

        previous_lows = data["low"].iloc[i-left:i]
        following_lows = data["low"].iloc[i+1:i+right+1]

        is_high = (
            candle["high"] > previous_highs.max()
            and candle["high"] > following_highs.max()
        )

        is_low = (
            candle["low"] < previous_lows.min()
            and candle["low"] < following_lows.min()
        )

        # A pivot is not knowable until the final right-side
        # candle has CLOSED. Record that availability time.
        interval = data.index.to_series().diff().dropna().median()
        confirmed_at = data.index[i + right] + interval

        if is_high:
            records.append({
                "pivot_time": data.index[i],
                "confirmed_at": confirmed_at,
                "price": float(candle["high"]),
                "type": "high",
                "level": "short_term",
            })

        if is_low:
            records.append({
                "pivot_time": data.index[i],
                "confirmed_at": confirmed_at,
                "price": float(candle["low"]),
                "type": "low",
                "level": "short_term",
            })

    return pd.DataFrame(records)


def promote_swings(pivots, source_level, target_level):
    """
    Promote pivots using the hierarchical structure described in #71.

    A middle high above neighbouring highs becomes a higher-level high.
    A middle low below neighbouring lows becomes a higher-level low.
    """

    source = pivots[
        (pivots["level"] == source_level)
    ].copy()

    promoted = []

    for swing_type in ["high", "low"]:
        subset = source[source["type"] == swing_type].reset_index(drop=True)

        for i in range(1, len(subset) - 1):
            previous = subset.iloc[i - 1]
            current = subset.iloc[i]
            following = subset.iloc[i + 1]

            if swing_type == "high":
                qualifies = (
                    current["price"] > previous["price"]
                    and current["price"] > following["price"]
                )
            else:
                qualifies = (
                    current["price"] < previous["price"]
                    and current["price"] < following["price"]
                )

            if qualifies:
                promoted.append({
                    "pivot_time": current["pivot_time"],
                    "confirmed_at": following["confirmed_at"],
                    "price": current["price"],
                    "type": swing_type,
                    "level": target_level,
                })

    return pd.DataFrame(promoted)


def classify_swings(pivots, tolerance=0.0):
    """Classify each swing against the previous swing of the same type."""

    if pivots.empty:
        return pivots.copy()

    result = pivots.sort_values("confirmed_at").copy()
    result["classification"] = None

    for swing_type in ["high", "low"]:
        subset = result[result["type"] == swing_type].sort_values("pivot_time")

        previous_price = None

        for idx, row in subset.iterrows():
            price = row["price"]

            if previous_price is None:
                label = "initial_high" if swing_type == "high" else "initial_low"
            elif abs(price - previous_price) <= tolerance:
                label = "EQH" if swing_type == "high" else "EQL"
            elif swing_type == "high":
                label = "HH" if price > previous_price else "LH"
            else:
                label = "HL" if price > previous_price else "LL"

            result.at[idx, "classification"] = label
            previous_price = price

    return result.sort_values(["confirmed_at", "pivot_time"]).reset_index(drop=True)


def build_market_structure(data, config=None):
    """Build short-, intermediate- and long-term market structure."""

    config = config or StructureConfig()
    df = validate_structure_data(data)

    short = detect_short_term_swings(df, config)

    if short.empty:
        empty = pd.DataFrame()
        return {
            "pivots": empty,
            "latest": empty,
            "summary": {
                "status": "insufficient_structure",
                "short_term_swings": 0,
                "intermediate_term_swings": 0,
                "long_term_swings": 0,
            },
        }

    intermediate = promote_swings(
        short, "short_term", "intermediate_term"
    )

    combined = pd.concat([short, intermediate], ignore_index=True)

    long_term = promote_swings(
        combined, "intermediate_term", "long_term"
    )

    all_pivots = pd.concat(
        [short, intermediate, long_term],
        ignore_index=True
    )

    all_pivots = classify_swings(
        all_pivots, config.equal_tolerance
    )

    counts = all_pivots["level"].value_counts().to_dict()

    latest = (
        all_pivots.sort_values("confirmed_at")
        .groupby("level", group_keys=False)
        .tail(1)
        .reset_index(drop=True)
    )

    return {
        "pivots": all_pivots,
        "latest": latest,
        "summary": {
            "status": "structure_detected",
            "short_term_swings": counts.get("short_term", 0),
            "intermediate_term_swings": counts.get("intermediate_term", 0),
            "long_term_swings": counts.get("long_term", 0),
        },
    }


def get_structure_events(result):
    """Return confirmed structure events in chronological order."""

    pivots = result["pivots"]

    if pivots.empty:
        return pivots.copy()

    return pivots.sort_values(
        ["confirmed_at", "pivot_time"]
    ).reset_index(drop=True)


def run_self_checks():
    """Basic automated checks using synthetic data."""

    index = pd.date_range(
        "2026-01-01",
        periods=100,
        freq="1h",
        tz="UTC"
    )

    base = [100 + (i % 10) * 2 + (i // 10) for i in range(100)]

    data = pd.DataFrame(index=index)
    data["open"] = base
    data["close"] = [x + 0.5 for x in base]
    data["high"] = [x + 2 for x in base]
    data["low"] = [x - 2 for x in base]

    result = build_market_structure(data)

    assert "pivots" in result
    assert "summary" in result
    assert not result["pivots"].empty

    pivots = result["pivots"]

    assert (pivots["confirmed_at"] >= pivots["pivot_time"]).all()
    assert pivots["level"].isin([
        "short_term",
        "intermediate_term",
        "long_term"
    ]).all()

    assert pivots["classification"].notna().all()

    print("MARKET STRUCTURE ENGINE: SELF-CHECKS PASSED")
    print(result["summary"])


if __name__ == "__main__":
    run_self_checks()
