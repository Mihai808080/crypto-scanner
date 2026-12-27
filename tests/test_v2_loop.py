"""Teste bucla de producție v2 (v2_scan.run_loop / loop_iteration).

Ceas fals + dependențe mock-uite (bare, funding, Telegram, blackout):
- în afara ferestrei de sesiune PB1 nu se scanează (nici fetch de bare);
- sizing 0 pe prior → semnalul se jurnalizează cu motiv, fără alertă;
- cu evidență forward (posterioare seed-uite local) → alertă trimisă,
  marcată doar după trimitere reușită, cu retry la eșec;
- dedupe: același semnal pe aceeași bară se jurnalizează o singură dată;
- snapshot-ul de context 4h se ia o dată per bară 4h;
- rulare uscată: niciun apel HTTP spre jurnal fără credențiale.

Rulare: python3 -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2
import measure
import v2_scan

M5 = 300000
H4 = 4 * 3600 * 1000


def _ts(y, mo, d, h, mi):
    return int(datetime(y, mo, d, h, mi, tzinfo=timezone.utc).timestamp() * 1000)


NOW_IN = _ts(2026, 1, 5, 7, 20)      # luni 07:20 UTC — în fereastra Londra
BAR_IN = _ts(2026, 1, 5, 7, 15)      # ultima bară M5 închisă
NOW_OUT = _ts(2026, 1, 5, 10, 0)     # în afara ferestrelor


def _bar(t, o=100.0, h=100.5, l=99.5, c=100.0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": 10.0, "tb": 5.0}


def _bars5m(bar_ts):
    bars = [_bar(bar_ts - (199 - i) * M5) for i in range(200)]
    bars.append(_bar(bar_ts + M5))  # bara în formare
    return bars


def _signal(bar_ts=BAR_IN):
    return {"playbook": "PB1", "symbol": "DOGEUSDT", "dir": 1, "bar_ts": bar_ts,
            "entry_ref": 100.0, "entry_signal": 100.4, "invalidare": 99.0,
            "tp1": 101.0, "tp2": 103.0, "valid_until_ms": bar_ts + 1800000,
            "context": {"regime": None, "funding_rate": 0.001, "funding_grade": "B",
                        "level_kind": "eq_low", "cost_r": None, "in_window": True,
                        "windows_mode": "utc"}}


def _seeded_state():
    """Stare cu evidență forward PB1: 40 de trade-uri umplute, expectancy pozitiv."""
    state = journal2.default_state()
    for i in range(40):
        row = journal2.make_row(
            {"playbook": "PB1", "symbol": "DOGEUSDT", "dir": 1,
             "bar_ts": BAR_IN - (40 - i) * 24 * 3600 * 1000,
             "entry_ref": 100.0, "entry_signal": 100.0, "invalidare": 99.0,
             "tp1": 101.0, "tp2": 103.0, "valid_until_ms": 0, "context": {}},
            {}, {"allowed": True, "reasons": []}, 0.5, 100.0)
        row.update({"filled": True, "exitReason": "TP2",
                    "rMultiple": 0.3 + (i % 3) * 0.05})
        state["local_resolved"].append(row)
    return state


class _LoopBase(unittest.TestCase):
    def setUp(self):
        self.state_path = tempfile.mktemp(suffix=".json")
        self.env = mock.patch.dict(os.environ, {
            "V2_SYMBOLS": "DOGEUSDT", "V2_PB1": "1", "V2_PB1_SYMBOLS": "DOGEUSDT",
            "SIGNALS_URL": "", "ALERTS_KEY": "", "TG_TOKEN": "", "TG_CHAT_ID": "",
        })
        self.env.start()
        self.addCleanup(self.env.stop)
        self.addCleanup(lambda: os.path.exists(self.state_path) and os.remove(self.state_path))

        def fake_get_bars(sym, iv, lim):
            if iv == "5m":
                # O bară de fill + una plată: rândul rămâne deschis.
                return ([_bar(BAR_IN + M5, o=100.3, h=100.4, l=99.9, c=100.2),
                         _bar(BAR_IN + 2 * M5)], "binance")
            return ([_bar(BAR_IN - (199 - i) * H4) for i in range(200)], "binance")

        self.get_bars = mock.Mock(side_effect=fake_get_bars)
        self.get_bars_forming = mock.Mock(
            side_effect=lambda s, iv, lim: (_bars5m(BAR_IN), "binance"))
        self.pb1 = mock.Mock(return_value=_signal())
        self.send = mock.Mock(return_value=True)
        patches = [
            mock.patch.object(v2_scan, "_state_path", return_value=self.state_path),
            mock.patch.object(v2_scan.data2, "get_bars", self.get_bars),
            mock.patch.object(v2_scan.data2, "get_bars_with_forming", self.get_bars_forming),
            mock.patch.object(v2_scan.data2, "funding_history", return_value=[]),
            mock.patch.object(v2_scan.playbooks, "pb1_sfp", self.pb1),
            mock.patch.object(v2_scan.scanner, "send_telegram", self.send),
            mock.patch.object(v2_scan.scanner, "estimate_slippage", return_value=0.0002),
            mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)


class TestWindowGate(_LoopBase):
    def test_outside_window_no_scan(self):
        state = journal2.default_state()
        v2_scan.loop_iteration(state, NOW_OUT)
        self.pb1.assert_not_called()
        self.get_bars_forming.assert_not_called()
        self.assertEqual(state["pending_rows"], [])


class TestSizingGate(_LoopBase):
    def test_zero_sizing_journals_without_alert(self):
        state = journal2.default_state()
        with mock.patch.object(journal2.requests, "post") as post:
            v2_scan.loop_iteration(state, NOW_IN)
        post.assert_not_called()  # uscat: niciun HTTP spre jurnal
        self.send.assert_not_called()
        self.assertEqual(len(state["pending_rows"]), 1)
        row = state["pending_rows"][0]
        self.assertIn("sizing_zero_fara_evidenta", row["gates"]["reasons"])
        self.assertFalse(row["gates"]["allowed"])
        self.assertEqual(row["sizingPct"], 0.0)


class TestAlertFlow(_LoopBase):
    def test_alert_after_evidence_and_retry_on_failure(self):
        state = _seeded_state()
        post = journal2.posteriors_from_rows(state["local_resolved"])["PB1"]
        self.assertGreater(measure.sizing_fraction(post), 0)

        self.send.side_effect = [False, True]
        v2_scan.loop_iteration(state, NOW_IN)
        row_id = f"PB1-DOGEUSDT-{BAR_IN}"
        self.assertIn(row_id, state["pending_alerts"])     # eșec → coadă retry
        self.assertNotIn(row_id, state["alerted"])          # nemarcat pe eșec
        self.assertEqual(len(state["pending_rows"]), 1)     # jurnalizat o dată

        v2_scan.loop_iteration(state, NOW_IN + 60_000)
        self.assertIn(row_id, state["alerted"])             # retry reușit → marcat
        self.assertNotIn(row_id, state["pending_alerts"])
        self.assertEqual(len(state["pending_rows"]), 1)     # dedupe: tot un rând
        sent_text = self.send.call_args[0][0]
        self.assertIn("PB1 v2", sent_text)
        self.assertIn("Risc propus", sent_text)

    def test_alert_expires_after_30min(self):
        state = _seeded_state()
        self.send.return_value = False
        v2_scan.loop_iteration(state, NOW_IN)
        row_id = f"PB1-DOGEUSDT-{BAR_IN}"
        self.assertIn(row_id, state["pending_alerts"])
        v2_scan.loop_iteration(state, BAR_IN + 31 * 60 * 1000)
        self.assertNotIn(row_id, state["pending_alerts"])
        self.assertNotIn(row_id, state["alerted"])


class TestContextAndLoop(_LoopBase):
    def test_context_snapshot_once_per_4h_bar(self):
        # PB6 (activ implicit) face propriile fetch-uri 4h; aici măsurăm doar snapshot-ul de context
        patcher = mock.patch.dict(os.environ, {"V2_PB6": "0", "V2_PB6X": "0", "V2_DCA": "0", "V2_DCAX": "0", "V2_DW3": "0",
                                               "V2_DCA1HT": "0", "V2_DCA1HF": "0"})
        patcher.start()
        self.addCleanup(patcher.stop)
        state = journal2.default_state()
        v2_scan.loop_iteration(state, NOW_IN)
        calls_4h = [c for c in self.get_bars.call_args_list if c.args[1] == "4h"]
        v2_scan.loop_iteration(state, NOW_IN + 60_000)
        calls_4h_after = [c for c in self.get_bars.call_args_list if c.args[1] == "4h"]
        self.assertEqual(len(calls_4h), 1)
        self.assertEqual(len(calls_4h_after), 1)  # aceeași bară 4h → fără re-fetch
        self.assertIn("DOGEUSDT", state["context"])

    def test_run_loop_max_iters_and_state_saved(self):
        clock = {"now": NOW_IN}
        sleeps = []

        def sleep_fn(s):
            sleeps.append(s)
            clock["now"] += int(s * 1000)

        rc = v2_scan.run_loop(now_fn=lambda: clock["now"], sleep_fn=sleep_fn, max_iters=2)
        self.assertEqual(rc, 0)
        self.assertEqual(len(sleeps), 1)
        self.assertTrue(os.path.exists(self.state_path))
        loaded = journal2.load_state(self.state_path)
        self.assertEqual(len(loaded["pending_rows"]), 1)


class TestMessage(unittest.TestCase):
    def test_message_shows_sizing_and_levels(self):
        row = journal2.make_row(_signal(), {"regime": "range", "funding_grade": "A",
                                            "cost_r": 0.12},
                                {"allowed": True, "reasons": []}, 0.5, 100.2)
        post = measure.PlaybookPosterior()
        post.update([(BAR_IN - i * H4, 0.3) for i in range(40)])
        msg = v2_scan.build_pb1_message(row, post)
        self.assertIn("PB1 v2", msg)
        self.assertIn("0.50%", msg)
        self.assertIn("P(edge&gt;0)", msg)


if __name__ == "__main__":
    unittest.main()
