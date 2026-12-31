from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Iterable


class RuleProvenance(str, Enum):
    SOURCE_DEFINED = "SOURCE_DEFINED"
    SOURCE_INTERPRETATION = "SOURCE_INTERPRETATION"
    QUANTFORGE_HYPOTHESIS = "QUANTFORGE_HYPOTHESIS"
    UNRESOLVED = "UNRESOLVED"


class SwingTier(str, Enum):
    RAW_PIVOT = "RAW_PIVOT"
    SHORT_TERM = "SHORT_TERM"
    INTERMEDIATE_BASIC = "INTERMEDIATE_BASIC"
    INTERMEDIATE_FVG_REBALANCED = "INTERMEDIATE_FVG_REBALANCED"
    LONG_TERM = "LONG_TERM"


class ProtectedSwingStatus(str, Enum):
    POTENTIAL = "POTENTIAL"
    CONFIRMED = "CONFIRMED"
    PROTECTED = "PROTECTED"
    RETESTED = "RETESTED"
    INVALIDATED = "INVALIDATED"
    SUPERSEDED = "SUPERSEDED"


class ClosureType(str, Enum):
    NONE = "NONE"
    C2_REVERSAL = "C2_REVERSAL"
    C3_CONTINUATION_BODY = "C3_CONTINUATION_BODY"
    C3_CONTINUATION_FULL_RANGE = "C3_CONTINUATION_FULL_RANGE"


class POIType(str, Enum):
    FVG = "FVG"
    RELEVANT_SWING = "RELEVANT_SWING"
    CISD_RETEST = "CISD_RETEST"
    OPPOSING_CANDLE_FALLBACK = "OPPOSING_CANDLE_FALLBACK"


class TimingBucket(str, Enum):
    EARLY = "EARLY"
    MIDDLE = "MIDDLE"
    LATE = "LATE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    close_time: datetime
    open: float
    high: float
    low: float
    close: float

    @property
    def range(self) -> float:
        return max(self.high - self.low, 0.0)

    @property
    def body_high(self) -> float:
        return max(self.open, self.close)

    @property
    def body_low(self) -> float:
        return min(self.open, self.close)


@dataclass(frozen=True)
class CanonicalEvent:
    event_id: str
    event_type: str
    direction: str  # "BULLISH" | "BEARISH"
    instrument: str
    timeframe: str
    formed_at: datetime
    confirmed_at: datetime
    available_at: datetime
    source_engine: str
    rule_id: str
    provenance: RuleProvenance
    status: str
    parent_ids: tuple[str, ...] = ()
    invalidated_at: datetime | None = None
    metadata: dict[str, object] = field(default_factory=dict)

    def is_visible_at(self, query_time: datetime) -> bool:
        return self.available_at <= query_time


@dataclass(frozen=True)
class POIEvent(CanonicalEvent):
    poi_type: POIType = POIType.FVG
    lower: float = 0.0
    upper: float = 0.0
    touched_at: datetime | None = None
    consumed_at: datetime | None = None
    relevance_score: float = 0.0


@dataclass(frozen=True)
class ClosureClassification:
    closure_type: ClosureType
    direction: str | None
    swept_prev_extreme: bool
    closed_inside_prev_range: bool
    broke_c2_body: bool
    broke_c2_full_range: bool
    swept_c2_extreme: bool
    wick_to_range_ratio: float
    available_at: datetime
    provenance: RuleProvenance

    def is_visible_at(self, query_time: datetime) -> bool:
        return self.available_at <= query_time


def opposing_wick_ratio(candle: Candle, direction: str) -> float:
    """SOURCE_DEFINED measurement; threshold interpretation remains ablatable."""
    rng = candle.range
    if rng <= 0:
        return 0.0
    if direction.upper() == "BULLISH":
        wick = max(candle.body_low - candle.low, 0.0)
    else:
        wick = max(candle.high - candle.body_high, 0.0)
    return wick / rng


