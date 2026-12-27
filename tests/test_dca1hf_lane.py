"""Lane DCA1HF (flip la TP, era 2026-12-26, RETRAS 2026-12-27 la decizia
lui Mihai): închidere integrală la țintă + deschidere inversă aceeași
mărime, stop dincolo de extrem +0,1×ATR14(semnal), țintă originea
piciorului, un singur flip. Testul inițial 2026-12-26 (+0,154R) era
greșit; corectat 2026-12-27: +0,090R vs baza DCA-1H +0,120R pe 1002
setup-uri OOS, 5/333 flip-uri câștigătoare — pierde, de aceea retras.
Paper, sizing 0, core-12, implicit oprit; rollback V2_DCA1HF=1."""
import os
import unittest
from unittest import mock

import journal2
import playbooks
import v2_scan

H = 3600 * 1000


def bar(i, o, h, l, c):
    return {"t": i * H, "o": o, "h": h, "l": l, "c": c, "v": 1.0}


class FlipExitTest(unittest.TestCase):
    def test_long_original_flip_short_iese_la_tinta_flip(self):
        # original long, țintă 110, origine 100, ATR 10 -> stop flip 111.
        # Flip short: bara0 nu atinge nici stopul (h<111) nici ținta (l>100);
        # bara1 l<100 -> TP+FLIP_TP maker la origine.
        bars = [bar(0, 110, 110.5, 105, 106),
                bar(1, 106, 107, 99.5, 100.5)]
        ex = journal2.flip_exit(1, bars, 0, tp=110.0, origin=100.0, atr=10.0)
        self.assertEqual((ex["reason"], ex["px"], ex["idx"], ex["kind"]),
                         ("TP+FLIP_TP", 100.0, 1, "maker"))

    def test_stop_flip_dincolo_de_extrem_taker(self):
        # h atinge 111 (stop flip) -> TP+FLIP_STOP taker la 111
        bars = [bar(0, 110, 111.2, 109, 110.5)]
        ex = journal2.flip_exit(1, bars, 0, tp=110.0, origin=100.0, atr=10.0)
        self.assertEqual((ex["reason"], ex["px"], ex["kind"]),
                         ("TP+FLIP_STOP", 111.0, "taker"))

    def test_sl_first_pe_aceeasi_bara(self):
        # bara atinge și stopul flip și ținta flip -> stopul câștigă (SL-first)
        bars = [bar(0, 110, 112, 99, 105)]
        ex = journal2.flip_exit(1, bars, 0, tp=110.0, origin=100.0, atr=10.0)
        self.assertEqual(ex["reason"], "TP+FLIP_STOP")

    def test_short_original_simetric(self):
        # original short, țintă 90, origine 100, ATR 10 -> stop flip 89.
        # Flip long: bara0 l>89, h<100; bara1 h>100 -> TP+FLIP_TP la 100.
        bars = [bar(0, 90, 95, 89.5, 94),
                bar(1, 94, 100.5, 93, 99)]
        ex = journal2.flip_exit(-1, bars, 0, tp=90.0, origin=100.0, atr=10.0)
        self.assertEqual((ex["reason"], ex["px"], ex["kind"]),
                         ("TP+FLIP_TP", 100.0, "maker"))
        # stop simetric: l atinge 89
        ex2 = journal2.flip_exit(-1, [bar(0, 90, 91, 88.8, 89.5)],
                                 0, tp=90.0, origin=100.0, atr=10.0)
        self.assertEqual((ex2["reason"], ex2["px"]), ("TP+FLIP_STOP", 89.0))

    def test_deschis_la_finalul_barelor_ramane_deschis(self):
        bars = [bar(0, 110, 110.5, 105, 106), bar(1, 106, 108, 104, 107)]
        self.assertIsNone(journal2.flip_exit(1, bars, 0, 110.0, 100.0, 10.0))

    def test_fara_atr_sau_origine_nu_inventeaza(self):
        bars = [bar(0, 110, 112, 99, 105)]
        self.assertIsNone(journal2.flip_exit(1, bars, 0, 110.0, 100.0, None))
        self.assertIsNone(journal2.flip_exit(1, bars, 0, 110.0, None, 10.0))


class LaneWiringTest(unittest.TestCase):
    def test_univers_core12_si_constante(self):
        self.assertEqual(playbooks.DCA1HF_SYMBOLS, playbooks.DCA_SYMBOLS)
        self.assertEqual(len(playbooks.DCA1HF_SYMBOLS), 12)
        self.assertEqual(playbooks.DCA1HF_FLIP_STOP_ATR_MULT, 0.1)
        self.assertEqual(journal2.DCA1HF_FLIP_STOP_ATR_MULT, 0.1)
        self.assertIn("DCA1HF", journal2.DCA_PLAYBOOKS)

    def test_semnal_sizing_zero_si_atr_in_context(self):
        ev = {"dir": 1, "t": 0, "close": 105.0, "atr": 2.5,
              "ladder": [[104.0, 1], [103.0, 2], [102.0, 3]],
              "stop_px": 99.0, "tp_px": 110.0,
              "info": {"leg_origin": 100.0, "leg_extreme": 110.0}}
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DCA1HF")
        self.assertEqual(sig["playbook"], "DCA1HF")
        self.assertEqual(sig["context"]["atr"], 2.5)
        self.assertEqual(sig["context"]["ladder"],
                         [[104.0, 1], [103.0, 2], [102.0, 3]])
        row = journal2.make_dca_row(sig, [], [], 105.0)
        self.assertEqual(row["sizingPct"], 0.0)

    def test_rollback_env(self):
        # DCA1HF retras 2026-12-27 (decizia lui Mihai, test corectat
        # +0,090R < baza +0,120R): implicit oprit, reactivare doar
        # explicită prin V2_DCA1HF=1 (rollback), ca PB6/PB6X.
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("V2_DCA1HF", None)
            self.assertFalse(v2_scan._dca1hf_enabled())
        with mock.patch.dict(os.environ, {"V2_DCA1HF": "0"}):
            self.assertFalse(v2_scan._dca1hf_enabled())
        with mock.patch.dict(os.environ, {"V2_DCA1HF": "1"}):
            self.assertTrue(v2_scan._dca1hf_enabled())

    def test_mesaje_etichetate_flip(self):
        import measure
        post = measure.PlaybookPosterior()
        row = {"dir": 1, "sym": "BTCUSDT", "invalidare": 99.0, "tp1": 110.0,
               "context": {"ladder": [[104.0, 1], [103.0, 2], [102.0, 3]]}}
        msg = v2_scan.build_dca_armed_message(row, post, "exploratory", "DCA1HF")
        self.assertIn("DCA1HF EXPLORATORIU", msg)
        self.assertIn("flip", msg)
        self.assertIn("sizing 0", msg)
        flip = {"dir": -1, "entry_px": 110.0, "stop_px": 110.25,
                "target_px": 100.0, "qty": 6}
        fmsg = v2_scan.build_dca1hf_flip_message(row, flip, post, "exploratory")
        self.assertIn("flip deschis", fmsg)
        self.assertIn("SHORT", fmsg)
        self.assertIn("sizing 0", fmsg)


if __name__ == "__main__":
    unittest.main()
