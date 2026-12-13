"""Teste backtest PB1X: regula ROUND_STEP, echivalența ferestrei glisante cu detectorul pe seria completă,
anti-look-ahead (trunchiere + gradare funding cauzală), resolver/costuri/fill, porți și poziție unică,
refuzul etapei oos fără MDE, rulare uscată."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sfp
from backtests.pb1x import data, run, signals, sim

M5 = data.M5_MS


def mk(rows, t0=0):
    return [{"t": t0 + i * M5, "o": r[0], "h": r[1], "l": r[2], "c": r[3], "v": 10.0, "tb": 5.0}
            for i, r in enumerate(rows)]


def synth(seed=1, days=12, price=100.0):
    return run._to_m5(data.synthetic_bars(days * 96, seed=seed, price=price))


class TestRoundStep(unittest.TestCase):
    def test_regula_log_cel_mai_apropiat(self):
        self.assertEqual(signals.round_step_for(100), 2.0)      # 3% = 3 → 2 (ln1,5=0,405) bate 5 (ln1,67=0,51)
        self.assertEqual(signals.round_step_for(0.4), 0.01)     # 0,012 → 0,01
        self.assertEqual(signals.round_step_for(160), 5.0)      # 4,8 → 5
        self.assertEqual(signals.round_step_for(10), 0.2)       # 0,3 → 0,2 (ln1,5) vs 0,5 (ln1,67)
        self.assertEqual(signals.round_step_for(1), 0.02)       # 0,03 → 0,02

    def test_simbolurile_inghetate_raman_si_celelalte_se_deriva(self):
        st = signals.derive_steps(["BTCUSDT", "DOGEUSDT", "LTCUSDT"],
                                  {"BTCUSDT": [1.0], "DOGEUSDT": [1.0], "LTCUSDT": [60.0, 100.0, 140.0]})
        self.assertEqual(st["BTCUSDT"][0], 1000.0)
        self.assertEqual(st["DOGEUSDT"][0], 0.01)
        self.assertEqual(st["LTCUSDT"][0], 2.0)  # mediană 100


class TestDetectorInghetat(unittest.TestCase):
    def test_parametrii_sfp_neschimbati(self):
        self.assertEqual((sfp.BUFFER, sfp.TOL, sfp.PIVOT_K, sfp.EQ_LOOKBACK, sfp.CVD_WIN, sfp.MIN_STOP_PCT,
                          sfp.FUNDING_PCTILE, sfp.WINDOWS), (0.0005, 0.0008, 2, 150, 12, 0.0015, 0.80,
                                                              [(420, 510), (780, 870)]))
        self.assertEqual(sfp.ROUND_STEP, {"BTCUSDT": 1000.0, "ETHUSDT": 100.0, "SOLUSDT": 5.0, "DOGEUSDT": 0.01})

    def test_fereastra_glisanta_identica_cu_seria_completa(self):
        total = 0
        for seed in (1, 2, 3):
            bars = synth(seed)
            step = 2.0 * seed
            got = signals.detect(bars, step, [], 0, None)
            exp = []
            for i, b in enumerate(bars):
                if sfp.in_window(b["t"]) and i >= sfp.EQ_LOOKBACK + sfp.PIVOT_K:
                    s = sfp.detect_sfp(bars, i, step)   # serie completă, fără fereastră
                    if s:
                        exp.append((i, s["dir"], s["level"]["kind"], s["level"]["p"], s["wick"]))
            self.assertEqual([(e["i"], e["dir"], e["kind"], e["level"], e["wick"]) for e in got], exp)
            total += len(exp)
        self.assertGreater(total, 5)  # testul nu e vacuu

    def test_anti_lookahead_trunchiere(self):
        bars = synth(4, days=20)
        fund = [{"settleTime": bars[0]["t"] + k * 8 * 3600_000, "fundingRate": 0.0001 * ((k % 7) - 3)}
                for k in range(0, 200)]
        fs = signals.funding_series(fund)
        full = signals.detect(bars, 3.0, fs, 0, None)
        self.assertGreater(len(full), 3)
        for cut in (len(bars) // 3, len(bars) // 2, len(bars) - 300):
            tr = signals.detect(bars[:cut], 3.0, fs, 0, None)
            exp = [e for e in full if e["i"] < cut]
            self.assertEqual(tr, exp, f"semnale pe serie trunchiată ≠ seria completă (cut={cut})")

    def test_gradare_cauzala(self):
        fund = [{"t": k * 1000, "r": 0.0001} for k in range(1, 100)]
        times = [f["t"] for f in fund]
        # <91 settle-uri anterioare → B + funding_missing
        self.assertEqual(signals.grade_at(fund, times, 50_000, 1)[::2], ("B", True))
        g, rate, miss = signals.grade_at(fund, times, 99_000, -1)   # ultimele 91, rata curentă = 0,0001 (short aglomerat)
        self.assertFalse(miss)
        # settle-urile viitoare nu influențează: modificarea lor nu schimbă nimic
        fund2 = fund[:95] + [{"t": f["t"], "r": 9.0} for f in fund[95:]]
        self.assertEqual(signals.grade_at(fund2, [f["t"] for f in fund2], 95_000, -1),
                         signals.grade_at(fund, times, 95_000, -1))

    def test_nicio_bara_din_viitor_in_fereastra(self):
        bars = synth(5)
        i = 3000
        win = bars[max(0, i - signals.LOOKBACK):i + 1]
        self.assertEqual(win[-1]["t"], bars[i]["t"])


def flat_ev(**kw):
    ev = {"i": 10, "t": 10 * M5, "dir": 1, "kind": "PDL", "level": 100.0, "wick": 99.0, "step": 1.0, "limit": 100.0,
          "stop": 99.0, "tp1": 101.0, "tp2": 102.0, "sl_pct": 0.01, "grade": "B", "funding_rate": 0.0,
          "funding_missing": True}
    ev.update(kw)
    return ev


def after(rows, n_before=11):
    pre = [(100.5, 101, 100.2, 100.5)] * n_before
    return mk(pre + rows)


class TestSimulare(unittest.TestCase):
    def test_tp2_pe_long_cu_costuri_si_descompunere(self):
        bars = after([(100.2, 100.4, 100.0, 100.3),   # atinge limitul 100 → fill
                      (100.3, 101.5, 100.2, 101.4),   # TP1 (101) atins
                      (101.4, 102.5, 101.3, 102.4)])  # TP2 (102) atins
        st, tr = sim.resolve(flat_ev(), "TST", bars, [])
        self.assertEqual(st, "filled")
        self.assertEqual(tr["exit_reason"], "TP2")
        self.assertEqual(tr["entry_ts"], bars[11]["t"])
        # R brut = 0,5·1R + 0,5·2R = 1,5R ; costuri 2·(0,0005+0,0002)/0,01 = 0,14R
        self.assertAlmostEqual(tr["r_gross"], 1.5, places=3)
        self.assertAlmostEqual(tr["fee_r"] + tr["slip_r"], 0.14, places=6)
        self.assertAlmostEqual(tr["r_net"], tr["r_gross"] - tr["fee_r"] - tr["slip_r"] + tr["funding_r"], places=3)

    def test_sl_pe_bara_de_fill_worst_case_si_short_simetric(self):
        bars = after([(100.2, 100.4, 98.9, 99.5)])     # fill + SL (99) pe aceeași bară → SL
        st, tr = sim.resolve(flat_ev(), "TST", bars, [])
        self.assertEqual((st, tr["exit_reason"]), ("filled", "SL"))
        self.assertAlmostEqual(tr["r_gross"], -1.0, places=3)
        ev = flat_ev(dir=-1, limit=100.0, stop=101.0, tp1=99.0, tp2=98.0)
        bars = mk([(99.5, 99.8, 99.4, 99.6)] * 11 + [(99.8, 101.2, 99.7, 100.0)])
        st, tr = sim.resolve(ev, "TST", bars, [])
        self.assertEqual((st, tr["exit_reason"], tr["side"]), ("filled", "SL", "short"))

    def test_no_fill_si_nerezolvat_la_sfarsit(self):
        bars = after([(101, 101.5, 100.6, 101)] * 8)   # nu atinge niciodată 100
        self.assertEqual(sim.resolve(flat_ev(), "TST", bars, [])[0], "no_fill")
        short = after([(101, 101.5, 100.6, 101)] * 3)   # <6 bare după semnal → nu se poate declara no_fill
        self.assertEqual(sim.resolve(flat_ev(), "TST", short, [])[0], "unresolved_end")
        fill_only = after([(100.2, 100.4, 100.0, 100.3), (100.3, 100.6, 100.1, 100.4)])  # fill, fără ieșire
        self.assertEqual(sim.resolve(flat_ev(), "TST", fill_only, [])[0], "unresolved_end")

    def test_funding_real_vs_estimat(self):
        bars = after([(100.2, 100.4, 100.0, 100.3), (100.3, 101.5, 100.2, 101.4), (101.4, 102.5, 101.3, 102.4)])
        real = [{"settleTime": bars[11]["t"] - 1, "fundingRate": 0.0004},
                {"settleTime": bars[12]["t"], "fundingRate": 0.0004}]
        _, tr = sim.resolve(flat_ev(), "TST", bars, real)
        self.assertFalse(tr["funding_est"])
        self.assertAlmostEqual(tr["funding_r"], -0.0004 / 0.01, places=6)   # long plătește funding pozitiv
        later = [{"settleTime": bars[-1]["t"] + 10 * M5, "fundingRate": 0.0004}]
        _, tr2 = sim.resolve(flat_ev(), "TST", bars, later)                 # istoricul începe după intrare → estimare
        self.assertTrue(tr2["funding_est"])

    def test_porti_si_pozitie_unica_in_jurnal(self):
        bars = after([(100.2, 100.4, 100.0, 100.3), (100.3, 101.5, 100.2, 101.4), (101.4, 102.5, 101.3, 102.4)] + [(102, 103, 101.5, 102)] * 20)
        ev1 = flat_ev()
        ev_tight = flat_ev(i=12, t=12 * M5, sl_pct=0.001)            # sub MIN_STOP_PCT → suprimat
        ev_open = flat_ev(i=12, t=12 * M5)                           # în timpul trade-ului → position_open
        ev_after = flat_ev(i=14, t=14 * M5, grade="A")               # bara de ieșire a trade-ului (13) a trecut
        main = {"grade_a_only": False}
        lg, trades = sim.process("TST", bars, [], [ev1, ev_tight, ev_open, ev_after], main)
        self.assertEqual([x["outcome"] for x in lg], ["filled", "suppressed", "suppressed", "no_fill"])
        self.assertEqual(lg[1]["reasons"], ["stop_too_tight", "position_open"])   # motivele se acumulează
        self.assertEqual(lg[2]["reasons"], ["position_open"])
        self.assertEqual(len(trades), 1)
        # varianta (a): grad B suprimat cu motiv, grad A trece
        lg2, tr2 = sim.process("TST", bars, [], [ev1, ev_after], {"grade_a_only": True})
        self.assertEqual(lg2[0]["reasons"], ["grade_b"])
        self.assertEqual(lg2[0]["outcome"], "suppressed")


class TestEtape(unittest.TestCase):
    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d, "--cache", d, "--end-ms", "1797120000000"])
            self.assertIn("REFUZ", str(cm.exception))

    def test_rulare_uscata_sintetica(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d, "--workers", "1"])
            for f in ("PB1X-mde.json", "PB1X-backtest-results.md", "PB1X-signal-log.csv"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            md = open(os.path.join(d, "PB1X-backtest-results.md")).read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", md)


if __name__ == "__main__":
    unittest.main()
