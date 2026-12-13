"""Teste backtest PB3: detector sweep/reclaim (scenarii mâna), contexte de range,
rezolvare trade, porți, anti-look-ahead prin trunchiere, fallback date, rulare uscată."""

import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtests.pb2 import signals as sig2
from backtests.pb2 import stats
from backtests.pb3 import data, run, signals, sim

M15 = data.M15_MS
UP, LO = 110.0, 100.0


def mk(rows, t0=0):
    """rows: (o, h, l, c)."""
    return [{"t": t0 + i * M15, "o": o, "h": h, "l": l, "c": c, "v": 10.0, "tb": 5.0}
            for i, (o, h, l, c) in enumerate(rows)]


def ctx_range(regime="range", upper=UP, lower=LO, valid=True):
    return [{"regime": regime, "upper": upper, "lower": lower, "atr": 3.0, "valid": valid}]


def detect(rows, **kw):
    bars = mk(rows)
    return signals.detect(bars, [0] * len(bars), kw.get("ctx", ctx_range()), [0.5] * len(bars))


INSIDE = (105, 105.5, 104.5, 105)


class TestDetector(unittest.TestCase):
    def test_sweep_sus_reclaim_in_aceeasi_bara(self):
        ev = detect([INSIDE, (109.5, 110.2, 109.4, 109.6), INSIDE])
        self.assertEqual([(e["i"], e["outcome"], e["dir"]) for e in ev], [(1, "reclaim", -1)])
        self.assertAlmostEqual(ev[0]["ext"], 110.2)

    def test_reclaim_pe_bara_a_doua_extrem_cumulat(self):
        ev = detect([INSIDE, (109.5, 110.2, 109.4, 110.03), (110.0, 110.4, 109.8, 109.9)])
        self.assertEqual([(e["i"], e["outcome"]) for e in ev], [(2, "reclaim")])
        self.assertAlmostEqual(ev[0]["ext"], 110.4)  # extremul include bara de reclaim

    def test_no_reclaim_dupa_fereastra(self):
        sweep = (110.0, 110.2, 109.9, 110.03)  # close peste graniță, dar sub +0,05%
        ev = detect([INSIDE, sweep, sweep, sweep, INSIDE])
        self.assertEqual([(e["i"], e["outcome"]) for e in ev], [(3, "no_reclaim")])

    def test_breakout_confirmat_invalideaza(self):
        ev = detect([INSIDE, (110.0, 110.5, 109.9, 110.2), INSIDE])
        self.assertEqual([(e["i"], e["outcome"]) for e in ev], [(1, "breakout")])

    def test_sub_pragul_de_sweep_nu_e_eveniment(self):
        self.assertEqual(detect([INSIDE, (109.5, 110.05, 109.4, 109.6)]), [])  # 110,05 < 110×1,0005

    def test_sweep_jos_long(self):
        ev = detect([INSIDE, (100.5, 100.6, 99.8, 100.4)])
        self.assertEqual([(e["i"], e["outcome"], e["dir"]) for e in ev], [(1, "reclaim", 1)])
        self.assertAlmostEqual(ev[0]["ext"], 99.8)

    def test_armare_dupa_breakout(self):
        out = (110.0, 110.5, 110.1, 110.3)
        ev = detect([INSIDE, out, out, out, INSIDE, (109.5, 110.2, 109.4, 109.6)])
        self.assertEqual([(e["i"], e["outcome"]) for e in ev], [(1, "breakout"), (5, "reclaim")])

    def test_regim_non_range_nu_genereaza(self):
        self.assertEqual(detect([INSIDE, (109.5, 110.2, 109.4, 109.6)], ctx=ctx_range("transition")), [])

    def test_range_invalid_se_logheaza_fara_setup(self):
        ev = detect([INSIDE, (109.5, 110.2, 109.4, 109.6)], ctx=ctx_range(valid=False))
        self.assertEqual([(e["i"], e["outcome"]) for e in ev], [(1, "range_invalid")])

    def test_granite_inghetate_la_sweep(self):
        ctx = [{"regime": "range", "upper": UP, "lower": LO, "atr": 3.0, "valid": True},
               {"regime": "range", "upper": 120.0, "lower": LO, "atr": 3.0, "valid": True}]
        bars = mk([INSIDE, (109.5, 110.2, 109.4, 110.03), (110.0, 110.3, 109.8, 109.9)])
        ev = signals.detect(bars, [0, 0, 1], ctx, [0.5] * 3)
        self.assertEqual(ev[0]["upper"], UP)


