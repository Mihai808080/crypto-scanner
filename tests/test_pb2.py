"""Teste backtest PB2: detector (scenarii mâna), anti-look-ahead prin
trunchiere, rezolvare trade, statistici, purge/embargo, rulare uscată."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtests.pb2 import data, run, signals, sim, stats

M15 = data.M15_MS
DAY = stats.DAY_MS


def path_bars(closes, tb_frac=0.7, t0=0):
    """Bare dintr-o cale de close-uri: o=close anterior, h=c+0,1, l=c-0,1
    (extremele din close, nu din open, ca pivoturile să fie stricte)."""
    out, prev = [], closes[0]
    for i, c in enumerate(closes):
        o = prev
        out.append({"t": t0 + i * M15, "o": o, "h": c + 0.1, "l": c - 0.1,
                    "c": c, "v": 10.0, "tb": 10.0 * tb_frac})
        prev = c
    return out


BOS_PATH = [100, 100, 100, 99, 98, 97, 98, 99, 100, 102, 104, 106, 108,
            107, 105, 103, 101.5, 101.0, 102, 103, 104, 105, 109]
CHOCH_PATH = [100, 100, 100, 99, 98, 97, 98, 99, 100, 102, 104, 106, 108,
              107, 105, 103, 101.5, 101.0, 102.5, 104, 105.5, 104.5, 104, 103.5, 106]


def longs(bars, **kw):
    regs = ["trend_up"] * len(bars)
    return [s for s in signals.detect_signals(bars, regs, **kw) if s["dir"] == 1]


class TestDetector(unittest.TestCase):
    def test_bos_long(self):
        sigs = longs(path_bars(BOS_PATH))
        self.assertEqual(len(sigs), 1)
        s = sigs[0]
        self.assertEqual((s["i"], s["kind"]), (22, "BOS"))
        self.assertAlmostEqual(s["inval"], 100.9)
        self.assertAlmostEqual(s["depth"], (108.1 - 100.9) / (108.1 - 96.9), places=6)
        self.assertGreater(s["cvd_delta"], 0)

    def test_choch_long_si_flag(self):
        bars = path_bars(CHOCH_PATH)
        sigs = longs(bars)
        self.assertEqual([(s["i"], s["kind"]) for s in sigs], [(24, "CHoCH")])
        self.assertEqual(longs(bars, allow_choch=False), [])

    def test_fara_pullback_in_zona_nu_semnaleaza(self):
        shallow = list(BOS_PATH)
        shallow[13:22] = [107, 106.5, 106, 105.8, 105.6, 106, 106.5, 107, 107.5]  # nu atinge nici Fib, nici EMA21
        self.assertEqual(longs(path_bars(shallow)), [])

    def test_inchidere_sub_fib786_invalideaza(self):
        deep = list(BOS_PATH)
        deep[17] = 98.0  # close sub nivelul Fib 0,786 (~99,3)
        self.assertEqual(longs(path_bars(deep)), [])

    def test_cvd_lipsa_si_semn(self):
        bars = path_bars(BOS_PATH)
        bars[20]["tb"] = None
        self.assertIsNone(longs(bars)[0]["cvd_delta"])
        neg = longs(path_bars(BOS_PATH, tb_frac=0.3))
        self.assertLess(neg[0]["cvd_delta"], 0)

    def test_short_oglinda(self):
        mirror = [200 - c for c in BOS_PATH]
        bars = path_bars(mirror, tb_frac=0.3)
        regs = ["trend_down"] * len(bars)
        sh = [s for s in signals.detect_signals(bars, regs) if s["dir"] == -1]
        self.assertEqual([(s["i"], s["kind"]) for s in sh], [(22, "BOS")])
        self.assertLess(sh[0]["cvd_delta"], 0)  # delta negativ = direcția shortului


class TestAntiLookAhead(unittest.TestCase):
    def test_semnale_trunchiate_egale_cu_cele_pe_seria_completa(self):
        bars = data.synthetic_bars(4000, seed=7)
        b4 = data.aggregate_4h(bars)
        full = signals.detect_signals(bars, signals.regime_series(bars, b4))
        self.assertGreater(len(full), 5, "test vacuos: prea puține semnale")
        for T in (900, 1500, 2200, 3100, 3999):
            tb = bars[:T]
            tb4 = data.aggregate_4h(tb)
            trunc = signals.detect_signals(tb, signals.regime_series(tb, tb4))
            self.assertEqual(trunc, [s for s in full if s["i"] <= T - 1], f"T={T}")

    def test_regim_cauzal(self):
        bars = data.synthetic_bars(3000, seed=3)
        b4 = data.aggregate_4h(bars)
        full = signals.regime_series(bars, b4)
        for T in (800, 1700, 2600):
            tb = bars[:T]
            self.assertEqual(signals.regime_series(tb, data.aggregate_4h(tb)), full[:T])


class TestResolve(unittest.TestCase):
    def _bars(self, rows):
        # rows: (o, h, l, c); intrarea e rows[0]
        return [{"t": i * M15, "o": o, "h": h, "l": l, "c": c, "v": 1, "tb": 0.5}
                for i, (o, h, l, c) in enumerate(rows)]

    def test_tp1_apoi_tp2(self):
        b = self._bars([(100, 100.5, 99.8, 100.2), (100.2, 101.6, 100, 101.5), (101.5, 103.2, 101, 103)])
        r = sim.resolve_trade(1, b, 0, 99.0, 103.0, [])
        self.assertEqual(r["exit_reason"], "TP2")
        self.assertAlmostEqual(r["r_gross"], 0.75 + 0.5 * 3.0)
        self.assertAlmostEqual(r["fee_r"], 0.1)
        self.assertAlmostEqual(r["slip_r"], 0.04)
        self.assertAlmostEqual(r["r_net"], 2.25 - 0.14)

    def test_sl_si_tp_pe_aceeasi_bara_sl_castiga(self):
        b = self._bars([(100, 101.6, 98.9, 100)])
        r = sim.resolve_trade(1, b, 0, 99.0, 103.0, [])
        self.assertEqual(r["exit_reason"], "SL")
        self.assertAlmostEqual(r["r_gross"], -1.0)
        self.assertFalse(r["tp1_hit"])

    def test_tp1_apoi_sl(self):
        b = self._bars([(100, 101.6, 99.9, 101), (101, 101.2, 98.9, 99)])
        r = sim.resolve_trade(1, b, 0, 99.0, 103.0, [])
        self.assertAlmostEqual(r["r_gross"], 0.75 - 0.5)

    def test_time_stop_24_bare(self):
        rows = [(100, 100.3, 99.7, 100.2)] * 30
        r = sim.resolve_trade(1, self._bars(rows), 0, 99.0, 103.0, [])
        self.assertEqual((r["exit_reason"], r["exit_idx"]), ("TIME", 23))
        self.assertAlmostEqual(r["r_gross"], 0.2)

    def test_short_oglinda(self):
        b = self._bars([(100, 100.2, 98.4, 98.5), (98.5, 98.6, 96.9, 97)])
        r = sim.resolve_trade(-1, b, 0, 101.0, 97.0, [])
        self.assertEqual(r["exit_reason"], "TP2")
        self.assertAlmostEqual(r["r_gross"], 0.75 + 0.5 * 3.0)

    def test_funding_semn_si_fereastra(self):
        b = self._bars([(100, 100.3, 99.7, 100.2)] * 30)
        fund = [{"settleTime": 5 * M15, "fundingRate": 0.0001},      # în fereastră
                {"settleTime": 500 * M15, "fundingRate": 0.5}]        # în afara ei
        rl = sim.resolve_trade(1, b, 0, 99.0, 103.0, fund)
        rs = sim.resolve_trade(-1, b, 0, 101.0, 97.0, fund)
        self.assertAlmostEqual(rl["funding_r"], -0.0001 / 0.01)   # long plătește
        self.assertAlmostEqual(rs["funding_r"], +0.0001 / 0.01)   # short primește
        self.assertFalse(rl["funding_est"])

    def test_date_terminate_inainte_de_iesire(self):
        b = self._bars([(100, 100.3, 99.7, 100.2)] * 5)
        self.assertIsNone(sim.resolve_trade(1, b, 0, 99.0, 103.0, []))

    def test_pick_tp2_pool_sau_3r(self):
        bars = path_bars(BOS_PATH + [109, 109, 109])
        tp2, src = sim.pick_tp2(bars, 23, 1, 109.0, 8.1, 1000.0)
        self.assertEqual(src, "3R")  # RN/PDH sunt mai aproape de 1,5R față de risc mare
        self.assertAlmostEqual(tp2, 109.0 + 3 * 8.1)


class TestGateSiJurnal(unittest.TestCase):
    def _run(self, bars, b4=None, start=0):
        return sim.run_symbol("BTCUSDT", bars, b4 or [], [], {"choch": True, "cvd_window": 12}, start)

    def test_semnalul_suprimat_ramane_in_jurnal_cu_motiv(self):
        bars = path_bars(BOS_PATH + [109.5, 110, 110.5])
        log, trades = self._run(bars)  # fără 4h => fără regim => suprimat
        longs_ = [r for r in log if r["dir"] == 1]
        self.assertEqual(len(longs_), 1)
        self.assertIn("regime", longs_[0]["reasons"])
        self.assertFalse(longs_[0]["traded"])
        self.assertEqual(trades, [])

    def test_cvd_contra_logat(self):
        bars = path_bars(BOS_PATH + [109.5, 110, 110.5], tb_frac=0.3)
        log, _ = self._run(bars)
        self.assertIn("cvd_contra", [r for r in log if r["dir"] == 1][0]["reasons"])

    def test_incalzirea_nu_intra_in_jurnal(self):
        bars = path_bars(BOS_PATH + [109.5])
        log, _ = self._run(bars, start=10**15)
        self.assertEqual(log, [])


class TestStats(unittest.TestCase):
    def test_cluster_ci(self):
        ci = stats.cluster_ci([1, 2, 3, 4], ["a", "b", "c", "d"])
        self.assertAlmostEqual(ci["mean"], 2.5)
        self.assertAlmostEqual(ci["se"], (4 / 3 * 5) ** 0.5 / 4)
        same = stats.cluster_ci([1, 1, -1, -1], ["a", "b", "a", "b"])
        self.assertAlmostEqual(same["se"], 0.0)
        self.assertIsNone(stats.cluster_ci([1, 2], ["a", "a"])["lo"])

    def test_cluster_mai_larg_decat_iid_cu_corelatie(self):
        vals = [1.0, 1.0, 1.0, -1.0, -1.0, -1.0, 0.5, 0.5]
        iid = stats.cluster_ci(vals, list(range(len(vals))))
        clu = stats.cluster_ci(vals, [0, 0, 0, 1, 1, 1, 2, 2])
        self.assertGreater(clu["se"], iid["se"])

    def test_t_quantile(self):
        self.assertAlmostEqual(stats.t_quantile(0.975, 30), 2.042, delta=0.005)
        self.assertAlmostEqual(stats.t_quantile(0.975, 10), 2.228, delta=0.01)

    def test_mde(self):
        self.assertEqual(stats.mde_n(1.2), 503)
        self.assertAlmostEqual(stats.mde_effect(1.2, 503), 0.15, delta=0.001)

    def test_drawdown_pf(self):
        self.assertAlmostEqual(stats.max_drawdown([1, -2, 1, -1, 3]), 2.0)
        self.assertAlmostEqual(stats.profit_factor([2, -1, -1, 1]), 1.5)

    def test_purge_si_embargo(self):
        b = [0, 10 * DAY, 20 * DAY, 30 * DAY, 40 * DAY, 50 * DAY]
        tr = [{"entry_ts": int(9.9 * DAY), "exit_ts": int(10.1 * DAY)},   # traversează -> purge
              {"entry_ts": int(10.5 * DAY), "exit_ts": int(10.6 * DAY)},  # embargo
              {"entry_ts": int(11.5 * DAY), "exit_ts": int(11.6 * DAY)},  # fold 1
              {"entry_ts": 5 * DAY, "exit_ts": int(5.1 * DAY)}]           # fold 0
        folds, cnt = stats.assign_folds(tr, b)
        self.assertEqual(cnt, {"purged": 1, "embargoed": 1})
        self.assertEqual((len(folds[0]), len(folds[1])), (1, 1))

    def test_verdicte(self):
        ok = {"n": 600, "mean": 0.3, "ci_lo": 0.1}
        self.assertEqual(stats.decide(ok, 1.2, 503)["verdict"], "ACCEPTAT")
        self.assertEqual(stats.decide({"n": 600, "mean": 0.1, "ci_lo": -0.05}, 1.2, 503)["verdict"], "RESPINS")
        self.assertEqual(stats.decide({"n": 80, "mean": 0.5, "ci_lo": 0.2}, 1.2, 503)["verdict"], "SUB-POWERED")
        self.assertEqual(stats.decide({"n": 400, "mean": 0.5, "ci_lo": 0.2}, 1.2, 503)["verdict"], "SUB-POWERED")


class TestRulareUscata(unittest.TestCase):
    def test_entrypoint_sintetic_fara_retea(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            for f in ("PB2-mde.json", "PB2-backtest-results.md", "PB2-signal-log.csv"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            txt = open(os.path.join(d, "PB2-backtest-results.md")).read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", txt)
            self.assertLess(txt.index("## MDE"), txt.index("## Cifre OOS"))


if __name__ == "__main__":
    unittest.main()
