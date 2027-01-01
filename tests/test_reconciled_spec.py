from quantforge.reconciled_spec import (
    C3Policy,
    Candle,
    Direction,
    FVGInactiveReason,
    FVGLifecycleState,
    FVGTracker,
    OBBoundsPolicy,
    SetupKind,
    StructuralInvalidationPolicy,
    TradeLifecycleState,
    build_closure_assessment,
    classify_setup_kind,
    compute_order_block_references,
    evaluate_c3_recovery,
    extract_opposing_series,
)


def test_c3_policies_differ_explicitly():
    c2 = Candle(open=1.1050, high=1.1120, low=1.1000, close=1.1060)
    c3_body_only = Candle(open=1.1060, high=1.1100, low=1.1040, close=1.1080)

    assert evaluate_c3_recovery(
        c2, c3_body_only, Direction.BULLISH, C3Policy.C3_BODY_ENGULF, require_prior_sweep=False
    )
    assert not evaluate_c3_recovery(
        c2, c3_body_only, Direction.BULLISH, C3Policy.C3_FULL_RANGE_BREAK, require_prior_sweep=False
    )


def test_c2_valid_survives_failed_ltf_cisd():
    c1 = Candle(open=1.1040, high=1.1100, low=1.1020, close=1.1080)
    c2 = Candle(open=1.1070, high=1.1090, low=1.1005, close=1.1050)
    res = build_closure_assessment(
        c1=c1,
        c2=c2,
        c3=None,
        direction=Direction.BULLISH,
        policy=C3Policy.C3_BODY_ENGULF,
        protected_swing_formed=True,
        ltf_cisd_confirmed=False,
    )
    assert res.c2_closure_valid is True
    assert res.setup_valid is False


def test_opposing_series_no_arbitrary_cap():
    candles = [
        Candle(open=1.110 - i * 0.001, high=1.111 - i * 0.001, low=1.109 - i * 0.001, close=1.1095 - i * 0.001)
        for i in range(25)
    ]
    series = extract_opposing_series(candles, swing_index=24, direction=Direction.BULLISH, max_series=None)
    assert series.length == 25
    assert series.start_index == 0
    assert series.cisd_ref_open == candles[0].open


def test_stop_hit_separated_from_structure_broken():
    state = TradeLifecycleState(
        direction=Direction.BULLISH,
        protected_swing_extreme=1.1000,
        execution_stop_price=1.1010,
        invalidation_policy=StructuralInvalidationPolicy.CLOSE_BEYOND_EXTREME,
    )
    state.observe_bar(Candle(open=1.1020, high=1.1030, low=1.0990, close=1.1015))
    assert state.stop_hit is True
    assert state.structure_broken is False
    assert state.thesis_invalid is False


def test_ob_references_do_not_collapse():
    candles = [
        Candle(open=1.1050, high=1.1060, low=1.1010, close=1.1020),
        Candle(open=1.1020, high=1.1030, low=1.0990, close=1.1000),
    ]
    series = extract_opposing_series(candles, swing_index=1, direction=Direction.BULLISH)
    refs = compute_order_block_references(
        series_candles=candles,
        cisd_ref_open=series.cisd_ref_open,
        protected_swing_extreme=1.0990,
        bounds_policy=OBBoundsPolicy.COMBINED_SERIES_BODY,
    )
    assert refs.cisd_ref_open == 1.1050
    assert refs.ob_bounds.low == 1.1000
    assert refs.ob_bounds.high == 1.1050
    assert refs.ob_mean_50 == 1.1025


def test_c3_recovery_does_not_force_continuation():
    kind = classify_setup_kind(
        at_meaningful_poi=True,
        established_trend_direction=Direction.BEARISH,
        candidate_direction=Direction.BULLISH,
        c2_closure_valid=False,
        c3_recovery_valid=True,
    )
    assert kind == SetupKind.REVERSAL


def test_fvg_lifecycle_records_distinct_inactive_reason():
    fvg = FVGTracker(direction=Direction.BULLISH, low=1.1000, high=1.1020, formed_at="t0", expires_at="t2")
    fvg.update(Candle(open=1.1015, high=1.1025, low=1.1005, close=1.1018), now_ts="t1")
    assert fvg.state == FVGLifecycleState.TOUCHED_CE
    fvg.update(Candle(open=1.1018, high=1.1022, low=1.1010, close=1.1015), now_ts="t2")
    assert fvg.inactive_reason == FVGInactiveReason.EXPIRED_BY_TIME
    assert fvg.state == FVGLifecycleState.SUPERSEDED
