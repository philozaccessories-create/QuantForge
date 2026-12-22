import unittest
import numpy as np
import pandas as pd

from price_delivery_engine import (
    validate_ohlc,
    calculate_candle_features,
    classify_price_phases,
    detect_range_manipulation,
    calculate_adr,
    classify_daily_bias,
    classify_weekly_profiles,
    build_price_delivery_context,
    build_ml_feature_frame,
    SOURCE_REGISTER,
)


def make_data(periods=1200, freq="15min"):
    idx = pd.date_range(
        "2026-01-05",
        periods=periods,
        freq=freq,
        tz="UTC",
    )

    x = np.arange(periods)
    close = (
        1.1000
        + 0.00020 * np.sin(x / 9)
        + 0.0000005 * x
    )
    open_ = np.r_[close[0], close[:-1]]
    high = np.maximum(open_, close) + 0.00010
    low = np.minimum(open_, close) - 0.00010

    return pd.DataFrame(
        {
            "open": open_,
            "high": high,
            "low": low,
            "close": close,
            "volume": 100,
        },
        index=idx,
    )


class TestPriceDeliveryEngine(unittest.TestCase):

    def setUp(self):
        self.data = make_data()

    def test_validation_converts_to_utc(self):
        result = validate_ohlc(self.data)
        self.assertEqual(str(result.index.tz), "UTC")

    def test_candle_features_exist(self):
        result = calculate_candle_features(self.data)
        self.assertIn("body_ratio", result.columns)
        self.assertIn("upper_wick_ratio", result.columns)
        self.assertIn("lower_wick_ratio", result.columns)

    def test_phase_classifier_returns_valid_states(self):
        result = classify_price_phases(self.data)
        allowed = {
            "EXPANSION",
            "RETRACEMENT",
            "CONSOLIDATION",
            "REVERSAL_CANDIDATE",
            "TRANSITION_UNCONFIRMED",
        }
        self.assertTrue(set(result["phase"].unique()).issubset(allowed))

    def test_manipulation_output(self):
        result = detect_range_manipulation(self.data)
        self.assertIn("manipulation_state", result.columns)
        self.assertIn("two_sided_sweep", result.columns)

    def test_adr_uses_previous_daily_ranges(self):
        daily = self.data.resample("1D").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
            }
        ).dropna()

        result = calculate_adr(daily, period=3)
        self.assertIn("adr", result.columns)
        self.assertTrue(result["adr"].isna().iloc[0])

    def test_daily_bias_has_separate_methods(self):
        daily = self.data.resample("1D").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
            }
        ).dropna()

        result = classify_daily_bias(daily)
        self.assertIn("bias_from_candle", result.columns)
        self.assertIn("bias_from_liquidity", result.columns)
        self.assertIn("daily_bias", result.columns)

    def test_weekly_profile_output(self):
        daily = self.data.resample("1D").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
            }
        ).dropna()

        weekly = daily.resample("W-SUN").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
            }
        ).dropna()

        result = classify_weekly_profiles(weekly)
        self.assertIn("weekly_profile", result.columns)

    def test_full_context_pipeline(self):
        daily = self.data.resample("1D").agg(
            {
                "open": "first",
                "high": "max",
                "low": "min",
                "close": "last",
            }
        ).dropna()

        result = build_price_delivery_context(
            self.data,
            daily_data=daily,
        )

        self.assertIn("summary", result)
        self.assertIn("phases", result)
        self.assertIn("daily_bias", result)
        self.assertIn("weekly_profiles", result)
        self.assertEqual(
            result["summary"]["status"],
            "RESEARCH_CONTEXT_NOT_TRADE_SIGNAL",
        )

    def test_ml_features_are_same_length(self):
        result = build_ml_feature_frame(self.data)
        self.assertEqual(len(result), len(self.data))
        self.assertGreater(len(result.columns), 10)

    def test_all_requested_sources_registered(self):
        self.assertEqual(len(SOURCE_REGISTER), 32)
        self.assertIn("#110", SOURCE_REGISTER)
        self.assertIn("#2", SOURCE_REGISTER)


if __name__ == "__main__":
    unittest.main(verbosity=2)
