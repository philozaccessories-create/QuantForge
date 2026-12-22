import unittest
import pandas as pd

from liquidity_dealing_range_engine import (
    detect_confirmed_swings,
    detect_fvgs,
    detect_liquidity_sweeps,
)


def make_market_data():
    """
    Handcrafted OHLC data containing:
    - A confirmed swing high
    - A confirmed swing low
    - A bullish FVG
    - A sweep above a prior swing high
    - A sweep below a prior swing low
    """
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

    opens = [
        (high + low) / 2
        for high, low in zip(highs, lows)
    ]

    index = pd.date_range(
        "2026-02-01",
        periods=len(highs),
        freq="5min",
        tz="UTC",
    )

    return pd.DataFrame(
        {
            "open": opens,
            "high": highs,
            "low": lows,
            "close": closes,
            "volume": [100] * len(highs),
        },
        index=index,
    )


class TestLiquidityEngine(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.data = make_market_data()

        cls.swings = detect_confirmed_swings(
            cls.data,
            left=1,
            right=1,
        )

        cls.fvgs = detect_fvgs(
            cls.data,
            min_size=0.0,
        )

        cls.sweeps = detect_liquidity_sweeps(
            cls.data,
            cls.swings,
        )

    def test_confirmed_swings_are_detected(self):
        self.assertGreater(
            len(self.swings),
            0,
            "No confirmed swings were detected.",
        )

        self.assertIn(
            "available_at",
            self.swings.columns,
            "Swing output must include its confirmation timestamp.",
        )

        self.assertTrue(
            self.swings["available_at"].notna().all(),
            "Every confirmed swing must have an availability timestamp.",
        )

    def test_bullish_fvg_is_detected(self):
        self.assertGreater(
            len(self.fvgs),
            0,
            "No FVGs were detected.",
        )

        self.assertIn("direction", self.fvgs.columns)
        self.assertIn("available_at", self.fvgs.columns)

        bullish = self.fvgs[
            self.fvgs["direction"].astype(str).str.lower().str.contains("bull")
        ]

        self.assertGreater(
            len(bullish),
            0,
            "The deliberately constructed bullish FVG was not detected.",
        )

    def test_liquidity_sweeps_are_detected(self):
        self.assertGreater(
            len(self.sweeps),
            0,
            "No liquidity sweeps were detected.",
        )

        self.assertIn(
            "available_at",
            self.sweeps.columns,
            "Sweep output must include its availability timestamp.",
        )

    def test_sweeps_are_not_available_before_their_candle(self):
        if len(self.sweeps) == 0:
            self.fail("Cannot test sweep timing: no sweeps were detected.")

        for _, sweep in self.sweeps.iterrows():
            self.assertGreaterEqual(
                sweep["available_at"],
                sweep["event_time"],
                "A sweep cannot become available before its event.",
            )


if __name__ == "__main__":
    print("\nQUANTFORGE — LIQUIDITY ENGINE VALIDATION")
    print("=" * 50)

    suite = unittest.defaultTestLoader.loadTestsFromTestCase(
        TestLiquidityEngine
    )

    result = unittest.TextTestRunner(verbosity=2).run(suite)

    print("\nDETECTION SUMMARY")
    print("-" * 50)
    print(f"Confirmed swings: {len(TestLiquidityEngine.swings)}")
    print(f"FVGs detected:    {len(TestLiquidityEngine.fvgs)}")
    print(f"Sweeps detected:  {len(TestLiquidityEngine.sweeps)}")

    print("\nSWING OUTPUT COLUMNS")
    print(list(TestLiquidityEngine.swings.columns))

    print("\nFVG OUTPUT COLUMNS")
    print(list(TestLiquidityEngine.fvgs.columns))

    print("\nSWEEP OUTPUT COLUMNS")
    print(list(TestLiquidityEngine.sweeps.columns))

    if not result.wasSuccessful():
        raise SystemExit(1)

    print("\nALL LIQUIDITY ENGINE TESTS PASSED.")
