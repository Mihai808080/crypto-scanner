"""scanner.py fără SyntaxWarning; mesajul TEST_PING se construiește corect.

Regresie 2026-12-15: concatenarea implicită urmată de o expresie
condițională între paranteze era parsată ca apel de funcție pe string
(SyntaxWarning „'str' object is not callable") — calea TEST_PING ar fi
crăpat la rulare. Fix: „+" explicit.
"""
import os
import unittest
import warnings
from unittest import mock

import scanner


class TestScannerSyntax(unittest.TestCase):
    def test_fara_syntax_warning(self):
        path = os.path.join(os.path.dirname(__file__), "..", "scanner.py")
        with open(path, encoding="utf-8") as f:
            src = f.read()
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            compile(src, "scanner.py", "exec")
        syntax_warnings = [w for w in caught if issubclass(w.category, SyntaxWarning)]
        self.assertEqual(syntax_warnings, [])

    def _test_ping_message(self, sfp_alerts):
        sent = []
        with mock.patch.dict(os.environ, {"TEST_PING": "1"}), \
             mock.patch.object(scanner, "SFP_ALERTS", sfp_alerts), \
             mock.patch.object(scanner, "send_telegram",
                               side_effect=lambda t: sent.append(t) or True):
            scanner.main()
        self.assertEqual(len(sent), 1)
        return sent[0]

    def test_test_ping_sfp_oprit(self):
        msg = self._test_ping_message(False)
        self.assertIn("Test crypto-scanner", msg)
        self.assertIn("Alertele SFP sunt oprite.", msg)

    def test_test_ping_sfp_pornit(self):
        msg = self._test_ping_message(True)
        self.assertIn("alerte SETUP (SFP)", msg)


if __name__ == "__main__":
    unittest.main()
