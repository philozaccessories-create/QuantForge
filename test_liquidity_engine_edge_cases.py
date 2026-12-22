import unittest
import pandas as pd

from liquidity_dealing_range_engine import detect_fvgs


def make_bearish_fvg_data():
    index = pd.date_range(
        "2026-02-02",
        periods=3,
        freq="5min",
        tz="UTC",
    )

    return pd.DataFrame(
        {
            "open":  [1.105, 1.100, 1.085],
            "high":  [1.110, 1.105, 1.090],
            "low":   [1.100, 1.095, 1.080],
            "close": [1.105, 1.100, 1.085],
            "volume": [100, 100, 100],
        },
        index=index,
    )


class TestLiquidityEngineEdgeCases(unittest.TestCase):

    def test_bearish_fvg_is_detected(self):
        data = make_bearish_fvg_data()
        fvgs = detect_fvgs(data, min_size=0.0)

        self.assertGreater(
            len(fvgs),
            0,
            "The deliberately constructed bearish FVG was not detected.",
        )

        bearish = fvgs[
            fvgs["direction"]
            .astype(str)
            .str.lower()
            .str.contains("bear")
        ]

        self.assertGreater(
            len(bearish),
            0,
            "No bearish FVG was returned.",
        )

    def test_fvg_is_not_available_before_its_event(self):
        data = make_bearish_fvg_data()
        fvgs = detect_fvgs(data, min_size=0.0)

        self.assertGreater(len(fvgs), 0)

        self.assertIn("event_time", fvgs.columns)
        self.assertIn("available_at", fvgs.columns)

        for _, fvg in fvgs.iterrows():
            self.assertGreaterEqual(
                fvg["available_at"],
                fvg["event_time"],
                "An FVG cannot be available before its detection event.",
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
