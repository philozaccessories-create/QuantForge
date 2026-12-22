import unittest
import pandas as pd

from price_delivery_engine import (
    _session_day,
    add_confirmation_evidence,
    classify_daily_session_profiles,
    evaluate_entry_timing,
)


class TestIntegratedPriceDeliveryHardening(unittest.TestCase):
    def test_session_day_uses_next_date_at_ny_17_and_handles_dst(self):
        idx = pd.DatetimeIndex([
            "2026-12-21 21:59:00+00:00", "2026-12-21 22:00:00+00:00",
            "2026-07-15 20:59:00+00:00", "2026-07-15 21:00:00+00:00",
        ])
        self.assertEqual(list(_session_day(idx)), [
            pd.Timestamp("2026-12-21").date(), pd.Timestamp("2026-12-22").date(),
            pd.Timestamp("2026-07-15").date(), pd.Timestamp("2026-07-16").date(),
        ])

    def test_confirmation_is_direction_matched(self):
        idx = pd.date_range("2026-01-05 10:00", periods=2, freq="5min", tz="UTC")
        manipulation = pd.DataFrame({
            "manipulation_state": ["BULLISH_REVERSAL_EXPECTED", "BEARISH_REVERSAL_EXPECTED"],
            "bullish_breakout_candidate": [False, False],
        }, index=idx)
        events = pd.DataFrame({
            "direction": ["bullish"],
            "available_at": [idx[0] + pd.Timedelta(minutes=5)],
        })
        result = add_confirmation_evidence(manipulation, cisd_events=events)
        self.assertTrue(bool(result["cisd_confirmed"].iloc[0]))
        self.assertFalse(bool(result["cisd_confirmed"].iloc[1]))

    def test_session_profiles_are_prefix_invariant(self):
        ny = "America/New_York"
        asia = pd.date_range("2026-01-05 20:00", "2026-01-05 23:55", freq="5min", tz=ny)
        london = pd.date_range("2026-01-06 02:00", "2026-01-06 04:55", freq="5min", tz=ny)
        new_york = pd.date_range("2026-01-06 08:30", "2026-01-06 09:00", freq="5min", tz=ny)
        idx = asia.append(london).append(new_york).tz_convert("UTC")
        df = pd.DataFrame({"open": 100.0, "high": 100.5, "low": 99.5, "close": 100.0}, index=idx)
        # London stays inside Asia. First NY candle sweeps its low and closes back inside.
        first_ny = idx.get_loc(pd.Timestamp("2026-01-06 08:30", tz=ny).tz_convert("UTC"))
        df.iloc[first_ny, df.columns.get_loc("low")] = 99.0
        cutoff = pd.Timestamp("2026-01-06 08:35", tz=ny).tz_convert("UTC")
        full = classify_daily_session_profiles(df)
        prefix = classify_daily_session_profiles(df.loc[:cutoff])
        pd.testing.assert_series_equal(
            full.loc[:cutoff, "profile_candidate"],
            prefix["profile_candidate"],
            check_names=False,
        )

    def test_completed_bar_is_not_automatically_marked_late(self):
        idx = pd.date_range("2026-01-05 10:00", periods=20, freq="5min", tz="UTC")
        df = pd.DataFrame({"open": 1.0, "high": 1.1, "low": 0.9, "close": 1.0}, index=idx)
        result = evaluate_entry_timing(df, adr_row=pd.Series({"adr": 0.02, "daily_range": 0.005}))
        self.assertEqual(result["timing_state"], "TIMING_BASIS_UNAVAILABLE")
        self.assertIsNone(result["elapsed_fraction"])
        self.assertFalse(result["entry_timing_eligible"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
