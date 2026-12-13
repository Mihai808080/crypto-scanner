"""Teste backtest PB4: percentila ATR, contextul de compresie, detectorul de breakout (scenarii
făcute de mână), porți/rezolvare trade, anti-look-ahead prin trunchiere, rulare uscată."""

import math
import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import features
from backtests.pb2 import stats
from backtests.pb3 import data
from backtests.pb4 import run, signals, sim

M15 = data.M15_MS
H4 = signals.H4_MS


def mk(rows, t0=0, v=10.0, tb=5.0):
    """rows: (o, h, l, c) sau (o, h, l, c, v, tb)."""
    out = []
    for i, r in enumerate(rows):
        o, h, l, c = r[:4]
        out.append({"t": t0 + i * M15, "o": o, "h": h, "l": l, "c": c,
                    "v": r[4] if len(r) > 4 else v, "tb": r[5] if len(r) > 5 else tb})
    return out


def ctx_one(active=True, sustained=True, reset=False, hi=110.0, lo=100.0):
    return [{"pct": 10.0, "reset": reset, "sustained": sustained, "active": active, "adx": 15.0,
             "hi": hi, "lo": lo, "mid": (hi + lo) / 2, "atr": 3.0, "t_close": 0}]


def detect(rows, ctxs=None, atr=0.5, k15=None):
    bars = mk(rows)
    ctxs = ctxs or ctx_one()
    k15 = k15 or [0] * len(bars)
    return signals.detect(bars, k15, ctxs, [atr] * len(bars))


FLAT = (105, 105.2, 104.8, 105, 10.0, 5.0)


def pre(n=60):
    """Istoric plat (volum 10) ca să existe 48 de bare pentru mediană și 12 pentru CVD."""
    return [FLAT] * n


class TestPercentila(unittest.TestCase):
    def test_definitie_si_none_la_inceput(self):
        vals = [float(x) for x in range(1, 11)]  # 1..10
        p = signals.atr_percentile(vals, window=5)
        self.assertEqual(p[:4], [None] * 4)
        self.assertAlmostEqual(p[4], 100.0)  # 5 e cel mai mare din {1..5}
        dec = [5.0, 4.0, 3.0, 2.0, 1.0]
        self.assertAlmostEqual(signals.atr_percentile(dec, window=5)[4], 20.0)  # doar el însuși <= 1

    def test_include_curentul_si_egalitatile(self):
        self.assertAlmostEqual(signals.atr_percentile([2.0] * 5, window=5)[4], 100.0)

    def test_cauzala_trunchiere(self):
        rnd = random.Random(4)
        vals = [rnd.random() for _ in range(500)]
        full = signals.atr_percentile(vals)
        for T in (180, 250, 499):
            self.assertEqual(signals.atr_percentile(vals[:T]), full[:T])


def b4_vol_series(n_high=200, n_low=12, hi_rng=4.0, lo_rng=0.2, osc=True):
    """Bare 4h: volatilitate mare apoi compresie; close oscilează (ADX mic)."""
    bars = []
    for i in range(n_high + n_low):
        rng = hi_rng if i < n_high else lo_rng
        c = 100 + (0.1 if i % 2 else -0.1) * (1 if osc else 0)
        bars.append({"t": i * H4, "o": c, "h": c + rng, "l": c - rng, "c": c, "v": 1.0, "tb": 0.5})
    return bars


