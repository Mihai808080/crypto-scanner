"""Teste lane DCA1HX: univers extins separat, jurnal/alerte proprii, absolvire per monedă."""
import unittest
from unittest import mock

import journal2
import measure
import playbooks
import v2_scan
from tests.test_dca_live import bars1h_series


class TestDcaxUniverse(unittest.TestCase):
    def test_univers_38_fara_suprapunere(self):
        self.assertEqual(len(playbooks.DCA1HX_SYMBOLS), 38)
        self.assertEqual(playbooks.DCA1HX_SYMBOLS, playbooks.PB6X_SYMBOLS)
        self.assertFalse(set(playbooks.DCA1HX_SYMBOLS) & set(playbooks.PB6_SYMBOLS))

    def test_semnal_playbook_dcax(self):
        bars, ctx = bars1h_series()
        ev = [e for e in playbooks.dca_events(bars, ctx) if e.get("ladder") and not e.get("fails")][0]
        sig = playbooks.dca_signal_from_event("RENDERUSDT", ev, playbook="DCA1HX")
        self.assertEqual(sig["playbook"], "DCA1HX")
        row = journal2.make_dca_row(sig, [], [], ev["close"])
        self.assertEqual(row["playbook"], "DCA1HX")
        self.assertTrue(row["id"].startswith("DCA1HX-RENDERUSDT-"))


class TestDcaxScan(unittest.TestCase):
    def _scan(self):
        bars, ctx = bars1h_series()
        state = journal2.default_state()
        sym = "RENDERUSDT"
        ev = [e for e in playbooks.dca_events(bars, ctx) if e.get("ladder") and not e.get("fails")][0]
        idx = next(i for i, b in enumerate(bars) if b["t"] == ev["t"])
        bars = bars[:idx + 30]  # fereastra scanării: evenimentul în ultimele 48 de bare
        state["dcax_seen"][sym] = bars[idx - 1]["t"]
        sent = []

        def fake_push(rows, state):
            state["pending_rows"].extend(rows)
            return True

        with mock.patch.object(journal2, "push_rows", side_effect=fake_push), \
             mock.patch.object(v2_scan.data2, "get_bars",
                               side_effect=lambda s, iv, lim: (bars if iv == "1h" else ctx, "test")), \
             mock.patch.object(v2_scan, "_dcax_symbols", return_value=[sym]), \
             mock.patch.object(v2_scan.scanner, "send_telegram",
                               side_effect=lambda t: sent.append(t) or True), \
             mock.patch.object(v2_scan.scanner, "send_telegram_photo",
                               side_effect=lambda p, t: sent.append(t) or True), \
             mock.patch.object(v2_scan, "_alerts_enabled", return_value=True), \
             mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False):
            n = v2_scan._scan_dcax(state, ev["t"] + 3600 * 1000, {})  # alertă proaspătă (<8h)
        return state, n, sent

    def test_jurnalizeaza_si_alerteaza_dcax(self):
        state, n, sent = self._scan()
        rows = [r for r in state["pending_rows"] if r.get("playbook") == "DCA1HX"]
        self.assertGreaterEqual(len(rows), 1)
        self.assertTrue(any("DCA 38 monede (DCA1HX) EXPLORATORIU" in t for t in sent))
        self.assertTrue(any("NETESTATĂ pe acest univers" in t for t in sent))
        self.assertFalse(any(r.get("playbook") == "DCA1H" for r in state["pending_rows"]))

    def test_posterior_separat(self):
        rows = []
        for i in range(3):
            rows.append({"v": 2, "playbook": "DCA1H", "sym": "BTCUSDT", "barTs": 1000 + i,
                         "filled": True, "rMultiple": 0.5, "exitReason": "TP"})
            rows.append({"v": 2, "playbook": "DCA1HX", "sym": "RENDERUSDT", "barTs": 2000 + i,
                         "filled": True, "rMultiple": -0.4, "exitReason": "STOP"})
        posts = journal2.posteriors_from_rows(rows)
        self.assertEqual(posts["DCA1H"].n, 3)
        self.assertEqual(posts["DCA1HX"].n, 3)
        self.assertGreater(posts["DCA1H"].mean_r, 0)
        self.assertLess(posts["DCA1HX"].mean_r, 0)


