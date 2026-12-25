"""Change in State of Delivery (CISD), shared by QuantForge standalone models.

Source rule: price closes through the OPEN of the first candle of the opposing
series. The level stays live until a close goes through it. It is replaced only
when a later opposing series makes a new extreme (v1 choice). A doji neither
starts nor breaks a series (v1 choice). Uses no future candles.
"""


def find_cisd(df, min_series=1, max_series=20):
    if min_series < 1 or max_series < min_series:
        raise ValueError("Invalid CISD series-length settings.")
    o, h, l, c = (df[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close"))
    events, pending = [], {1: None, -1: None}
    run, run_dir, run_id = [], 0, 0
    for i in range(len(df)):
        for sign in (1, -1):
            p = pending[sign]
            if p and (c[i] - p["level"]) * sign > 0:
                events.append(dict(
                    i=i,
                    direction="bullish" if sign == 1 else "bearish",
                    reference_price=p["level"],
                    confirming_close=c[i],
                    series_start=df.index[p["start"]],
                    series_end=df.index[p["end"]],
                    series_length=p["length"],
                    extreme=p["extreme"],
                ))
                pending[sign] = None
        colour = 1 if c[i] > o[i] else -1 if c[i] < o[i] else 0
        if colour == 0:
            continue
        if colour != run_dir:
            run, run_dir, run_id = [], colour, run_id + 1
        run.append(i)
        series = run[-max_series:]
        if len(series) < min_series:
            continue
        sign = -colour
        extreme = min(l[j] for j in series) if sign == 1 else max(h[j] for j in series)
        p = pending[sign]
        if p is None or p["run"] == run_id or (p["extreme"] - extreme) * sign > 0:
            pending[sign] = dict(
                run=run_id,
                level=o[series[0]],
                start=series[0],
                end=i,
                length=len(series),
                extreme=extreme,
            )
    return events
