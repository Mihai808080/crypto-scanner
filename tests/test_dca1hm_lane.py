"""Lane DCA1HM „DCA lună" (era 2026-12-28, decizia lui Mihai): DCA bază
core-12 cu filtru calendar V2 — setup acceptat doar ±3 zile de lună plină
(long) / lună nouă (short), exact ca testul pre-înregistrat 2026-12-28
(n=201, +0,445R, 3,10 R/lună, Holm cumulat m=84 trece; exploratoriu).
Paper, sizing 0. RETRAS 2026-12-28 (nu s-a replicat pe istoric nevăzut):
implicit oprit, rollback V2_DCA1HM=1."""
import importlib.util
import os
import unittest
from unittest import mock

import journal2
import lane_names
import playbooks
import v2_scan

DAY_MS = 86400 * 1000
REF_MS = int(playbooks.MOON_REF_NEW_TS * 1000)  # lună nouă de referință
FULL_MS = REF_MS + int(playbooks.MOON_SYNODIC_DAYS / 2 * DAY_MS)


class MoonFilterTest(unittest.TestCase):
    def test_long_doar_luna_plina(self):
        self.assertTrue(playbooks.dca1hm_moon_ok(1, FULL_MS))
        self.assertTrue(playbooks.dca1hm_moon_ok(1, FULL_MS + 3 * DAY_MS - 1))
        self.assertTrue(playbooks.dca1hm_moon_ok(1, FULL_MS - 3 * DAY_MS + 1))
        self.assertFalse(playbooks.dca1hm_moon_ok(1, FULL_MS + 3 * DAY_MS + 3600 * 1000))
        self.assertFalse(playbooks.dca1hm_moon_ok(1, REF_MS))  # lună nouă: nu long

    def test_short_doar_luna_noua(self):
        self.assertTrue(playbooks.dca1hm_moon_ok(-1, REF_MS))
        self.assertTrue(playbooks.dca1hm_moon_ok(-1, REF_MS + 3 * DAY_MS - 1))
        self.assertTrue(playbooks.dca1hm_moon_ok(-1, REF_MS - 3 * DAY_MS + 1))
        self.assertFalse(playbooks.dca1hm_moon_ok(-1, REF_MS + 3 * DAY_MS + 3600 * 1000))
        self.assertFalse(playbooks.dca1hm_moon_ok(-1, FULL_MS))  # lună plină: nu short

    def test_paritate_cu_scriptul_de_test(self):
        # Aceeași formulă ca backtests/calendar20261228/backtest_calendar.py
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                            "backtests", "calendar20261228", "backtest_calendar.py")
        spec = importlib.util.spec_from_file_location("backtest_calendar", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        base = 1767225600000  # 2026-01-01 UTC
        for k in range(0, 400):
            ts = base + k * 37 * 3600 * 1000
            for d in (1, -1):
                self.assertEqual(playbooks.dca1hm_moon_ok(d, ts),
                                 mod.v2({"sig_ts": ts, "dir": d}),
                                 f"ts={ts} dir={d}")


class LaneWiringTest(unittest.TestCase):
    def test_univers_core12_si_jurnal(self):
        self.assertEqual(playbooks.DCA1HM_SYMBOLS, playbooks.DCA_SYMBOLS)
        self.assertEqual(len(playbooks.DCA1HM_SYMBOLS), 12)
        self.assertIn("DCA1HM", journal2.DCA_PLAYBOOKS)
        self.assertIn("dca1hm_seen", journal2.default_state())

    def test_nume_clar(self):
        self.assertEqual(lane_names.lane_display_name("DCA1HM"), "DCA lună (DCA1HM)")
        self.assertIn("lună plină", lane_names.lane_description("DCA1HM"))

    def test_retras_implicit_oprit(self):
        # Retras 2026-12-28: implicit oprit; reactivare doar explicită V2_DCA1HM=1.
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("V2_DCA1HM", None)
            self.assertFalse(v2_scan._dca1hm_enabled())
        with mock.patch.dict(os.environ, {"V2_DCA1HM": "0"}):
            self.assertFalse(v2_scan._dca1hm_enabled())
        with mock.patch.dict(os.environ, {"V2_DCA1HM": "1"}):
            self.assertTrue(v2_scan._dca1hm_enabled())

    def test_mesaj_armare_etichetat_luna(self):
        import measure
        row = {"dir": 1, "sym": "BTCUSDT", "invalidare": 99.0, "tp1": 110.0,
               "context": {"ladder": [[104.0, 1], [103.0, 2], [102.0, 3]]}}
        msg = v2_scan.build_dca_armed_message(
            row, measure.PlaybookPosterior(), "exploratory", "DCA1HM")
        self.assertIn("DCA lună (DCA1HM) EXPLORATORIU", msg)
        self.assertIn("+0,445R", msg)
        self.assertIn("sizing 0", msg)
        self.assertIn("Forward DCA lună (DCA1HM)", msg)

    def test_semnal_sizing_zero(self):
        ev = {"dir": -1, "t": REF_MS, "close": 95.0, "atr": 2.5,
              "ladder": [[96.0, 1], [97.0, 2], [98.0, 3]],
              "stop_px": 101.0, "tp_px": 90.0,
              "info": {"leg_origin": 100.0, "leg_extreme": 90.0}}
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DCA1HM")
        self.assertEqual(sig["playbook"], "DCA1HM")
        row = journal2.make_dca_row(sig, [], [], 95.0)
        self.assertEqual(row["sizingPct"], 0.0)
        # în afara ferestrei: suprimat, fără fill, nu intră în posterior
        row2 = journal2.make_dca_row(sig, ["moon_window"], [], 95.0)
        self.assertEqual(row2["exitReason"], "SUPPRESSED")
        self.assertFalse(row2["filled"])


if __name__ == "__main__":
    unittest.main()
