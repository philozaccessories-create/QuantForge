"""
QuantForge price-delivery hardening utilities.
"""

from __future__ import annotations

from typing import Any

import pandas as pd

NEW_YORK = "America/New_York"


def validate_datetime_index(index: pd.DatetimeIndex) -> pd.DatetimeIndex:
    if not isinstance(index, pd.DatetimeIndex):
        raise TypeError("Expected a pandas DatetimeIndex.")

    if index.tz is None:
        raise ValueError("DatetimeIndex must be timezone-aware.")

    if index.has_duplicates:
        raise ValueError("DatetimeIndex contains duplicate timestamps.")

    if not index.is_monotonic_increasing:
        raise ValueError("DatetimeIndex must be sorted.")

    return index.tz_convert("UTC")


def fx_trading_day(index, rollover_hour=17, timezone=NEW_YORK):
    """
    Assign FX trading dates using the New York rollover.

    Before rollover: current New York calendar date.
    At or after rollover: next New York calendar date.
    """
    if not 0 <= rollover_hour <= 23:
        raise ValueError("rollover_hour must be between 0 and 23")

    validate_datetime_index(index)
    local_index = index.tz_convert(timezone)

    labels = []
    for timestamp in local_index:
        trading_date = timestamp.date()

        if timestamp.hour >= rollover_hour:
            trading_date = (
                pd.Timestamp(trading_date) + pd.Timedelta(days=1)
            ).date()

        labels.append(trading_date)

    return pd.Series(labels, index=index, name="fx_trading_day")



def bar_available_at(
    index: pd.DatetimeIndex,
    bar_duration: str | pd.Timedelta,
) -> pd.DatetimeIndex:
    utc_index = validate_datetime_index(index)
    duration = pd.Timedelta(bar_duration)

    if duration <= pd.Timedelta(0):
        raise ValueError("bar_duration must be positive.")

    return utc_index + duration


def assert_no_future_availability(
    events: pd.DataFrame,
    decision_time_column: str = "decision_time",
    available_column: str = "available_at",
) -> None:
    required = {decision_time_column, available_column}
    missing = required.difference(events.columns)

    if missing:
        raise KeyError(f"Missing columns: {sorted(missing)}")

    decision = pd.to_datetime(events[decision_time_column], utc=True)
    available = pd.to_datetime(events[available_column], utc=True)

    invalid = available > decision

    if invalid.any():
        bad_rows = events.index[invalid].tolist()[:10]
        raise AssertionError(
            f"Future information detected. Rows: {bad_rows}"
        )


def compare_prefix_frames(
    full_frame: pd.DataFrame,
    prefix_frame: pd.DataFrame,
    cutoff: pd.Timestamp,
    *,
    excluded_columns: tuple[str, ...] = (),
) -> None:
    cutoff = pd.Timestamp(cutoff)

    if cutoff.tzinfo is None:
        raise ValueError("cutoff must be timezone-aware.")

    cutoff = cutoff.tz_convert("UTC")

    full = full_frame.loc[full_frame.index <= cutoff].copy()
    prefix = prefix_frame.loc[prefix_frame.index <= cutoff].copy()

    columns = [
        c for c in full.columns
        if c not in excluded_columns and c in prefix.columns
    ]

    if not full.index.equals(prefix.index):
        raise AssertionError("Historical output indices differ.")

    if columns:
        pd.testing.assert_frame_equal(
            full[columns],
            prefix[columns],
            check_dtype=False,
            check_exact=False,
            rtol=1e-10,
            atol=1e-12,
        )


def compare_engine_prefix(
    full_result: dict[str, Any],
    prefix_result: dict[str, Any],
    cutoff: pd.Timestamp,
    *,
    excluded_outputs: tuple[str, ...] = (
        "daily",
        "weekly",
        "adr",
        "summary",
    ),
) -> list[str]:
    checked = []

    for key, full_value in full_result.items():
        if key in excluded_outputs:
            continue

        prefix_value = prefix_result.get(key)

        if not isinstance(full_value, pd.DataFrame):
            continue

        if not isinstance(prefix_value, pd.DataFrame):
            continue

        if not isinstance(full_value.index, pd.DatetimeIndex):
            continue

        if not isinstance(prefix_value.index, pd.DatetimeIndex):
            continue

        compare_prefix_frames(full_value, prefix_value, cutoff)
        checked.append(key)

    return checked
