"""Standalone QuantForge Fractal Model v1: Daily bias -> 1H setup -> 5M entry.

Research code. Places no orders and leaves original git engines untouched.
"""
from __future__ import annotations

import argparse
from collections import Counter

import pandas as pd

from cisd_core import find_cisd

H1, M5 = pd.Timedelta("1h"), pd.Timedelta("5min")
COLS = ["open", "high", "low", "close"]


def resample(m5, rule):
    local = m5.tz_convert("America/New_York")
    wall = local.index.tz_localize(None) + pd.Timedelta("7h")
    key = wall.floor(rule)
    out = local[COLS].groupby(key).agg({"open": "first", "high": "max", "low": "min", "close": "last"})
    ends = (out.index + pd.Timedelta(rule) - pd.Timedelta("7h")).tz_localize(
        "America/New_York", ambiguous=True, nonexistent="shift_forward"
    ).tz_convert("UTC")
    out.index = ends
    out.index.name = "closed_at"
    return out[out.index <= m5.index[-1] + M5]


def candle_equilibrium(candle, direction, closure_number):
    lo, hi = float(candle.low), float(candle.high)
    mid = 0.5 * (lo + hi)
    if closure_number == 3:
        body_mid = 0.5 * (float(candle.open) + float(candle.close))
        return 0.5 * (mid + body_mid) if direction == "bullish" else mid
    return mid


def closure(df, i):
    if i < 1:
        return None
    a, b = df.iloc[i - 1], df.iloc[i]
    up, down = b.high > a.high, b.low < a.low
    if up != down and a.low <= b.close <= a.high:
        return (1 if down else -1), 2
    if not up and not down:
        for sign, edge in ((1, max(a.open, a.close)), (-1, min(a.open, a.close))):
            prior = closure(df, i - 1)
            if (b.close - edge) * sign > 0 and prior != (sign, 2):
                return sign, 3
    return None


def swings(df, n=2):
    out = []
    for i in range(n, len(df) - n):
        near = df.iloc[i - n : i + n + 1].drop(df.index[i])
        if df.high.iloc[i] > near.high.max():
            out.append((i, i + n, 1, df.high.iloc[i]))
        if df.low.iloc[i] < near.low.min():
            out.append((i, i + n, -1, df.low.iloc[i]))
    return out


def at_poi(df, i, sign, pivots):
    extreme = df.low.iloc[i] if sign == 1 else df.high.iloc[i]
    col = df.low if sign == 1 else df.high
    for pos, known, kind, price in pivots:
        if kind == -sign and known < i and (price - extreme) * sign > 0:
            if ((col.iloc[pos + 1 : i] - price) * sign > 0).all():
                return True
    for k in range(max(2, i - 50), i):
        first, third = df.iloc[k - 2], df.iloc[k]
        near, far = (third.low, first.high) if sign == 1 else (third.high, first.low)
        if (near - far) * sign > 0 and (extreme - near) * sign <= 0:
            if ((df.close.iloc[k + 1 : i] - far) * sign >= 0).all():
                return True
    return False


def manipulation_leg(df, i, sign, pivots):
    window = df.low.iloc[i - 1 : i + 1] if sign == 1 else df.high.iloc[i - 1 : i + 1]
    extreme = window.min() if sign == 1 else window.max()
    pos = df.index.get_loc(window.idxmin() if sign == 1 else window.idxmax())
    origins = [p for p in pivots if p[2] == sign and p[0] < pos and p[1] <= i]
    if not origins:
        return None
    origin = origins[-1][3]
    if (origin - extreme) * sign <= 0:
        raise ValueError("leg origin must sit beyond sweep extreme in setup direction")
    return extreme, pos, origin


def projections(extreme, origin, pivots, i):
    size = abs(origin - extreme)
    known = [p[3] for p in pivots if p[1] <= i][-11:]
    legs = [abs(a - b) for a, b in zip(known, known[1:])]
    large = bool(legs) and size >= 1.5 * sum(legs) / len(legs)
    sign = 1 if origin > extreme else -1
    return [origin + sign * n * size for n in ((1.0,) if large else (2.0, 2.5, 4.0))]


