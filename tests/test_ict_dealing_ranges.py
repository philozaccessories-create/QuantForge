import pandas as pd
import pytest

import liquidity_dealing_range_engine as engine


def _make_ohlc(rows):
    idx = pd.DatetimeIndex([r[0] for r in rows], name="timestamp")
    return pd.DataFrame(
        {
            "open": [r[1] for r in rows],
            "high": [r[2] for r in rows],
            "low": [r[3] for r in rows],
            "close": [r[4] for r in rows],
        },
        index=idx,
    )


def _patch_atr(monkeypatch, value=10.0):
    def _fake_atr(market, period=14):
        return pd.Series(value, index=market.index, dtype="float64")

    monkeypatch.setattr(engine, "_atr", _fake_atr, raising=False)


def test_bsl_then_ssl_produces_bullish_candidate(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 112, 99, 110), (t1, 105, 106, 88, 90), (t2, 90, 110, 89, 106)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps, htf_bias="bullish")
    assert len(out) == 1
    assert out.iloc[0]["direction"] == "bullish"
    assert out.iloc[0]["status"] == "active_ict_candidate"
    assert out.iloc[0]["bias_alignment"] == "htf_aligned"


def test_ssl_then_bsl_produces_bearish_candidate(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 101, 88, 92), (t1, 95, 114, 94, 110), (t2, 110, 111, 92, 94)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 114.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps, htf_bias="bearish")
    assert len(out) == 1
    assert out.iloc[0]["direction"] == "bearish"
    assert out.iloc[0]["status"] == "active_ict_candidate"
    assert out.iloc[0]["bias_alignment"] == "htf_aligned"


def test_single_sweep_produces_no_validated_range(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1 = pd.Timestamp("2027-01-01 09:00"), pd.Timestamp("2027-01-01 10:00")
    df = _make_ohlc([(t0, 100, 115, 99, 102), (t1, 102, 104, 90, 92)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 115.0}
    ])
    assert engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps).empty


def test_opposing_sweeps_without_displacement_do_not_validate(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 112, 99, 110), (t1, 105, 106, 88, 90), (t2, 90, 96, 89, 94)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps, htf_bias="bullish")
    assert out.iloc[0]["status"] == "liquidity_sequence_without_displacement"


def test_countertrend_range_not_labelled_htf_aligned(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 112, 99, 110), (t1, 105, 106, 88, 90), (t2, 90, 112, 89, 108)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps, htf_bias="bearish")
    assert out.iloc[0]["bias_alignment"] == "countertrend"
    assert out.iloc[0]["status"] == "countertrend_candidate"


def test_eq_is_exact_midpoint(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 113.0, 99, 110), (t1, 105, 106, 87.0, 90), (t2, 90, 110, 89, 106)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 113.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 87.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps)
    assert out.iloc[0]["eq_price"] == pytest.approx(100.0)


def test_events_cannot_be_used_before_availability(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 112, 99, 110), (t1, 105, 106, 88, 90)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t2, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
    ])
    assert engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps).empty


def test_later_opposing_sweep_adds_range_without_rewriting_history(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2, t3, t4 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
        pd.Timestamp("2027-01-01 12:00"),
        pd.Timestamp("2027-01-01 13:00"),
    )
    df = _make_ohlc([
        (t0, 100, 112, 99, 110),
        (t1, 105, 106, 88, 90),
        (t2, 90, 110, 89, 106),
        (t3, 105, 120, 104, 118),
        (t4, 118, 119, 98, 100),
    ])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
        {"event_time": t3, "available_at": t3, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 120.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps)
    assert len(out) == 2
    assert (out.iloc[0]["range_high"], out.iloc[0]["range_low"]) == (112.0, 88.0)
    assert (out.iloc[1]["range_high"], out.iloc[1]["range_low"]) == (120.0, 88.0)


def test_unvalidated_status_excluded_from_active_candidates(monkeypatch):
    _patch_atr(monkeypatch, 10.0)
    t0, t1, t2 = (
        pd.Timestamp("2027-01-01 09:00"),
        pd.Timestamp("2027-01-01 10:00"),
        pd.Timestamp("2027-01-01 11:00"),
    )
    df = _make_ohlc([(t0, 100, 112, 99, 110), (t1, 105, 106, 88, 90), (t2, 90, 96, 89, 94)])
    sweeps = pd.DataFrame([
        {"event_time": t0, "available_at": t0, "liquidity_type": "BSL", "direction": "bearish", "swept_extreme": 112.0},
        {"event_time": t1, "available_at": t1, "liquidity_type": "SSL", "direction": "bullish", "swept_extreme": 88.0},
    ])
    out = engine.build_ict_dealing_ranges(df, pd.DataFrame(), sweeps, htf_bias="bullish")
    validated = out.loc[
        out["status"].isin([
            "active_ict_candidate",
            "validated_bias_unavailable",
            "countertrend_candidate",
        ])
    ]
    assert len(out) == 1
    assert validated.empty
