"""Teste regime.py: serii sintetice trend / range / tranziție."""

import math
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import regime

H4 = 4 * 3600 * 1000


def _bars(closes, spread=0.3):
    return [{"t": i * H4, "o": c, "h": c + spread, "l": c - spread, "c": c,
             "v": 10.0, "tb": 5.0} for i, c in enumerate(closes)]


class TestRegime(unittest.TestCase):
    def test_trend_up(self):
        closes = [100 + i * 0.5 + (0.1 if i % 2 else -0.1) for i in range(150)]
        out = regime.classify_regime(_bars(closes))
        self.assertEqual(out["regime"], "trend_up")
        self.assertGreaterEqual(out["adx"], 25)
        self.assertGreater(out["ema_slope"], 0)

    def test_trend_down(self):
        closes = [200 - i * 0.5 + (0.1 if i % 2 else -0.1) for i in range(150)]
        out = regime.classify_regime(_bars(closes))
        self.assertEqual(out["regime"], "trend_down")
        self.assertLess(out["ema_slope"], 0)

    def test_range(self):
        rng = random.Random(1)
        closes = [100 + 4 * math.sin(i * 2 * math.pi / 20) + rng.uniform(-1.5, 1.5)
                  for i in range(180)]
        out = regime.classify_regime(_bars(closes, spread=0.4))
        self.assertEqual(out["regime"], "range", out)
        self.assertLess(out["adx"], 20)
        self.assertGreaterEqual(out["touches"], 2)

    def test_transition_on_volatility_jump(self):
        rng = random.Random(7)
        closes = [100 + rng.uniform(-0.05, 0.05) for _ in range(140)]
        closes += [103 if i % 2 == 0 else 97 for i in range(10)]
        out = regime.classify_regime(_bars(closes, spread=0.5))
        self.assertEqual(out["regime"], "transition", out)
        self.assertGreater(out["vol_pctile"], 80)

    def test_insufficient_bars_is_transition(self):
        out = regime.classify_regime(_bars([100 + i * 0.1 for i in range(30)]))
        self.assertEqual(out["regime"], "transition")


if __name__ == "__main__":
    unittest.main()
