"""Test pe date sintetice pentru testul de separare: separare cunoscută
(+0,30R pentru 75+ față de 60–74) + corelație intra-bară (efect aleatoriu
de bară). Verifică recuperarea efectului și că SE-ul grupat > SE-ul naiv
— exact motivul pentru care grupăm pe bară.

Rulare: python3 -m unittest discover -s tests -v
"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from analysis import separation_test as st


def _synthetic(seed=42, n_bars=160, per_bar=10, effect=0.30, bar_sd=0.6, idio_sd=1.0):
    """Jurnal sintetic: fiecare bară are un efect comun tuturor semnalelor
    ei (regim de piață) → corelație intra-bară. Bucket-ul 75+ primește
    +effect R față de 60–74; 85+ primește +effect + 0,15 (trend)."""
    rng = random.Random(seed)
    rows = []
    base_ts = 1_754_000_000_000
    for g in range(n_bars):
        bar_effect = rng.gauss(0, bar_sd)
        bar_ts = base_ts + g * 4 * 3600 * 1000
        # Compoziția pe bucket-uri variază pe bară (regim de piață: în bare
        # puternice multe monede scorează mare) — ca în jurnalul real. Fără
        # asta, contrastul intra-bară ar anula efectul de bară și SE-ul
        # grupat nu ar avea de ce să depășească SE-ul naiv.
        mix = rng.betavariate(1.5, 1.5)
        p_low = 0.75 - 0.5 * mix
        p_mid = 0.30
        for _ in range(per_bar):
            u = rng.random()
            if u < p_low:
                score = rng.uniform(60, 75)
                mu = 0.0
            elif u < p_low + p_mid:
                score = rng.uniform(75, 85)
                mu = effect
            else:
                score = rng.uniform(85, 98)
                mu = effect + 0.15
            r = mu + bar_effect + rng.gauss(0, idio_sd)
            rows.append({"strat": "conf", "barTs": bar_ts, "scoreAdj": round(score, 2),
                         "rMultiple": round(r, 4)})
    # Câteva rânduri nerezolvate + alt strat, ca filtrarea să fie testată.
    rows.append({"strat": "conf", "barTs": base_ts, "scoreAdj": 80.0})
    rows.append({"strat": "alt", "barTs": base_ts, "scoreAdj": 90.0, "rMultiple": 5.0})
    return rows


class TestSeparationSynthetic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.prep = st.prepare(_synthetic())
        cls.data = cls.prep["resolved"]

    def test_filtering(self):
        self.assertEqual(self.prep["unresolved"], 1)
        self.assertEqual(len(self.data), 160 * 10)

    def test_primary_recovers_effect(self):
        res = st.compare(self.data, ("75-84", "85+"))
        self.assertIsNotNone(res)
        # Efectul adevărat al amestecului 75+ e ~0,30–0,35R.
        self.assertAlmostEqual(res["beta"], 0.32, delta=0.15)
        self.assertGreater(res["beta"], 0)
        self.assertLess(res["p"], 0.05)

    def test_clustered_se_exceeds_naive(self):
        res = st.compare(self.data, ("75-84", "85+"))
        self.assertGreater(res["se_cluster"], res["se_naive"])
        # MDE-ul trebuie să fie sub efectul injectat (testul are putere).
        self.assertLess(res["mde"], 0.35)

    def test_secondary_and_trend_positive(self):
        sec = st.compare(self.data, ("85+",))
        self.assertGreater(sec["beta"], 0.25)
        tr = st.trend(self.data)
        self.assertGreater(tr["beta"], 0)
        self.assertLess(tr["p"], 0.05)

    def test_no_effect_no_false_positive(self):
        prep0 = st.prepare(_synthetic(seed=7, effect=0.0))
        # Cu effect=0, 85+ tot are +0,15 în generator — folosim primarul pe
        # 75-84 vs 60-74 (ambele cu mu=0) ca control negativ.
        res = st.compare(prep0["resolved"], ("75-84",))
        self.assertLess(abs(res["beta"]), 0.2)
        self.assertGreater(res["p"], 0.01)

    def test_bucket_stats_and_aggregates(self):
        stats = st.bucket_stats(self.data)
        self.assertGreater(stats["85+"]["mean_r"], stats["60-74"]["mean_r"])
        agg = st.bar_bucket_aggregates(self.data)
        self.assertEqual(sum(a["n"] for a in agg), len(self.data))
        self.assertAlmostEqual(sum(a["sumR"] for a in agg),
                               sum(d["r"] for d in self.data), places=6)

    def test_t_distribution_sanity(self):
        # Valori cunoscute: t=2, df=10 → p bilateral ≈ 0,0734; cuantila 0,975 df=10 ≈ 2,228.
        self.assertAlmostEqual(st.t_p_two_sided(2.0, 10), 0.0734, delta=0.001)
        self.assertAlmostEqual(st.t_quantile(0.975, 10), 2.228, delta=0.01)
        self.assertAlmostEqual(st.t_p_two_sided(0.0, 30), 1.0, delta=1e-9)

    def test_dedupe_by_id_keeps_first(self):
        rows = [
            {"id": "a-1", "strat": "conf", "barTs": 1_754_000_000_000,
             "scoreAdj": 80.0, "rMultiple": 1.0},
            # Duplicat la livrare at-least-once (același id, R diferit) —
            # trebuie eliminat, păstrat primul.
            {"id": "a-1", "strat": "conf", "barTs": 1_754_000_000_000,
             "scoreAdj": 80.0, "rMultiple": -5.0},
            {"id": "b-1", "strat": "conf", "barTs": 1_754_000_000_000,
             "scoreAdj": 65.0, "rMultiple": 0.5},
            # Rând fără id — păstrat (nu poate fi deduplicat).
            {"strat": "conf", "barTs": 1_754_000_000_000,
             "scoreAdj": 90.0, "rMultiple": 2.0},
        ]
        prep = st.prepare(rows)
        self.assertEqual(prep["duplicates_removed"], 1)
        self.assertEqual(len(prep["resolved"]), 3)
        self.assertAlmostEqual(sum(d["r"] for d in prep["resolved"]), 3.5)
        report = st.render_report(prep)
        self.assertIn("Duplicate pe id eliminate", report)

    def test_report_renders(self):
        report = st.render_report(self.prep)
        self.assertIn("Primar (pre-înregistrat): 75+ vs 60–74", report)
        self.assertIn("MDE", report)
        self.assertIn("Breakdown lunar", report)


if __name__ == "__main__":
    unittest.main()