class TestContextCompresie(unittest.TestCase):
    def test_compresie_sustinuta_activa_cu_cutie(self):
        b4 = b4_vol_series()
        ctx = signals.compression_context(b4, 20.0)
        # chiar la prima bară joasă ATR scade doar treptat (Wilder) -> percentila coboară, apoi se susține
        last = ctx[-1]
        self.assertLessEqual(last["pct"], 20.0)
        self.assertTrue(last["sustained"])
        self.assertTrue(last["active"])
        box = b4[-12:]
        self.assertEqual(last["hi"], max(x["h"] for x in box))
        self.assertEqual(last["lo"], min(x["l"] for x in box))
        self.assertAlmostEqual(last["mid"], (last["hi"] + last["lo"]) / 2)

    def test_sustinut_cere_6_bare_consecutive(self):
        b4 = b4_vol_series(n_low=40)
        ctx = signals.compression_context(b4, 20.0)
        for i, c in enumerate(ctx):
            if c["sustained"]:
                self.assertTrue(all(ctx[j]["pct"] is not None and ctx[j]["pct"] <= 20.0 for j in range(i - 5, i + 1)))
        self.assertTrue(any(c["sustained"] for c in ctx))
        self.assertFalse(any(c["sustained"] for c in ctx[:179]))  # nu există percentilă înainte de 180 bare

    def test_adx_blocheaza_activarea(self):
        # trend puternic cu volatilitate în scădere: compresie dar ADX >= 25
        bars = []
        p = 100.0
        for i in range(260):
            rng = 4.0 if i < 200 else 0.2
            o = p
            p = p + 1.0
            bars.append({"t": i * H4, "o": o, "h": p + rng, "l": o - rng, "c": p, "v": 1.0, "tb": 0.5})
        ctx = signals.compression_context(bars, 20.0)
        self.assertTrue(any(c["sustained"] and c["adx"] >= 25 and not c["active"] for c in ctx))

    def test_prag_10_mai_strict(self):
        b4 = b4_vol_series(n_low=30)
        c20 = signals.compression_context(b4, 20.0)
        c10 = signals.compression_context(b4, 10.0)
        for a, b in zip(c20, c10):
            if b["sustained"]:
                self.assertTrue(a["sustained"])  # ≤10% implică ≤20%
        self.assertGreaterEqual(sum(c["sustained"] for c in c20), sum(c["sustained"] for c in c10))

    def test_resetare_cand_percentila_depaseste_pragul(self):
        b4 = b4_vol_series(n_low=30)
        b4 += [dict(b, t=(len(b4) + j) * H4) for j, b in enumerate(b4_vol_series(n_high=40, n_low=0))]  # revenire vol mare
        ctx = signals.compression_context(b4, 20.0)
        self.assertTrue(any(c["reset"] for c in ctx[-40:]))
        self.assertFalse(ctx[-1]["sustained"])


class TestDetector(unittest.TestCase):
    def test_breakout_long_pragul_0_1_atr(self):
        rows = pre() + [(105, 110.04, 104.9, 110.04)]   # 110 + 0,1×0,5 = 110,05 -> sub prag
        self.assertEqual(detect(rows)[0], [])
        rows = pre() + [(105, 110.2, 104.9, 110.06, 25.0, 9.0)]
        ev, eps = detect(rows)
        self.assertEqual([(e["i"], e["dir"]) for e in ev], [(60, 1)])
        self.assertEqual((ev[0]["hi"], ev[0]["lo"], ev[0]["mid"]), (110.0, 100.0, 105.0))
        self.assertEqual(len(eps), 1)
        self.assertTrue(eps[0]["fired"])

    def test_breakout_short(self):
        ev, _ = detect(pre() + [(105, 105.1, 99.0, 99.9, 25.0, 1.0)])
        self.assertEqual([(e["i"], e["dir"]) for e in ev], [(60, -1)])

    def test_un_singur_breakout_per_episod(self):
        out = (105, 111.0, 104.9, 110.5, 25.0, 9.0)
        ev, eps = detect(pre() + [out, out, out])
        self.assertEqual(len(ev), 1)
        self.assertEqual(len(eps), 1)

    def test_rearmare_dupa_resetare_si_formare_noua(self):
        out = (105, 111.0, 104.9, 110.5, 25.0, 9.0)
        rows = pre() + [out, FLAT, out, FLAT, out]
        ctxs = [ctx_one()[0], ctx_one(sustained=False, active=False, reset=True)[0], ctx_one()[0]]
        k15 = [0] * 61 + [1, 1] + [2, 2, 2]  # episod 1 cu breakout (i=60); resetare la k=1; episod nou la k=2
        k15 = k15[:len(rows)]
        ev, eps = detect(rows, ctxs, k15=k15)
        self.assertEqual([e["i"] for e in ev], [60, 64])
        self.assertEqual(len(eps), 2)
        self.assertIsNotNone(eps[0]["t_end"])

    def test_fara_reset_nu_rearmeaza_chiar_cu_compresie_activa(self):
        out = (105, 111.0, 104.9, 110.5, 25.0, 9.0)
        rows = pre() + [out, FLAT, out]
        ctxs = [ctx_one()[0], ctx_one()[0]]  # k=1 tot în compresie, fără reset
        ev, _ = detect(rows, ctxs, k15=[0] * 61 + [1, 1])
        self.assertEqual(len(ev), 1)

    def test_adx_inactiv_nu_genereaza_si_nu_reseteaza(self):
        out = (105, 111.0, 104.9, 110.5, 25.0, 9.0)
        rows = pre() + [out]
        self.assertEqual(detect(rows, ctx_one(active=False))[0], [])
        # episod rămâne deschis cât ADX>=25; când devine activ, breakout-ul se detectează
        rows = pre() + [FLAT, out]
        ctxs = [ctx_one(active=False)[0], ctx_one()[0]]
        ev, eps = detect(rows, ctxs, k15=[0] * 61 + [1])
        self.assertEqual([e["i"] for e in ev], [61])
        self.assertEqual(len(eps), 1)

    def test_episod_fara_breakout_si_deschis(self):
        ev, eps = detect(pre() + [FLAT])
        self.assertEqual(ev, [])
        self.assertEqual(len(eps), 1)
        self.assertFalse(eps[0]["fired"])
        self.assertIsNone(eps[0]["t_end"])

    def test_mediana_volum_exclude_bara_curenta(self):
        rows = pre() + [(105, 111.0, 104.9, 110.5, 15.0, 9.0)]
        ev, _ = detect(rows)
        self.assertAlmostEqual(ev[0]["vol_med"], 10.0)     # mediana celor 48 anterioare
        self.assertAlmostEqual(ev[0]["vol_ratio"], 1.5)    # exact 1,5× -> trece pragul (>=)
        rows2 = [(105, 105.2, 104.8, 105, 10.0 if j % 2 else 1.0, 5.0) for j in range(60)]
        rows2 += [(105, 111.0, 104.9, 110.5, 1000.0, 9.0)]
        self.assertLess(detect(rows2)[0][0]["vol_med"], 10.0)  # bara uriașă nu intră în mediană

    def test_cvd_pe_12_bare_inclusiv_breakout(self):
        rows = [(105, 105.2, 104.8, 105, 10.0, 5.0)] * 55 + [(105, 105.2, 104.8, 105, 10.0, 3.0)] * 5
        rows += [(105, 111.0, 104.9, 110.5, 10.0, 10.0)]
        ev, _ = detect(rows)
        # 6 bare neutre (tb=5, delta 0) + 5 bare cu delta -4 + bara de breakout delta +10
        self.assertAlmostEqual(ev[0]["cvd_delta"], 5 * (2 * 3 - 10) + (2 * 10 - 10))

    def test_cvd_lipsa_cand_tb_none(self):
        rows = pre() + [(105, 111.0, 104.9, 110.5, 25.0, None)]
        self.assertIsNone(detect(rows)[0][0]["cvd_delta"])


