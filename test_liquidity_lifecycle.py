import inspect
import unittest

import pandas as pd

from liquidity_dealing_range_engine import (
    LiquidityConfig,
    detect_confirmed_swings,
    detect_liquidity_sweeps,
    classify_liquidity_resistance,
    detect_order_block_candidates,
)


def market_data():
    highs = [
        1.100, 1.105, 1.102, 1.103, 1.120,
        1.110, 1.100, 1.090, 1.095, 1.115,
        1.105, 1.100, 1.090,
    ]
    lows = [
        1.090, 1.095, 1.101, 1.096, 1.100,
        1.090, 1.085, 1.070, 1.082, 1.090,
        1.095, 1.060, 1.075,
    ]
    closes = [
        1.095, 1.100, 1.102, 1.100, 1.104,
        1.090, 1.095, 1.080, 1.090, 1.110,
        1.100, 1.080, 1.085,
    ]

    index = pd.date_range(
        "2026-02-01",
        periods=len(highs),
        freq="5min",
        tz="UTC",
    )

    return pd.DataFrame(
        {
            "open": [(h + l) / 2 for h, l in zip(highs, lows)],
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": [100] * len(highs),
        },
        index=index,
    )


def find_column(frame, candidates):
    for name in candidates:
        if name in frame.columns:
            return name
    raise AssertionError(
        f"Could not find expected column. "
        f"Candidates={candidates}; available={list(frame.columns)}"
    )


def add_future_reversal(data):
    """Add extreme closes so either directional reversal condition can be tested."""
    extra_index = pd.date_range(
        data.index[-1] + pd.Timedelta(minutes=5),
        periods=2,
        freq="5min",
    )

    extra = pd.DataFrame(
        {
            "open": [1.0, 1.0],
            "high": [1.01, 2.01],
            "low": [0.49, 0.99],
            "close": [0.50, 2.00],
            "volume": [100, 100],
        },
        index=extra_index,
    )

    return pd.concat([data, extra])


def make_order_block_data():
    index = pd.date_range(
        "2026-02-03",
        periods=7,
        freq="5min",
        tz="UTC",
    )

    return pd.DataFrame(
        {
            "open": [
                1.1000,
                1.1100,
                1.1080,
                1.1000,
                1.1050,
                1.0900,
                1.0920,
            ],
            "high": [
                1.1050,
                1.1120,
                1.1100,
                1.1350,
                1.1080,
                1.0980,
                1.1000,
            ],
            "low": [
                1.0950,
                1.0990,
                1.0970,
                1.0990,
                1.0850,
                1.0870,
                1.0880,
            ],
            "close": [
                1.1020,
                1.1000,
                1.0980,
                1.1300,
                1.0900,
                1.0920,
                1.0950,
            ],
            "volume": [100] * 7,
        },
        index=index,
    )


