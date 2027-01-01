"""Compatibility shim: delegates swing hierarchy to authoritative_swing_hierarchy."""

from __future__ import annotations

from typing import Sequence
import pandas as pd

from .authoritative_swing_hierarchy import (
    AuthoritativeSwing as SwingNode,
    build_authoritative_hierarchy,
    swings_available_at,
)


def build_nested_swings(
    df: pd.DataFrame,
    *,
    timeframe: str = "D",
    ts_col: str = "timestamp_utc",
    left_bars: int = 1,
    right_bars: int = 1,
    strict: bool = True,
) -> dict[str, list[SwingNode]]:
    if ts_col != "timestamp_utc" and ts_col in df.columns:
        df = df.rename(columns={ts_col: "timestamp_utc"})
    return build_authoritative_hierarchy(
        df,
        timeframe=timeframe,
        left_bars=left_bars,
        right_bars=right_bars,
        strict=strict,
    )


def confirmed_swings_as_of(
    swings: Sequence[SwingNode],
    bar_index: int,
) -> list[SwingNode]:
    return swings_available_at(swings, bar_index)


__all__ = [
    "SwingNode",
    "build_nested_swings",
    "confirmed_swings_as_of",
    "build_authoritative_hierarchy",
    "swings_available_at",
]
