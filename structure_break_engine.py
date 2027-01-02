"""QuantForge structural break classification: BOS versus MSS.

BOS is a confirmed close through a swing in the established structural trend.
MSS is a confirmed close through the opposing swing against that trend.
CISD remains a separate delivery-state event. All pivots must be confirmed
before the break candle opens; availability is the break candle close.
"""
from __future__ import annotations
import pandas as pd


def _validate(data):
    if not isinstance(data, pd.DataFrame):
        raise TypeError("data must be a pandas DataFrame")
    if not isinstance(data.index, pd.DatetimeIndex) or data.index.tz is None:
        raise ValueError("timezone-aware DatetimeIndex required")
    required = {"open", "high", "low", "close"}
    missing = required.difference(data.columns)
    if missing:
        raise ValueError(f"missing OHLC columns: {sorted(missing)}")
    df = data.sort_index().copy()
    if df.index.has_duplicates or df[list(required)].isna().any().any():
        raise ValueError("duplicate timestamps or missing OHLC values")
    if (df["high"] < df[["open", "close", "low"]].max(axis=1)).any():
        raise ValueError("invalid candle high")
    if (df["low"] > df[["open", "close", "high"]].min(axis=1)).any():
        raise ValueError("invalid candle low")
    return df


def _latest_unique_swings(pivots, timestamp):
    required = {"pivot_time", "confirmed_at", "price", "type"}
    if pivots is None or pivots.empty or not required.issubset(pivots.columns):
        return {"high": pd.DataFrame(), "low": pd.DataFrame()}
    known = pivots.loc[pivots["confirmed_at"] <= timestamp].copy()
    if known.empty:
        return {"high": pd.DataFrame(), "low": pd.DataFrame()}
    rank = {"long_term": 3, "intermediate_term": 2, "short_term": 1}
    levels = known["level"] if "level" in known else pd.Series("short_term", index=known.index)
    known["_rank"] = levels.map(rank).fillna(0)
    known = known.sort_values(["_rank", "confirmed_at"], ascending=[False, True])
    known = known.drop_duplicates(["type", "pivot_time"], keep="first")
    return {kind: known.loc[known["type"] == kind].sort_values("pivot_time").reset_index(drop=True)
            for kind in ("high", "low")}


def _trend_state(swings):
    highs, lows = swings["high"], swings["low"]
    if len(highs) < 2 or len(lows) < 2:
        return "unknown"
    h0, h1 = float(highs.iloc[-2]["price"]), float(highs.iloc[-1]["price"])
    l0, l1 = float(lows.iloc[-2]["price"]), float(lows.iloc[-1]["price"])
    if h1 > h0 and l1 > l0:
        return "bullish"
    if h1 < h0 and l1 < l0:
        return "bearish"
    return "transitioning"


def detect_structural_breaks(data, structure_result, timeframe_duration="5min"):
    df = _validate(data)
    pivots = structure_result.get("pivots", pd.DataFrame())
    duration = pd.Timedelta(timeframe_duration)
    if duration <= pd.Timedelta(0):
        raise ValueError("timeframe_duration must be positive")
    columns = ["event_time", "available_at", "event_type", "direction",
               "trend_before", "trend_after", "broken_level", "broken_price",
               "pivot_type", "pivot_time", "ambiguous_break", "source"]
    records, consumed = [], set()
    for i in range(1, len(df)):
        timestamp = df.index[i]
        swings = _latest_unique_swings(pivots, timestamp)
        trend = _trend_state(swings)
        previous_close, close = float(df["close"].iloc[i-1]), float(df["close"].iloc[i])
        candidates = []
        if not swings["high"].empty:
            pivot = swings["high"].iloc[-1]
            price = float(pivot["price"])
            if previous_close <= price and close > price:
                candidates.append(("high", pivot, "bullish"))
        if not swings["low"].empty:
            pivot = swings["low"].iloc[-1]
            price = float(pivot["price"])
            if previous_close >= price and close < price:
                candidates.append(("low", pivot, "bearish"))
        if not candidates:
            continue
        ambiguous = len(candidates) > 1
        for pivot_type, pivot, direction in candidates:
            key = (pivot_type, str(pivot["pivot_time"]), direction)
            if key in consumed:
                continue
            consumed.add(key)
            if ambiguous or trend == "transitioning":
                event_type, trend_after = "AMBIGUOUS", "unknown"
            elif trend == "unknown":
                event_type, trend_after = "INITIAL_BREAK", direction
            elif direction == trend:
                event_type, trend_after = "BOS", trend
            else:
                event_type, trend_after = "MSS", direction
            records.append({
                "event_time": timestamp, "available_at": timestamp + duration,
                "event_type": event_type, "direction": direction,
                "trend_before": trend, "trend_after": trend_after,
                "broken_level": pivot["pivot_time"], "broken_price": float(pivot["price"]),
                "pivot_type": pivot_type, "pivot_time": pivot["pivot_time"],
                "ambiguous_break": ambiguous, "source": "structural_break",
            })
    return pd.DataFrame(records, columns=columns)


def detect_bos(data, structure_result, timeframe_duration="5min"):
    events = detect_structural_breaks(data, structure_result, timeframe_duration)
    return events.loc[events["event_type"] == "BOS"].reset_index(drop=True)


def detect_mss(data, structure_result, timeframe_duration="5min"):
    events = detect_structural_breaks(data, structure_result, timeframe_duration)
    return events.loc[events["event_type"] == "MSS"].reset_index(drop=True)
