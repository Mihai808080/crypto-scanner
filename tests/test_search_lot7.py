"""Lotul 7 SEARCH: confluență PB6 × DCA-1H (CF1–CF3).

Verifică: (1) cu poarta dezactivată builder-ul e exact `mss_retrace` (DCA-1H lotul 6) și motorul produce același
jurnal; (2) seria de stare PB6 și builder-ul cu poartă sunt cauzale (trunchiere pe 4h și 1h); (3) semantica porții:
granițele intervalului de poziție [entry_ts, exit_ts) și ale ferestrei de eveniment (T − W, T]; (4) semantica în motor:
armarea respinsă e jurnalizată `confluence_gate`, nu primește `position_open`, nu înlocuiește scara vie și nu
blochează poziția; (5) registrul/contorul lotului 7.
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2  # noqa: F401,E402 — ordinea importurilor evită ciclul
from backtests.search import data, engine, hypotheses as H, run, signals  # noqa: E402

HOUR = 3_600_000
H4 = 4 * HOUR


def series(n_1h=7200, seed=11, price=100.0):
    """1h sintetic + 4h agregat din el (aliniat la miezul nopții UTC), ca în date: bare închise."""
    b1 = data.synthetic_bars(n_1h, HOUR, seed=seed, price=price)
    b4 = []
    for k in range(0, len(b1) - 3, 4):
        g = b1[k:k + 4]
        b4.append({"t": g[0]["t"], "o": g[0]["o"], "h": max(x["h"] for x in g), "l": min(x["l"] for x in g),
                   "c": g[-1]["c"], "v": sum(x["v"] for x in g), "tb": sum(x["tb"] for x in g)})
    return b1, b4


def cut_ctx(b4, cut_ms):
    return [x for x in b4 if x["t"] + H4 <= cut_ms]


class TestRegresieFaraPoarta(unittest.TestCase):
    def test_builder_identic_cu_mss_retrace(self):
        b1, b4 = series()
        ref = H.BY_ID_LOT6["DCA-1H"]
        for h in H.HYPOTHESES_LOT7:
            p = {k: v for k, v in h["params"].items() if k not in ("cf_gate", "cf_window_h")}
            self.assertEqual(p, ref["params"], h["id"])  # niciun parametru DCA schimbat
            ctx = {"step": HOUR, "funding": [], "ctx_bars": b4}
            self.assertEqual(signals.mss_retrace_cf(b1, p, ctx)[0], signals.mss_retrace(b1, ref["params"], ctx)[0])

    def test_motor_identic_fara_poarta(self):
        b1, b4 = series(seed=5)
        ref = H.BY_ID_LOT6["DCA-1H"]
        h = dict(H.BY_ID_LOT7["CF3"], params=dict(ref["params"]))
        st = b1[900]["t"]
        lg_r, tr_r = engine.process("S", b1, [], ref, st, None, ctx_bars=b4)
        lg_c, tr_c = engine.process("S", b1, [], h, st, None, ctx_bars=b4)
        self.assertEqual(lg_r, lg_c)
        self.assertEqual(tr_r, tr_c)
        self.assertGreater(len(lg_r), 0)


class TestAntiLookAhead(unittest.TestCase):
    def test_stare_pb6_trunchiere(self):
        _, b4 = series(n_1h=9000, seed=3)
        full = signals.pb6_state(b4)
        self.assertGreater(len(full["positions"]), 5)
        self.assertGreater(len(full["events"]), 5)
        for L in (900, 1300, 1700, 2100):
            cut = b4[L - 1]["t"] + H4
            st = signals.pb6_state(b4[:L])
            for T in range(cut - 30 * 24 * HOUR, cut + 1, HOUR):
                for d in (1, -1):
                    self.assertEqual(signals.pb6_gate_ok(full, "pb6_position", d, T),
                                     signals.pb6_gate_ok(st, "pb6_position", d, T), (L, T, d))
                    for wh in (24, 168):
                        self.assertEqual(signals.pb6_gate_ok(full, "pb6_event", d, T, wh * HOUR),
                                         signals.pb6_gate_ok(st, "pb6_event", d, T, wh * HOUR), (L, T, d, wh))

    def test_builder_cu_poarta_trunchiere(self):
        b1, b4 = series(n_1h=7200, seed=9)
        for h in H.HYPOTHESES_LOT7:
            ctx = {"step": HOUR, "funding": [], "ctx_bars": b4}
            full, _ = signals.mss_retrace_cf(b1, h["params"], ctx)
            for L in (3000, 5000, 7000):
                cut = b1[L - 1]["t"] + HOUR
                tr, _ = signals.mss_retrace_cf(b1[:L], h["params"],
                                               {"step": HOUR, "funding": [], "ctx_bars": cut_ctx(b4, cut)})
                self.assertEqual([e for e in full if e["i"] < L], tr, (h["id"], L))


class TestSemanticaPortii(unittest.TestCase):
    def test_interval_pozitie(self):
        st = {"positions": [(1, 1000 * HOUR, 1010 * HOUR), (-1, 1020 * HOUR, signals.INF_MS)], "events": []}
        ok = lambda d, T: signals.pb6_gate_ok(st, "pb6_position", d, T)  # noqa: E731
        self.assertFalse(ok(1, 999 * HOUR))
        self.assertTrue(ok(1, 1000 * HOUR))       # entry exact la T contează
        self.assertTrue(ok(1, 1009 * HOUR))
        self.assertFalse(ok(1, 1010 * HOUR))      # [entry_ts, exit_ts): la exit_ts e închisă
        self.assertFalse(ok(-1, 1005 * HOUR))     # altă direcție
        self.assertTrue(ok(-1, 5000 * HOUR))      # deschisă la capătul datelor

    def test_fereastra_eveniment(self):
        st = {"positions": [], "events": [(1, 100 * H4)]}
        ok = lambda T, wh: signals.pb6_gate_ok(st, "pb6_event", 1, T, wh * HOUR)  # noqa: E731
        self.assertFalse(ok(100 * H4 - HOUR, 24))  # înainte de închiderea barei
        self.assertTrue(ok(100 * H4, 24))          # bara care se închide exact la T contează
        self.assertTrue(ok(100 * H4 + 23 * HOUR, 24))
        self.assertFalse(ok(100 * H4 + 24 * HOUR, 24))  # (T − 24h, T]: exact 24h în urmă nu mai contează
        self.assertTrue(ok(100 * H4 + 167 * HOUR, 168))
        self.assertFalse(ok(100 * H4 + 168 * HOUR, 168))
        self.assertFalse(signals.pb6_gate_ok(st, "pb6_event", -1, 100 * H4, 24 * HOUR))

    def test_pozitie_period_end(self):
        # serie care se termină cu o poziție PB6 încă deschisă → deschisă la orice T din date
        _, b4 = series(n_1h=9000, seed=3)
        from backtests.pb6 import sim as pb6sim
        from backtests.pb6.run import VARIANTS
        for L in range(1500, 2200, 7):
            _, tr = pb6sim.process("S", b4[:L], [], VARIANTS["main"], 0, None)
            if tr and tr[-1]["period_end"]:
                st = signals.pb6_state(b4[:L])
                d, en, ex = st["positions"][-1]
                if ex == signals.INF_MS:
                    self.assertTrue(signals.pb6_gate_ok(st, "pb6_position", d, b4[L - 1]["t"] + H4))
                    return
        self.skipTest("nicio poziție deschisă la capăt în seria sintetică")


def ladder_ev(i, bars, d, origin, extreme, gated=False):
    h = abs(extreme - origin)
    ladder = [(extreme - d * r * h, w) for r, w in ((0.5, 1), (0.618, 2), (0.786, 3))]
    ev = {"i": i, "t": bars[i]["t"], "dir": d, "close": bars[i]["c"], "atr": 1.0, "fails": [],
          "info": {"leg_origin": origin, "leg_extreme": extreme, "ladder": ladder},
          "stop_px": origin - d * 0.1, "tp_px": extreme, "ladder": ladder}
    if gated:
        ev["gated"] = True
    return ev


class TestMotorPoarta(unittest.TestCase):
    """Armarea respinsă: `confluence_gate`, nu înlocuiește scara vie, nu primește `position_open`."""

    def setUp(self):
        rows = [(100, 100.2, 99.8, 100)] * 5
        rows += [(100, 100, 94, 95)]                       # bara 5: umple 0,5 (95) — scara armată la bara 3
        rows += [(95, 96, 94.5, 95.5)] * 4                 # 6..9: deschis, fără TP/stop
        rows += [(95.5, 110.5, 95, 110)]                   # 10: TP 110 (trecere strictă)
        rows += [(110, 110.2, 109.8, 110)] * 4
        self.bars = [{"t": k * HOUR, "o": o, "h": hh, "l": ll, "c": c, "v": 1.0, "tb": 0.5}
                     for k, (o, hh, ll, c) in enumerate(rows)]
        self.hyp = dict(H.BY_ID_LOT7["CF1"], signal="_test_cf")

    def _run(self, events):
        signals.BUILDERS["_test_cf"] = lambda bars, p, ctx: (events, None)
        try:
            return engine.process("S", self.bars, [], self.hyp, 0, None)
        finally:
            del signals.BUILDERS["_test_cf"]

    def test_respinsa_nu_inlocuieste_scara(self):
        live = ladder_ev(3, self.bars, 1, 90.0, 110.0)
        gated = ladder_ev(7, self.bars, 1, 90.0, 110.0, gated=True)
        log, tr = self._run([live, gated])
        self.assertEqual(len(tr), 1)
        self.assertEqual(tr[0]["exit_reason"], "TP")          # nu SUPERSEDED la bara 7
        self.assertEqual(log[1]["reasons"], ["confluence_gate"])  # fără position_open: poarta precede poziția
        self.assertFalse(log[1]["traded"])
        # fără poartă, același al doilea eveniment ar fi înlocuit scara (comportamentul lotului 6)
        _, tr6 = self._run([ladder_ev(3, self.bars, 1, 90.0, 110.0), ladder_ev(7, self.bars, 1, 90.0, 110.0)])
        self.assertEqual(tr6[0]["exit_reason"], "SUPERSEDED")

    def test_respinsa_nu_blocheaza_pozitia(self):
        gated = ladder_ev(2, self.bars, 1, 90.0, 110.0, gated=True)
        live = ladder_ev(3, self.bars, 1, 90.0, 110.0)
        log, tr = self._run([gated, live])
        self.assertEqual(len(tr), 1)
        self.assertEqual(tr[0]["sig_idx"], 3)
        self.assertNotIn("position_open", log[1]["reasons"])


class TestRegistruLot7(unittest.TestCase):
    def test_contor_si_definitii(self):
        self.assertEqual((H.COUNTER_START_LOT7, H.N_LOT7, H.COUNTER_END_LOT7), (72, 3, 75))
        self.assertEqual(H.COUNTER_START_LOT7, H.COUNTER_END_LOT6)
        self.assertEqual([h["id"] for h in H.HYPOTHESES_LOT7], ["CF1", "CF2", "CF3"])
        g = {h["id"]: (h["params"]["cf_gate"], h["params"].get("cf_window_h")) for h in H.HYPOTHESES_LOT7}
        self.assertEqual(g, {"CF1": ("pb6_position", None), "CF2": ("pb6_event", 24), "CF3": ("pb6_event", 168)})
        for h in H.HYPOTHESES_LOT7:
            self.assertEqual((h["tf"], h["ctx_tf"], h["cost_model"], h["signal"]), ("1h", "4h", "maker", "mss_retrace_cf"))
        self.assertIn(7, run.LOTS)
        self.assertEqual(run.LOT_REFERENCE[7], "DCA-1H")

    def test_registru_lot7_corespunde_codului(self):
        import json
        with open(run.registry_path()) as f:
            disk = {h["id"]: h for h in json.load(f)["hypotheses"]}
        for h in H.HYPOTHESES_LOT7:
            for k, v in h.items():
                self.assertEqual(disk[h["id"]][k], json.loads(json.dumps(v)), (h["id"], k))
            self.assertEqual(disk[h["id"]]["lot"], 7)

    def test_oos_citeste_fereastra_lotului(self):
        # etapa oos a unui lot >= 2 folosește end_ms din secțiunea lotului, nu de la nivelul de sus (lotul 1)
        import json, tempfile
        from unittest import mock
        with tempfile.TemporaryDirectory() as d:
            reg = os.path.join(d, "registry.json")
            with open(reg, "w") as f:
                json.dump({}, f)
            with open(os.path.join(d, "SEARCH-mde.json"), "w") as f:
                json.dump({"end_ms": 111, "lot7": {"end_ms": 222}}, f)
            seen = {}

            def fake_load(end_ms, *a, **k):
                seen["end"] = end_ms
                raise SystemExit("stop")
            with mock.patch.object(run, "registry_path", return_value=reg), mock.patch.object(run, "DOCS", d), \
                    mock.patch.object(run, "load_all", fake_load):
                with self.assertRaises(SystemExit):
                    run.main(["--stage", "oos", "--lot", "7", "--out", d])
            self.assertEqual(seen["end"], 222)

    def test_pb6_main_inghetat(self):
        self.assertEqual({k: v for k, v in signals._pb6_main().items() if k != "desc"},
                         {"n_entry": 20, "n_exit": 10, "ema_filter": True})


if __name__ == "__main__":
    unittest.main()