def b4_series(prices):
    """Bare 4h dintr-o cale de close-uri (high/low din close ±0,2 ca pivoturile să fie stricte)."""
    return [{"t": i * signals.H4_MS, "o": p, "h": p + 0.2, "l": p - 0.2, "c": p, "v": 1.0, "tb": 0.5}
            for i, p in enumerate(prices)]


class TestRangeContext(unittest.TestCase):
    wave = [100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100, 101, 102, 103, 104, 105, 104, 103, 102, 101, 100]

    def test_granite_din_ultimele_pivoturi_confirmate(self):
        b4 = b4_series(self.wave)
        ctx = signals.range_context(b4, ["range"] * len(b4))
        # primul pivot high (idx 5, 105,2) devine cunoscut la idx 8 (k=3); înainte nu există graniță
        self.assertIsNone(ctx[7]["upper"])
        self.assertAlmostEqual(ctx[8]["upper"], 105.2)
        self.assertIsNone(ctx[8]["lower"])
        self.assertAlmostEqual(ctx[13]["lower"], 99.8)  # pivot low idx 10 confirmat la 13

    def test_banda_atr_validare(self):
        b4 = b4_series(self.wave)
        c = signals.range_context(b4, ["range"] * len(b4))[-1]
        self.assertEqual(c["valid"], 1.5 * c["atr"] <= c["upper"] - c["lower"] <= 6 * c["atr"])

    def test_doua_atingeri(self):
        b4 = b4_series(self.wave)
        one = signals.range_context(b4, ["range"] * len(b4))
        two = signals.range_context(b4, ["range"] * len(b4), two_touch=True)
        self.assertIsNotNone(one[-1]["upper"])
        self.assertAlmostEqual(two[-1]["upper"], 105.2)  # al doilea high egal cu primul
        self.assertIsNone(two[8]["upper"])  # un singur pivot: nu contează ca graniță


def sig_row(d=-1, upper=UP, lower=LO, ext=110.4, i=1, atr15=0.5, cvd=-5.0, t=None):
    return {"i": i, "t": i * M15 if t is None else t, "i_sweep": i, "side": "upper" if d == -1 else "lower",
            "dir": d, "outcome": "reclaim", "regime": "range", "upper": upper, "lower": lower, "atr4": 3.0,
            "ext": ext, "atr15": atr15, "cvd_delta": cvd}


CFG = {"cvd": False, "two_touch": False, "cvd_window": 6}