class TestDcaScanLog(unittest.TestCase):
    """Linia de log a scanării orare DCA (observabilitate, 2026-12-15)."""

    def _run(self, bars, ctx, seen_ts, now_ms):
        import logging
        state = journal2.default_state()
        sym = "RENDERUSDT"
        state["dcax_seen"][sym] = seen_ts
        records = []

        class _Capture(logging.Handler):
            def emit(self, record):
                records.append(record.getMessage())

        logger = logging.getLogger("v2_scan")
        handler = _Capture(level=logging.INFO)
        old_level = logger.level
        logger.setLevel(logging.INFO)
        logger.addHandler(handler)
        try:
            with mock.patch.object(journal2, "push_rows", return_value=True), \
                 mock.patch.object(v2_scan.data2, "get_bars",
                                   side_effect=lambda s, iv, lim: (bars if iv == "1h" else ctx, "test")), \
                 mock.patch.object(v2_scan, "_dcax_symbols", return_value=[sym]), \
                 mock.patch.object(v2_scan.scanner, "send_telegram", return_value=True), \
                 mock.patch.object(v2_scan.scanner, "send_telegram_photo", return_value=True), \
                 mock.patch.object(v2_scan, "_alerts_enabled", return_value=True), \
                 mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False):
                n = v2_scan._scan_dcax(state, now_ms, {})
        finally:
            logger.removeHandler(handler)
            logger.setLevel(old_level)
        return n, [r for r in records if "scan orar" in r]

    def test_log_cu_armare(self):
        bars, ctx = bars1h_series()
        ev = [e for e in playbooks.dca_events(bars, ctx) if e.get("ladder") and not e.get("fails")][0]
        idx = next(i for i, b in enumerate(bars) if b["t"] == ev["t"])
        bars = bars[:idx + 30]
        n, lines = self._run(bars, ctx, bars[idx - 1]["t"], ev["t"] + 3600 * 1000)
        self.assertGreaterEqual(n, 1)
        self.assertEqual(len(lines), 1)
        self.assertIn("DCA1HX scan orar: 1 monede cu bară nouă,", lines[0])
        self.assertIn(f"{n} scări jurnalizate", lines[0])

    def test_log_fara_armare(self):
        bars, ctx = bars1h_series()
        ev = [e for e in playbooks.dca_events(bars, ctx) if e.get("ladder") and not e.get("fails")][0]
        idx = next(i for i, b in enumerate(bars) if b["t"] == ev["t"])
        bars = bars[:idx]  # evenimentul nu e încă în fereastră (cauzal)
        n, lines = self._run(bars, ctx, bars[idx - 2]["t"], bars[-1]["t"] + 3600 * 1000)
        self.assertEqual(n, 0)
        self.assertEqual(lines, ["DCA1HX scan orar: 1 monede cu bară nouă, 0 scări jurnalizate"])

    def test_fara_bara_noua_fara_log(self):
        bars, ctx = bars1h_series()
        n, lines = self._run(bars, ctx, bars[-1]["t"], bars[-1]["t"] + 3600 * 1000)
        self.assertEqual(n, 0)
        self.assertEqual(lines, [])


class TestDcaxGraduation(unittest.TestCase):
    def test_absolvire_o_data(self):
        state = journal2.default_state()
        rows = []
        for i in range(35):
            rows.append({"v": 2, "playbook": "DCA1HX", "sym": "RENDERUSDT",
                         "barTs": 1704067200000 + i * 86400000,
                         "filled": True, "rMultiple": 0.35, "exitReason": "TP"})
        sent = []
        with mock.patch.object(v2_scan, "_journal_rows", return_value=rows), \
             mock.patch.object(v2_scan, "_dcax_alerts_enabled", return_value=True), \
             mock.patch.object(journal2, "journal_configured", return_value=True), \
             mock.patch.object(v2_scan.scanner, "send_telegram",
                               side_effect=lambda t: sent.append(t) or True):
            n1 = v2_scan._dcax_graduation_check(state)
            n2 = v2_scan._dcax_graduation_check(state)
        self.assertEqual(n1, 1)
        self.assertEqual(n2, 0)  # o singură dată
        self.assertIn("RENDERUSDT", state["dcax_graduated"])
        self.assertIn("monedă absolventă", sent[0])


if __name__ == "__main__":
    unittest.main()
