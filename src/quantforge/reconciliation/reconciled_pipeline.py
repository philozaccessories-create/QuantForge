from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Protocol

from .canonical_model import (
    Candle,
    ClosureClassification,
    ClosureType,
    POIEvent,
    ProtectedSwingRecord,
    ProtectedSwingStatus,
    TimingBucket,
    derive_ic_cisd_timing,
    select_canonical_poi,
)


class ProtectedSwingAdapter(Protocol):
    def detect(self, path_or_rows: object) -> list[ProtectedSwingRecord]: ...


class Section9Adapter(Protocol):
    def evaluate(self, snapshot: dict[str, object]) -> dict[str, object]: ...


class Section7Adapter(Protocol):
    def build_plan(self, payload: dict[str, object]) -> dict[str, object]: ...


@dataclass
class EngineAdapters:
    """Explicit adapters replacing guessed entry-point discovery in unified_cross_engine.py."""

    protected_swing_fn: Callable[[object], list[ProtectedSwingRecord]]
    section9_fn: Callable[[dict[str, object]], dict[str, object]]
    section7_fn: Callable[[dict[str, object]], dict[str, object]]


@dataclass
class DecisionResult:
    decision: str  # "BUY" | "SELL" | "WAIT"
    stage_reached: str
    reason: str
    daily_bias_route: str | None = None
    timing_bucket: TimingBucket = TimingBucket.UNKNOWN
    poi_id: str | None = None
    protected_swing_id: str | None = None
    trade_plan: dict[str, object] | None = None


def evaluate_2027_sequential_pipeline(
    *,
    as_of: datetime,
    instrument: str,
    htf_candle: Candle,
    closure: ClosureClassification,
    pois: list[POIEvent],
    protected_swing: ProtectedSwingRecord | None,
    ltf_fractal_aligned: bool,
    continuation_confirmed: bool,
    adr_remaining_ratio: float | None,
    range_consumed_ratio: float | None,
    adapters: EngineAdapters,
    prop_limits: dict[str, float | None] | None = None,
    news_paused: bool = False,
    min_adr_remaining_ratio: float = 0.20,
    min_rr: float = 2.0,
) -> DecisionResult:
    """
    Fail-closed sequential orchestrator accepting BOTH C2 and C3 daily-bias routes,
    deriving IC-CISD timing causally, and invoking Section 9 + Section 7 adapters.
    """
    if news_paused:
        return DecisionResult("WAIT", "NEWS_GATE", "Paused for Forex Factory red-folder window")

    if closure.direction is None or closure.closure_type == ClosureType.NONE:
        return DecisionResult("WAIT", "DAILY_BIAS", "No valid C2 reversal or C3 continuation closure")

    if not closure.is_visible_at(as_of):
        return DecisionResult("WAIT", "CAUSALITY_GATE", "Bias closure not yet available")

    direction = closure.direction
    route = closure.closure_type.value

    poi = select_canonical_poi(pois, as_of=as_of, direction=direction, allow_fallback=False)
    if poi is None or poi.touched_at is None or poi.touched_at > as_of:
        return DecisionResult(
            "WAIT", "POI_REACTION", "Missing or untouchable canonical POI", daily_bias_route=route
        )

    if protected_swing is None or protected_swing.status not in (
        ProtectedSwingStatus.PROTECTED,
        ProtectedSwingStatus.RETESTED,
    ):
        return DecisionResult(
            "WAIT",
            "PROTECTED_SWING",
            "No confirmed protected swing",
            daily_bias_route=route,
            poi_id=poi.event_id,
        )

    if not protected_swing.is_visible_at(as_of):
        return DecisionResult(
            "WAIT",
            "CAUSALITY_GATE",
            "Protected swing not yet visible",
            daily_bias_route=route,
            poi_id=poi.event_id,
        )

    timing = derive_ic_cisd_timing(
        htf_open_time=htf_candle.timestamp,
        htf_close_time=htf_candle.close_time,
        cisd_confirmed_at=protected_swing.cisd_confirmed_at,
        range_consumed_ratio=range_consumed_ratio,
    )
    if timing in (TimingBucket.LATE, TimingBucket.UNKNOWN):
        return DecisionResult(
            "WAIT",
            "IC_CISD_TIMING",
            f"IC-CISD timing rejected: {timing.value}",
            daily_bias_route=route,
            timing_bucket=timing,
            poi_id=poi.event_id,
            protected_swing_id=protected_swing.swing_id,
        )

    if not ltf_fractal_aligned:
        return DecisionResult(
            "WAIT", "LTF_FRACTAL", "Lower-timeframe fractal not aligned", daily_bias_route=route, timing_bucket=timing
        )

    if not continuation_confirmed:
        return DecisionResult(
            "WAIT", "CONTINUATION", "Continuation not confirmed", daily_bias_route=route, timing_bucket=timing
        )

    if adr_remaining_ratio is not None and adr_remaining_ratio < min_adr_remaining_ratio:
        return DecisionResult(
            "WAIT", "ADR_FEASIBILITY", "Insufficient remaining ADR for target", daily_bias_route=route, timing_bucket=timing
        )

    s9_snapshot = {
        "instrument": instrument,
        "direction": direction,
        "daily_bias_route": route,
        "poi_id": poi.event_id,
        "protected_swing_id": protected_swing.swing_id,
        "timing": timing.value,
        "as_of": as_of.isoformat(),
    }
    s9_out = adapters.section9_fn(s9_snapshot)
    if not s9_out.get("authorized", False):
        return DecisionResult(
            "WAIT", "SECTION_9", str(s9_out.get("reason", "Section 9 rejected")), daily_bias_route=route, timing_bucket=timing
        )

    s7_payload = {
        "instrument": instrument,
        "direction": direction,
        "stop_price": protected_swing.invalidation_price,
        "protected_swing_id": protected_swing.swing_id,
        "min_rr": min_rr,
        "prop_limits": prop_limits or {},
    }
    plan = adapters.section7_fn(s7_payload)
    if float(plan.get("rr", 0.0)) < min_rr:
        return DecisionResult(
            "WAIT", "SECTION_7_RISK", "Target R:R below minimum threshold", daily_bias_route=route, timing_bucket=timing
        )

    limits = prop_limits or {}
    if limits.get("max_daily_loss_r") is None or limits.get("max_total_drawdown_r") is None:
        return DecisionResult(
            "WAIT", "PROP_COMPLIANCE", "Prop-firm limits unconfigured (null)", daily_bias_route=route, timing_bucket=timing
        )

    return DecisionResult(
        decision="BUY" if direction == "BULLISH" else "SELL",
        stage_reached="FINAL_DECISION",
        reason="Approved through sequential 2027 pipeline",
        daily_bias_route=route,
        timing_bucket=timing,
        poi_id=poi.event_id,
        protected_swing_id=protected_swing.swing_id,
        trade_plan=plan,
    )
