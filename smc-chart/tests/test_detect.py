import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import bos_choch  # noqa: E402
import data  # noqa: E402
import fvg  # noqa: E402
import main  # noqa: E402
import swings  # noqa: E402
import trend  # noqa: E402
from data import Candle  # noqa: E402


def mk(prices):
    """Build candles from (high, low, close) tuples; open = previous close."""
    out, prev = [], prices[0][2]
    for i, (h, l, c) in enumerate(prices):
        out.append(Candle(i * 60, prev, h, l, c, 1.0))
        prev = c
    return out


# up-leg, pullback, higher high (BOS up), then a drop through the last swing low (CHOCH down)
PATH = [(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (13, 12, 12.5), (12.5, 11, 11.5),
        (12, 10.5, 11), (12.5, 11, 12), (14, 12, 13.8), (15, 13.5, 14.8), (14.5, 12.5, 13),
        (13, 10, 10.2), (11, 8, 8.5), (10, 7, 7.5), (9.5, 7, 8), (9, 6.5, 7)]


class SwingTests(unittest.TestCase):
    def test_finds_high_and_low(self):
        c = mk([(10, 9, 9.5), (11, 10, 10.5), (12, 11, 11.5), (15, 12, 14), (12, 11, 11.5),
                (11, 10, 10.5), (10, 8, 8.5), (11, 9, 10), (12, 10, 11), (13, 11, 12)])
        found = swings.find_swings(c, 2)
        self.assertIn(("H", 3), [(s["type"], s["i"]) for s in found])
        self.assertIn(("L", 6), [(s["type"], s["i"]) for s in found])


class BosChochTests(unittest.TestCase):
    def test_bos_then_choch(self):
        c = mk(PATH)
        events = bos_choch.find_bos_choch(c, swings.find_swings(c, 1))
        kinds = [(e["type"], e["dir"]) for e in events]
        self.assertIn(("BOS", "bull"), kinds)
        self.assertIn(("CHOCH", "bear"), kinds)


class TrendTests(unittest.TestCase):
    def test_trend_follows_last_break(self):
        c = mk(PATH)
        events = bos_choch.find_bos_choch(c, swings.find_swings(c, 1))
        t = trend.find_trend(len(c), events)
        self.assertEqual(t[0], 0)
        self.assertEqual(t[-1], -1)
        self.assertEqual(len(t), len(c))


class FvgTests(unittest.TestCase):
    def test_bullish_gap_open_then_mitigated(self):
        c = mk([(10, 9, 9.5), (10, 9, 9.5), (14, 9.6, 13.5), (15, 12, 14.5), (16, 14, 15.5), (15.5, 14.2, 15)])
        bull = [z for z in fvg.find_fvgs(c, 0.1) if z["dir"] == "bull"]
        self.assertTrue(bull)
        self.assertEqual(bull[0]["bottom"], 10)  # high of the candle before the impulse
        self.assertEqual(bull[0]["top"], 12)     # low of the candle after the impulse
        self.assertIsNone(bull[0]["mit"])
        c.append(Candle(999, 15, 15, 11.5, 11.8, 1.0))  # trades back into the gap
        self.assertIsNotNone(fvg.find_fvgs(c, 0.1)[0]["mit"])

    def test_box_length_is_capped(self):
        c = mk([(10, 9, 9.5), (10, 9, 9.5), (14, 9.6, 13.5), (15, 12, 14.5)] + [(16, 14, 15)] * 30)
        z = fvg.find_fvgs(c, 0.1, max_bars=5)[0]
        self.assertIsNone(z["mit"])                 # still open...
        self.assertEqual(z["end"], z["start"] + 5)  # ...but only drawn for 5 bars


class MainTests(unittest.TestCase):
    def test_analyze_combines_everything(self):
        res = main.analyze(mk(PATH), swing_len=1, min_gap=0.1)
        self.assertEqual(set(res), {"swings", "events", "trend_at", "fvgs"})


class DataTests(unittest.TestCase):
    def test_resample_and_microseconds(self):
        self.assertEqual(data._to_seconds("1735689600000"), 1735689600)      # ms
        self.assertEqual(data._to_seconds("1735689600000000"), 1735689600)   # us
        c = [Candle(0, 1, 2, 0.5, 1.5, 1), Candle(60, 1.5, 3, 1, 2, 1), Candle(120, 2, 2.5, 1.8, 2.2, 1)]
        r = data.resample(c, 2)
        self.assertEqual(len(r), 2)
        self.assertEqual((r[0].o, r[0].h, r[0].l, r[0].c, r[0].v), (1, 3, 0.5, 2, 2))

    def test_config_file_name_is_used(self):
        path, candles = data.load_data()  # reads config.DATA_FILE
        self.assertTrue(path.endswith("BTCUSDT-1m-synthetic.csv"))
        self.assertGreater(len(candles), 1000)
        # a bare file name is found in sample_data/ too
        self.assertEqual(data.resolve_path("BTCUSDT-1m-synthetic.csv"), path)


if __name__ == "__main__":
    unittest.main()