CFG = {"cvd": True, "thr": 20.0}


def ev_row(d=1, i=0, mid=105.0, vr=2.0, cvd=5.0, hi=110.0, lo=100.0, t=None):
    return {"i": i, "t": i * M15 if t is None else t, "dir": d, "side": "up" if d == 1 else "down",
            "hi": hi, "lo": lo, "mid": mid, "atr4": 3.0, "atr15": 0.5, "close": 110.5, "adx4": 15.0,
            "pct4": 10.0, "vol_ratio": vr, "vol_med": 10.0, "cvd_delta": cvd, "ep_t_start": 0}


def long_bars(extra):
    """Bara 0 = semnal; bara 1 = intrare la 110,0 (stop 105 => R=5, TP1 117,5, TP2 125)."""
    return mk([(110.0, 110.5, 109.8, 110.4), (110.0, 110.5, 109.5, 110.0)] + extra)


class TestSim(unittest.TestCase):
    def test_tp1_apoi_tp2_long(self):
        bars = long_bars([(110, 118.0, 109.9, 117.0), (117, 125.5, 116.0, 125.0)])
        log, tr = sim.process_events("X", bars, [ev_row(i=0, mid=105.0)], [], CFG, 0)
        self.assertEqual(len(tr), 1)
        t = tr[0]
        self.assertEqual(t["exit_reason"], "TP2")
        self.assertAlmostEqual(t["tp1"], 117.5)
        self.assertAlmostEqual(t["tp2"], 125.0)
        self.assertAlmostEqual(t["r_gross"], 0.5 * 1.5 + 0.5 * 3.0, places=6)
        self.assertAlmostEqual(t["fee_r"], 2 * 0.0005 / (5 / 110.0))

    def test_short_oglindit(self):
        bars = mk([(100.0, 100.2, 99.5, 99.6), (100.0, 100.4, 99.6, 100.0), (100, 100.1, 92.0, 92.5),
                   (92.5, 100.2, 92.4, 100.0)])
        _, tr = sim.process_events("X", bars, [ev_row(d=-1, i=0, mid=105.0, cvd=-5.0)], [], CFG, 0)
        self.assertAlmostEqual(tr[0]["tp1"], 100 - 1.5 * 5)
        self.assertAlmostEqual(tr[0]["tp2"], 100 - 3 * 5)
        self.assertTrue(tr[0]["tp1_hit"])
        self.assertEqual(tr[0]["exit_reason"], "BE")
        self.assertAlmostEqual(tr[0]["r_gross"], 0.5 * 1.5, places=6)

    def test_sl_si_tp1_pe_aceeasi_bara_sl_castiga(self):
        bars = long_bars([(110, 118.0, 104.0, 110.0)])
        _, tr = sim.process_events("X", bars, [ev_row(i=0)], [], CFG, 0)
        self.assertEqual(tr[0]["exit_reason"], "SL")
        self.assertFalse(tr[0]["tp1_hit"])
        self.assertAlmostEqual(tr[0]["r_gross"], -1.0)

    def test_tp1_apoi_be_de_la_bara_urmatoare(self):
        bars = long_bars([(110, 118.0, 109.9, 117.0), (117, 117.5, 109.0, 110.0)])
        _, tr = sim.process_events("X", bars, [ev_row(i=0)], [], CFG, 0)
        self.assertEqual(tr[0]["exit_reason"], "BE")
        self.assertAlmostEqual(tr[0]["r_gross"], 0.5 * 1.5, places=6)

    def test_time_stop_32_bare(self):
        rows = [(110, 110.5, 109.5, 110.0)] * 60
        bars = mk([(110.0, 110.5, 109.8, 110.4)] + rows)
        _, tr = sim.process_events("X", bars, [ev_row(i=0)], [], CFG, 0)
        self.assertEqual(tr[0]["exit_reason"], "TIME")
        self.assertEqual(tr[0]["exit_idx"] - 1 + 1, 32)  # intrare la bara 1, a 32-a bară = indicele 32

    def test_porti_de_confirmare_si_motive(self):
        bars = long_bars([(110, 110.2, 109.9, 110.0)] * 5)
        log, tr = sim.process_events("X", bars, [ev_row(vr=1.49)], [], CFG, 0)
        self.assertEqual((tr, log[0]["reasons"]), ([], ["volume"]))
        log, _ = sim.process_events("X", bars, [ev_row(vr=None)], [], CFG, 0)
        self.assertIn("volume", log[0]["reasons"])
        log, _ = sim.process_events("X", bars, [ev_row(cvd=-1.0)], [], CFG, 0)
        self.assertEqual(log[0]["reasons"], ["cvd_contra"])
        log, _ = sim.process_events("X", bars, [ev_row(cvd=None)], [], CFG, 0)
        self.assertEqual(log[0]["reasons"], ["cvd_missing"])
        bars = long_bars([(110, 110.2, 109.9, 110.0)] * 40)
        log, tr = sim.process_events("X", bars, [ev_row(cvd=-1.0)], [], dict(CFG, cvd=False), 0)  # varianta (a)
        self.assertEqual(len(tr), 1)
        self.assertFalse(log[0]["reasons"])

    def test_stop_prea_strans_si_cost(self):
        bars = long_bars([(110, 110.2, 109.9, 110.0)] * 5)
        log, tr = sim.process_events("X", bars, [ev_row(mid=109.9)], [], CFG, 0)  # risc 0,09%
        self.assertEqual(tr, [])
        self.assertIn("stop_too_tight", log[0]["reasons"])
        self.assertIn("cost", log[0]["reasons"])
        # risc 0,3% (>0,15%) dar cost_R = 0,0012/0,003 = 0,4 > 0,25 -> doar costul suprimă
        log, tr = sim.process_events("X", bars, [ev_row(mid=109.67)], [], CFG, 0)
        self.assertEqual(log[0]["reasons"], ["cost"])
        self.assertAlmostEqual(log[0]["cost_r"], 0.0012 / (0.33 / 110.0), places=6)

    def test_risc_invalid_cand_open_depaseste_stopul(self):
        bars = mk([(110.0, 110.5, 109.8, 110.4), (104.0, 104.5, 103.5, 104.0), (104, 104.5, 103, 104)])
        log, tr = sim.process_events("X", bars, [ev_row(i=0, mid=105.0)], [], CFG, 0)  # long, open sub stop
        self.assertEqual((tr, log[0]["reasons"]), ([], ["invalid_risk"]))

    def test_un_singur_trade_deschis(self):
        bars = mk([(110.0, 110.5, 109.8, 110.4)] + [(110, 110.5, 109.5, 110.0)] * 60)
        log, tr = sim.process_events("X", bars, [ev_row(i=0), ev_row(i=3)], [], CFG, 0)
        self.assertEqual(len(tr), 1)
        self.assertIn("open_trade", log[1]["reasons"])

    def test_fereastra_de_evaluare(self):
        bars = long_bars([(110, 110.2, 109.9, 110.0)] * 5)
        evs = [ev_row(i=0, t=100), ev_row(i=3, t=1000)]
        log, _ = sim.process_events("X", bars, evs, [], CFG, 500)
        self.assertEqual(len(log), 1)
        log, _ = sim.process_events("X", bars, evs, [], CFG, 0, eval_end_ms=500)
        self.assertEqual(len(log), 1)


