"""Teste measure.py: posterior, sizing monoton, pauză, shrinkage."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import measure

H4 = 4 * 3600 * 1000


def _trades(n, mean, spread=0.5):
    """n trade-uri cu media dată, bare distincte, varianță nenulă."""
    out = []
    for i in range(n):
        r = mean + (spread if i % 2 == 0 else -spread)
        out.append((i * H4, r))
    if n % 2 == 1:
        ts, _ = out[-1]
        out[-1] = (ts, mean)
    return out


class TestPosterior(unittest.TestCase):
    def test_prior_without_trades(self):
        p = measure.PlaybookPosterior()
        self.assertEqual(p.post_mean, 0.0)
        self.assertEqual(p.p_edge, 0.5)
        self.assertEqual(measure.sizing_fraction(p), 0.0)

    def test_p_edge_in_unit_interval_and_grows_with_mean(self):
        lo = measure.PlaybookPosterior().update(_trades(50, 0.05))
        hi = measure.PlaybookPosterior().update(_trades(50, 0.3))
        for p in (lo, hi):
            self.assertGreater(p.p_edge, 0.0)
            self.assertLess(p.p_edge, 1.0)
        self.assertGreater(hi.p_edge, lo.p_edge)
        self.assertGreater(hi.post_mean, lo.post_mean)

    def test_posterior_shrinks_toward_prior_with_few_trades(self):
        p = measure.PlaybookPosterior().update(_trades(4, 0.4))
        self.assertLess(p.post_mean, 0.4)
        self.assertGreater(p.post_mean, 0.0)

    def test_clustering_widens_posterior(self):
        # Aceleași 20 de trade-uri: în 2 clustere de bară vs 20 de bare.
        clustered = [(0, 0.5)] * 10 + [(H4, -0.1)] * 10
        spread = [(i * H4, 0.5 if i < 10 else -0.1) for i in range(20)]
        pc = measure.PlaybookPosterior().update(clustered)
        ps = measure.PlaybookPosterior().update(spread)
        self.assertAlmostEqual(pc.mean_r, ps.mean_r)
        self.assertGreater(pc.post_sd, ps.post_sd)


class TestSizing(unittest.TestCase):
    def test_sizing_grows_with_mean(self):
        s_lo = measure.sizing_fraction(measure.PlaybookPosterior().update(_trades(100, 0.05)))
        s_hi = measure.sizing_fraction(measure.PlaybookPosterior().update(_trades(100, 0.3)))
        self.assertGreater(s_hi, s_lo)
        self.assertGreater(s_lo, 0.0)

    def test_sizing_grows_with_n_same_mean(self):
        s10 = measure.sizing_fraction(measure.PlaybookPosterior().update(_trades(10, 0.2)))
        s100 = measure.sizing_fraction(measure.PlaybookPosterior().update(_trades(100, 0.2)))
        self.assertGreater(s100, s10)

    def test_sizing_capped_and_zero_when_negative(self):
        p = measure.PlaybookPosterior().update(_trades(500, 0.5, spread=0.2))
        self.assertLessEqual(measure.sizing_fraction(p), 0.005)
        neg = measure.PlaybookPosterior().update(_trades(50, -0.2))
        self.assertEqual(measure.sizing_fraction(neg), 0.0)


class TestPauseAndShrinkage(unittest.TestCase):
    def test_pause_at_30_negative_not_at_29(self):
        p29 = measure.PlaybookPosterior().update(_trades(29, -0.2))
        p30 = measure.PlaybookPosterior().update(_trades(30, -0.2))
        self.assertFalse(measure.paused(p29))
        self.assertTrue(measure.paused(p30))
        self.assertLess(p30.p_edge, 0.6)

    def test_no_pause_when_edge_positive(self):
        p = measure.PlaybookPosterior().update(_trades(40, 0.2))
        self.assertFalse(measure.paused(p))

    def test_shrinkage(self):
        small = measure.shrink_cell(1.0, 2, 0.0, k=20)
        big = measure.shrink_cell(1.0, 200, 0.0, k=20)
        self.assertAlmostEqual(small, 2 / 22)
        self.assertAlmostEqual(big, 200 / 220)
        self.assertLess(small, 0.1)     # tras puternic spre medie
        self.assertGreater(big, 0.9)    # aproape neafectat

    def test_report_shape(self):
        p = measure.PlaybookPosterior().update(_trades(40, 0.2))
        rep = measure.report(p, "confirmatory")
        self.assertEqual(rep["n"], 40)
        self.assertEqual(rep["band"], "confirmatory")
        self.assertGreater(rep["sizing_pct"], 0.0)
        self.assertLessEqual(rep["sizing_pct"], 0.5)
        with self.assertRaises(ValueError):
            measure.report(p, "altceva")


if __name__ == "__main__":
    unittest.main()
