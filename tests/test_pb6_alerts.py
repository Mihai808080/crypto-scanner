"""Alerte informative PB6 (decizia lui Mihai, 2026-12-14).

Alertele sunt etichetate exploratoriu/nevalidat, fără sugestie de risc,
trimise o singură dată (marcare după succes), amânate în blackout de
știri, sărite dacă semnalul e vechi. Jurnalizarea și sizing 0 nu se
schimbă.
"""
import os
import unittest
from unittest import mock

import measure
import v2_scan


def _row(bar_ts=1_700_000_000_000, allowed=True, alert_gates=()):
    return {
        "id": f"PB6-BTCUSDT-{bar_ts}", "v": 2, "playbook": "PB6",
        "sym": "BTCUSDT", "barTs": bar_ts, "dir": 1,
        "entryRef": 100.0, "entryExec": 100.5, "invalidare": 97.0,
        "slPct": 0.03, "sizingPct": 0.0,
        "gates": {"allowed": allowed, "reasons": []},
        "context": {"cost_r": 0.05, "alert_gates": list(alert_gates)},
        "exitReason": None, "exitPx": None, "exitTs": None, "rMultiple": None,
    }


class TestPb6Alerts(unittest.TestCase):
    def setUp(self):
        self.post = measure.PlaybookPosterior()
        self.state = {}

    def test_entry_message_labeled_exploratory(self):
        msg = v2_scan.build_pb6_entry_message(_row(), self.post, "exploratory")
        self.assertIn("EXPLORATORIU", msg)
        self.assertIn("NEVALIDATĂ", msg)
        self.assertIn("sizing 0", msg)
        self.assertIn("Forward PB6", msg)
        self.assertNotIn("Risc propus", msg)

    def test_entry_message_concrete_prices(self):
        row = _row()
        row["context"]["exit_ch"] = 95.0
        msg = v2_scan.build_pb6_entry_message(row, self.post, "exploratory")
        # entry 100, SL 97 → risc 3 → +1R 103, +2R 106, +3R 109
        self.assertIn("Entry ≈ <b>100</b>", msg)
        self.assertIn("SL: <b>97</b>", msg)
        self.assertIn("+1R 103", msg)
        self.assertIn("+2R 106", msg)
        self.assertIn("+3R 109", msg)
        self.assertIn("close 4h sub 95", msg)

    def test_entry_alert_sent_once(self):
        sent = []
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: sent.append(t) or True), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}):
            now = _row()["barTs"] + 60_000
            self.assertTrue(v2_scan._pb6_send_entry_alert(
                self.state, _row(), self.post, "exploratory", now))
            self.assertFalse(v2_scan._pb6_send_entry_alert(
                self.state, _row(), self.post, "exploratory", now))
        self.assertEqual(len(sent), 1)

    def test_alerts_off_no_send(self):
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: self.fail("nu trebuie trimis")), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "0"}):
            now = _row()["barTs"] + 60_000
            self.assertFalse(v2_scan._pb6_send_entry_alert(
                self.state, _row(), self.post, "exploratory", now))

    def test_suppressed_row_no_alert(self):
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: self.fail("nu trebuie trimis")), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}):
            now = _row()["barTs"] + 60_000
            self.assertFalse(v2_scan._pb6_send_entry_alert(
                self.state, _row(allowed=False), self.post, "exploratory", now))

    def test_stale_entry_skipped(self):
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: self.fail("nu trebuie trimis")), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}):
            row = _row()
            now = row["barTs"] + v2_scan.PB6_ALERT_MAX_AGE_MS + 1
            self.assertFalse(v2_scan._pb6_send_entry_alert(
                self.state, row, self.post, "exploratory", now))
            self.assertEqual(self.state["pb6_alerted"][f"{row['id']}:entry"],
                             "skipped_stale")

    def test_blackout_defers_then_sends(self):
        sent = []
        row = _row(alert_gates=["blackout_stiri"])
        now = row["barTs"] + 60_000
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: sent.append(t) or True), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}), \
             mock.patch.object(v2_scan.risk, "news_blackout_active",
                               return_value=True):
            self.assertFalse(v2_scan._pb6_send_entry_alert(
                self.state, row, self.post, "exploratory", now))
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: sent.append(t) or True), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}), \
             mock.patch.object(v2_scan.risk, "news_blackout_active",
                               return_value=False):
            self.assertTrue(v2_scan._pb6_send_entry_alert(
                self.state, row, self.post, "exploratory", now))
        self.assertEqual(len(sent), 1)

    def test_exit_alert_once_with_result(self):
        row = _row()
        row.update({"exitReason": "CHANNEL", "exitPx": 112.0,
                    "exitTs": row["barTs"] + 10 * 14_400_000, "rMultiple": 2.4})
        sent = []
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: sent.append(t) or True), \
             mock.patch.object(v2_scan.journal2, "journal_configured",
                               return_value=True), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}):
            n = v2_scan._pb6_send_exit_alerts(self.state, [row], self.post, "exploratory")
            n2 = v2_scan._pb6_send_exit_alerts(self.state, [row], self.post, "exploratory")
        self.assertEqual((n, n2), (1, 0))
        self.assertIn("+2.400R", sent[0])
        self.assertIn("CHANNEL", sent[0])

    def test_status_messages(self):
        self.assertIn("PAUZĂ", v2_scan.build_pb6_status_message("pause", self.post))
        self.assertIn("CANDIDAT", v2_scan.build_pb6_status_message("candidate", self.post))


if __name__ == "__main__":
    unittest.main()


class TestPb6Charts(unittest.TestCase):
    def _bars(self, n=120):
        base = 1_700_000_000_000
        bars = []
        px = 100.0
        for k in range(n):
            o = px
            c = px * (1.001 if k % 3 else 0.999)
            bars.append({"t": base + k * 14_400_000, "o": o,
                         "h": max(o, c) * 1.002, "l": min(o, c) * 0.998,
                         "c": c, "v": 1.0})
            px = c
        return bars

    def test_render_png(self):
        import chart as chart_mod
        bars = self._bars()
        row = _row(bar_ts=bars[80]["t"])
        png = chart_mod.render_pb6_chart(bars, row, "entry")
        self.assertTrue(png and png[:8] == b"\x89PNG\r\n\x1a\n")

    def test_send_with_chart_photo(self):
        import v2_scan as vs
        bars = self._bars()
        row = _row(bar_ts=bars[80]["t"])
        with mock.patch.object(vs.scanner, "send_telegram_photo", return_value=True) as ph, \
             mock.patch.dict(os.environ, {"V2_PB6_CHARTS": "1"}):
            self.assertTrue(vs._pb6_send_with_chart(row, "text", "entry", bars))
        ph.assert_called_once()

    def test_chart_failure_falls_back_to_text(self):
        import v2_scan as vs
        bars = self._bars()
        row = _row(bar_ts=bars[80]["t"])
        with mock.patch("chart.render_pb6_chart", return_value=None), \
             mock.patch.object(vs.scanner, "send_telegram", return_value=True) as tg, \
             mock.patch.dict(os.environ, {"V2_PB6_CHARTS": "1"}):
            self.assertTrue(vs._pb6_send_with_chart(row, "text", "entry", bars))
        tg.assert_called_once_with("text")

    def test_charts_off_text_only(self):
        import v2_scan as vs
        row = _row()
        with mock.patch.object(vs.scanner, "send_telegram", return_value=True) as tg, \
             mock.patch.dict(os.environ, {"V2_PB6_CHARTS": "0"}):
            self.assertTrue(vs._pb6_send_with_chart(row, "text", "entry", []))
        tg.assert_called_once_with("text")
