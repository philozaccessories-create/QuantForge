"""Usage: python fractal_lab/ablate.py EURUSD_M5.csv --tz ny7"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from core import load
from model import COMPONENTS, TARGETS, candidates

STACKS = {
    "CORE": ["d1_trend", "h1_poi", "h1_closure", "nested_model"],
    "NARRATIVE": ["d1_trend", "d1_took_ith", "d1_poi", "d1_inside_prev", "po3", "m5_displacement"],
    "MMXM": ["d1_trend", "h1_poi", "h1_relevant_sweep", "m5_displacement"],
}
LADDER = ["d1_trend", "h1_poi", "h1_closure", "nested_model", "h1_relevant_sweep", "m5_displacement", "killzone"]


def select(df, gates, target="2R"):
    """Apply gates, then allow one open position at a time."""
    d = df[df[f"r_{target}"].notna()]
    for g in gates:
        d = d[d[g]]
    keep, free = [], None
    for idx, t, x in zip(d.index, d.time, d[f"exit_{target}"]):
        if free is None or t >= free:
            keep.append(idx)
            free = x
    return d.loc[keep]


def stats(d, target="2R"):
    r = d[f"r_{target}"].to_numpy()
    if not len(r):
        return dict(trades=0, win=np.nan, avg_r=np.nan, ci95=np.nan, total_r=0.0, max_dd=0.0)
    eq = np.r_[0, r.cumsum()]
    return dict(trades=len(r), win=(r > 0).mean(), avg_r=r.mean(),
                ci95=1.96 * r.std(ddof=1) / len(r) ** 0.5 if len(r) > 1 else np.nan,
                total_r=r.sum(), max_dd=(eq - np.maximum.accumulate(eq)).min())


def beats_random(df, d, target="2R", n=500):
    """Share of same-sized random samples of all candidates that the selection beats."""
    pool = df[f"r_{target}"].dropna().to_numpy()
    k = len(d)
    if k < 10 or k >= len(pool):
        return np.nan
    rng = np.random.default_rng(1)
    means = np.array([rng.choice(pool, k, replace=False).mean() for _ in range(n)])
    return (d[f"r_{target}"].mean() > means).mean()


def variants():
    yield "baseline", [], "2R"
    for g in COMPONENTS:
        yield f"alone:{g}", [g], "2R"
    for n in range(2, len(LADDER) + 1):
        yield f"ladder:+{LADDER[n - 1]}", LADDER[:n], "2R"
    for name, gates in STACKS.items():
        for tg in TARGETS:
            yield f"{name}:target={tg}", gates, tg
        for g in gates:
            yield f"{name}:without:{g}", [x for x in gates if x != g], "2R"


def report(df):
    rows = []
    for name, gates, tg in variants():
        d = select(df, gates, tg)
        rows.append(dict(variant=name, **stats(d, tg), beats_random=beats_random(df, d, tg)))
    return pd.DataFrame(rows).round(3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("--tz", default="UTC", help="UTC, IANA zone, or ny7 for MT5 server time")
    ap.add_argument("--pip", type=float, default=0.0001, help="0.01 for JPY pairs")
    ap.add_argument("--cost", type=float, default=1.0, help="round-trip spread+slippage, pips")
    ap.add_argument("--entry", choices=["market", "retrace"], default="market")
    ap.add_argument("--holdout", action="store_true", help="open the final 20%% (do this ONCE)")
    ap.add_argument("--out", default="fractal_results")
    a = ap.parse_args()
    m5 = load(a.data, a.tz)
    df = candidates(m5, pip=a.pip, cost_pips=a.cost, entry_mode=a.entry)
    if df.empty:
        raise SystemExit("No candidates: need several months of data.")
    t0, t1 = m5.index[0], m5.index[-1]
    c1, c2 = t0 + (t1 - t0) * 0.6, t0 + (t1 - t0) * 0.8
    parts = {"develop": df[df.time < c1], "confirm": df[(df.time >= c1) & (df.time < c2)]}
    if a.holdout:
        parts["holdout"] = df[df.time >= c2]
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    df[df.time < (t1 if a.holdout else c2)].to_csv(out / "candidates.csv", index=False)
    for name, part in parts.items():
        rep = report(part)
        rep.to_csv(out / f"ablation_{name}.csv", index=False)
        print(f"\n=== {name}: {part.time.min()} to {part.time.max()} ===")
        print(rep.to_string(index=False))
        core = select(part, STACKS["CORE"])
        if len(core):
            print("\nCORE by session\n", core.groupby("session")["r_2R"].agg(["size", "mean"]).round(3))


if __name__ == "__main__":
    main()
