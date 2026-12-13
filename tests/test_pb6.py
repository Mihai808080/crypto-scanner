"""Teste backtest PB6: canale Donchian (fără bara curentă, egalitate ≠ breakout), filtru EMA200,
stop 2×ATR, ieșire pe canal la open-ul următor, poziție unică, anti-look-ahead prin trunchiere,
MDE pe serie tăiată = antrenarea din rularea completă, rulare uscată."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import features
from backtests.pb2 import stats
from backtests.pb3 import data as data3
from backtests.pb6 import report, run, signals, sim

H4 = signals.H4_MS
V20 = {"n_entry": 20, "n_exit": 10, "ema_filter": True}
V20_NOEMA = {"n_entry": 20, "n_exit": 10, "ema_filter": False}


def mk(rows, t0=0):
    return [{"t": t0 + i * H4, "o": r[0], "h": r[1], "l": r[2], "c": r[3], "v": 10.0, "tb": 5.0}
            for i, r in enumerate(rows)]


FLAT = (100.0, 100.5, 99.5, 100.0)


def flat(n=230):
    return [FLAT] * n


def go(rows, variant=V20, funding=None, start=0, end=None):
    bars = mk(rows)
    log, trades = sim.process("TST", bars, funding or [], variant, start, end)
    return bars, log, trades


class TestCanaleSiSemnale(unittest.TestCase):
    def test_canalul_exclude_bara_curenta(self):
        bars = mk(flat() + [(100, 110, 99, 105)])
        i = len(bars) - 1
        self.assertEqual(signals.channel_hi(bars, i, 20), 100.5)  # 110 al barei curente nu intră
        self.assertEqual(signals.channel_lo(bars, i, 20), 99.5)
        self.assertIsNone(signals.channel_hi(bars, 19, 20))  # <20 bare anterioare

    def test_breakout_long_si_short_strict(self):
        ev = lambda rows: signals.detect(mk(rows), 20, *signals.indicators(mk(rows)))  # noqa: E731
        self.assertEqual([e["dir"] for e in ev(flat() + [(100, 102, 100, 101)])], [1])
        self.assertEqual([e["dir"] for e in ev(flat() + [(100, 100, 98, 99)])], [-1])
        self.assertEqual(ev(flat() + [(100, 100.5, 100, 100.5)]), [])  # close == max20 → nu e breakout
        self.assertEqual(ev(flat() + [(100, 100, 99.5, 99.5)]), [])    # close == min20 → nu e breakout

    def test_fara_semnale_sub_min_bare(self):
        rows = flat(100) + [(100, 102, 100, 101)]
        bars = mk(rows)
        self.assertEqual(signals.detect(bars, 20, *signals.indicators(bars)), [])

    def test_ieșire_pe_canal_definitie(self):
        bars = mk(flat() + [(100, 100.2, 98, 98.5)])
        self.assertTrue(signals.exit_signal(bars, len(bars) - 1, 1, 10))   # long: close < min10
        self.assertFalse(signals.exit_signal(bars, len(bars) - 1, -1, 10))  # short: close nu > max10


class TestFiltruEma(unittest.TestCase):
    def rows_sub_ema(self):
        # 200 bare la 120, apoi 30 la 100: canalul de 20 bare e ~100, EMA200 rămâne ~115
        return [(120, 120.5, 119.5, 120)] * 200 + flat(30) + [(100, 102.5, 100, 102)]

    def test_long_sub_ema_e_respins_si_logat(self):
        bars, log, trades = go(self.rows_sub_ema())
        self.assertEqual(len(log), 1)
        self.assertFalse(log[0]["ema_ok"])
        self.assertIn("ema_filter", log[0]["reasons"])
        self.assertEqual(trades, [])
        self.assertLess(log[0]["close"], log[0]["ema"])

    def test_varianta_fara_filtru_il_tranzactioneaza(self):
        _, log, trades = go(self.rows_sub_ema() + [(102, 102.5, 101.8, 102.2)], variant=V20_NOEMA)
        self.assertEqual(len(trades), 1)
        self.assertNotIn("ema_filter", log[0]["reasons"])

    def test_short_peste_ema_e_respins(self):
        rows = [(80, 80.5, 79.5, 80)] * 200 + [(100, 100.5, 99.5, 100)] * 30 + [(100, 100, 97.5, 98)]
        _, log, trades = go(rows)
        self.assertIn("ema_filter", log[0]["reasons"])
        self.assertEqual(trades, [])


class TestTrade(unittest.TestCase):
    def long_setup(self, extra):
        return flat() + [(100, 102.2, 100, 102.0)] + extra  # semnal la bara 230

    def test_entry_open_urmator_si_stop_2atr(self):
        rows = self.long_setup([(102.5, 103, 102, 102.8), (102.8, 103, 100, 100.5)])
        bars, log, trades = go(rows)
        ema, atr = signals.indicators(bars)
        t = trades[0]
        self.assertEqual(t["entry"], 102.5)  # open-ul barei i+1, nu close-ul semnalului
        self.assertAlmostEqual(t["stop"], 102.5 - 2 * atr[230])
        self.assertAlmostEqual(t["sl_pct"], 2 * atr[230] / 102.5)
        self.assertEqual(t["sig_idx"], 230)

    def test_stop_intrabar_r_minus_1_si_costuri(self):
        bars0 = mk(self.long_setup([(102.5, 103, 102, 102.8)]))
        _, atr = signals.indicators(bars0)
        stop = 102.5 - 2 * atr[230]
        rows = self.long_setup([(102.5, 103, 102, 102.8), (102.8, 103, stop - 0.1, stop + 0.2)])
        _, _, trades = go(rows)
        t = trades[0]
        self.assertEqual(t["exit_reason"], "STOP")
        self.assertAlmostEqual(t["r_gross"], -1.0)
        self.assertAlmostEqual(t["fee_r"], 2 * 0.0005 / t["sl_pct"])
        self.assertAlmostEqual(t["slip_r"], 2 * 0.0002 / t["sl_pct"])
        self.assertAlmostEqual(t["r_net"], -1.0 - t["fee_r"] - t["slip_r"] + t["funding_r"])
        self.assertEqual(t["funding_r"], 0.0)

    def test_stop_castiga_fata_de_canal_pe_aceeasi_bara(self):
        bars0 = mk(self.long_setup([(102.5, 103, 102, 102.8)]))
        _, atr = signals.indicators(bars0)
        stop = 102.5 - 2 * atr[230]
        # bara atinge stopul ȘI închide sub canalul de 10 bare (99.5): stopul câștigă (ieșire la stop, aceeași bară)
        rows = self.long_setup([(102.5, 103, 102, 102.8), (102.8, 102.9, stop - 1, 97.0), (97, 98, 96, 97)])
        _, _, trades = go(rows)
        self.assertEqual(trades[0]["exit_reason"], "STOP")
        self.assertEqual(trades[0]["exit_idx"], 232)
        self.assertAlmostEqual(trades[0]["exit_px"], stop)

    def ramp(self):
        """Semnal la 230, intrare 231 la 102.5, urcare 10 bare cu minime crescătoare (min10 urcă)."""
        up = [(102.5 + k, 103.5 + k, 102 + k, 103.3 + k) for k in range(11)]  # bare 231..241
        return flat() + [(100, 102.2, 100, 102.0)] + up

    def test_iesire_pe_canal_la_open_urmator(self):
        # bara 242 închide sub min10 (103.0) fără să atingă stopul (~100.33) => ieșire la open-ul barei 243
        rows = self.ramp() + [(113, 113.2, 101, 102.5), (102.0, 102.5, 101.5, 102.2)]
        bars = mk(rows)
        _, atr = signals.indicators(bars)
        _, log, trades = go(rows)
        t = trades[0]
        self.assertEqual(t["exit_reason"], "CHANNEL")
        self.assertEqual(t["exit_idx"], 243)
        self.assertEqual(t["exit_px"], 102.0)  # open-ul barei următoare celei care a închis sub canal
        self.assertAlmostEqual(t["r_gross"], (102.0 - 102.5) / (2 * atr[230]))
        self.assertEqual(t["exit_ts"], 243 * H4)
        self.assertFalse(t["period_end"])

    def test_inchidere_sub_canal_fara_bara_urmatoare_e_period_end(self):
        rows = self.ramp() + [(113, 113.2, 101, 102.5)]
        _, _, trades = go(rows)
        self.assertEqual(trades[0]["exit_reason"], "PERIOD_END")
        self.assertTrue(trades[0]["period_end"])

    def wide(self, extra):
        W = (100, 101.5, 98.5, 100)
        return [W] * 230 + [(100, 104, 100, 103.5)] + extra  # semnal long la 230 (ATR ~3, stop sub canal)

    def test_semnal_contrar_cat_timp_pozitia_e_deschisa_apoi_reintrare(self):
        rows = self.wide([(103.5, 103.6, 98.0, 98.2),   # 231: close < min20 (short) și < min10 (ieșire), stop neatins
                          (98.0, 98.5, 97.5, 98.0),     # 232: ieșire executată la open 98.0
                          (98.0, 98.0, 96.0, 96.5),     # 233: semnal short, poziția e închisă => valid
                          (96.4, 96.8, 95.5, 96.0)])    # 234: bara de intrare a short-ului
        _, log, trades = go(rows)
        by_t = {r["t"] // H4: r for r in log}
        self.assertEqual(by_t[231]["dir"], -1)
        self.assertEqual(by_t[231]["reasons"], ["position_open"])  # contrar, dar ieșirea o face canalul
        self.assertEqual(trades[0]["exit_reason"], "CHANNEL")
        self.assertEqual(trades[0]["exit_idx"], 232)
        self.assertEqual(trades[0]["exit_px"], 98.0)
        self.assertEqual(by_t[233]["reasons"], [])
        self.assertEqual([t["dir"] for t in trades], [1, -1])
        self.assertEqual(trades[1]["entry"], 96.4)

    def test_semnal_pe_bara_stopului_este_valid(self):
        bars0 = mk(self.long_setup([(102.5, 103, 102, 102.8)]))
        _, atr = signals.indicators(bars0)
        stop = 102.5 - 2 * atr[230]
        # bara 232: atinge stopul (long închis intrabar) și închide sub min20 => semnal short valid, intrare la open 233
        rows = self.long_setup([(102.5, 103, 102, 102.8), (102.8, 103, stop - 3, stop - 2.5), (stop - 2.5, stop - 2, stop - 4, stop - 3)])
        _, log, trades = go(rows, variant=V20_NOEMA)
        self.assertEqual([t["dir"] for t in trades], [1, -1])
        self.assertEqual(trades[0]["exit_reason"], "STOP")
        self.assertEqual(trades[1]["entry_ts"], 233 * H4)

    def test_stop_prea_strans_si_cost(self):
        rows = [(100, 100.02, 99.98, 100)] * 230 + [(100, 100.05, 100, 100.04)]  # ATR mic => sl_pct ~0,08%
        _, log, trades = go(rows + [(100.04, 100.05, 100.0, 100.04)])
        self.assertEqual(trades, [])
        self.assertIn("stop_too_tight", log[0]["reasons"])
        self.assertIn("cost", log[0]["reasons"])

    def test_no_entry_bar_la_ultima_bara(self):
        _, log, trades = go(flat() + [(100, 102.2, 100, 102.0)])
        self.assertEqual(trades, [])
        self.assertEqual(log[0]["reasons"], ["no_entry_bar"])

    def test_period_end_la_ultimul_close(self):
        rows = self.long_setup([(102.5, 103, 102.2, 102.9), (102.9, 104, 102.8, 103.7)])
        bars, _, trades = go(rows)
        t = trades[0]
        self.assertTrue(t["period_end"])
        self.assertEqual(t["exit_reason"], "PERIOD_END")
        self.assertEqual(t["exit_px"], bars[-1]["c"])
        self.assertEqual(t["exit_ts"], bars[-1]["t"] + H4)

    def test_funding_real_in_fereastra(self):
        bars0 = mk(self.long_setup([(102.5, 103, 102, 102.8)]))
        _, atr = signals.indicators(bars0)
        stop = 102.5 - 2 * atr[230]
        rows = self.long_setup([(102.5, 103, 102, 102.8), (102.8, 103, stop - 0.1, stop + 0.2)])
        fund = [{"settleTime": 0, "fundingRate": 0.0}, {"settleTime": 231 * H4 + 1000, "fundingRate": 0.0004}]
        _, _, trades = go(rows, funding=fund)
        t = trades[0]
        self.assertFalse(t["funding_est"])
        self.assertAlmostEqual(t["funding_r"], -0.0004 / t["sl_pct"])  # long plătește funding pozitiv

    def test_fereastra_de_evaluare(self):
        rows = self.long_setup([(102.5, 103, 102, 102.8)])
        _, log, _ = go(rows, start=232 * H4)  # semnalele de la barele 230/231 sunt încălzire
        self.assertEqual(log, [])
        _, log, _ = go(rows, end=230 * H4)  # semnalul e la/după capătul ferestrei
        self.assertEqual(log, [])


class TestAntiLookAhead(unittest.TestCase):
    def series(self, n=900, seed=5):
        b15 = data3.synthetic_bars(n * 16, seed=seed)
        return data3.aggregate_4h(b15)[:n]

    def test_indicatori_si_canale_cauzale(self):
        full = self.series()
        T = 640
        trunc = full[:T]
        ef, af = signals.indicators(full)
        et, at = signals.indicators(trunc)
        self.assertEqual(ef[:T], et)
        self.assertEqual(af[:T], at)
        for i in range(T):
            for n in (10, 20, 55):
                self.assertEqual(signals.channel_hi(full, i, n), signals.channel_hi(trunc, i, n))
                self.assertEqual(signals.channel_lo(full, i, n), signals.channel_lo(trunc, i, n))

    def test_semnale_pe_serie_trunchiata_egale_cu_cele_complete(self):
        full = self.series()
        for n_entry in (20, 55):
            evf = signals.detect(full, n_entry, *signals.indicators(full))
            for T in (400, 640, 777):
                trunc = full[:T]
                evt = signals.detect(trunc, n_entry, *signals.indicators(trunc))
                self.assertEqual([e for e in evf if e["i"] < T], evt)
        self.assertTrue(evf)  # testul nu e gol

    def test_iesirea_pe_canal_cauzala(self):
        full = self.series()
        T = 500
        for j in range(T):
            for d in (1, -1):
                self.assertEqual(signals.exit_signal(full, j, d, 10), signals.exit_signal(full[:T], j, d, 10))

    def test_jurnal_trunchiat_e_prefix_al_jurnalului_complet(self):
        full = self.series()
        T = 700
        for cfg in (V20, V20_NOEMA):
            lf, _ = sim.process("S", full, [], cfg, 0)
            lt, _ = sim.process("S", full[:T], [], cfg, 0)
            keep = [(r["t"], r["dir"], r["close"], r["ema"], r["atr"], r["ema_ok"]) for r in lf if r["t"] < full[T - 1]["t"]]
            got = [(r["t"], r["dir"], r["close"], r["ema"], r["atr"], r["ema_ok"]) for r in lt if r["t"] < full[T - 1]["t"]]
            self.assertEqual(keep, got)


class TestMdeSiOos(unittest.TestCase):
    def test_antrenarea_pe_serie_taiata_reproduce_rularea_completa(self):
        ds, start, end = run.load_synthetic()
        bounds = stats.fold_bounds(start, end)
        trunc = run.simulate(ds, start, bounds[1], truncate_ms=bounds[1])
        full = run.simulate(ds, start, None)
        for v in run.VARIANTS:
            n_t = len(stats.assign_folds(trunc[v]["trades"], bounds)[0][0])
            n_f = len(stats.assign_folds(full[v]["trades"], bounds)[0][0])
            self.assertEqual(n_t, n_f, v)
            self.assertGreater(n_f, 0)

    def test_etapa_mde_nu_vede_bare_oos(self):
        ds, start, end = run.load_synthetic()
        bounds = stats.fold_bounds(start, end)
        res = run.simulate(ds, start, bounds[1], truncate_ms=bounds[1])
        for v, r in res.items():
            for t in r["trades"]:
                self.assertLessEqual(t["exit_ts"], bounds[1])
                self.assertFalse(t["period_end"])

    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d])
            self.assertIn("PB6-mde.json", str(cm.exception))

    def test_variante_si_contor_declarate(self):
        self.assertEqual(list(run.VARIANTS), ["main", "a_noema", "b_55_20"])
        self.assertEqual((run.VARIANTS["main"]["n_entry"], run.VARIANTS["main"]["n_exit"]), (20, 10))
        self.assertFalse(run.VARIANTS["a_noema"]["ema_filter"])
        self.assertEqual((run.VARIANTS["b_55_20"]["n_entry"], run.VARIANTS["b_55_20"]["n_exit"]), (55, 20))
        self.assertTrue(run.VARIANTS["b_55_20"]["ema_filter"])
        self.assertEqual(run.TOTAL_VARIANTS_PROJECT, 15)
        self.assertEqual(len(run.SYMBOLS), 12)

    def test_concentrare_top5(self):
        tr = [{"r_net": x} for x in (10, 5, 3, 2, 1, 0.5, -1, -2)]
        c = report.concentration(tr)
        self.assertAlmostEqual(c["sum"], 18.5)
        self.assertAlmostEqual(c["top"], 21.0)
        self.assertAlmostEqual(c["share"], 21.0 / 18.5)
        self.assertAlmostEqual(c["mean_ex_top"], (0.5 - 1 - 2) / 3)
        self.assertIsNone(report.concentration([{"r_net": -1}, {"r_net": 0.5}])["share"])  # ΣR<=0

    def test_rulare_uscata(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            for f in ("PB6-mde.json", "PB6-backtest-results.md", "PB6-signal-log.csv"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            md = open(os.path.join(d, "PB6-backtest-results.md")).read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", md)
            self.assertIn("Ponderea top-5", md)


if __name__ == "__main__":
    unittest.main()