def classify_c2_c3(
    c1: Candle,
    c2: Candle,
    c3: Candle | None = None,
    *,
    allow_full_range_c3_variant: bool = False,
) -> ClosureClassification:
    """
    Reconciles C2 reversal vs. C3 continuation without silently conflating
    body-break (2027 primary) with full-range break (stricter variant).
    """
    bull_sweep = c2.low < c1.low
    bull_reclaim = bull_sweep and (c2.close > c1.low)
    bear_sweep = c2.high > c1.high
    bear_reclaim = bear_sweep and (c2.close < c1.high)

    if bull_reclaim and not bear_reclaim:
        return ClosureClassification(
            closure_type=ClosureType.C2_REVERSAL,
            direction="BULLISH",
            swept_prev_extreme=True,
            closed_inside_prev_range=c2.close <= c1.high,
            broke_c2_body=False,
            broke_c2_full_range=False,
            swept_c2_extreme=False,
            wick_to_range_ratio=opposing_wick_ratio(c2, "BULLISH"),
            available_at=c2.close_time,
            provenance=RuleProvenance.SOURCE_DEFINED,
        )

    if bear_reclaim and not bull_reclaim:
        return ClosureClassification(
            closure_type=ClosureType.C2_REVERSAL,
            direction="BEARISH",
            swept_prev_extreme=True,
            closed_inside_prev_range=c2.close >= c1.low,
            broke_c2_body=False,
            broke_c2_full_range=False,
            swept_c2_extreme=False,
            wick_to_range_ratio=opposing_wick_ratio(c2, "BEARISH"),
            available_at=c2.close_time,
            provenance=RuleProvenance.SOURCE_DEFINED,
        )

    if c3 is None:
        return ClosureClassification(
            closure_type=ClosureType.NONE,
            direction=None,
            swept_prev_extreme=bull_sweep or bear_sweep,
            closed_inside_prev_range=False,
            broke_c2_body=False,
            broke_c2_full_range=False,
            swept_c2_extreme=False,
            wick_to_range_ratio=0.0,
            available_at=c2.close_time,
            provenance=RuleProvenance.SOURCE_DEFINED,
        )

    bull_c2_failed = c2.close <= c1.low
    bull_body_break = bull_c2_failed and (c3.close > c2.body_high)
    bull_full_range_break = bull_c2_failed and (c3.close > c2.high)

    bear_c2_failed = c2.close >= c1.high
    bear_body_break = bear_c2_failed and (c3.close < c2.body_low)
    bear_full_range_break = bear_c2_failed and (c3.close < c2.low)

    if bull_body_break:
        use_full = allow_full_range_c3_variant and bull_full_range_break
        return ClosureClassification(
            closure_type=(
                ClosureType.C3_CONTINUATION_FULL_RANGE
                if use_full
                else ClosureType.C3_CONTINUATION_BODY
            ),
            direction="BULLISH",
            swept_prev_extreme=bull_sweep,
            closed_inside_prev_range=False,
            broke_c2_body=True,
            broke_c2_full_range=bull_full_range_break,
            swept_c2_extreme=c3.high > c2.high or c3.low < c2.low,
            wick_to_range_ratio=opposing_wick_ratio(c3, "BULLISH"),
            available_at=c3.close_time,
            provenance=(
                RuleProvenance.SOURCE_INTERPRETATION
                if use_full
                else RuleProvenance.SOURCE_DEFINED
            ),
        )

    if bear_body_break:
        use_full = allow_full_range_c3_variant and bear_full_range_break
        return ClosureClassification(
            closure_type=(
                ClosureType.C3_CONTINUATION_FULL_RANGE
                if use_full
                else ClosureType.C3_CONTINUATION_BODY
            ),
            direction="BEARISH",
            swept_prev_extreme=bear_sweep,
            closed_inside_prev_range=False,
            broke_c2_body=True,
            broke_c2_full_range=bear_full_range_break,
            swept_c2_extreme=c3.high > c2.high or c3.low < c2.low,
            wick_to_range_ratio=opposing_wick_ratio(c3, "BEARISH"),
            available_at=c3.close_time,
            provenance=(
                RuleProvenance.SOURCE_INTERPRETATION
                if use_full
                else RuleProvenance.SOURCE_DEFINED
            ),
        )

    return ClosureClassification(
        closure_type=ClosureType.NONE,
        direction=None,
        swept_prev_extreme=bull_sweep or bear_sweep,
        closed_inside_prev_range=False,
        broke_c2_body=bull_body_break or bear_body_break,
        broke_c2_full_range=bull_full_range_break or bear_full_range_break,
        swept_c2_extreme=c3.high > c2.high or c3.low < c2.low,
        wick_to_range_ratio=0.0,
        available_at=c3.close_time,
        provenance=RuleProvenance.SOURCE_DEFINED,
    )


@dataclass
class LongTermSwingLifecycle:
    """Enforces HTF reaction + two ST flanks before LT confirmation."""

    direction: str
    htf_poi_id: str
    reaction_observed_at: datetime
    first_st_confirmed_at: datetime | None = None
    second_st_confirmed_at: datetime | None = None
    invalidated_at: datetime | None = None

    @property
    def state(self) -> str:
        if self.invalidated_at is not None:
            return "INVALIDATED"
        if self.second_st_confirmed_at is not None:
            return "LONG_TERM_SWING_CONFIRMED"
        if self.first_st_confirmed_at is not None:
            return "SECOND_ST_SWING_PENDING"
        return "UNCONFIRMED_HTF_REACTION"

    def record_st_flank(self, confirmed_at: datetime) -> str:
        if self.invalidated_at is not None:
            return self.state
        if self.first_st_confirmed_at is None:
            self.first_st_confirmed_at = confirmed_at
        elif self.second_st_confirmed_at is None and confirmed_at > self.first_st_confirmed_at:
            self.second_st_confirmed_at = confirmed_at
        return self.state