class TestLiquidityLifecycle(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.data = market_data()
        cls.swings = detect_confirmed_swings(
            cls.data,
            left=1,
            right=1,
        )
        cls.sweeps = detect_liquidity_sweeps(
            cls.data,
            cls.swings,
        )

    def test_sweep_without_reversal_remains_pending(self):
        self.assertGreater(
            len(self.sweeps),
            0,
            "Fixture did not produce a liquidity sweep.",
        )

        available_col = find_column(
            self.sweeps,
            ["available_at"],
        )

        first_sweep = self.sweeps.iloc[[0]]
        sweep_time = first_sweep.iloc[0][available_col]

        # Only make price data available up to the sweep.
        truncated_data = self.data.loc[:sweep_time]

        result = classify_liquidity_resistance(
            self.swings,
            first_sweep,
            df=truncated_data,
        )

        self.assertGreater(len(result), 0)

        status_col = find_column(
            result,
            ["lifecycle_status"],
        )

        statuses = result[status_col].astype(str).str.lower()

        self.assertTrue(
            statuses.str.contains("pending").any(),
            f"Sweep was not left pending. Results:\n{result}",
        )

        self.assertFalse(
            statuses.str.contains("confirmed").any(),
            "A sweep without subsequent reversal was incorrectly confirmed.",
        )

    def test_reversal_can_confirm_hrlr(self):
        self.assertGreater(len(self.sweeps), 0)

        first_sweep = self.sweeps.iloc[[0]]
        extended_data = add_future_reversal(self.data)

        result = classify_liquidity_resistance(
            self.swings,
            first_sweep,
            df=extended_data,
        )

        self.assertGreater(len(result), 0)

        status_col = find_column(
            result,
            ["lifecycle_status"],
        )
        class_col = find_column(
            result,
            ["resistance_class"],
        )

        statuses = result[status_col].astype(str).str.lower()
        classes = result[class_col].astype(str).str.upper()

        self.assertTrue(
            (
                statuses.str.contains("confirmed")
                & classes.str.contains("HRLR")
            ).any(),
            f"No confirmed HRLR found. Results:\n{result}",
        )

    def test_untouched_failure_swing_can_form_lrlr_pool(self):
        # Create a second, lower swing high from an existing confirmed high.
        swing_type_col = find_column(
            self.swings,
            ["event_type"],
        )
        price_col = find_column(
            self.swings,
            ["price", "level", "swing_price"],
        )
        event_col = find_column(
            self.swings,
            ["event_time"],
        )
        available_col = find_column(
            self.swings,
            ["available_at"],
        )

        high_rows = self.swings[
            self.swings[swing_type_col]
            .astype(str)
            .str.lower()
            .str.contains("high")
        ]

        self.assertGreater(
            len(high_rows),
            0,
            "Fixture contains no confirmed swing high.",
        )

        first_high = high_rows.iloc[[0]].copy()
        second_high = first_high.copy()

        second_high[price_col] = (
            float(first_high.iloc[0][price_col]) - 0.0005
        )
        second_high[event_col] = (
            self.swings[event_col].max() + pd.Timedelta(minutes=5)
        )
        second_high[available_col] = (
            second_high[event_col] + pd.Timedelta(minutes=5)
        )

        constructed_swings = pd.concat(
            [self.swings, second_high],
            ignore_index=True,
        )

        # No sweep records: the failure swing remains untouched.
        empty_sweeps = self.sweeps.iloc[0:0].copy()

        result = classify_liquidity_resistance(
            constructed_swings,
            empty_sweeps,
            df=self.data,
        )

        class_col = find_column(
            result,
            ["resistance_class"],
        )

        classes = result[class_col].astype(str).str.upper()

        self.assertTrue(
            classes.str.contains("LRLR").any(),
            f"No LRLR failure-swing pool found. Results:\n{result}",
        )

    def test_order_block_uses_body_midpoint_and_invalidates(self):
        data = make_order_block_data()

        config = LiquidityConfig(
            atr_period=3,
            displacement_atr_multiple=0.5,
            order_block_lookback=5,
        )

        result = detect_order_block_candidates(
            data,
            atr_period=3,
            displacement_multiple=0.5,
            lookback=5,
        )

        self.assertGreater(
            len(result),
            0,
            f"No order block detected. Output columns: {list(result.columns)}",
        )

        threshold_col = find_column(
            result,
            ["mean_threshold"],
        )
        status_col = find_column(
            result,
            ["status"],
        )
        direction_col = find_column(
            result,
            ["direction"],
        )

        bullish = result[
            result[direction_col]
            .astype(str)
            .str.lower()
            .str.contains("bull")
        ]

        self.assertGreater(
            len(bullish),
            0,
            f"No bullish order block detected. Results:\n{result}",
        )

        # The two bearish candle bodies:
        # Candle 1: 1.1100 to 1.1000
        # Candle 2: 1.1080 to 1.0980
        # Aggregate body midpoint = (1.1100 + 1.0980) / 2
        expected_midpoint = 1.1040

        actual_midpoint = float(
            bullish.iloc[0][threshold_col]
        )

        self.assertAlmostEqual(
            actual_midpoint,
            expected_midpoint,
            places=6,
            msg=(
                "Order block threshold is not the aggregate body midpoint. "
                "It must not use the full candle range."
            ),
        )

        statuses = bullish[status_col].astype(str).str.lower()

        self.assertTrue(
            statuses.str.contains("invalid").any(),
            f"Order block was not invalidated after a close through its "
            f"body midpoint. Results:\n{bullish}",
        )


if __name__ == "__main__":
    print("\nQUANTFORGE — LIQUIDITY LIFECYCLE TESTS")
    print("=" * 55)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestLiquidityLifecycle
    )
    result = unittest.TextTestRunner(verbosity=2).run(suite)

    if not result.wasSuccessful():
        raise SystemExit(1)

    print("\nALL LIFECYCLE TESTS PASSED.")