def pick_target(sign, entry, stop, candidates, min_rr=2.0):
    good = [t for t in candidates if (t - entry) * sign >= min_rr * abs(entry - stop) - 1e-9]
    return min(good, key=lambda t: abs(t - entry)) if good else None


def run_model(m5, stop_buffer=0.0001):
    if m5.index.tz is None or not m5.index.is_monotonic_increasing or m5.index.has_duplicates:
        raise ValueError("Need a sorted, unique, timezone-aware index.")
    m5 = m5.tz_convert("UTC")
    daily, hourly = resample(m5, "1D"), resample(m5, "1h")
    pivots = swings(hourly)
    h1_cisd = {(e["i"], e["direction"]) for e in find_cisd(hourly)}
    m5_cisd = find_cisd(m5)
    signals, why = [], Counter()

    for i in range(2, len(hourly)):
        for sign in (1, -1):
            name = "bullish" if sign == 1 else "bearish"
            now, before = closure(hourly, i), closure(hourly, i - 1)
            if now and now[0] == sign:
                c_pos, number = i, now[1]
            elif before == (sign, 2):
                c_pos, number = i - 1, 2
            else:
                continue
            if (i, name) not in h1_cisd:
                why["no 1H CISD"] += 1
                continue
            ready = hourly.index[i]
            days = daily.index.searchsorted(ready, side="right") - 1
            bias = closure(daily, days) if days >= 1 else None
            if not bias or bias[0] != sign:
                why["daily bias"] += 1
                continue
            poi_pos = c_pos if number == 2 else c_pos - 1
            if not at_poi(hourly, poi_pos, sign, pivots):
                why["no POI"] += 1
                continue
            try:
                leg = manipulation_leg(hourly, c_pos, sign, pivots)
            except ValueError:
                why["bad leg anchor"] += 1
                continue
            if not leg:
                why["no manipulation leg"] += 1
                continue
            extreme, _, origin = leg
            eq = candle_equilibrium(hourly.iloc[c_pos], name, number)
            entry_event = None
            start = m5.index.searchsorted(ready)
            for j in range(start, min(start + 12, len(m5))):
                bar = m5.iloc[j]
                worst = bar.low if sign == 1 else bar.high
                if (worst - eq) * sign < 0:
                    why["EQ not respected"] += 1
                    break
                entry_event = next((e for e in m5_cisd if e["i"] == j and e["direction"] == name), None)
                if entry_event:
                    break
            else:
                why["no 5M CISD in time"] += 1
            if not entry_event:
                continue
            entry = entry_event["confirming_close"]
            stop = extreme - sign * stop_buffer
            col = hourly.high if sign == 1 else hourly.low
            untaken = [
                price for pos, known, kind, price in pivots
                if kind == sign and known <= i and ((col.iloc[pos + 1 : i + 1] - price) * sign < 0).all()
            ]
            target = pick_target(sign, entry, stop, untaken + projections(extreme, origin, pivots, i))
            if target is None:
                why["no 2R target"] += 1
                continue
            signals.append(dict(
                available_at=m5.index[entry_event["i"]] + M5,
                direction=name,
                closure=number,
                entry=entry,
                stop=stop,
                target=target,
                rr=abs(target - entry) / abs(entry - stop),
                eq=eq,
                leg_extreme=extreme,
                leg_origin=origin,
            ))
    return pd.DataFrame(signals), why


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test or not args.csv:
        idx = pd.date_range("2026-01-05", periods=4, freq="5min", tz="UTC")
        d = pd.DataFrame([(105, 106, 101, 102), (102, 103, 99, 100), (100, 104, 99.5, 103), (103, 107, 102, 106)], columns=COLS, index=idx)
        assert [(e["i"], e["direction"]) for e in find_cisd(d)] == [(3, "bullish")]
        print("Standalone fractal_model_v1 self-test: PASSED")
        return
    df = pd.read_csv(args.csv)
    df.columns = [c.lower() for c in df.columns]
    df.index = pd.to_datetime(df.pop("time"), utc=True)
    signals, rejected = run_model(df[COLS].astype(float))
    print(signals.to_string(index=False) if len(signals) else "No signals.")
    print("Rejected:", dict(rejected))


if __name__ == "__main__":
    main()