@dataclass
class ProtectedSwingRecord:
    swing_id: str
    direction: str
    invalidation_price: float
    origin_method: str  # "LIQUIDITY_SWEEP" | "FVG_REACTION"
    poi_id: str | None
    cisd_confirmed_at: datetime | None
    available_at: datetime
    status: ProtectedSwingStatus = ProtectedSwingStatus.POTENTIAL

    def is_visible_at(self, query_time: datetime) -> bool:
        return self.available_at <= query_time

    def confirm_and_protect(self, cisd_time: datetime, poi_touched_at: datetime | None) -> None:
        if poi_touched_at is not None and cisd_time <= poi_touched_at:
            return
        self.cisd_confirmed_at = cisd_time
        self.available_at = max(self.available_at, cisd_time)
        if self.status == ProtectedSwingStatus.POTENTIAL:
            self.status = ProtectedSwingStatus.PROTECTED

    def evaluate_price(self, bar_close: float, bar_time: datetime, retested: bool = False) -> None:
        if bar_time < self.available_at:
            return
        if self.status in (ProtectedSwingStatus.INVALIDATED, ProtectedSwingStatus.SUPERSEDED):
            return
        breached = (
            bar_close < self.invalidation_price
            if self.direction == "BULLISH"
            else bar_close > self.invalidation_price
        )
        if breached:
            self.status = ProtectedSwingStatus.INVALIDATED
        elif retested and self.status == ProtectedSwingStatus.PROTECTED:
            self.status = ProtectedSwingStatus.RETESTED


POI_PRIORITY: dict[POIType, int] = {
    POIType.FVG: 0,
    POIType.RELEVANT_SWING: 1,
    POIType.CISD_RETEST: 2,
    POIType.OPPOSING_CANDLE_FALLBACK: 3,
}


def select_canonical_poi(
    pois: Iterable[POIEvent],
    *,
    as_of: datetime,
    direction: str,
    allow_fallback: bool = False,
) -> POIEvent | None:
    """Deterministic POI selection using causality, validity, priority, and tie-breaks."""
    eligible: list[POIEvent] = []
    for poi in pois:
        if poi.direction != direction:
            continue
        if not poi.is_visible_at(as_of):
            continue
        if poi.status in ("INVALIDATED", "CONSUMED"):
            continue
        if poi.poi_type == POIType.OPPOSING_CANDLE_FALLBACK and not allow_fallback:
            continue
        eligible.append(poi)

    if not eligible:
        return None

    eligible.sort(
        key=lambda p: (
            POI_PRIORITY.get(p.poi_type, 99),
            -p.relevance_score,
            -p.confirmed_at.timestamp(),
            p.event_id,
        )
    )
    return eligible[0]


def derive_ic_cisd_timing(
    *,
    htf_open_time: datetime,
    htf_close_time: datetime,
    cisd_confirmed_at: datetime | None,
    range_consumed_ratio: float | None,
    early_progress_cutoff: float = 0.35,
    late_progress_cutoff: float = 0.75,
    max_consumed_for_early: float = 0.50,
) -> TimingBucket:
    """
    Derives IC-CISD timing from actual event timestamps + range consumption.
    QUANTFORGE_HYPOTHESIS cutoffs; remains conservative UNKNOWN if timestamps are missing.
    """
    if cisd_confirmed_at is None or htf_close_time <= htf_open_time:
        return TimingBucket.UNKNOWN
    if cisd_confirmed_at < htf_open_time or cisd_confirmed_at > htf_close_time:
        return TimingBucket.UNKNOWN

    total_sec = (htf_close_time - htf_open_time).total_seconds()
    elapsed_ratio = (cisd_confirmed_at - htf_open_time).total_seconds() / total_sec

    if range_consumed_ratio is not None and range_consumed_ratio >= 0.90:
        return TimingBucket.LATE

    if elapsed_ratio <= early_progress_cutoff and (
        range_consumed_ratio is None or range_consumed_ratio <= max_consumed_for_early
    ):
        return TimingBucket.EARLY
    if elapsed_ratio >= late_progress_cutoff:
        return TimingBucket.LATE
    return TimingBucket.MIDDLE