class TestSim(unittest.TestCase):
    def test_short_tp1_apoi_tp2(self):
        # entry 109,5, stop 110,4+0,05=110,45 -> risc 0,95; mid 105 (4,5 => 4,737R), tp2 = 100+1 = 101
        bars = mk([INSIDE, (109.5, 109.6, 109.0, 109.2), (109.5, 109.6, 104.8, 105), (105, 105.2, 100.5, 101)])
        log, tr = sim.process_events("X", bars, [sig_row(i=0)], [], CFG, 0)
        self.assertEqual(len(tr), 1)
        t = tr[0]
        self.assertEqual(t["exit_reason"], "TP2")
        risk = 110.45 - 109.5
        self.assertAlmostEqual(t["r_gross"], 0.5 * 4.5 / risk + 0.5 * 8.5 / risk, places=6)
        self.assertAlmostEqual(t["fee_r"], 2 * 0.0005 / (risk / 109.5))

    def test_sl_si_tp_pe_aceeasi_bara_sl_castiga(self):
        bars = mk([INSIDE, (109.5, 110.6, 104.0, 105)])
        r = sim.resolve_trade(-1, bars, 1, 110.45, 105.0, 101.0, [])
        self.assertEqual(r["exit_reason"], "SL")
        self.assertAlmostEqual(r["r_gross"], -1.0)
        self.assertFalse(r["tp1_hit"])

    def test_tp1_apoi_break_even(self):
        bars = mk([INSIDE, (109.5, 109.6, 104.9, 105.5), (105.5, 109.6, 105.0, 109.0)])
        r = sim.resolve_trade(-1, bars, 1, 110.45, 105.0, 101.0, [])
        self.assertEqual(r["exit_reason"], "BE")
        self.assertAlmostEqual(r["r_gross"], 0.5 * 4.5 / 0.95, places=6)

    def test_time_stop_48_bare(self):
        rows = [INSIDE] + [(109.5, 109.8, 109.2, 109.5)] * 60
        r = sim.resolve_trade(-1, mk(rows), 1, 110.45, 105.0, 101.0, [])
        self.assertEqual((r["exit_reason"], r["exit_idx"]), ("TIME", 48))

    def test_funding_real_si_estimat(self):
        h = 8 * 3600 * 1000
        fund = [{"settleTime": 0, "fundingRate": 0.0001}, {"settleTime": 8 * h, "fundingRate": 0.0003},
                {"settleTime": 16 * h, "fundingRate": 0.0001}]
        v, est = sim.funding_r(-1, 7 * h, 9 * h, fund, 0.01)
        self.assertFalse(est)
        self.assertAlmostEqual(v, 0.0003 / 0.01)  # short încasează funding pozitiv
        v2, est2 = sim.funding_r(-1, -20 * h, -10 * h, fund, 0.01)  # înainte de istoric
        self.assertTrue(est2)

    def test_porti_jurnal_complet(self):
        # stop foarte strâns -> stop_too_tight + cost (ambele motive în jurnal), niciun trade
        bars = mk([INSIDE, (109.5, 109.6, 109.4, 109.5), (109.5, 109.6, 109.4, 109.5)])
        ev = [sig_row(ext=109.55, atr15=0.01)]
        log, tr = sim.process_events("X", bars, ev, [], CFG, 0)
        self.assertEqual(tr, [])
        self.assertIn("stop_too_tight", log[0]["reasons"])
        self.assertIn("cost", log[0]["reasons"])

    def test_tp1_in_spate(self):
        bars = mk([INSIDE, (104.0, 104.6, 103.4, 104.0), (104.0, 104.1, 103.0, 103.5)])
        log, tr = sim.process_events("X", bars, [sig_row(ext=110.4)], [], CFG, 0)
        self.assertIn("tp1_behind_entry", log[0]["reasons"])  # entry 104 sub mijloc, short

    def test_un_singur_trade_deschis(self):
        rows = [INSIDE, (109.5, 109.8, 109.2, 109.5)] + [(109.5, 109.8, 109.2, 109.5)] * 60
        bars = mk(rows)
        evs = [sig_row(i=0, ext=110.4), sig_row(i=3, ext=110.4)]
        log, tr = sim.process_events("X", bars, evs, [], CFG, 0)
        self.assertEqual(len(tr), 1)
        self.assertIn("open_trade", log[1]["reasons"])

    def test_cvd_variant(self):
        bars = mk([INSIDE, (109.5, 109.8, 109.2, 109.5)] * 5)
        cfg = dict(CFG, cvd=True)
        log, _ = sim.process_events("X", bars, [sig_row(cvd=+5.0)], [], cfg, 0)
        self.assertIn("cvd_contra", log[0]["reasons"])
        log, _ = sim.process_events("X", bars, [sig_row(cvd=None)], [], cfg, 0)
        self.assertIn("cvd_missing", log[0]["reasons"])


