"""Candidates = every 5m CISD. Each component is a True/False column: nothing is filtered here."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from cisd_core import find_cisd  # noqa: E402
from core import NY, analyze, bars  # noqa: E402

COMPONENTS = ["w1_trend", "w1_poi", "d1_trend", "d1_not_ranging", "d1_poi", "d1_took_ith",
              "d1_inside_prev", "d1_closure", "d1_lt_protected", "h1_poi", "h1_sweep", "h1_relevant_sweep",
              "h1_closure", "nested_model", "po3", "m5_displacement", "killzone"]
TARGETS = ["2R", "draw", "sd2", "sd4"]


def _sim(h, l, c, start, s, entry, stop, target, hold, skip_target_first):
    end = min(len(c) - 1, start + hold)
    for j in range(start, end + 1):
        if (l[j] <= stop) if s > 0 else (h[j] >= stop):   # stop first: conservative
            return (stop - entry) * s, j
        if not (skip_target_first and j == start) and ((h[j] >= target) if s > 0 else (l[j] <= target)):
            return (target - entry) * s, j
    return (c[end] - entry) * s, end


def candidates(m5, pip=0.0001, cost_pips=1.0, entry_mode="market", hold=288, max_cost_r=0.2):
    w1, wz = analyze(bars(m5, "W1"))
    d1, dz = analyze(bars(m5, "D1"), htf_zones=wz)
    h1b = bars(m5, "H1")
    bars_d1 = bars(m5, "D1")
    h1, _ = analyze(h1b, htf_zones=dz)
    o, h, l, c = (m5[k].to_numpy() for k in ("open", "high", "low", "close"))
    t = m5.index
    now = t + pd.Timedelta("5min")
    events = find_cisd(m5)
    cisd_t = {1: [], -1: []}
    for e in events:
        cisd_t[1 if e["direction"] == "bullish" else -1].append(now[e["i"]])
    cisd_t = {s: pd.DatetimeIndex(v) for s, v in cisd_t.items()}
    ny = t.tz_convert(NY)
    hour_key = t.floor("1h")
    hr_open = m5.open.groupby(hour_key).transform("first").to_numpy()
    hr_low = m5.low.groupby(hour_key).cummin().to_numpy()
    hr_high = m5.high.groupby(hour_key).cummax().to_numpy()

    def last(state, when):
        k = state["known"].searchsorted(when, side="right") - 1
        return (None, k) if k < 0 else (state.iloc[k], k)

    cache, rows = {}, []
    for e in events:
        i, s = e["i"], 1 if e["direction"] == "bullish" else -1
        if i < 50 or i + 2 >= len(m5):
            continue
        w, wk = last(w1, now[i])
        d, dk = last(d1, now[i])
        x, hk = last(h1, now[i])
        if d is None or x is None or dk < 20 or hk < 80:
            continue
        stop = e["extreme"] - s * pip
        # displacement: a same-direction FVG printed in the last 3 closed bars
        gap = None
        for j in range(i, i - 3, -1):
            near, far = (l[j], h[j - 2]) if s > 0 else (h[j], l[j - 2])
            if (near - far) * s > 0:
                gap = near
                break
        if entry_mode == "market":
            start, entry = i + 1, o[i + 1]
        else:  # retrace: limit at the gap edge, valid 12 bars
            if gap is None:
                continue
            start = None
            for j in range(i + 1, min(i + 13, len(m5))):
                if (l[j] <= gap) if s > 0 else (h[j] >= gap):
                    start, entry = j, (min(o[j], gap) if s > 0 else max(o[j], gap))
                    break
            if start is None:
                continue
        risk = (entry - stop) * s
        if risk <= 0 or cost_pips * pip / risk > max_cost_r:
            continue
        # manipulation leg: sweeping extreme -> opposite swing before it
        seg = slice(max(0, i - 36), i + 1)
        arr = l[seg] if s > 0 else h[seg]
        ex = seg.start + int(arr.argmin() if s > 0 else arr.argmax())
        origin = (h if s > 0 else l)[max(0, ex - 24):ex + 1]
        origin = origin.max() if s > 0 else origin.min()
        leg = abs(origin - (l[ex] if s > 0 else h[ex]))
        ok_hour = ny[i].hour in (2, 3, 4, 7, 8, 9)
        # relevant level: extreme of the previous 3 completed days
        key = (dk, s)
        if key not in cache:
            prior = bars_d1.iloc[max(0, dk - 2):dk + 1]
            cache[key] = prior.low.min() if s > 0 else prior.high.max()
        ref = cache[key]
        recent = h1b.iloc[hk - 2:hk + 1]
        rel = (recent.low.min() < ref < recent.close.iloc[-1]) if s > 0 else (recent.high.max() > ref > recent.close.iloc[-1])
        # model inside a model: last closed 1h is C2/C3 AND held a same-way 5m CISD
        hstart, hend = h1.known.iat[hk] - pd.Timedelta("1h"), h1.known.iat[hk]
        inside = cisd_t[s]
        nested = bool(x[f"closure_{s}"]) and inside.searchsorted(hend, "right") > inside.searchsorted(hstart, "right")
        po3 = (hr_low[i] < hr_open[i] < c[i]) if s > 0 else (hr_high[i] > hr_open[i] > c[i])
        flags = dict(
            w1_trend=w is not None and w.trend == s, w1_poi=w is not None and w[f"poi_{s}"],
            d1_trend=d.trend == s, d1_not_ranging=not d.ranging, d1_poi=d[f"poi_{s}"],
            d1_took_ith=d[f"took_ith_{s}"], d1_inside_prev=d.inside_prev, d1_closure=d[f"closure_{s}"], d1_lt_protected=d[f"lt_{s}"],
            h1_poi=x[f"poi_{s}"], h1_sweep=x[f"sweep_prev_{s}"], h1_relevant_sweep=rel,
            h1_closure=x[f"closure_{s}"], nested_model=nested, po3=po3,
            m5_displacement=gap is not None, killzone=ok_hour)
        draw = d[f"draw_{s}"]
        targets = {"2R": entry + s * 2 * risk, "draw": draw,
                   "sd2": origin + s * 2 * leg, "sd4": origin + s * 4 * leg}
        row = dict(time=t[start], dir=s, entry=entry, stop=stop, risk_pips=risk / pip,
                   session="London" if ny[i].hour in (2, 3, 4) else "NewYork" if ny[i].hour in (7, 8, 9) else "other")
        row.update({k: bool(v) for k, v in flags.items()})
        for name, tg in targets.items():
            if pd.isna(tg) or (tg - entry) * s < 2 * risk - 1e-9:
                row[f"r_{name}"], row[f"exit_{name}"] = np.nan, pd.NaT
                continue
            pnl, j = _sim(h, l, c, start, s, entry, stop, tg, hold, entry_mode != "market")
            row[f"r_{name}"] = (pnl - cost_pips * pip) / risk
            row[f"exit_{name}"] = now[j]
        rows.append(row)
    return pd.DataFrame(rows)

