"""Teste features.py v2: valori cunoscute + anti-look-ahead prin trunchiere."""

import math
import os
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import features

H1 = 3600 * 1000


def _bar(t, o=100.0, h=101.0, l=99.0, c=100.0, v=10.0, tb=5.0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "tb": tb}


def _series(n=80):
    bars = []
    for i in range(n):
        c = 100 + i * 0.3 + (1.5 if i % 7 == 3 else 0.0)
        bars.append(_bar(i * H1, o=c - 0.2, h=c + 0.8, l=c - 0.9, c=c,
                         v=10 + i % 5, tb=3 + (i % 4)))
    return bars


class TestEmaAtrAdx(unittest.TestCase):
    def test_ema_known_values(self):
        self.assertEqual(features.ema([10, 10, 10], 5), [10, 10, 10])
        self.assertEqual(features.ema([0, 8, 8], 3), [0, 4, 6])  # k=0.5
        self.assertEqual(features.ema([], 5), [])

    def test_atr_flat_and_constant_range(self):
        flat = [_bar(i * H1, h=100, l=100, c=100) for i in range(20)]
        self.assertEqual(features.atr(flat), [0.0] * 20)
        rng = [_bar(i * H1, h=101, l=99, c=100) for i in range(20)]
        self.assertTrue(all(abs(x - 2.0) < 1e-9 for x in features.atr(rng)))

    def test_adx_strong_trend_and_flat(self):
        up = [_bar(i * H1, o=100 + i, h=100.5 + i, l=99.5 + i, c=100 + i)
              for i in range(60)]
        self.assertAlmostEqual(features.adx(up)[-1], 100.0, places=6)
        flat = [_bar(i * H1, h=100, l=100, c=100) for i in range(60)]
        self.assertEqual(features.adx(flat)[-1], 0.0)

    def test_anti_lookahead_truncation(self):
        bars = _series(80)
        trunc = bars[:50]
        closes = [b["c"] for b in bars]
        self.assertEqual(features.ema(closes, 21)[:50],
                         features.ema(closes[:50], 21))
        self.assertEqual(features.atr(bars)[:50], features.atr(trunc))
        self.assertEqual(features.adx(bars)[:50], features.adx(trunc))
        self.assertEqual(features.cvd_series(bars)[:50], features.cvd_series(trunc))


class TestCvd(unittest.TestCase):
    def test_cvd_known(self):
        bars = [_bar(0, v=10, tb=7), _bar(H1, v=10, tb=3), _bar(2 * H1, v=4, tb=4)]
        self.assertEqual(features.cvd_series(bars), [4.0, 0.0, 4.0])

    def test_cvd_none_when_tb_missing(self):
        bars = [_bar(0, tb=5), _bar(H1, tb=None)]
        self.assertIsNone(features.cvd_series(bars))


class TestPivots(unittest.TestCase):
    def _bars(self):
        hs = [1, 2, 3, 10, 3, 2, 1, 2, 3, 4, 3, 2, 1, 1, 1]
        return [_bar(i * H1, h=float(h), l=float(h - 1), c=float(h)) for i, h in enumerate(hs)]

    def test_confirmed_pivots(self):
        piv = features.confirmed_pivots(self._bars(), k=3)
        highs = [p for p in piv if p["kind"] == "high"]
        lows = [p for p in piv if p["kind"] == "low"]
        self.assertEqual([(p["index"], p["confirm_index"]) for p in highs], [(3, 6), (9, 12)])
        self.assertEqual([(p["index"], p["confirm_index"]) for p in lows], [(6, 9)])

    def test_pivot_appears_only_after_confirmation(self):
        bars = self._bars()
        before = features.confirmed_pivots(bars[:6], k=3)   # confirmarea (6) lipsește
        self.assertEqual([p for p in before if p["index"] == 3], [])
        after = features.confirmed_pivots(bars[:7], k=3)    # bara 6 există
        self.assertEqual(len([p for p in after if p["index"] == 3]), 1)


