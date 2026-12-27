"""Alertele SFP oprite implicit (decizia 2026-12-14, după PB1X) +
jurnalul PB1 oprit implicit (decizia lui Mihai, 2026-12-27).

Cu SFP_ALERTS oprit, scan_pass nu apelează sfp.scan_sfp (nicio alertă
SFP); cu SFP_ALERTS pornit, îl apelează per simbol. Jurnalizarea PB1
din v2 e oprită implicit (V2_PB1); reactivare doar V2_PB1=1.
"""
import os
import unittest
from unittest import mock

import scanner


class TestSfpAlertsOff(unittest.TestCase):
    def _run_pass(self, sfp_alerts):
        calls = []
        with mock.patch.object(scanner, "SFP_ALERTS", sfp_alerts), \
             mock.patch.object(scanner, "check_price_alerts", lambda: None), \
             mock.patch.object(scanner, "load_watchlist_cloud", lambda: []), \
             mock.patch.object(scanner, "scan_universe", lambda: None), \
             mock.patch.object(scanner.sfp, "scan_sfp",
                               lambda sym, send: calls.append(sym)), \
             mock.patch.object(scanner.time, "sleep", lambda s: None):
            scanner.scan_pass()
        return calls

    def test_default_off(self):
        self.assertFalse(scanner.SFP_ALERTS)

    def test_off_no_sfp_scan(self):
        self.assertEqual(self._run_pass(False), [])

    def test_on_scans_each_symbol(self):
        self.assertEqual(self._run_pass(True), scanner.SFP_SYMBOLS)



class TestPb1JournalOff(unittest.TestCase):
    """Jurnalul PB1 oprit implicit (decizia lui Mihai, 2026-12-27, după PB1X).

    Fără V2_PB1, loop_iteration nu scanează PB1 (fără detector, fără
    rânduri noi); reactivarea e doar explicită, V2_PB1=1. Rezolvarea
    rândurilor deschise continuă (în _resolve_cycle, neatinsă aici).
    """

    def _run_iteration(self, env):
        import journal2
        import v2_scan
        state = journal2.default_state()
        full_env = {"V2_PB6": "0", "V2_PB6X": "0", "V2_DCA": "0",
                    "V2_DCAX": "0", "V2_DW3": "0",
                    "V2_DCA1HT": "0", "V2_DCA1HF": "0"}
        full_env.update(env)
        with mock.patch.dict(os.environ, full_env), \
                mock.patch.object(v2_scan, "_prune"), \
                mock.patch.object(v2_scan, "_context_snapshot"), \
                mock.patch.object(v2_scan, "_resolve_cycle", return_value={}), \
                mock.patch.object(v2_scan, "_scan_pb1", return_value=0) as scan, \
                mock.patch.object(journal2, "save_state"):
            if "V2_PB1" not in env:
                os.environ.pop("V2_PB1", None)
            v2_scan.loop_iteration(state, 0)
        return scan

    def test_implicit_oprit_dupa_decizia_2026_12_27(self):
        import v2_scan
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("V2_PB1", None)
            self.assertFalse(v2_scan._pb1_enabled())
        with mock.patch.dict(os.environ, {"V2_PB1": "0"}):
            self.assertFalse(v2_scan._pb1_enabled())
        with mock.patch.dict(os.environ, {"V2_PB1": "1"}):
            self.assertTrue(v2_scan._pb1_enabled())

    def test_oprit_nu_scaneaza_pb1(self):
        self._run_iteration({}).assert_not_called()
        self._run_iteration({"V2_PB1": "0"}).assert_not_called()

    def test_reactivat_explicit_scaneaza_pb1(self):
        self._run_iteration({"V2_PB1": "1"}).assert_called_once()


if __name__ == "__main__":
    unittest.main()
