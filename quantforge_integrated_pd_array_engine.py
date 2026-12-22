"""
QUANTFORGE — INTEGRATED PD-ARRAY & EXECUTION MODEL ENGINE
=========================================================

One integrated, causal research module for TTrades source set:
#6, #18, #22, #25, #31, #32, #45, #49, #81, #100, #102, #104, #107.

Includes:
- FVG / BISI / SIBI detection, CE, fill and invalidation lifecycle
- IFVG detection and retest tracking
- Order blocks using complete opposing candle series and body mean threshold
- Breaker blocks with source-specific structural sequences and zone policies
- Mitigation blocks (separate from breakers; no sweep requirement)
- Propulsion blocks with parent-order-block linkage
- OTE retracement zones
- Unicorn breaker/FVG overlap model
- Continuation quality filter and continuation-OB pathway
- Fractal MTF inversion entry model (HTF sweep/reclaim -> MTF CISD -> LTF IFVG)
- Source provenance, event timestamps, availability timestamps, explicit status

IMPORTANT:
1. All timestamps are candle OPEN times. Events become usable at available_at.
2. This module detects/researches setups. It does not place orders.
3. No profitability is implied. Thresholds not numerically specified by sources are
   explicit configuration parameters, not silently invented source rules.
4. Pass completed candles only. Do not feed an unfinished candle as a completed bar.
5. Source IDs are retained on each object so downstream ML/backtests can audit provenance.

Dependencies: pandas, numpy.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Iterable, Any
import numpy as np
import pandas as pd


SOURCE_MAP = {
    "#6": "Trading Breaker Blocks for Continuations",
    "#18": "Why Your Continuations Fail (Order Blocks + CISD Explained)",
    "#22": "How to Trade Inversion Fair Value Gaps Correctly",
    "#25": "Unicorn Entry Model Explained for High R Trades",
    "#31": "Breaker Blocks Simplified",
    "#32": "Optimal Trade Entry Explained for Precision Trading",
    "#45": "Mitigation Blocks Simplified",
    "#49": "Understanding Fair Value Gaps",
    "#81": "Refining Entries with the Fractal Model: 1-Minute Inversion Precision",
    "#100": "Inversion Fair Value Gaps Explained (IFVG)",
    "#102": "Mastering Propulsion Blocks: Precision Trading with Order Blocks",
    "#104": "Using Order Blocks for Continuations",
    "#107": "Order Blocks in Trading Simplified",
}


@dataclass
class PDArrayConfig:
    timezone: str = "America/New_York"
    # Source-defined fixed levels are encoded directly. These are tunable filters,
    # not source claims, where the source gives no numerical threshold.
    fvg_min_size: float = 0.0
    ob_lookback_bars: int = 8
    ob_min_displacement_atr: float = 1.0
    atr_period: int = 14
    swing_left: int = 2
    swing_right: int = 2
    breaker_zone_policy: str = "series"  # "series" (#31) or "specific_last_candle" (#25)
    breaker_sweep_lookback: int = 20
    mitigation_lookback: int = 20
    propulsion_require_close_inside_parent: bool = True
    continuation_max_recovery_bars: int = 3
    continuation_max_opposing_wick_fraction: float = 0.45
    continuation_grind_overlap_threshold: float = 0.65
    ote_lower: float = 0.62
    ote_preferred: float = 0.705
    ote_upper: float = 0.79
    ifvg_close_buffer: float = 0.0
    retest_tolerance: float = 0.0
    min_unicorn_overlap: float = 0.0
    # Source #81 uses explicit daily/H1/M5/M1 hierarchy; durations are caller-defined.
    htf_duration: str = "1h"
    mtf_duration: str = "5min"
    ltf_duration: str = "1min"


def _validate_ohlc(data: pd.DataFrame) -> pd.DataFrame:
    if not isinstance(data, pd.DataFrame):
        raise TypeError("OHLC input must be a pandas DataFrame.")
    df = data.copy()
    df.columns = [str(c).lower() for c in df.columns]
    required = ["open", "high", "low", "close"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing OHLC columns: {missing}")
    if not isinstance(df.index, pd.DatetimeIndex) or df.index.tz is None:
        raise ValueError("OHLC index must be a timezone-aware DatetimeIndex.")
    df = df.sort_index()
    if df.index.has_duplicates:
        raise ValueError("Duplicate candle timestamps.")
    for c in required:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if df[required].isna().any().any():
        raise ValueError("OHLC contains missing/non-numeric values.")
    bad = (
        (df.high < df.low) | (df.high < df.open) | (df.high < df.close)
        | (df.low > df.open) | (df.low > df.close)
    )
    if bad.any():
        raise ValueError(f"Invalid OHLC relationships in {int(bad.sum())} candles.")
    df.index = df.index.tz_convert("UTC")
    df.index.name = "timestamp_utc"
    return df


def _duration(value: str) -> pd.Timedelta:
    d = pd.Timedelta(value)
    if d <= pd.Timedelta(0):
        raise ValueError(f"Duration must be positive: {value}")
    return d


def _empty(columns: Iterable[str]) -> pd.DataFrame:
    return pd.DataFrame(columns=list(columns))


def _atr(df: pd.DataFrame, period: int) -> pd.Series:
    pc = df.close.shift(1)
    tr = pd.concat(
        [(df.high - df.low), (df.high - pc).abs(), (df.low - pc).abs()],
        axis=1,
    ).max(axis=1)
    return tr.rolling(period, min_periods=max(2, period // 2)).mean()


def _candle_direction(row) -> str:
    if row.close > row.open:
        return "bullish"
    if row.close < row.open:
        return "bearish"
    return "neutral"


def _zone_touch(row, low: float, high: float, tolerance: float = 0.0) -> bool:
    return row.low <= high + tolerance and row.high >= low - tolerance


def _records_frame(records, columns):
    return pd.DataFrame(records, columns=columns) if records else _empty(columns)


def _source_ids(value):
    return "|".join(value if isinstance(value, (tuple, list)) else (value,))


# ---------------------------------------------------------------------------
# 1. FVG FORMATION + ORIGINAL GAP LIFECYCLE (#49)
# ---------------------------------------------------------------------------

def detect_fvgs(data: pd.DataFrame, config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg = config or PDArrayConfig()
    df = _validate_ohlc(data)
    out = []
    interval = df.index.to_series().diff().dropna().median()
    if pd.isna(interval) or interval <= pd.Timedelta(0):
        raise ValueError("At least two regularly spaced candles are required to timestamp FVG availability.")
    for i in range(2, len(df)):
        first, middle, third = df.iloc[i-2], df.iloc[i-1], df.iloc[i]
        # Bullish BISI: first high < third low.
        if float(third.low - first.high) > cfg.fvg_min_size:
            lo, hi = float(first.high), float(third.low)
            out.append({
                "array_id": f"FVG_{df.index[i].value}_BULL",
                "array_type": "fvg", "direction": "bullish",
                "formed_at": df.index[i], "available_at": df.index[i] + interval,
                "lower": lo, "upper": hi, "ce": (lo + hi) / 2.0,
                "size": hi-lo, "first_candle_time": df.index[i-2],
                "middle_candle_time": df.index[i-1], "third_candle_time": df.index[i],
                "status": "open", "invalidation_at": pd.NaT,
                "source_ids": _source_ids(("#49", "#22", "#100")),
                "label": "BISI",
            })
        # Bearish SIBI: third high < first low.
        if float(first.low - third.high) > cfg.fvg_min_size:
            lo, hi = float(third.high), float(first.low)
            out.append({
                "array_id": f"FVG_{df.index[i].value}_BEAR",
                "array_type": "fvg", "direction": "bearish",
                "formed_at": df.index[i], "available_at": df.index[i] + interval,
                "lower": lo, "upper": hi, "ce": (lo + hi) / 2.0,
                "size": hi-lo, "first_candle_time": df.index[i-2],
                "middle_candle_time": df.index[i-1], "third_candle_time": df.index[i],
                "status": "open", "invalidation_at": pd.NaT,
                "source_ids": _source_ids(("#49", "#22", "#100")),
                "label": "SIBI",
            })
    return _records_frame(out, [
        "array_id","array_type","direction","formed_at","available_at","lower","upper",
        "ce","size","first_candle_time","middle_candle_time","third_candle_time",
        "status","invalidation_at","source_ids","label"
    ])


def update_fvg_lifecycle(data: pd.DataFrame, fvgs: pd.DataFrame,
                         config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    """Causal lifecycle fields are computed at each bar; final status is retrospective."""
    cfg = config or PDArrayConfig()
    df = _validate_ohlc(data)
    if fvgs.empty:
        return fvgs.copy()
    result = fvgs.copy()
    # QUANTFORGE_UTC_DATETIME_FIX
    # Keep every event timestamp column consistently UTC-aware.
    for _col in result.columns:
        if _col.endswith('_at'):
            result[_col] = pd.to_datetime(result[_col], utc=True, errors='coerce')

    result["first_touch_at"] = pd.NaT
    result["ce_breached_at"] = pd.NaT
    result["full_gap_close_at"] = pd.NaT
    result["fill_fraction_max"] = 0.0
    for ix, z in result.iterrows():
        subsequent = df.loc[df.index > z.formed_at]
        first_touch = ce_breach = full_close = pd.NaT
        max_fill = 0.0
        for ts, bar in subsequent.iterrows():
            if _zone_touch(bar, z.lower, z.upper, cfg.retest_tolerance) and pd.isna(first_touch):
                first_touch = ts
            if z.direction == "bullish":
                fill = np.clip((z.upper - max(float(bar.low), z.lower)) / max(z.size, 1e-12), 0, 1)
                ce_cross = bar.close < z.ce
                full_cross = bar.close < z.lower
            else:
                fill = np.clip((min(float(bar.high), z.upper) - z.lower) / max(z.size, 1e-12), 0, 1)
                ce_cross = bar.close > z.ce
                full_cross = bar.close > z.upper
            max_fill = max(max_fill, float(fill))
            if ce_cross and pd.isna(ce_breach):
                ce_breach = ts
            if full_cross and pd.isna(full_close):
                full_close = ts
                break
        result["first_touch_at"] = result["first_touch_at"].astype("object")
        result.at[ix, "first_touch_at"] = first_touch
        result["ce_breached_at"] = result["ce_breached_at"].astype("object")
        result.at[ix, "ce_breached_at"] = ce_breach
        result["full_gap_close_at"] = result["full_gap_close_at"].astype("object")
        result.at[ix, "full_gap_close_at"] = full_close
        result.at[ix, "fill_fraction_max"] = max_fill
        result.at[ix, "status"] = "fully_invalidated" if pd.notna(full_close) else (
            "ce_breached" if pd.notna(ce_breach) else (
                "mitigated" if pd.notna(first_touch) else "open"
            )
        )
        result["invalidation_at"] = result["invalidation_at"].astype("object")
        result.at[ix, "invalidation_at"] = full_close if pd.notna(full_close) else ce_breach
    return result


# ---------------------------------------------------------------------------
# 2. SWINGS + LIQUIDITY SWEEPS (supporting structures)
# ---------------------------------------------------------------------------

def detect_confirmed_swings(data: pd.DataFrame, left=2, right=2) -> pd.DataFrame:
    df = _validate_ohlc(data)
    if left < 1 or right < 1:
        raise ValueError("Swing windows must be >= 1.")
    out = []
    interval = df.index.to_series().diff().dropna().median()
    if pd.isna(interval) or interval <= pd.Timedelta(0):
        raise ValueError("At least two candles are required to timestamp swing confirmation.")
    for i in range(left, len(df)-right):
        h = df.high.iloc[i-left:i+right+1]
        l = df.low.iloc[i-left:i+right+1]
        if df.high.iloc[i] == h.max() and (h == h.max()).sum() == 1:
            out.append({"pivot_time":df.index[i],"available_at":df.index[i+right]+interval,
                        "price":float(df.high.iloc[i]),"type":"high"})
        if df.low.iloc[i] == l.min() and (l == l.min()).sum() == 1:
            out.append({"pivot_time":df.index[i],"available_at":df.index[i+right]+interval,
                        "price":float(df.low.iloc[i]),"type":"low"})
    return _records_frame(out, ["pivot_time","available_at","price","type"])


def detect_liquidity_sweeps(data: pd.DataFrame, swings: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    df = _validate_ohlc(data)
    swings = swings if swings is not None else detect_confirmed_swings(df)
    out = []
    if swings.empty:
        return _empty(["event_time","available_at","direction","level_time","level_price","sweep_extreme","source_ids"])
    for i, (ts, bar) in enumerate(df.iterrows()):
        known = swings[swings.available_at <= ts]
        for _, s in known.iterrows():
            if s.type == "high" and bar.high > s.price and bar.close < s.price:
                out.append({"event_time":ts,"available_at":ts+interval,
                            "direction":"bearish","level_time":s.pivot_time,
                            "level_price":float(s.price),"sweep_extreme":float(bar.high),
                            "source_ids":"#6|#18|#31|#104"})
            elif s.type == "low" and bar.low < s.price and bar.close > s.price:
                out.append({"event_time":ts,"available_at":ts+interval,
                            "direction":"bullish","level_time":s.pivot_time,
                            "level_price":float(s.price),"sweep_extreme":float(bar.low),
                            "source_ids":"#6|#18|#31|#104"})
    if not out:
        return _empty(["event_time","available_at","direction","level_time","level_price","sweep_extreme","source_ids"])
    return pd.DataFrame(out).drop_duplicates(["event_time","direction","level_time"]).reset_index(drop=True)


# ---------------------------------------------------------------------------
# 3. ORDER BLOCKS (#104, #107)
# ---------------------------------------------------------------------------

def detect_order_blocks(data: pd.DataFrame, config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg = config or PDArrayConfig()
    df = _validate_ohlc(data)
    atr = _atr(df, cfg.atr_period)
    out = []
    for i in range(1, len(df)):
        current = df.iloc[i]
        a = atr.iloc[i]
        if pd.isna(a) or a <= 0:
            continue
        direction = _candle_direction(current)
        if direction == "neutral":
            continue
        displacement = abs(float(current.close-current.open))
        if displacement < cfg.ob_min_displacement_atr * float(a):
            continue
        # Find the contiguous opposing candle series immediately before displacement.
        opposing = "bearish" if direction == "bullish" else "bullish"
        start = i-1
        while start >= max(0, i-cfg.ob_lookback_bars) and _candle_direction(df.iloc[start]) == opposing:
            start -= 1
        start += 1
        if start >= i or _candle_direction(df.iloc[start]) != opposing:
            continue
        series = df.iloc[start:i]
        # Confirm displacement closes beyond the entire opposing series.
        if direction == "bullish" and current.close <= float(series.high.max()):
            continue
        if direction == "bearish" and current.close >= float(series.low.min()):
            continue
        body_low = float(min(series.open.min(), series.close.min()))
        body_high = float(max(series.open.max(), series.close.max()))
        zone_low = float(series.low.min())
        zone_high = float(series.high.max())
        out.append({
            "array_id":f"OB_{df.index[i].value}_{direction}",
            "array_type":"order_block","direction":direction,
            "formed_at":df.index[i],"available_at":df.index[i],
            "series_start":df.index[start],"series_end":df.index[i-1],
            "series_length":i-start,"lower":zone_low,"upper":zone_high,
            "body_lower":body_low,"body_upper":body_high,
            "mean_threshold":(body_low+body_high)/2.0,
            "opening_price":float(series.iloc[-1].open),
            "displacement_atr":displacement/float(a),
            "status":"active","invalidation_at":pd.NaT,
            "source_ids":"#104|#107",
        })
    return _records_frame(out, [
        "array_id","array_type","direction","formed_at","available_at","series_start","series_end",
        "series_length","lower","upper","body_lower","body_upper","mean_threshold",
        "opening_price","displacement_atr","status","invalidation_at","source_ids"
    ])


def update_order_block_lifecycle(data: pd.DataFrame, obs: pd.DataFrame) -> pd.DataFrame:
    df = _validate_ohlc(data)
    if obs.empty:
        return obs.copy()
    out = obs.copy()
    out["first_retest_at"] = pd.NaT
    for ix, z in out.iterrows():
        for ts, bar in df.loc[df.index > z.formed_at].iterrows():
            if pd.isna(out.at[ix,"first_retest_at"]) and _zone_touch(bar,z.lower,z.upper):
                out.at[ix,"first_retest_at"] = ts
            # Source #107: close beyond body mean threshold invalidates.
            invalid = (z.direction=="bullish" and bar.close < z.mean_threshold) or (
                z.direction=="bearish" and bar.close > z.mean_threshold
            )
            if invalid:
                out.at[ix,"status"]="invalidated"
                out.at[ix,"invalidation_at"]=ts
                break
    return out


# ---------------------------------------------------------------------------
# 4. BREAKER BLOCKS (#6, #25, #31)
# ---------------------------------------------------------------------------

def detect_breaker_blocks(data: pd.DataFrame, config: Optional[PDArrayConfig] = None,
                          swings: Optional[pd.DataFrame] = None,
                          sweeps: Optional[pd.DataFrame] = None) -> pd.DataFrame:
    cfg = config or PDArrayConfig()
    df = _validate_ohlc(data)
    swings = swings if swings is not None else detect_confirmed_swings(df,cfg.swing_left,cfg.swing_right)
    sweeps = sweeps if sweeps is not None else detect_liquidity_sweeps(df,swings)
    out=[]
    if swings.empty:
        return _empty(["array_id","array_type","direction","formed_at","available_at","lower","upper","zone_policy","sweep_at","source_ids"])
    # Identify four-pivot sequence, only after every pivot is confirmed.
    for direction in ("bullish","bearish"):
        seq_types = ["low","high","low","high"] if direction=="bullish" else ["high","low","high","low"]
        for j in range(3,len(swings)):
            s=swings.sort_values("available_at").reset_index(drop=True)
            w=s.iloc[j-3:j+1]
            if list(w.type)!=seq_types:
                continue
            p=[float(x) for x in w.price]
            if direction=="bullish":
                qualifies=p[2]<p[0] and p[3]>p[1]
            else:
                qualifies=p[2]>p[0] and p[3]<p[1]
            if not qualifies:
                continue
            end_avail=w.available_at.max()
            sweep_rows=sweeps[(sweeps.direction==direction)&(sweeps.available_at<=end_avail)]
            if not sweep_rows.empty:
                sweep_rows=sweep_rows[sweep_rows.event_time>=w.iloc[0].pivot_time]
            # #31/#25 structure sequence implies liquidity run; #6 also documents SMT route.
            # This engine only records actual sweep route; SMT alternative is an external evidence field.
            if sweep_rows.empty:
                continue
            pivot_a=w.iloc[0].pivot_time
            pivot_b=w.iloc[1].pivot_time
            candles=df.loc[(df.index>=pivot_a)&(df.index<=pivot_b)]
            if candles.empty:
                continue
            if cfg.breaker_zone_policy=="specific_last_candle":
                desired="bearish" if direction=="bullish" else "bullish"
                candidates=candles[candles.apply(_candle_direction,axis=1)==desired]
                if candidates.empty: continue
                zone=candidates.iloc[-1:]
            else:
                desired="bullish" if direction=="bullish" else "bearish"
                zone=candles[candles.apply(_candle_direction,axis=1)==desired]
                if zone.empty: zone=candles
            out.append({
                "array_id":f"BB_{w.iloc[-1].pivot_time.value}_{direction}",
                "array_type":"breaker_block","direction":direction,
                "formed_at":w.iloc[-1].pivot_time,"available_at":end_avail,
                "lower":float(zone.low.min()),"upper":float(zone.high.max()),
                "zone_policy":cfg.breaker_zone_policy,
                "sequence_times":"|".join(str(x) for x in w.pivot_time),
                "sweep_at":sweep_rows.iloc[-1].event_time,
                "status":"active","source_ids":"#6|#25|#31",
            })
    if not out:
        return _empty(["array_id","array_type","direction","formed_at","available_at","lower","upper","zone_policy","sequence_times","sweep_at","status","source_ids"])
    return pd.DataFrame(out).drop_duplicates("array_id").reset_index(drop=True)


# ---------------------------------------------------------------------------
# 5. MITIGATION BLOCKS (#45) — deliberately separate from breaker detection
# ---------------------------------------------------------------------------

def detect_mitigation_blocks(data: pd.DataFrame, order_blocks: pd.DataFrame,
                             config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg=config or PDArrayConfig()
    df=_validate_ohlc(data)
    out=[]
    if order_blocks.empty: return _empty(["array_id","array_type","direction","formed_at","available_at","lower","upper","parent_ob_id","failure_swing","status","source_ids"])
    # A parent OB fails through its mean threshold; later price revisits the failed zone.
    for _,ob in order_blocks.iterrows():
        later=df.loc[df.index>ob.formed_at]
        failure=None
        for ts,bar in later.iterrows():
            failed=(ob.direction=="bullish" and bar.close<ob.mean_threshold) or (ob.direction=="bearish" and bar.close>ob.mean_threshold)
            if failed:
                failure=ts; break
        if failure is None: continue
        after=df.loc[df.index>failure]
        if after.empty: continue
        # Mitigation retest is the first subsequent revisit. No sweep prerequisite (#45).
        for ts,bar in after.iterrows():
            if _zone_touch(bar,ob.lower,ob.upper,cfg.retest_tolerance):
                new_direction="bearish" if ob.direction=="bullish" else "bullish"
                out.append({
                    "array_id":f"MB_{ob.array_id}_{ts.value}",
                    "array_type":"mitigation_block","direction":new_direction,
                    "formed_at":failure,"available_at":ts,
                    "lower":float(ob.lower),"upper":float(ob.upper),
                    "parent_ob_id":ob.array_id,"failure_swing":None,
                    "status":"retested","source_ids":"#45|#107",
                })
                break
    return _records_frame(out,["array_id","array_type","direction","formed_at","available_at","lower","upper","parent_ob_id","failure_swing","status","source_ids"])


# ---------------------------------------------------------------------------
# 6. PROPULSION BLOCKS (#102)
# ---------------------------------------------------------------------------

def detect_propulsion_blocks(data: pd.DataFrame, order_blocks: pd.DataFrame,
                             config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg=config or PDArrayConfig()
    df=_validate_ohlc(data)
    out=[]
    if order_blocks.empty: return _empty(["array_id","array_type","direction","formed_at","available_at","lower","upper","opening_price","mean_threshold","parent_ob_id","status","source_ids"])
    for _,ob in order_blocks.iterrows():
        parent=df.loc[(df.index>ob.formed_at)&(df.index<=ob.formed_at+pd.Timedelta(days=30))]
        touched=False
        for ts,bar in parent.iterrows():
            if not touched and _zone_touch(bar,ob.lower,ob.upper,cfg.retest_tolerance):
                touched=True; continue
            if not touched: continue
            expected_opposing="bearish" if ob.direction=="bullish" else "bullish"
            if _candle_direction(bar)!=expected_opposing:
                continue
            # Next candle must displace in parent direction and close beyond internal candle.
            nxt=df.loc[df.index>ts]
            if nxt.empty: continue
            confirm_ts,confirm=nxt.iloc[0].name,nxt.iloc[0]
            displaced=(ob.direction=="bullish" and confirm.close>bar.high) or (ob.direction=="bearish" and confirm.close<bar.low)
            if not displaced: continue
            body_lo=float(min(bar.open,bar.close)); body_hi=float(max(bar.open,bar.close))
            mean=(body_lo+body_hi)/2
            out.append({
                "array_id":f"PB_{ob.array_id}_{ts.value}",
                "array_type":"propulsion_block","direction":ob.direction,
                "formed_at":ts,"available_at":confirm_ts,
                "lower":float(bar.low),"upper":float(bar.high),
                "opening_price":float(bar.open),"mean_threshold":mean,
                "parent_ob_id":ob.array_id,"status":"active",
                "source_ids":"#102|#107",
            })
            break
    return _records_frame(out,["array_id","array_type","direction","formed_at","available_at","lower","upper","opening_price","mean_threshold","parent_ob_id","status","source_ids"])


# ---------------------------------------------------------------------------
# 7. OTE (#32)
# ---------------------------------------------------------------------------

def calculate_ote(data: pd.DataFrame, swings: Optional[pd.DataFrame] = None,
                  config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg=config or PDArrayConfig()
    df=_validate_ohlc(data)
    swings=swings if swings is not None else detect_confirmed_swings(df,cfg.swing_left,cfg.swing_right)
    out=[]
    if swings.empty: return _empty(["ote_id","direction","formed_at","available_at","range_low","range_high","ote_lower","preferred_705","ote_upper","source_ids"])
    s=swings.sort_values("available_at").reset_index(drop=True)
    # Pair adjacent confirmed opposite pivots; a later impulse endpoint defines the range.
    for i in range(1,len(s)):
        a,b=s.iloc[i-1],s.iloc[i]
        if a.type==b.type: continue
        low=min(float(a.price),float(b.price)); high=max(float(a.price),float(b.price)); span=high-low
        if span<=0: continue
        direction="bullish" if a.type=="low" and b.type=="high" else "bearish"
        if direction=="bullish":
            zlo=high-cfg.ote_upper*span; z705=high-cfg.ote_preferred*span; zhi=high-cfg.ote_lower*span
        else:
            zlo=low+cfg.ote_lower*span; z705=low+cfg.ote_preferred*span; zhi=low+cfg.ote_upper*span
        out.append({"ote_id":f"OTE_{b.pivot_time.value}_{direction}","direction":direction,
                    "formed_at":b.pivot_time,"available_at":b.available_at,
                    "range_low":low,"range_high":high,"ote_lower":min(zlo,zhi),
                    "preferred_705":z705,"ote_upper":max(zlo,zhi),"source_ids":"#32"})
    return _records_frame(out,["ote_id","direction","formed_at","available_at","range_low","range_high","ote_lower","preferred_705","ote_upper","source_ids"])


# ---------------------------------------------------------------------------
# 8. UNICORN (#25) — actual breaker/FVG intersection
# ---------------------------------------------------------------------------

def detect_unicorns(breakers: pd.DataFrame, fvgs: pd.DataFrame,
                    config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    cfg=config or PDArrayConfig()
    out=[]
    if breakers.empty or fvgs.empty:
        return _empty(["setup_id","direction","formed_at","available_at","lower","upper","breaker_id","fvg_id","overlap_size","source_ids"])
    for _,bb in breakers.iterrows():
        for _,fvg in fvgs.iterrows():
            if bb.direction!=fvg.direction or fvg.available_at<bb.available_at:
                continue
            lo=max(float(bb.lower),float(fvg.lower)); hi=min(float(bb.upper),float(fvg.upper))
            overlap=hi-lo
            if overlap<=cfg.min_unicorn_overlap: continue
            out.append({"setup_id":f"UNICORN_{bb.array_id}_{fvg.array_id}",
                        "direction":bb.direction,"formed_at":max(bb.formed_at,fvg.formed_at),
                        "available_at":max(bb.available_at,fvg.available_at),
                        "lower":lo,"upper":hi,"breaker_id":bb.array_id,"fvg_id":fvg.array_id,
                        "overlap_size":overlap,"source_ids":"#25|#31|#49"})
    return _records_frame(out,["setup_id","direction","formed_at","available_at","lower","upper","breaker_id","fvg_id","overlap_size","source_ids"])


# ---------------------------------------------------------------------------
# 9. CONTINUATION QUALITY (#18, #104)
# ---------------------------------------------------------------------------

def evaluate_continuation_quality(data: pd.DataFrame, direction: str,
                                  start_time, poi_low: float, poi_high: float,
                                  config: Optional[PDArrayConfig] = None,
                                  opposing_target_reached: bool = False) -> dict:
    cfg=config or PDArrayConfig()
    if direction not in ("bullish","bearish"): raise ValueError("direction must be bullish/bearish")
    df=_validate_ohlc(data)
    bars=df.loc[df.index>=pd.Timestamp(start_time)]
    if bars.empty:
        return {"eligible":False,"quality":"insufficient_data","reasons":["no_bars_after_poi"],"source_ids":"#18|#104"}
    first_reaction=None
    for ts,bar in bars.iterrows():
        if _zone_touch(bar,poi_low,poi_high,cfg.retest_tolerance):
            first_reaction=ts; break
    if first_reaction is None:
        return {"eligible":False,"quality":"no_poi_reaction","reasons":["poi_not_revisited"],"source_ids":"#18|#104"}
    reaction=bars.loc[first_reaction:]
    displacement_index=None
    for n,(ts,bar) in enumerate(reaction.iterrows()):
        d=_candle_direction(bar)
        aligned=d==direction
        rng=max(float(bar.high-bar.low),1e-12)
        body=abs(float(bar.close-bar.open))
        opposing_wick=(bar.high-max(bar.open,bar.close)) if direction=="bullish" else (min(bar.open,bar.close)-bar.low)
        wick_fraction=max(0.0,float(opposing_wick))/rng
        if aligned and wick_fraction<=cfg.continuation_max_opposing_wick_fraction:
            displacement_index=n; break
    reasons=[]
    if opposing_target_reached: reasons.append("higher_timeframe_objective_already_reached")
    if displacement_index is None: reasons.append("no_clean_directional_displacement")
    elif displacement_index+1>cfg.continuation_max_recovery_bars: reasons.append("recovery_too_slow")
    # Overlap ratio approximates grinding/sideways action; explicitly configurable.
    overlap_ratio=0.0
    if len(reaction)>=3:
        overlaps=[]
        for j in range(1,min(len(reaction),6)):
            prev=reaction.iloc[j-1]; cur=reaction.iloc[j]
            inter=max(0.0,min(prev.high,cur.high)-max(prev.low,cur.low))
            denom=max(min(prev.high-prev.low,cur.high-cur.low),1e-12)
            overlaps.append(inter/denom)
        overlap_ratio=float(np.mean(overlaps)) if overlaps else 0.0
    if overlap_ratio>=cfg.continuation_grind_overlap_threshold:
        reasons.append("grinding_or_overlapping_recovery")
    eligible=not reasons
    return {"eligible":eligible,"quality":"qualified" if eligible else "rejected",
            "first_poi_reaction_at":first_reaction,
            "displacement_bar_number":None if displacement_index is None else displacement_index+1,
            "overlap_ratio":overlap_ratio,"reasons":reasons,
            "source_ids":"#18|#104"}


def detect_continuation_order_blocks(order_blocks: pd.DataFrame, cisd_events: pd.DataFrame,
                                     config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    """Attach same-direction, preceding/available CISD evidence to OB candidates."""
    if order_blocks.empty: return order_blocks.copy()
    out=order_blocks.copy()
    out["cisd_confirmed"]=False
    out["cisd_event_time"]=pd.NaT
    if cisd_events is None or cisd_events.empty: return out
    for ix,ob in out.iterrows():
        events=cisd_events[(cisd_events.direction==ob.direction)&
                           (cisd_events.available_at<=ob.available_at)]
        if not events.empty:
            event=events.sort_values("available_at").iloc[-1]
            out.at[ix,"cisd_confirmed"]=True
            out.at[ix,"cisd_event_time"]=event.get("event_time",event.get("available_at"))
    out["source_ids"]=out["source_ids"].astype(str)+"|#104"
    return out


# ---------------------------------------------------------------------------
# 10. FRACTAL MTF IFVG ENTRY (#81, #22, #100, #104)
# ---------------------------------------------------------------------------

def build_fractal_inversion_entries(htf_data: pd.DataFrame, mtf_data: pd.DataFrame,
                                    ltf_data: pd.DataFrame,
                                    htf_sweeps: Optional[pd.DataFrame] = None,
                                    mtf_cisd: Optional[pd.DataFrame] = None,
                                    config: Optional[PDArrayConfig] = None) -> pd.DataFrame:
    """
    Daily bias is external input/context; this function enforces:
      HTF sweep/reclaim -> same-direction MTF CISD -> LTF IFVG.
    Supply already-confirmed daily bias separately if needed by caller.
    """
    cfg=config or PDArrayConfig()
    htf=_validate_ohlc(htf_data); mtf=_validate_ohlc(mtf_data); ltf=_validate_ohlc(ltf_data)
    if htf_sweeps is None:
        htf_sweeps=detect_liquidity_sweeps(htf)
    if mtf_cisd is None:
        # Local CISD detector, same opposing-series close-through logic.
        mtf_cisd=detect_cisd_events(mtf,cfg.mtf_duration)
    if htf_sweeps.empty or mtf_cisd.empty:
        return _empty(["setup_id","direction","available_at","htf_sweep_at","mtf_cisd_at","ifvg_id","entry_zone_low","entry_zone_high","entry_ce","source_ids"])
    ltf_fvgs=detect_fvgs(ltf,cfg)
    # Inversions are closes beyond the complete opposing FVG boundary.
    out=[]
    for _,sw in htf_sweeps.iterrows():
        direction=sw.direction
        cisd=mtf_cisd[(mtf_cisd.direction==direction)&(mtf_cisd.available_at>=sw.available_at)]
        if cisd.empty: continue
        c=cisd.iloc[0]
        eligible_fvgs=ltf_fvgs[(ltf_fvgs.direction!=direction)&(ltf_fvgs.available_at>=c.available_at)]
        for _,gap in eligible_fvgs.iterrows():
            after=ltf.loc[ltf.index>=gap.available_at]
            inversion_time=None
            for ts,bar in after.iterrows():
                if direction=="bullish" and bar.close>gap.upper+cfg.ifvg_close_buffer:
                    inversion_time=ts; break
                if direction=="bearish" and bar.close<gap.lower-cfg.ifvg_close_buffer:
                    inversion_time=ts; break
            if inversion_time is None: continue
            # Retest after inversion; CE is the refined reference, not a guaranteed fill.
            retest=None
            for ts,bar in ltf.loc[ltf.index>inversion_time].iterrows():
                if _zone_touch(bar,float(gap.lower),float(gap.upper),cfg.retest_tolerance):
                    retest=ts; break
            out.append({"setup_id":f"FRACTAL_IFVG_{sw.event_time.value}_{gap.array_id}",
                        "direction":direction,"available_at":retest if retest is not None else inversion_time,
                        "htf_sweep_at":sw.event_time,"mtf_cisd_at":c.event_time,
                        "ifvg_id":gap.array_id,"entry_zone_low":float(gap.lower),
                        "entry_zone_high":float(gap.upper),"entry_ce":float(gap.ce),
                        "inversion_at":inversion_time,"retest_at":retest,
                        "entry_trigger":"retest" if retest is not None else "inversion_close",
                        "source_ids":"#81|#22|#100|#104"})
            break
    return _records_frame(out,["setup_id","direction","available_at","htf_sweep_at","mtf_cisd_at","ifvg_id","entry_zone_low","entry_zone_high","entry_ce","inversion_at","retest_at","entry_trigger","source_ids"])


def detect_cisd_events(data: pd.DataFrame, timeframe: str = "1min",
                       min_series: int = 1, max_series: int = 20) -> pd.DataFrame:
    df=_validate_ohlc(data); dur=_duration(timeframe); out=[]
    for i in range(1,len(df)):
        prev_dir=_candle_direction(df.iloc[i-1])
        if prev_dir=="neutral": continue
        start=i-1
        while start>0 and i-start<max_series and _candle_direction(df.iloc[start-1])==prev_dir:
            start-=1
        length=i-start
        if length<min_series: continue
        ref=float(df.open.iloc[start]); close=float(df.close.iloc[i])
        direction=("bullish" if prev_dir=="bearish" and close>ref else
                   "bearish" if prev_dir=="bullish" and close<ref else None)
        if direction:
            out.append({"event_time":df.index[i],"available_at":df.index[i]+dur,
                        "direction":direction,"reference_price":ref,
                        "series_start":df.index[start],"series_end":df.index[i-1],
                        "series_length":length,"source_ids":"#81|#104"})
    return _records_frame(out,["event_time","available_at","direction","reference_price","series_start","series_end","series_length","source_ids"])


# ---------------------------------------------------------------------------
# 11. SINGLE ENTRY POINT — all engines wired together
# ---------------------------------------------------------------------------

def build_pd_array_suite(data: pd.DataFrame, config: Optional[PDArrayConfig] = None,
                         cisd_events: Optional[pd.DataFrame] = None) -> dict:
    """
    Run the complete single-timeframe PD-array stack on completed OHLC candles.
    Composite MTF entries are built separately with build_fractal_inversion_entries().
    """
    cfg=config or PDArrayConfig()
    df=_validate_ohlc(data)
    swings=detect_confirmed_swings(df,cfg.swing_left,cfg.swing_right)
    sweeps=detect_liquidity_sweeps(df,swings)
    fvgs=detect_fvgs(df,cfg)
    fvgs_lifecycle=update_fvg_lifecycle(df,fvgs,cfg)
    obs=detect_order_blocks(df,cfg)
    obs_lifecycle=update_order_block_lifecycle(df,obs)
    breakers=detect_breaker_blocks(df,cfg,swings,sweeps)
    mitigations=detect_mitigation_blocks(df,obs,cfg)
    propulsion=detect_propulsion_blocks(df,obs,cfg)
    ote=calculate_ote(df,swings,cfg)
    unicorns=detect_unicorns(breakers,fvgs,cfg)
    continuation_obs=detect_continuation_order_blocks(obs,cisd_events,cfg)
    return {
        "config":cfg,
        "swings":swings,
        "liquidity_sweeps":sweeps,
        "fvgs":fvgs_lifecycle,
        "order_blocks":obs_lifecycle,
        "breaker_blocks":breakers,
        "mitigation_blocks":mitigations,
        "propulsion_blocks":propulsion,
        "ote_zones":ote,
        "unicorn_setups":unicorns,
        "continuation_order_blocks":continuation_obs,
        "source_map":SOURCE_MAP.copy(),
        "summary":{
            "candles":len(df),"swings":len(swings),"sweeps":len(sweeps),
            "fvgs":len(fvgs_lifecycle),"order_blocks":len(obs_lifecycle),
            "breakers":len(breakers),"mitigation_blocks":len(mitigations),
            "propulsion_blocks":len(propulsion),"ote_zones":len(ote),
            "unicorn_setups":len(unicorns),
        }
    }


def run_self_checks() -> None:
    """Deterministic synthetic checks for core definitions and integration."""
    idx=pd.date_range("2026-01-05",periods=80,freq="5min",tz="UTC")
    # Smooth oscillation plus a strong directional impulse to create test structures.
    x=np.arange(len(idx),dtype=float)
    close=1.10+0.00025*np.sin(x/2.8)+0.00001*x
    op=np.r_[close[0],close[:-1]]
    hi=np.maximum(op,close)+0.00008
    lo=np.minimum(op,close)-0.00008
    # Inject a clear bullish three-candle gap at bars 20-22.
    op[20],close[20],hi[20],lo[20]=1.1000,1.1001,1.1002,1.0998
    op[21],close[21],hi[21],lo[21]=1.1003,1.1010,1.1011,1.1002
    op[22],close[22],hi[22],lo[22]=1.1012,1.1014,1.1015,1.1011
    df=pd.DataFrame({"open":op,"high":hi,"low":lo,"close":close},index=idx)
    cfg=PDArrayConfig(atr_period=5,ob_min_displacement_atr=0.5)
    suite=build_pd_array_suite(df,cfg)
    assert "fvgs" in suite and "order_blocks" in suite and "unicorn_setups" in suite
    assert len(suite["fvgs"])>=1, "FVG detector failed synthetic three-candle gap."
    fvg=suite["fvgs"].iloc[0]
    assert fvg.lower < fvg.ce < fvg.upper
    assert fvg.direction in ("bullish","bearish")
    assert fvg.available_at == fvg.formed_at + pd.Timedelta("5min")
    assert (suite["swings"]["available_at"] > suite["swings"]["pivot_time"]).all()
    assert suite["source_map"]["#81"].startswith("Refining")
    # FVG prefix causality: a future candle cannot change formation at an earlier index.
    prefix=detect_fvgs(df.iloc[:23],cfg)
    full=detect_fvgs(df,cfg)
    assert set(prefix.array_id).issubset(set(full.array_id))
    # OTE bounds must be ordered.
    if not suite["ote_zones"].empty:
        assert (suite["ote_zones"].ote_lower<=suite["ote_zones"].ote_upper).all()
    print("QUANTFORGE INTEGRATED PD-ARRAY ENGINE: SELF-CHECKS PASSED")
    print(suite["summary"])


if __name__ == "__main__":
    run_self_checks()
