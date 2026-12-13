"""Teste PB2b: anti-look-ahead pe seria trunchiată, tăierea mecanică a datelor OOS la etapa mde,
reproducerea n de antrenare, convenția de funding, refuzul etapei oos fără MDE, rulare uscată."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtests.pb2 import signals, sim, stats
from backtests.pb2b import data, run

M15 = data.M15_MS


class TestAntiLookAhead(unittest.TestCase):
    def test_semnale_trunchiate_egale_cu_cele_pe_seria_completa(self):
        for seed in (5, 9):
            bars = data.synthetic_bars(5000, seed=seed)
            b4 = data.aggregate_4h(bars)
            full = signals.detect_signals(bars, signals.regime_series(bars, b4), cvd_window=12)
            self.assertGreater(len(full), 5, "test vacuos: prea puține semnale")
            for T in (1000, 2100, 3300, 4999):
                tb = bars[:T]
                trunc = signals.detect_signals(tb, signals.regime_series(tb, data.aggregate_4h(tb)), cvd_window=12)
                self.assertEqual(trunc, [s for s in full if s["i"] <= T - 1], f"seed={seed} T={T}")


class TestTruncareSiMde(unittest.TestCase):
    def setUp(self):
        self.dataset, self.start, self.end = run.load_synthetic()
        self.bounds = stats.fold_bounds(self.start, self.end)

    def test_truncare_fara_bare_oos(self):
        cut = self.bounds[1]
        tr = run.truncate(self.dataset, cut)
        for d in tr.values():
            self.assertTrue(d["b15"] and d["b4"])
            self.assertLessEqual(d["b15"][-1]["t"] + M15, cut)
            self.assertLessEqual(d["b4"][-1]["t"] + data.H4_MS, cut)

    def test_antrenarea_din_date_trunchiate_reproduce_seria_completa(self):
        """n și trade-urile de antrenare sunt aceleași pe date tăiate și pe date complete (după purge)."""
        full = run.simulate(self.dataset, self.start, None, lambda s: s)
        cut = run.simulate(run.truncate(self.dataset, self.bounds[1]), self.start, None, lambda s: s)
        for v in run.VARIANTS:
            a = stats.assign_folds(full[v]["trades"], self.bounds)[0][0]
            b = stats.assign_folds(cut[v]["trades"], self.bounds)[0][0]
            key = lambda t: (t["sym"], t["entry_ts"])  # noqa: E731
            self.assertEqual(sorted(map(key, a)), sorted(map(key, b)), v)
            self.assertEqual(sorted(round(t["r_net"], 9) for t in a), sorted(round(t["r_net"], 9) for t in b), v)

    def test_mde_proiectie(self):
        res = run.simulate(run.truncate(self.dataset, self.bounds[1]), self.start, None, lambda s: s)
        mde = run.mde_stage(res, self.bounds, {}, self.start, self.end)
        m = mde["variants"]["main"]
        self.assertAlmostEqual(m["projected_oos_n"], m["train_rate_per_day"] * mde["oos_days"])
        self.assertEqual(m["n_needed_for_verdict"], max(100, m["n_req"]))
        self.assertEqual(len(run.SYMBOLS), 12)
        self.assertEqual(run.MONTHS, 36)


class TestFunding(unittest.TestCase):
    def _bars(self):
        rows = [(100, 101, 99.5, 100.5)] + [(100.5, 109, 100, 108)] * 3
        return [{"t": i * 8 * 3600_000, "o": o, "h": h, "l": l, "c": c, "v": 1, "tb": 0.5}
                for i, (o, h, l, c) in enumerate(rows)]

    def test_funding_fn_implicit_neschimbat_si_fn_aplicat(self):
        bars = self._bars()
        base = sim.resolve_trade(1, bars, 0, 99.0, 104.0, [])
        custom = sim.resolve_trade(1, bars, 0, 99.0, 104.0, [], funding_fn=lambda *a: (-0.5, True))
        self.assertTrue(base["funding_est"])  # fără istoric și fără rată: 0, marcat estimat (comportament PB2)
        self.assertEqual(base["funding_r"], 0.0)
        self.assertEqual(custom["funding_r"], -0.5)
        self.assertAlmostEqual(custom["r_net"], base["r_net"] - 0.5)

    def test_conventie_estimare_inainte_de_primul_settle(self):
        from backtests.pb3.sim import funding_r
        hist = [{"settleTime": 10 * 8 * 3600_000, "fundingRate": 0.0001},
                {"settleTime": 11 * 8 * 3600_000, "fundingRate": 0.0003}]
        r_est, est = funding_r(1, 0, 3 * 8 * 3600_000, hist, 0.01)  # intrare înainte de istoric => estimat
        self.assertTrue(est)
        self.assertLess(r_est, 0)  # long plătește rata mediană pozitivă
        r_real, est2 = funding_r(1, 10 * 8 * 3600_000, 11 * 8 * 3600_000, hist, 0.01)
        self.assertFalse(est2)
        self.assertAlmostEqual(r_real, -0.0003 / 0.01)  # settle în (intrare, ieșire]


class TestEntrypoint(unittest.TestCase):
    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d])  # refuză ÎNAINTE de orice acces la rețea
            self.assertIn("PB2b-mde.json", str(cm.exception))

    def test_rulare_uscata(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            for f in ("PB2b-mde.json", "PB2b-backtest-results.md", "PB2b-signal-log.csv"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            with open(os.path.join(d, "PB2b-backtest-results.md"), encoding="utf-8") as fh:
                txt = fh.read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", txt)
            self.assertIn("Verdict final", txt)
            self.assertLess(txt.index("## MDE"), txt.index("## Cifre OOS"))
            self.assertIn("total proiect: 18", txt)
            with open(os.path.join(d, "PB2b-mde.json"), encoding="utf-8") as fh:
                json.load(fh)


if __name__ == "__main__":
    unittest.main()
