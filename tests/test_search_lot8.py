"""Lotul 8 SEARCH: variante de scară DCA (DW1–DW3).

Verifică: (1) scara implicită a `mss_retrace` = scara DCA-1H, iar declararea ei explicită (`ladder_levels`) dă exact
aceleași evenimente și același jurnal în motor; (2) variantele schimbă DOAR nivelurile/ponderile și armarea (cel mai
adânc nivel); (3) geometria scării pe un picior construit; (4) builder-ul de scară e cauzal (trunchiere 1h + 4h);
(5) registrul/contorul lotului 8 (75 → 78).
"""

import json
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2  # noqa: F401,E402 — ordinea importurilor evită ciclul
from backtests.search import engine, hypotheses as H, run, signals  # noqa: E402
from test_search_lot7 import HOUR, cut_ctx, series  # noqa: E402

DCA = H.BY_ID_LOT6["DCA-1H"]
STD = [list(x) for x in signals.LADDER_DCA1H]


class TestRegresieScaraStandard(unittest.TestCase):
    def test_scara_implicita_e_dca1h(self):
        self.assertEqual(signals.LADDER_DCA1H, ((0.5, 1), (0.618, 2), (0.786, 3)))
        self.assertNotIn("ladder_levels", DCA["params"])  # lotul 6 rămâne pe scara implicită

    def test_explicit_standard_identic(self):
        b1, b4 = series(seed=5)
        ctx = {"step": HOUR, "funding": [], "ctx_bars": b4}
        a, _ = signals.mss_retrace(b1, DCA["params"], ctx)
        b, _ = signals.mss_retrace(b1, dict(DCA["params"], ladder_levels=STD), ctx)
        self.assertEqual(a, b)
        self.assertTrue(any(e.get("ladder") for e in a))
        st = b1[900]["t"]
        h = dict(DCA, params=dict(DCA["params"], ladder_levels=STD))
        self.assertEqual(engine.process("S", b1, [], DCA, st, None, ctx_bars=b4),
                         engine.process("S", b1, [], h, st, None, ctx_bars=b4))


class TestVariante(unittest.TestCase):
    def test_doar_scara_si_armarea_difera(self):
        exp = {"DW1": ([[0.382, 1], [0.5, 2], [0.618, 3]], 0.618),
               "DW2": ([[0.5, 1], [0.618, 2], [0.786, 3], [0.886, 4]], 0.886),
               "DW3": ([[0.5, 1], [0.618, 2], [0.786, 5]], 0.786)}
        for h in H.HYPOTHESES_LOT8:
            lv, retr = exp[h["id"]]
            self.assertEqual(h["params"]["ladder_levels"], lv)
            self.assertEqual(h["params"]["retrace"], retr)
            rest = {k: v for k, v in h["params"].items() if k not in ("ladder_levels", "retrace")}
            self.assertEqual(rest, {k: v for k, v in DCA["params"].items() if k != "retrace"}, h["id"])
            for k in ("tf", "ctx_tf", "signal", "cost_model", "stop_mult", "max_bars", "step"):
                self.assertEqual(h[k], DCA[k], (h["id"], k))

    def test_geometria_scarii(self):
        b1, b4 = series(seed=5)
        ctx = {"step": HOUR, "funding": [], "ctx_bars": b4}
        for h in H.HYPOTHESES_LOT8:
            evs = [e for e in signals.mss_retrace(b1, h["params"], ctx)[0] if e.get("ladder")]
            self.assertTrue(evs, h["id"])
            for e in evs:
                inf, d = e["info"], e["dir"]
                hgt = abs(inf["leg_extreme"] - inf["leg_origin"])
                want = [(inf["leg_extreme"] - d * r * hgt, w) for r, w in h["params"]["ladder_levels"]]
                self.assertEqual(e["ladder"], want)
                self.assertEqual(e["tp_px"], inf["leg_extreme"])
                self.assertAlmostEqual(e["stop_px"], inf["leg_origin"] - d * 0.1 * e["atr"])
                self.assertAlmostEqual(inf["zone"], inf["leg_extreme"] - d * h["params"]["retrace"] * hgt)


class TestAntiLookAhead(unittest.TestCase):
    def test_builder_scara_trunchiere(self):
        b1, b4 = series(n_1h=7200, seed=9)
        for h in H.HYPOTHESES_LOT8:
            full, _ = signals.mss_retrace(b1, h["params"], {"step": HOUR, "funding": [], "ctx_bars": b4})
            self.assertTrue(full, h["id"])
            for L in (3000, 5000, 7000):
                cut = b1[L - 1]["t"] + HOUR
                tr, _ = signals.mss_retrace(b1[:L], h["params"],
                                            {"step": HOUR, "funding": [], "ctx_bars": cut_ctx(b4, cut)})
                self.assertEqual([e for e in full if e["i"] < L], tr, (h["id"], L))


class TestRegistruLot8(unittest.TestCase):
    def test_contor(self):
        self.assertEqual((H.COUNTER_START_LOT8, H.N_LOT8, H.COUNTER_END_LOT8), (75, 3, 78))
        self.assertEqual(H.COUNTER_START_LOT8, H.COUNTER_END_LOT7)
        self.assertEqual([h["id"] for h in H.HYPOTHESES_LOT8], ["DW1", "DW2", "DW3"])
        self.assertIn(8, run.LOTS)
        self.assertEqual(run.LOT_REFERENCE[8], "DCA-1H")

    def test_registru_lot8_corespunde_codului(self):
        with open(run.registry_path()) as f:
            disk = {h["id"]: h for h in json.load(f)["hypotheses"]}
        if "DW1" not in disk:
            self.skipTest("registrul lotului 8 încă negenerat")
        for h in H.HYPOTHESES_LOT8:
            for k, v in h.items():
                self.assertEqual(disk[h["id"]][k], json.loads(json.dumps(v)), (h["id"], k))
            self.assertEqual(disk[h["id"]]["lot"], 8)


if __name__ == "__main__":
    unittest.main()