def range_bound(n, seed=3, k=0.02, sd=0.4):
    """Serie M15 mean-reverting (Ornstein–Uhlenbeck discret) care produce regim `range` real,
    cu wick-uri ce depășesc granițele (sweep-uri) și rupturi."""
    rnd = random.Random(seed)
    bars, prev = [], 100.0
    for i in range(n):
        c = prev + k * (100 - prev) + rnd.gauss(0, sd)
        h = max(prev, c) + abs(rnd.gauss(0, 0.3))
        l = min(prev, c) - abs(rnd.gauss(0, 0.3))
        bars.append({"t": 1_700_000_000_000 // M15 * M15 + i * M15, "o": prev, "h": h, "l": l, "c": c,
                     "v": 10.0, "tb": 5.0})
        prev = c
    return bars


class TestAntiLookAhead(unittest.TestCase):
    def _events(self, bars, reg4_fn, variant):
        b4 = data.aggregate_4h(bars)
        return sim.build_events(bars, b4, reg4_fn(b4), variant)

    def test_trunchiere_evenimente_identice(self):
        bars = range_bound(12000)
        force = lambda b4: ["range"] * len(b4)  # noqa: E731  (regimul e testat separat mai jos)
        for variant in (CFG, dict(CFG, two_touch=True)):
            full = self._events(bars, force, variant)
            self.assertGreater(len(full), 15, "test vacuos: prea puține evenimente")
            self.assertTrue(any(e["outcome"] == "reclaim" for e in full))
            for T in (1500, 3600, 6900, 10300, 11999):
                tr = self._events(bars[:T], force, variant)
                self.assertEqual(tr, [e for e in full if e["i"] <= T - 1], f"T={T}")

    def test_trunchiere_cu_regim_real(self):
        bars = range_bound(12000)
        real = lambda b4: sig2.regime_per_4h(b4)  # noqa: E731
        full = self._events(bars, real, CFG)
        self.assertGreater(sum(1 for e in full if e["outcome"] == "reclaim"), 10, "test vacuos: regim range lipsă")
        for T in (2500, 5500, 9000):
            tr = self._events(bars[:T], real, CFG)
            self.assertEqual(tr, [e for e in full if e["i"] <= T - 1], f"T={T}")

    def test_context_range_cauzal(self):
        b4 = data.aggregate_4h(range_bound(12000))
        full = signals.range_context(b4, ["range"] * len(b4))
        for T in (60, 140, 200):
            self.assertEqual(signals.range_context(b4[:T], ["range"] * T), full[:T])


class TestDateSiPipeline(unittest.TestCase):
    def test_months_back(self):
        from datetime import datetime, timezone
        end = int(datetime(2026, 12, 13, tzinfo=timezone.utc).timestamp() * 1000)
        d = datetime.fromtimestamp(data.months_back(end, 36) / 1000, tz=timezone.utc)
        self.assertEqual((d.year, d.month, d.day), (2023, 12, 13))

    def test_fallback_mexc_doar_cand_mirror_lipseste(self):
        start, end, now = 0, 100 * M15, 10**15
        mk_b = lambda a, b: [{"t": i * M15, "o": 1, "h": 1, "l": 1, "c": 1, "v": 1, "tb": 1.0} for i in range(a, b)]  # noqa: E731
        full, src = data.with_fallback("X", "15m", start, end, now, lambda *a: mk_b(0, 100), lambda *a: [])
        self.assertEqual(src, "binance_spot")
        late = lambda *a: mk_b(40, 100)  # noqa: E731
        called = []
        def ff(*a):
            called.append(a)
            return [dict(b, tb=None) for b in mk_b(0, 39)]
        bars, src = data.with_fallback("X", "15m", start, end, now, late, ff)
        self.assertEqual(src, "mexc_fallback+binance_spot")
        self.assertEqual(len(called), 1)
        self.assertEqual(len(bars), 99)
        self.assertIsNone(bars[0]["tb"])

    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d])  # refuză ÎNAINTE de orice acces la rețea
            self.assertIn("PB3-mde.json", str(cm.exception))

    def test_rulare_uscata(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            self.assertTrue(os.path.exists(os.path.join(d, "PB3-mde.json")))
            with open(os.path.join(d, "PB3-backtest-results.md"), encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", txt)
            self.assertIn("Verdict final", txt)


if __name__ == "__main__":
    unittest.main()
