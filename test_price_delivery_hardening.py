import unittest

import pandas as pd

from price_delivery_hardening import (
    validate_datetime_index,
    fx_trading_day,
    bar_available_at,
    assert_no_future_availability,
    compare_prefix_frames,
)


class TestPriceDeliveryHardening(unittest.TestCase):

    def test_naive_index_is_rejected(self):
        index = pd.date_range("2026-01-01", periods=3, freq="h")

        with self.assertRaises(ValueError):
            validate_datetime_index(index)

    def test_unsorted_index_is_rejected(self):
        index = pd.DatetimeIndex([
            "2026-01-01 02:00:00+00:00",
            "2026-01-01 01:00:00+00:00",
        ])

        with self.assertRaises(ValueError):
            validate_datetime_index(index)

    def test_fx_rollover_before_and_after_17_new_york(self):
        index = pd.DatetimeIndex([
            "2026-12-21 21:59:00+00:00",
            "2026-12-21 22:00:00+00:00",
        ])

        labels = fx_trading_day(index)

        self.assertEqual(str(labels.iloc[0]), "2026-12-21")
        self.assertEqual(str(labels.iloc[1]), "2026-12-22")

    def test_fx_rollover_handles_dst(self):
        # New York is UTC-5 in January and UTC-4 in July.
        index = pd.DatetimeIndex([
            "2026-01-15 21:59:00+00:00",
            "2026-01-15 22:00:00+00:00",
            "2026-07-15 20:59:00+00:00",
            "2026-07-15 21:00:00+00:00",
        ])

        labels = fx_trading_day(index)

        self.assertEqual(str(labels.iloc[0]), "2026-01-15")
        self.assertEqual(str(labels.iloc[1]), "2026-01-16")
        self.assertEqual(str(labels.iloc[2]), "2026-07-15")
        self.assertEqual(str(labels.iloc[3]), "2026-07-16")

    def test_bar_availability_is_after_bar_open(self):
        index = pd.DatetimeIndex([
            "2026-01-01 10:00:00+00:00",
            "2026-01-01 10:05:00+00:00",
        ])

        available = bar_available_at(index, "5min")

        self.assertEqual(
            available[0],
            pd.Timestamp("2026-01-01 10:05:00+00:00"),
        )
        self.assertEqual(
            available[1],
            pd.Timestamp("2026-01-01 10:10:00+00:00"),
        )

    def test_future_event_availability_is_rejected(self):
        events = pd.DataFrame({
            "decision_time": ["2026-01-01 10:00:00+00:00"],
            "available_at": ["2026-01-01 10:05:00+00:00"],
        })

        with self.assertRaises(AssertionError):
            assert_no_future_availability(events)

    def test_valid_event_availability_passes(self):
        events = pd.DataFrame({
            "decision_time": ["2026-01-01 10:05:00+00:00"],
            "available_at": ["2026-01-01 10:05:00+00:00"],
        })

        assert_no_future_availability(events)

    def test_prefix_comparison_detects_changed_history(self):
        index = pd.date_range(
            "2026-01-01",
            periods=4,
            freq="h",
            tz="UTC",
        )

        full = pd.DataFrame({"signal": [0, 1, 1, 0]}, index=index)
        prefix = pd.DataFrame({"signal": [0, 0, 1]}, index=index[:3])

        with self.assertRaises(AssertionError):
            compare_prefix_frames(full, prefix, index[2])

    def test_prefix_comparison_accepts_identical_history(self):
        index = pd.date_range(
            "2026-01-01",
            periods=4,
            freq="h",
            tz="UTC",
        )

        full = pd.DataFrame({"signal": [0, 1, 1, 0]}, index=index)
        prefix = pd.DataFrame({"signal": [0, 1, 1]}, index=index[:3])

        compare_prefix_frames(full, prefix, index[2])


if __name__ == "__main__":
    unittest.main(verbosity=2)
