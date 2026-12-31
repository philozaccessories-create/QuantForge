from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .canonical_model import RuleProvenance, SwingTier


class TargetLifecycleState(str, Enum):
    IDENTIFIED = "IDENTIFIED"
    AVAILABLE = "AVAILABLE"
    APPROACHED = "APPROACHED"
    SWEPT_OR_CONSUMED = "SWEPT_OR_CONSUMED"
    INVALIDATED = "INVALIDATED"


class WickAction(str, Enum):
    DIRECT_CONTINUATION = "DIRECT_CONTINUATION"
    REDUCE_TARGET = "REDUCE_TARGET"
    WAIT_NEXT_CANDLE = "WAIT_NEXT_CANDLE"
    REJECT = "REJECT"


@dataclass(frozen=True)
class RangeScopedEQ:
    range_id: str
    eq_type: str  # previous_day_eq | candle_3_eq | confirmation_candle_eq | dealing_range_eq | swing_leg_eq
    timeframe: str
    low: float
    high: float
    available_at: datetime
    provenance: RuleProvenance = RuleProvenance.SOURCE_DEFINED

    @property
    def midpoint(self) -> float:
        return (self.low + self.high) / 2.0


@dataclass(frozen=True)
class ManipulationLegEvent:
    leg_id: str
    direction: str  # BULLISH | BEARISH
    origin_price: float
    extreme_price: float
    confirmed_at: datetime
    available_at: datetime
    historical_avg_range: float | None = None

    @property
    def leg_size(self) -> float:
        return abs(self.extreme_price - self.origin_price)

    def projection_band(self) -> tuple[str, float, float]:
        if self.historical_avg_range and self.historical_avg_range > 0:
            ratio = self.leg_size / self.historical_avg_range
            if ratio >= 1.5:
                return ("LARGE_LEG_REDUCED", -1.0, -1.0)
            if ratio >= 1.15:
                return ("EXPANDING_LEG", -4.0, -4.5)
        return ("AVERAGE_LEG", -2.0, -2.5)


@dataclass
class TargetLifecycleRecord:
    target_id: str
    target_type: str  # PDH | PDL | PWH | PWL | FVG | EQH | EQL | FIB_EXT | SD_EXT
    direction: str
    price: float
    timeframe: str
    available_at: datetime
    state: TargetLifecycleState = TargetLifecycleState.IDENTIFIED
    consumed_at: datetime | None = None

    def advance(
        self,
        as_of: datetime,
        bar_high: float,
        bar_low: float,
        invalidated: bool = False,
    ) -> None:
        if as_of < self.available_at or self.state in (
            TargetLifecycleState.SWEPT_OR_CONSUMED,
            TargetLifecycleState.INVALIDATED,
        ):
            return
        if invalidated:
            self.state = TargetLifecycleState.INVALIDATED
            return
        if self.state == TargetLifecycleState.IDENTIFIED:
            self.state = TargetLifecycleState.AVAILABLE
        touched = bar_low <= self.price <= bar_high
        if touched:
            self.state = TargetLifecycleState.SWEPT_OR_CONSUMED
            self.consumed_at = as_of
        elif self.state == TargetLifecycleState.AVAILABLE:
            span = max(abs(bar_high - bar_low), 1e-12)
            near = (
                abs(bar_high - self.price) <= span * 0.25
                or abs(bar_low - self.price) <= span * 0.25
            )
            if near:
                self.state = TargetLifecycleState.APPROACHED


@dataclass(frozen=True)
class SwingRelevanceAssessment:
    tier: SwingTier
    is_relevant: bool
    is_failure_swing: bool
    distance_to_range_ratio: float
    distance_to_atr_ratio: float
    reasons: tuple[str, ...] = field(default_factory=tuple)


def classify_swing_relevance(
    *,
    swing_price: float,
    neighbor_price: float,
    dealing_range_span: float,
    atr_value: float,
    has_htf_poi: bool,
    fvg_rebalanced_and_displaced: bool = False,
    min_atr_ratio: float = 0.5,
) -> SwingRelevanceAssessment:
    delta = abs(swing_price - neighbor_price)
    range_ratio = delta / dealing_range_span if dealing_range_span > 0 else 0.0
    atr_ratio = delta / atr_value if atr_value > 0 else 0.0

    if fvg_rebalanced_and_displaced:
        return SwingRelevanceAssessment(
            tier=SwingTier.INTERMEDIATE_FVG_REBALANCED,
            is_relevant=True,
            is_failure_swing=False,
            distance_to_range_ratio=range_ratio,
            distance_to_atr_ratio=atr_ratio,
            reasons=("fvg_rebalanced_displacement",),
        )

    is_failure = (atr_ratio < min_atr_ratio) and not has_htf_poi
    reasons: list[str] = []
    if has_htf_poi:
        reasons.append("htf_poi_anchored")
    if is_failure:
        reasons.append("insufficient_contextual_separation")

    return SwingRelevanceAssessment(
        tier=SwingTier.SHORT_TERM,
        is_relevant=not is_failure,
        is_failure_swing=is_failure,
        distance_to_range_ratio=range_ratio,
        distance_to_atr_ratio=atr_ratio,
        reasons=tuple(reasons),
    )


def evaluate_wick_policy(
    wick_ratio: float,
    *,
    mode: str = "contextual",  # none | 0.50 | 0.65 | 0.75 | contextual
    adr_remaining_ratio: float | None = None,
) -> WickAction:
    if mode == "none":
        return WickAction.DIRECT_CONTINUATION
    if mode in ("0.50", "0.65", "0.75"):
        cutoff = float(mode)
        return WickAction.WAIT_NEXT_CANDLE if wick_ratio > cutoff else WickAction.DIRECT_CONTINUATION
    if wick_ratio >= 0.75:
        return WickAction.WAIT_NEXT_CANDLE
    if wick_ratio >= 0.65 or (adr_remaining_ratio is not None and adr_remaining_ratio < 0.25):
        return WickAction.REDUCE_TARGET
    return WickAction.DIRECT_CONTINUATION
