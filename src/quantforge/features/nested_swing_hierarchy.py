"""Compatibility facade for the canonical swing hierarchy engine.

New development should import swing_hierarchy_engine_v03 directly.
"""
from __future__ import annotations
from typing import Sequence
import pandas as pd
from .swing_hierarchy_engine_v03 import (
    SwingNode, detect_base_swings, promote_swings,
    build_nested_swings as _build_nested_swings,
    confirmed_swings_as_of,
)

def detect_short_term_swings_structural(
    df: pd.DataFrame, *, high_col="high", low_col="low",
    ts_col="timestamp_utc", min_reversal_bars=1,
    min_reversal_delta=0.0, strict=True,
):
    """Legacy name; ST swings now use the canonical nested pivot rule."""
    if min_reversal_bars != 1 or min_reversal_delta != 0.0:
        raise ValueError("Legacy reversal thresholds are retired; use canonical structural swing rules.")
    base_highs, base_lows = detect_base_swings(
        df, high_col=high_col, low_col=low_col, ts_col=ts_col, strict=strict
    )
    return (
        promote_swings(base_highs, target_tier="ST", strict=strict),
        promote_swings(base_lows, target_tier="ST", strict=strict),
    )

def build_nested_swings(
    df: pd.DataFrame, *, min_reversal_bars=1,
    min_reversal_delta=0.0, strict=True, max_flank_span=None,
):
    if min_reversal_bars != 1 or min_reversal_delta != 0.0:
        raise ValueError("Legacy reversal thresholds are retired; use canonical structural swing rules.")
    if max_flank_span is not None:
        raise ValueError("Flank-span overrides are retired; only immediate neighbours define promotion.")
    return _build_nested_swings(df, strict=strict)

__all__ = ["SwingNode", "detect_short_term_swings_structural",
           "build_nested_swings", "confirmed_swings_as_of"]