class TestLiquidityLevels(unittest.TestCase):
    def _bars(self):
        day1 = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
        hs1 = [110, 111, 112, 113, 114, 120, 114, 113, 112, 111, 112, 113,
               120.05, 113, 112, 111, 110, 110, 110, 110, 110, 110, 110, 110]
        bars = []
        for i, h in enumerate(hs1):
            bars.append(_bar(day1 + i * H1, h=float(h), l=80.0 if i == 3 else 100.0, c=105.0))
        day2 = day1 + 24 * H1
        day2_data = [(105, 98, 102), (106, 97, 103), (118, 96, 104), (107, 95, 103),
                     (108, 94, 102), (109, 96, 103), (110, 97, 103), (111, 98, 103.4)]
        for i, (h, l, c) in enumerate(day2_data):
            bars.append(_bar(day2 + i * H1, h=float(h), l=float(l), c=float(c)))
        bars.append(_bar(day2 + 8 * H1, h=130.0, l=90.0, c=125.0))  # bara i
        return bars

    def test_levels(self):
        bars = self._bars()
        i = len(bars) - 1
        lv = features.liquidity_levels(bars, i, 5.0)
        by_kind = {(x["kind"], x["side"]): x["p"] for x in lv}
        self.assertEqual(by_kind[("PDH", "high")], 120.05)
        self.assertEqual(by_kind[("PDL", "low")], 80.0)
        self.assertEqual(by_kind[("DAYH", "high")], 118.0)
        self.assertEqual(by_kind[("DAYL", "low")], 94.0)
        self.assertEqual(by_kind[("ASIAH", "high")], 118.0)
        self.assertEqual(by_kind[("ASIAL", "low")], 94.0)
        self.assertEqual(by_kind[("RN", "low")], 100.0)
        self.assertEqual(by_kind[("RN", "high")], 105.0)
        self.assertAlmostEqual(by_kind[("EQ", "high")], 120.025, places=9)

    def test_levels_ignore_current_bar_prices(self):
        bars = self._bars()
        i = len(bars) - 1
        base = features.liquidity_levels(bars, i, 5.0)
        mutated = [dict(b) for b in bars]
        mutated[i].update({"h": 9999.0, "l": 0.01, "c": 5000.0})
        self.assertEqual(base, features.liquidity_levels(mutated, i, 5.0))
        self.assertEqual(base, features.liquidity_levels(bars[:i + 1], i, 5.0))


class TestPercentilesAndCost(unittest.TestCase):
    def test_funding_percentile(self):
        hist = [0.001 * i for i in range(10)]
        self.assertEqual(features.funding_percentile(hist, 0.0045), 50.0)
        self.assertEqual(features.funding_percentile(hist, 0.01), 100.0)
        self.assertIsNone(features.funding_percentile(hist[:9], 0.001))

    def test_realized_vol_percentile(self):
        calm = [100.0] * 50  # volatilitate zero peste tot → percentila 100
        self.assertEqual(features.realized_vol_percentile(calm), 100.0)
        # Volatil apoi calm: percentila curentă trebuie să fie mică.
        rets = [0.05 if i % 2 == 0 else -0.05 for i in range(40)] + [0.001] * 20
        closes = [100.0]
        for r in rets:
            closes.append(closes[-1] * math.exp(r))
        self.assertLess(features.realized_vol_percentile(closes), 10.0)
        self.assertIsNone(features.realized_vol_percentile([100, 101, 102]))

    def test_cost_r(self):
        self.assertAlmostEqual(features.cost_r(0.002, 0.0005, 0.01), 0.2)
        self.assertIsNone(features.cost_r(0.002, 0.0005, 0.0))
        self.assertIsNone(features.cost_r(0.002, 0.0005, -0.01))


if __name__ == "__main__":
    unittest.main()
