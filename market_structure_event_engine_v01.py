"""Confirmed BOS and MSS events for QuantForge."""
from __future__ import annotations
import pandas as pd

def _empty_events():
    return pd.DataFrame(columns=["event_time","available_at","direction","event_type","broken_price","broken_pivot_time","structure_state","structure_level","source"])

def _last_pivot(known, kind):
    selected = known.loc[known["type"] == kind]
    if selected.empty: return None
    return selected.sort_values(["confirmed_at","pivot_time"]).iloc[-1]

def _state(high, low):
    if high is None or low is None: return "undetermined"
    h, l = str(high.get("classification","")).upper(), str(low.get("classification","")).upper()
    if h == "HH" and l == "HL": return "bullish"
    if h == "LH" and l == "LL": return "bearish"
    return "mixed"

def detect_bos_mss(data, structure_result, *, timeframe_duration, structure_level="short_term"):
    """Return (BOS, MSS); only swings confirmed before the breaking bar are eligible."""
    required = {"open","high","low","close"}
    if not isinstance(data,pd.DataFrame) or not required.issubset(data.columns):
        raise ValueError("data must be an OHLC DataFrame")
    if not isinstance(data.index,pd.DatetimeIndex) or data.index.tz is None:
        raise ValueError("data must have a timezone-aware DatetimeIndex")
    if data.index.has_duplicates or not data.index.is_monotonic_increasing:
        raise ValueError("data index must be unique and chronological")
    pivots = structure_result.get("pivots")
    if not isinstance(pivots,pd.DataFrame) or pivots.empty: return _empty_events(),_empty_events()
    needed = {"pivot_time","confirmed_at","price","type","level","classification"}
    if not needed.issubset(pivots.columns):
        raise ValueError(f"structure pivots missing columns: {sorted(needed-set(pivots.columns))}")
    duration = pd.Timedelta(timeframe_duration)
    if duration <= pd.Timedelta(0): raise ValueError("timeframe_duration must be positive")
    scoped = pivots.loc[pivots["level"] == structure_level]
    if scoped.empty: return _empty_events(),_empty_events()
    bos, mss = [], []
    broken_levels = set()
    closes = data["close"].astype(float)
    for i in range(1,len(data)):
        bar_open = data.index[i]
        known = scoped.loc[scoped["confirmed_at"] <= bar_open]
        high, low = _last_pivot(known,"high"), _last_pivot(known,"low")
        state = _state(high,low)
        if state not in ("bullish","bearish"): continue
        prev_close, close = float(closes.iloc[i-1]),float(closes.iloc[i])
        cross_high = high is not None and prev_close <= float(high["price"]) and close > float(high["price"])
        cross_low = low is not None and prev_close >= float(low["price"]) and close < float(low["price"])
        if cross_high == cross_low: continue
        if cross_high:
            direction,pivot,kind = "bullish",high,"high"
            event_type = "BOS" if state == "bullish" else "MSS"
        else:
            direction,pivot,kind = "bearish",low,"low"
            event_type = "BOS" if state == "bearish" else "MSS"
        level_key = (kind, pd.Timestamp(pivot["pivot_time"]))
        if level_key in broken_levels:
            continue
        broken_levels.add(level_key)
        record = {"event_time":bar_open,"available_at":bar_open+duration,"direction":direction,
                  "event_type":event_type,"broken_price":float(pivot["price"]),
                  "broken_pivot_time":pivot["pivot_time"],"structure_state":state,
                  "structure_level":structure_level,"source":"confirmed_swing_close_break"}
        (bos if event_type == "BOS" else mss).append(record)
    cols = _empty_events().columns
    return pd.DataFrame(bos,columns=cols),pd.DataFrame(mss,columns=cols)

def link_cisd_to_mss(cisd_events,mss_events,*,ltf_duration,lookback_bars=20):
    """Link same-direction CISD to MSS using event availability, not HTF candle-open time."""
    columns = ["cisd_time","cisd_available_at","mss_time","mss_available_at","direction",
               "cisd_reference_price","mss_broken_price","time_between","available_at","confirmed","relationship"]
    if cisd_events is None or mss_events is None or cisd_events.empty or mss_events.empty:
        return pd.DataFrame(columns=columns)
    c_req={"event_time","available_at","direction","reference_price"}
    m_req={"event_time","available_at","direction","broken_price"}
    if not c_req.issubset(cisd_events.columns) or not m_req.issubset(mss_events.columns):
        raise ValueError("CISD/MSS event schemas are incomplete")
    lookback=pd.Timedelta(ltf_duration)*int(lookback_bars)
    records=[]
    for mss in mss_events.to_dict("records"):
        eligible=cisd_events.loc[
            (cisd_events["direction"]==mss["direction"]) &
            (cisd_events["available_at"]<=mss["available_at"]) &
            (cisd_events["available_at"]>=mss["available_at"]-lookback)]
        if eligible.empty: continue
        cisd=eligible.sort_values("available_at").iloc[-1]
        records.append({"cisd_time":cisd["event_time"],"cisd_available_at":cisd["available_at"],
                        "mss_time":mss["event_time"],"mss_available_at":mss["available_at"],
                        "direction":mss["direction"],"cisd_reference_price":float(cisd["reference_price"]),
                        "mss_broken_price":float(mss["broken_price"]),
                        "time_between":mss["available_at"]-cisd["available_at"],
                        "available_at":mss["available_at"],"confirmed":True,
                        "relationship":"cisd_preceded_same_direction_mss"})
    return pd.DataFrame(records,columns=columns)