def vol_cycle(n, seed=5, high=2400, low=800):
    """Serie M15 cu cicluri de volatilitate (mare/mică) + salturi la ieșirea din compresie,
    volum cu coadă grea și taker-buy corelat cu direcția; produce episoade de compresie reale."""
    rnd = random.Random(seed)
    bars, prev, drift = [], 100.0, 0.0
    for i in range(n):
        ph = i % (high + low)
        sd = 0.006 if ph < high else 0.0004
        if ph == high + low - 40:
            drift = rnd.choice([-0.004, 0.004])
        elif ph == high + low - 25:
            drift = 0.0
        c = prev * (1 + drift + rnd.gauss(0, sd))
        h = max(prev, c) * (1 + abs(rnd.gauss(0, sd / 3)))
        l = min(prev, c) * (1 - abs(rnd.gauss(0, sd / 3)))
        v = 100 * math.exp(rnd.gauss(0, 0.45))
        tb = v * min(max(0.5 + (c - prev) / prev * 60 + rnd.gauss(0, 0.04), 0.02), 0.98)
        bars.append({"t": 1_700_000_000_000 // M15 * M15 + i * M15, "o": prev, "h": h, "l": l, "c": c, "v": v, "tb": tb})
        prev = c
    return bars


class TestAntiLookAhead(unittest.TestCase):
    def _ev(self, bars, thr):
        return sim.build_events(bars, data.aggregate_4h(bars), thr)

    def test_trunchiere_evenimente_si_episoade_identice(self):
        bars = vol_cycle(16000)
        for thr in (20.0, 10.0):
            ev_full, ep_full = self._ev(bars, thr)
            self.assertGreaterEqual(len(ep_full), 2, "test vacuos: prea puține episoade")
            self.assertGreaterEqual(len(ev_full), 2, "test vacuos: prea puține breakout-uri")
            self.assertTrue(any(e["vol_ratio"] is not None and e["cvd_delta"] is not None for e in ev_full))
            cuts = {e["i"] + 1 for e in ev_full} | {e["i"] + 2 for e in ev_full} | {5000, 9000, 15999}
            for T in sorted(cuts):
                if T >= len(bars):
                    continue
                ev_t, ep_t = self._ev(bars[:T], thr)
                self.assertEqual(ev_t, [e for e in ev_full if e["i"] <= T - 1], f"thr={thr} T={T}")
                self.assertEqual([e["i_start"] for e in ep_t],
                                 [e["i_start"] for e in ep_full if e["i_start"] <= T - 1], f"thr={thr} T={T}")

    def test_context_4h_cauzal(self):
        b4 = data.aggregate_4h(vol_cycle(16000))
        full = signals.compression_context(b4, 20.0)
        self.assertTrue(any(c["sustained"] for c in full))
        for T in (150, 230, 400, 700):
            tr = signals.compression_context(b4[:T], 20.0)
            self.assertEqual(tr, full[:T])

    def test_mediana_si_cvd_cauzale(self):
        bars = vol_cycle(3000)
        for i in (60, 500, 2999):
            for T in (i + 1, i + 50):
                if T > len(bars):
                    continue
                self.assertEqual(signals.volume_ratio(bars[:T], i), signals.volume_ratio(bars, i))
                self.assertEqual(signals.cvd_delta(bars[:T], i, 12), signals.cvd_delta(bars, i, 12))


class TestPipeline(unittest.TestCase):
    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d])  # refuză ÎNAINTE de orice acces la rețea
            self.assertIn("PB4-mde.json", str(cm.exception))

    def test_variante_declarate(self):
        self.assertEqual(set(run.VARIANTS), {"main", "a_nocvd", "b_p10"})
        self.assertEqual(run.TOTAL_VARIANTS_PROJECT, 9)
        self.assertEqual((run.VARIANTS["b_p10"]["thr"], run.VARIANTS["a_nocvd"]["cvd"]), (10.0, False))

    def test_rulare_uscata(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            self.assertTrue(os.path.exists(os.path.join(d, "PB4-mde.json")))
            with open(os.path.join(d, "PB4-backtest-results.md"), encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", txt)
            self.assertIn("Verdict final", txt)
            self.assertTrue(os.path.exists(os.path.join(d, "PB4-signal-log.csv")))


if __name__ == "__main__":
    unittest.main()
