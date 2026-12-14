"""Alertele SFP oprite implicit (decizia 2026-12-14, după PB1X).

Cu SFP_ALERTS oprit, scan_pass nu apelează sfp.scan_sfp (nicio alertă
SFP); cu SFP_ALERTS pornit, îl apelează per simbol. Jurnalizarea SFP
trăiește în v2 (PB1) și nu e afectată.
"""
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


if __name__ == "__main__":
    unittest.main()
