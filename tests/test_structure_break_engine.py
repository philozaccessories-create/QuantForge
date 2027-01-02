"""Tests for QuantForge BOS/MSS classification."""
import pandas as pd
from structure_break_engine import detect_structural_breaks


def fixture(trend, direction):
    idx = pd.date_range("2027-01-01", periods=5, freq="5min", tz="UTC")
    if trend == "bullish":
        highs, lows = [100., 105.], [90., 95.]
    else:
        highs, lows = [110., 105.], [100., 95.]
    pivots = pd.DataFrame([
        {"pivot_time": idx[0], "confirmed_at": idx[1], "price": highs[0], "type": "high", "level": "short_term"},
        {"pivot_time": idx[1], "confirmed_at": idx[2], "price": highs[1], "type": "high", "level": "short_term"},
        {"pivot_time": idx[0], "confirmed_at": idx[1], "price": lows[0], "type": "low", "level": "short_term"},
        {"pivot_time": idx[1], "confirmed_at": idx[2], "price": lows[1], "type": "low", "level": "short_term"},
    ])
    target = (105. if direction == "bullish" else 95.)
    prior = target - .5 if direction == "bullish" else target + .5
    final = target + 1. if direction == "bullish" else target - 1.
    frame = pd.DataFrame({"open":[prior]*5,
        "high":[prior+1]*4+[max(prior,final)+1],
        "low":[prior-1]*4+[min(prior,final)-1],
        "close":[prior]*4+[final]}, index=idx)
    return frame, {"pivots":pivots}


def test_bullish_bos():
    f,s=fixture("bullish","bullish")
    assert "BOS" in detect_structural_breaks(f,s).event_type.tolist()


def test_bullish_mss_after_bearish_structure():
    f,s=fixture("bearish","bullish")
    assert "MSS" in detect_structural_breaks(f,s).event_type.tolist()


def test_bearish_mss_after_bullish_structure():
    f,s=fixture("bullish","bearish")
    assert "MSS" in detect_structural_breaks(f,s).event_type.tolist()


def test_event_available_only_after_close():
    f,s=fixture("bullish","bullish")
    e=detect_structural_breaks(f,s)
    assert (e.available_at > e.event_time).all()
