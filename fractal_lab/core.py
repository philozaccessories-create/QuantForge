"""Causal multi-timeframe analyzer. Every row is stamped with the time it became knowable."""
import numpy as np
import pandas as pd

NY = "America/New_York"


def load(path, tz="UTC"):
    """CSV or parquet of 5-minute bars stamped at bar OPEN.
    tz: 'UTC', an IANA zone, or 'ny7' (usual MT5 server time = New York + 7h)."""
    path = str(path)
    df = pd.read_parquet(path) if path.endswith(".parquet") else pd.read_csv(path, sep=None, engine="python")
    df.columns = [str(c).strip("<>").lower() for c in df.columns]
    if not isinstance(df.index, pd.DatetimeIndex):
        if {"date", "time"} <= set(df.columns):
            t = df["date"].astype(str) + " " + df["time"].astype(str)
        else:
            t = df[next(c for c in ("timestamp_utc", "timestamp", "datetime", "time", "date") if c in df.columns)]
        df.index = pd.DatetimeIndex(pd.to_datetime(t))
    if df.index.tz is None:
        if tz == "ny7":
            df.index = (df.index - pd.Timedelta("7h")).tz_localize(NY, ambiguous="NaT", nonexistent="NaT")
        else:
            df.index = df.index.tz_localize(tz, ambiguous="NaT", nonexistent="NaT")
    df = df[df.index.notna()]
    df.index = df.index.tz_convert("UTC")
    df = df[["open", "high", "low", "close"]].astype(float).dropna().sort_index()
    df = df[~df.index.duplicated()]
    step = df.index.to_series().diff().median()
    if step != pd.Timedelta("5min"):
        raise ValueError(f"Need 5-minute bars, found {step}")
    return df


def bars(m5, tf):
    """Resample. FX day rolls 17:00 New York. 'known' = when the bar has closed."""
    d = m5.copy()
    d.index = d.index.tz_convert(NY).tz_localize(None) + pd.Timedelta("7h")
    rule = {"H1": "1h", "D1": "1D", "W1": "W-FRI"}[tf]
    out = d.resample(rule).agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    if tf == "H1":
        end = out.index + pd.Timedelta("1h")
    elif tf == "D1":
        end = out.index + pd.Timedelta("1D")
    else:
        end = out.index + pd.Timedelta("1D")  # label is Friday
    end = (end - pd.Timedelta("7h")).tz_localize(NY, ambiguous=True, nonexistent="shift_forward")
    out["known"] = end.tz_convert("UTC")
    return out[out["known"] <= m5.index[-1] + pd.Timedelta("5min")]


def analyze(df, htf_zones=None, lookback_tap=3, event_window=10):
    """Run the SAME questions on any timeframe. Returns (state per closed bar, FVG zones).
    Columns ending _1 are bullish, _-1 bearish."""
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    n = len(df)
    known = df["known"].to_numpy()
    cols = ["poi", "closure", "took_ith", "sweep_prev", "lt"]
    out = {f"{k}_{s}": np.zeros(n, bool) for k in cols for s in (1, -1)}
    trend = np.zeros(n, int)
    ranging = np.zeros(n, bool)
    draw = {1: np.full(n, np.nan), -1: np.full(n, np.nan)}
    st = {1: [], -1: []}          # short-term pivots: (price, bar)
    it = {1: [], -1: []}          # intermediate pivots
    lt = {1: [], -1: []}          # long-term: ST pivot reacting from a higher-timeframe zone
    live = {1: [], -1: []}        # untaken pivot prices (1 = buyside, -1 = sellside)
    zones, open_z = [], []
    last_take = {1: -10**6, -1: -10**6}
    state = 0
    for i in range(n):
        for s, ext in ((1, h), (-1, l)):
            # take liquidity before adding new pivots
            if it[s] and (ext[i] - it[s][-1][0]) * s > 0 and i > it[s][-1][1] + 1:
                last_take[s] = i
            live[s] = [p for p in live[s] if (ext[i] - p) * s <= 0]
        if i >= 2:
            j = i - 1
            for s, ext in ((1, h), (-1, l)):
                if (ext[j] - ext[j - 1]) * s > 0 and (ext[j] - ext[i]) * s > 0:
                    st[s].append((ext[j], j))
                    if (ext[i] - ext[j]) * s <= 0:
                        live[s].append(ext[j])
                    if len(st[s]) >= 3:
                        a, b, d = st[s][-3:]
                        if (b[0] - a[0]) * s > 0 and (b[0] - d[0]) * s > 0:
                            it[s].append(b)
                        if htf_zones is not None and _in_zone(htf_zones, known[i], -s, l[b[1]], h[b[1]]):
                            lt[s].append(b)
        for s in (1, -1):
            ref = it[-s] or st[-s]
            key = it[s] or st[s]
            if key and (c[i] - key[-1][0]) * s > 0:
                state = s
        trend[i] = state
        for s in (1, -1):   # long-term protection: LT low (bull) / LT high (bear) not yet closed through
            out[f"lt_{s}"][i] = bool(lt[-s]) and (c[i] - lt[-s][-1][0]) * s > 0
        if i >= 10:
            hi5, lo5 = h[i - 9:i - 4].max(), l[i - 9:i - 4].min()
            ranging[i] = not ((c[i - 4:i + 1] > hi5).any() or (c[i - 4:i + 1] < lo5).any())
        # fair value gaps: create, tap, invalidate
        keep = []
        for z in open_z:
            s, near, far = z["dir"], z["near"], z["far"]
            if (c[i] - far) * s < 0:
                z["dead"] = known[i]
                continue
            if (l[i] if s > 0 else h[i]) * s <= near * s:
                z["touch"] = i
            keep.append(z)
        open_z = keep
        if i >= 2:
            for s in (1, -1):
                near, far = (l[i], h[i - 2]) if s > 0 else (h[i], l[i - 2])
                if (near - far) * s > 0:
                    z = dict(dir=s, near=near, far=far, born=known[i], dead=None, touch=-10**6)
                    zones.append(z)
                    open_z.append(z)
        for s in (1, -1):
            out[f"poi_{s}"][i] = any(z["dir"] == s and i - z["touch"] < lookback_tap for z in open_z)
            out[f"took_ith_{s}"][i] = i - last_take[s] < event_window
            above = [p for p in live[s] if (p - c[i]) * s > 0]
            if above:
                draw[s][i] = min(above) if s > 0 else max(above)
            ext = l if s > 0 else h
            if i >= 2:
                c2 = (ext[i] - ext[i - 1]) * s < 0 and l[i - 1] <= c[i] <= h[i - 1]
                swept_prev = (ext[i - 1] - ext[i - 2]) * s < 0
                body = max(o[i - 1], c[i - 1]) if s > 0 else min(o[i - 1], c[i - 1])
                c3 = swept_prev and (c[i] - body) * s > 0 and (ext[i] - ext[i - 1]) * s >= 0
                out[f"closure_{s}"][i] = c2 or c3
                out[f"sweep_prev_{s}"][i] = c2 or swept_prev
    res = pd.DataFrame(out, index=df.index)
    res["trend"], res["ranging"] = trend, ranging
    res["draw_1"], res["draw_-1"] = draw[1], draw[-1]
    res["inside_prev"] = (df.close <= df.high.shift()) & (df.close >= df.low.shift())
    res["known"] = df["known"]
    return res, zones


def _in_zone(zones, t, direction, lo, hi):
    for z in zones:
        if z["dir"] == direction and z["born"] <= t and (z["dead"] is None or z["dead"] > t):
            a, b = sorted((z["near"], z["far"]))
            if lo <= b and hi >= a:
                return True
    return False
