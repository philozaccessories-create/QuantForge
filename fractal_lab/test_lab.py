"""python fractal_lab/test_lab.py  -- no real data needed."""
import numpy as np
import pandas as pd

from ablate import report, select
from model import COMPONENTS, candidates


def fake(n=60000, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-06", periods=n * 2, freq="5min", tz="UTC")
    idx = idx[idx.dayofweek < 5][:n]
    c = 1.1 + np.cumsum(rng.normal(0, 0.0003, n))
    o = np.r_[1.1, c[:-1]]
    w = np.abs(rng.normal(0, 0.00015, (2, n)))
    return pd.DataFrame(dict(open=o, high=np.maximum(o, c) + w[0], low=np.minimum(o, c) - w[1], close=c), index=idx)


m5 = fake()
full = candidates(m5)
cut = candidates(m5.iloc[:40000])
both = cut.merge(full, on=["time", "dir"], suffixes=("_a", "_b"))
bad = {g: int((both[f"{g}_a"] != both[f"{g}_b"]).sum()) for g in COMPONENTS}
assert len(both) > 500 and not any(bad.values()), f"LOOK-AHEAD: {bad}"
assert (full.risk_pips > 0).all()
assert len(select(full, ["d1_trend"])) < len(full)
rep = report(full)
base = rep.iloc[0]
assert -0.4 < base.avg_r < 0.15, f"random data should not be profitable: {base.avg_r}"
print(rep.to_string(index=False))
print(f"\nPASS: {len(both)} shared candidates, no look-ahead; random-data baseline avg R {base.avg_r}")
