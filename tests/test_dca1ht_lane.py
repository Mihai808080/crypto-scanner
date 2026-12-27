"""Lane DCA1HT (varianta A trailing, era 2026-12-26): jumătate la țintă +
trailing 1×ATR14(semnal) pe rest, exact ca în testul din 2026-12-26
(+0,130R corectat 2026-12-27, 4,53 R/lună vs baza DCA-1H +0,120R / 4,19 pe 1002 setup-uri OOS).
Paper, sizing 0, core-12, rollback V2_DCA1HT=0."""
import os
import unittest
from unittest import mock

import journal2
import playbooks
import v2_scan

H = 3600 * 1000


def bar(i, o, h, l, c):
    return {"t": i * H, "o": o, "h": h, "l": l, "c": c, "v": 1.0}


class TrailingExitTest(unittest.TestCase):
    def test_long_trailing_urca_doar_in_favoare_si_iese_la_trail(self):
        # țintă 110, distanță 2: extrem 110 -> trail 108; bara1 h=115 (extrem
        # urcă după verificare), bara2 l=112.5 > trail 113? nu: 112.5<=113 iese
        bars = [bar(0, 110, 111, 109.5, 110.5),   # l>108, extrem -> 111
                bar(1, 111, 115, 110.5, 114),     # l>109, extrem -> 115
                bar(2, 114, 114.5, 112.5, 113)]   # trail=113, l=112.5 -> ieșire
        ex = journal2.trailing_exit(1, bars, 0, tp=110.0, origin=100.0, trail_dist=2.0)
        self.assertEqual(ex["reason"], "TP+TRAIL")
        self.assertEqual(ex["px"], 113.0)
        self.assertEqual(ex["idx"], 2)
        self.assertEqual(ex["kind"], "taker")

    def test_long_trail_din_barele_anterioare_conservator(self):
        # bara curentă face high nou dar low-ul atinge trail-ul VECHI -> iese
        # la trail-ul vechi, nu beneficiază de high-ul aceleiași bare
        bars = [bar(0, 110, 120, 107.9, 119)]
        ex = journal2.trailing_exit(1, bars, 0, tp=110.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"]), ("TP+TRAIL", 108.0))

    def test_short_simetric(self):
        bars = [bar(0, 90, 90.5, 85, 86),    # trail=92, extrem -> 85
                bar(1, 86, 87.5, 86, 87)]    # trail=87, h=87.5 -> ieșire
        ex = journal2.trailing_exit(-1, bars, 0, tp=90.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"]), ("TP+TRAIL", 87.0))

    def test_invalidare_dupa_tinta_iese_la_open_urmator(self):
        bars = [bar(0, 110, 111, 109.5, 99.0),   # close sub origine, l>trail? 109.5>108 da
                bar(1, 98.0, 99, 97, 98.5)]
        ex = journal2.trailing_exit(1, bars, 0, tp=110.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"], ex["idx"]), ("TP+INVALID", 98.0, 1))

    def test_gap_dincolo_de_stop_iese_la_open(self):
        # Corecție 2026-12-27: bara deschide dincolo de trailing stop ->
        # ieșire la open (mai rău decât stopul), nu la nivelul stopului,
        # ca în testul corectat. Long: trail=108, open=105 -> px=105.
        bars = [bar(0, 105, 106, 104, 105.5)]
        ex = journal2.trailing_exit(1, bars, 0, tp=110.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"]), ("TP+TRAIL", 105.0))
        # Short simetric: trail=92, open=95 -> px=95.
        bars = [bar(0, 95, 96, 94, 94.5)]
        ex = journal2.trailing_exit(-1, bars, 0, tp=90.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"]), ("TP+TRAIL", 95.0))
        # Fără gap (open în favoare, low atinge trail-ul) -> px = trail.
        bars = [bar(0, 109, 110, 107.5, 109.5)]
        ex = journal2.trailing_exit(1, bars, 0, tp=110.0, origin=100.0, trail_dist=2.0)
        self.assertEqual((ex["reason"], ex["px"]), ("TP+TRAIL", 108.0))

    def test_deschis_la_finalul_barelor_ramane_deschis(self):
        bars = [bar(0, 110, 112, 109.5, 111), bar(1, 111, 113, 110.5, 112)]
        self.assertIsNone(journal2.trailing_exit(1, bars, 0, 110.0, 100.0, 2.0))


class LaneWiringTest(unittest.TestCase):
    def test_univers_core12_si_constante(self):
        self.assertEqual(playbooks.DCA1HT_SYMBOLS, playbooks.DCA_SYMBOLS)
        self.assertEqual(len(playbooks.DCA1HT_SYMBOLS), 12)
        self.assertEqual(playbooks.DCA1HT_TP_FRAC, 0.5)
        self.assertEqual(playbooks.DCA1HT_TRAIL_ATR_MULT, 1.0)
        self.assertIn("DCA1HT", journal2.DCA_PLAYBOOKS)

    def test_semnal_poarta_atr_in_context(self):
        ev = {"dir": 1, "t": 0, "close": 105.0, "atr": 2.5,
              "ladder": [[104.0, 1], [103.0, 2], [102.0, 3]],
              "stop_px": 99.0, "tp_px": 110.0,
              "info": {"leg_origin": 100.0, "leg_extreme": 110.0}}
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DCA1HT")
        self.assertEqual(sig["playbook"], "DCA1HT")
        self.assertEqual(sig["context"]["atr"], 2.5)
        self.assertEqual(sig["context"]["ladder"], [[104.0, 1], [103.0, 2], [102.0, 3]])
        row = journal2.make_dca_row(sig, [], [], 105.0)
        self.assertEqual(row["sizingPct"], 0.0)

    def test_rollback_env(self):
        with mock.patch.dict(os.environ, {"V2_DCA1HT": "0"}):
            self.assertFalse(v2_scan._dca1ht_enabled())
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("V2_DCA1HT", None)
            self.assertTrue(v2_scan._dca1ht_enabled())

    def test_mesaj_armare_etichetat_trailing(self):
        import measure
        row = {"dir": 1, "sym": "BTCUSDT", "invalidare": 99.0, "tp1": 110.0,
               "context": {"ladder": [[104.0, 1], [103.0, 2], [102.0, 3]]}}
        msg = v2_scan.build_dca_armed_message(
            row, measure.PlaybookPosterior(), "exploratory", "DCA1HT")
        self.assertIn("DCA trailing (DCA1HT) EXPLORATORIU", msg)
        self.assertIn("trailing 1×ATR", msg)
        self.assertIn("sizing 0", msg)


if __name__ == "__main__":
    unittest.main()
