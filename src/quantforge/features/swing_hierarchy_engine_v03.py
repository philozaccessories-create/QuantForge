"""Canonical causal ST -> IT -> LT swing hierarchy."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Literal, Sequence
import pandas as pd

Polarity = Literal["HIGH", "LOW"]
Tier = Literal["BASE", "ST", "IT", "LT"]

@dataclass(frozen=True)
class SwingNode:
    tier: Tier
    polarity: Polarity
    index: int
    timestamp: pd.Timestamp
    price: float
    confirmed_index: int
    confirmed_timestamp: pd.Timestamp
    children: tuple["SwingNode", ...] = ()
    flank_left: tuple["SwingNode", ...] = ()
    flank_right: tuple["SwingNode", ...] = ()

def _validate(df, ts_col, high_col, low_col):
    missing=[c for c in (ts_col,high_col,low_col) if c not in df.columns]
    if missing: raise ValueError(f"Missing required columns: {missing}")
    x=df.copy()
    x[ts_col]=pd.to_datetime(x[ts_col],utc=True,errors="raise")
    if x[ts_col].isna().any(): raise ValueError("Null timestamps are not allowed.")
    if x[ts_col].duplicated().any(): raise ValueError("Duplicate timestamps; refusing to reorder.")
    if not x[ts_col].is_monotonic_increasing: raise ValueError("Timestamps must already be chronological.")
    for c in (high_col,low_col):
        x[c]=pd.to_numeric(x[c],errors="raise")
        if x[c].isna().any(): raise ValueError(f"Null values in {c}.")
    if (x[high_col]<x[low_col]).any(): raise ValueError("Invalid OHLC: high below low.")
    return x

def detect_base_swings(df, *, high_col="high", low_col="low", ts_col="timestamp_utc", strict=True):
    """One-left/one-right local pivots; available after the right bar."""
    x=_validate(df,ts_col,high_col,low_col)
    h=x[high_col].to_numpy(float); l=x[low_col].to_numpy(float)
    t=x[ts_col].reset_index(drop=True); highs=[]; lows=[]
    for i in range(1,len(x)-1):
        ph=(h[i]>h[i-1] and h[i]>h[i+1]) if strict else (h[i]>=h[i-1] and h[i]>=h[i+1] and (h[i]>h[i-1] or h[i]>h[i+1]))
        pl=(l[i]<l[i-1] and l[i]<l[i+1]) if strict else (l[i]<=l[i-1] and l[i]<=l[i+1] and (l[i]<l[i-1] or l[i]<l[i+1]))
        if ph: highs.append(SwingNode("BASE","HIGH",i,t.iloc[i],float(h[i]),i+1,t.iloc[i+1]))
        if pl: lows.append(SwingNode("BASE","LOW",i,t.iloc[i],float(l[i]),i+1,t.iloc[i+1]))
    return highs,lows

def promote_swings(constituents: Sequence[SwingNode], *, target_tier: Tier, strict=True):
    """Centre must exceed/fall below its immediate same-polarity neighbours."""
    if target_tier not in ("ST","IT","LT"): raise ValueError("target_tier must be ST, IT or LT.")
    nodes=sorted(constituents,key=lambda s:s.index)
    if any(a.index>=b.index for a,b in zip(nodes,nodes[1:])): raise ValueError("Pivot indices must be unique and chronological.")
    if not nodes: return []
    polarity=nodes[0].polarity
    if any(s.polarity!=polarity for s in nodes): raise ValueError("Promote highs and lows separately.")
    out=[]
    for i in range(1,len(nodes)-1):
        left,mid,right=nodes[i-1],nodes[i],nodes[i+1]
        if polarity=="HIGH":
            valid=(mid.price>left.price and mid.price>right.price) if strict else (mid.price>=left.price and mid.price>=right.price)
        else:
            valid=(mid.price<left.price and mid.price<right.price) if strict else (mid.price<=left.price and mid.price<=right.price)
        if valid:
            confirm=max((left,right),key=lambda s:s.confirmed_index)
            out.append(SwingNode(target_tier,polarity,mid.index,mid.timestamp,mid.price,confirm.confirmed_index,confirm.confirmed_timestamp,(left,mid,right),(left,),(right,)))
    return out

def build_nested_swings(df, *, high_col="high", low_col="low", ts_col="timestamp_utc", strict=True):
    base_h,base_l=detect_base_swings(df,high_col=high_col,low_col=low_col,ts_col=ts_col,strict=strict)
    st_h=promote_swings(base_h,target_tier="ST",strict=strict); st_l=promote_swings(base_l,target_tier="ST",strict=strict)
    it_h=promote_swings(st_h,target_tier="IT",strict=strict); it_l=promote_swings(st_l,target_tier="IT",strict=strict)
    lt_h=promote_swings(it_h,target_tier="LT",strict=strict); lt_l=promote_swings(it_l,target_tier="LT",strict=strict)
    return {"st_highs":st_h,"st_lows":st_l,"it_highs":it_h,"it_lows":it_l,"lt_highs":lt_h,"lt_lows":lt_l}

def confirmed_swings_as_of(swings: Sequence[SwingNode], bar_index: int):
    return [s for s in swings if s.confirmed_index<=bar_index]

def hierarchy_frame(df, *, strict=True):
    x=_validate(df,"timestamp_utc","high","low")
    hierarchy=build_nested_swings(x,strict=strict); out=x.copy()
    for key,nodes in hierarchy.items():
        polarity="high" if key.endswith("highs") else "low"; tier=key.split("_")[0]; p=f"{tier}_{polarity}"
        out[f"{p}_confirmed"]=False
        out[f"{p}_pivot_timestamp"]=pd.Series(pd.NaT,index=out.index,dtype="datetime64[ns, UTC]")
        out[f"{p}_price"]=float("nan")
        out[f"{p}_available_at_utc"]=pd.Series(pd.NaT,index=out.index,dtype="datetime64[ns, UTC]")
        out[f"{p}_left_price"]=float("nan"); out[f"{p}_right_price"]=float("nan")
        for s in nodes:
            j=s.confirmed_index
            out.iloc[j,out.columns.get_loc(f"{p}_confirmed")]=True
            out.iloc[j,out.columns.get_loc(f"{p}_pivot_timestamp")]=s.timestamp
            out.iloc[j,out.columns.get_loc(f"{p}_price")]=s.price
            out.iloc[j,out.columns.get_loc(f"{p}_available_at_utc")]=s.confirmed_timestamp
            out.iloc[j,out.columns.get_loc(f"{p}_left_price")]=s.flank_left[0].price
            out.iloc[j,out.columns.get_loc(f"{p}_right_price")]=s.flank_right[0].price
    out["swing_hierarchy_version"]="canonical_swing_hierarchy_v03"
    return out
