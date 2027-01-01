from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Literal, Sequence


class Direction(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"


class C3Policy(str, Enum):
    C3_BODY_ENGULF = "C3_BODY_ENGULF"
    C3_FULL_RANGE_BREAK = "C3_FULL_RANGE_BREAK"


class StructuralInvalidationPolicy(str, Enum):
    CLOSE_BEYOND_EXTREME = "CLOSE_BEYOND_EXTREME"
    WICK_BEYOND_EXTREME = "WICK_BEYOND_EXTREME"


class OBBoundsPolicy(str, Enum):
    COMBINED_SERIES_BODY = "COMBINED_SERIES_BODY"
    ANCHOR_CANDLE_BODY = "ANCHOR_CANDLE_BODY"


class FVGLifecycleState(str, Enum):
    ACTIVE = "ACTIVE"
    TOUCHED_CE = "TOUCHED_CE"
    PARTIAL_MITIGATED = "PARTIAL_MITIGATED"
    INVALIDATED_OR_INVERTED = "INVALIDATED_OR_INVERTED"
    SUPERSEDED = "SUPERSEDED"


class FVGInactiveReason(str, Enum):
    NONE = "NONE"
    EXPIRED_BY_TIME = "EXPIRED_BY_TIME"
    FULLY_FILLED = "FULLY_FILLED"
    SUPERSEDED_BY_STRUCTURE = "SUPERSEDED_BY_STRUCTURE"


class SetupKind(str, Enum):
    REVERSAL = "REVERSAL"
    CONTINUATION = "CONTINUATION"
    INDETERMINATE = "INDETERMINATE"


class SwingTier(str, Enum):
    RAW_SWING = "RAW_SWING"
    RELEVANT_SWING = "RELEVANT_SWING"
    PROTECTED_SWING = "PROTECTED_SWING"
    HIERARCHICAL_SWING = "HIERARCHICAL_SWING"


@dataclass(frozen=True)
class Candle:
    open: float
    high: float
    low: float
    close: float
    timestamp: str = ""

    @property
    def body_low(self) -> float:
        return min(self.open, self.close)

    @property
    def body_high(self) -> float:
        return max(self.open, self.close)

    def is_doji(self, eps: float = 1e-9) -> bool:
        return abs(self.close - self.open) <= eps


@dataclass(frozen=True)
class PriceBounds:
    low: float
    high: float

    @property
    def midpoint_50(self) -> float:
        return (self.low + self.high) / 2.0


@dataclass(frozen=True)
class PriceReferences:
    cisd_ref_open: float
    ob_bounds: PriceBounds
    ob_mean_50: float
    protected_swing_extreme: float


@dataclass(frozen=True)
class OpposingSeriesResult:
    direction: Direction
    start_index: int
    end_index: int
    length: int
    extreme: float
    cisd_ref_open: float
    ignored_dojis: int
    interrupted: bool


@dataclass(frozen=True)
class CandleClosureAssessment:
    c2_closure_valid: bool
    c3_recovery_valid: bool
    protected_swing_formed: bool
    ltf_cisd_confirmed: bool
    setup_valid: bool
    c3_policy_used: C3Policy


@dataclass(frozen=True)
class SwingClassification:
    tier: SwingTier
    price: float
    hierarchy_label: Literal["ST", "IT", "LT"] | None = None
    is_protected: bool = False
    confirmed_by_cisd: bool = False
    available_at: str | None = None


@dataclass
class TradeLifecycleState:
    direction: Direction
    protected_swing_extreme: float
    execution_stop_price: float
    invalidation_policy: StructuralInvalidationPolicy = StructuralInvalidationPolicy.CLOSE_BEYOND_EXTREME
    protected_swing_confirmed: bool = False
    stop_hit: bool = False
    structure_broken: bool = False
    thesis_invalid: bool = False
    reasons: list[str] = field(default_factory=list)

    def observe_bar(self, bar: Candle) -> None:
        if self.direction == Direction.BULLISH:
            if bar.low <= self.execution_stop_price and not self.stop_hit:
                self.stop_hit = True
                self.reasons.append("STOP_HIT")
            broken = (
                bar.close < self.protected_swing_extreme
                if self.invalidation_policy == StructuralInvalidationPolicy.CLOSE_BEYOND_EXTREME
                else bar.low < self.protected_swing_extreme
            )
        else:
            if bar.high >= self.execution_stop_price and not self.stop_hit:
                self.stop_hit = True
                self.reasons.append("STOP_HIT")
            broken = (
                bar.close > self.protected_swing_extreme
                if self.invalidation_policy == StructuralInvalidationPolicy.CLOSE_BEYOND_EXTREME
                else bar.high > self.protected_swing_extreme
            )

        if broken and not self.structure_broken:
            self.structure_broken = True
            self.thesis_invalid = True
            self.reasons.append("STRUCTURE_BROKEN")


def evaluate_c2_closure(c1: Candle, c2: Candle, direction: Direction) -> bool:
    if direction == Direction.BULLISH:
        swept = c2.low < c1.low
        closed_inside = c1.low <= c2.close <= c1.high
        return swept and closed_inside
    swept = c2.high > c1.high
    closed_inside = c1.low <= c2.close <= c1.high
    return swept and closed_inside


def evaluate_c3_recovery(
    c2: Candle,
    c3: Candle,
    direction: Direction,
    policy: C3Policy,
    require_prior_sweep: bool = True,
    c1: Candle | None = None,
) -> bool:
    if require_prior_sweep and c1 is not None:
        swept = c2.low < c1.low if direction == Direction.BULLISH else c2.high > c1.high
        if not swept:
            return False

    if direction == Direction.BULLISH:
        if policy == C3Policy.C3_BODY_ENGULF:
            return c3.close > c2.body_high and c3.close > c2.open
        return c3.close > c2.high and c3.close > c2.open

    if policy == C3Policy.C3_BODY_ENGULF:
        return c3.close < c2.body_low and c3.close < c2.open
    return c3.close < c2.low and c3.close < c2.open


def build_closure_assessment(
    c1: Candle,
    c2: Candle,
    c3: Candle | None,
    direction: Direction,
    policy: C3Policy,
    protected_swing_formed: bool,
    ltf_cisd_confirmed: bool,
    ic_cisd_standalone_allowed: bool = False,
    require_c3_prior_sweep: bool = True,
) -> CandleClosureAssessment:
    c2_valid = evaluate_c2_closure(c1, c2, direction)
    c3_valid = (
        evaluate_c3_recovery(
            c2=c2,
            c3=c3,
            direction=direction,
            policy=policy,
            require_prior_sweep=require_c3_prior_sweep,
            c1=c1,
        )
        if c3 is not None
        else False
    )
    closure_ok = c2_valid or c3_valid
    cisd_ok = ltf_cisd_confirmed or ic_cisd_standalone_allowed
    setup_valid = closure_ok and protected_swing_formed and cisd_ok
    return CandleClosureAssessment(
        c2_closure_valid=c2_valid,
        c3_recovery_valid=c3_valid,
        protected_swing_formed=protected_swing_formed,
        ltf_cisd_confirmed=ltf_cisd_confirmed,
        setup_valid=setup_valid,
        c3_policy_used=policy,
    )


def extract_opposing_series(
    candles: Sequence[Candle],
    swing_index: int,
    direction: Direction,
    max_series: int | None = None,
    allow_single_interruption: bool = False,
    doji_eps: float = 1e-9,
) -> OpposingSeriesResult:
    if not candles or not (0 <= swing_index < len(candles)):
        raise ValueError("Invalid candles sequence or swing_index")

    def is_opposing(c: Candle) -> bool:
        if direction == Direction.BULLISH:
            return c.close < c.open
        return c.close > c.open

    indices: list[int] = []
    ignored_dojis = 0
    interruptions = 0
    interrupted = False

    idx = swing_index
    while idx >= 0:
        candle = candles[idx]
        if candle.is_doji(doji_eps):
            if indices:
                ignored_dojis += 1
            idx -= 1
            continue

        if is_opposing(candle):
            if max_series is not None and len(indices) >= max_series:
                break
            indices.append(idx)
            idx -= 1
            continue

        if indices and allow_single_interruption and interruptions == 0:
            interruptions += 1
            interrupted = True
            idx -= 1
            continue
        break

    if not indices:
        indices = [swing_index]

    indices.reverse()
    start_idx = indices[0]
    end_idx = indices[-1]
    subset = candles[start_idx : end_idx + 1]
    extreme = (
        min(c.low for c in subset)
        if direction == Direction.BULLISH
        else max(c.high for c in subset)
    )
    return OpposingSeriesResult(
        direction=direction,
        start_index=start_idx,
        end_index=end_idx,
        length=len(indices),
        extreme=extreme,
        cisd_ref_open=candles[start_idx].open,
        ignored_dojis=ignored_dojis,
        interrupted=interrupted,
    )


def compute_order_block_references(
    series_candles: Sequence[Candle],
    cisd_ref_open: float,
    protected_swing_extreme: float,
    bounds_policy: OBBoundsPolicy = OBBoundsPolicy.COMBINED_SERIES_BODY,
    anchor_index: int = -1,
) -> PriceReferences:
    if not series_candles:
        raise ValueError("series_candles must not be empty")

    if bounds_policy == OBBoundsPolicy.ANCHOR_CANDLE_BODY:
        anchor = series_candles[anchor_index]
        bounds = PriceBounds(low=anchor.body_low, high=anchor.body_high)
    else:
        bounds = PriceBounds(
            low=min(c.body_low for c in series_candles),
            high=max(c.body_high for c in series_candles),
        )

    return PriceReferences(
        cisd_ref_open=cisd_ref_open,
        ob_bounds=bounds,
        ob_mean_50=bounds.midpoint_50,
        protected_swing_extreme=protected_swing_extreme,
    )


def classify_setup_kind(
    at_meaningful_poi: bool,
    established_trend_direction: Direction | None,
    candidate_direction: Direction,
    c2_closure_valid: bool,
    c3_recovery_valid: bool,
) -> SetupKind:
    if at_meaningful_poi and (
        established_trend_direction is None
        or established_trend_direction != candidate_direction
    ):
        return SetupKind.REVERSAL
    if established_trend_direction == candidate_direction and (
        c2_closure_valid or c3_recovery_valid
    ):
        return SetupKind.CONTINUATION
    return SetupKind.INDETERMINATE


@dataclass
class FVGTracker:
    direction: Direction
    low: float
    high: float
    formed_at: str
    expires_at: str | None = None
    state: FVGLifecycleState = FVGLifecycleState.ACTIVE
    inactive_reason: FVGInactiveReason = FVGInactiveReason.NONE
    inverted: bool = False

    @property
    def ce_midpoint(self) -> float:
        return (self.low + self.high) / 2.0

    def update(
        self,
        bar: Candle,
        now_ts: str | None = None,
        opposing_structure_broken: bool = False,
        ce_close_invalidates: bool = True,
    ) -> None:
        if self.inactive_reason != FVGInactiveReason.NONE:
            self.state = FVGLifecycleState.SUPERSEDED
            return

        if self.expires_at is not None and now_ts is not None and now_ts >= self.expires_at:
            self.inactive_reason = FVGInactiveReason.EXPIRED_BY_TIME
            self.state = FVGLifecycleState.SUPERSEDED
            return

        if opposing_structure_broken:
            self.inactive_reason = FVGInactiveReason.SUPERSEDED_BY_STRUCTURE
            self.state = FVGLifecycleState.SUPERSEDED
            return

        touches_ce = bar.low <= self.ce_midpoint <= bar.high
        overlaps_gap = bar.high >= self.low and bar.low <= self.high

        if self.direction == Direction.BULLISH:
            full_fill = bar.low <= self.low
            closed_through_ce = bar.close < self.ce_midpoint
            closed_through_gap = bar.close < self.low
        else:
            full_fill = bar.high >= self.high
            closed_through_ce = bar.close > self.ce_midpoint
            closed_through_gap = bar.close > self.high

        if closed_through_gap:
            self.inverted = True
            self.state = FVGLifecycleState.INVALIDATED_OR_INVERTED
            return

        if full_fill:
            self.inactive_reason = FVGInactiveReason.FULLY_FILLED
            self.state = FVGLifecycleState.SUPERSEDED
            return

        if ce_close_invalidates and closed_through_ce:
            self.state = FVGLifecycleState.INVALIDATED_OR_INVERTED
            return

        if touches_ce:
            self.state = FVGLifecycleState.TOUCHED_CE
        elif overlaps_gap and self.state == FVGLifecycleState.ACTIVE:
            self.state = FVGLifecycleState.PARTIAL_MITIGATED
