"""Nume clare în alertele Telegram (cererea lui Mihai, 2026-12-27).

Fiecare mesaj de lane activ arată numele clar + codul tehnic în paranteze
+ linia scurtă ce face strategia. Jurnalul păstrează codurile tehnice.
"""
import unittest

import lane_names
import measure
import v2_scan

ROW = {"dir": 1, "sym": "BTCUSDT", "invalidare": 99.0, "tp1": 110.0,
       "entryRef": 100.0, "exitPx": 110.0, "exitReason": "TP", "rMultiple": 1.0,
       "context": {"ladder": [[104.0, 1], [103.0, 2], [102.0, 3]],
                   "fills": [[0, 104.0, "limit", 1, 0]]}}

EXPECTED = {
    "DCA1H": "DCA bază (DCA1H)",
    "DCA1HX": "DCA 38 monede (DCA1HX)",
    "DW3": "DCA ponderi mari (DW3)",
    "DCA1HT": "DCA trailing (DCA1HT)",
}


class TestLaneNames(unittest.TestCase):
    def test_nume_si_descrieri(self):
        for code, name in EXPECTED.items():
            self.assertEqual(lane_names.lane_display_name(code), name)
            self.assertTrue(lane_names.lane_description(code))
        # cod retras/necunoscut: rămâne ca atare, fără descriere inventată
        self.assertEqual(lane_names.lane_display_name("DCA1HF"), "DCA1HF")
        self.assertEqual(lane_names.lane_description("DCA1HF"), "")
        self.assertIsNone(lane_names.lane_desc_line("DCA1HF"))
        # absolvire per monedă
        self.assertEqual(lane_names.lane_display_name("DCA1HX/BTCUSDT"),
                         "DCA 38 monede (DCA1HX)/BTCUSDT")

    def test_toate_mesajele_au_numele_clar(self):
        post = measure.PlaybookPosterior()
        fill = (0, 104.0, "limit", 1, 0)
        for code, name in EXPECTED.items():
            msgs = [
                v2_scan.build_dca_armed_message(ROW, post, "exploratory", code),
                v2_scan.build_dca_fill_message(ROW, fill, [fill], post, "exploratory", code),
                v2_scan.build_dca_exit_message(ROW, post, "exploratory", code),
                v2_scan.build_dca_status_message("pause", post, code),
            ]
            for msg in msgs:
                self.assertIn(name, msg)
                self.assertIn(lane_names.lane_description(code), msg)


if __name__ == "__main__":
    unittest.main()
