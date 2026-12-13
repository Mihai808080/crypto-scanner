"""Teste unitare pentru reparările P0 (13 dec 2026).

Acoperă: prev_month_dir cu 200 de bare (componenta moartă C2), pragul de
scor sweep + suprimarea fără marcare (C3), marcarea anti-spam doar după
trimitere reușită (I3), retry-ul Telegram, parsarea funding-ului MEXC
(C1) și paritatea de context evaluate_symbol vs scan_universe (I1).

Rulare: python3 -m unittest discover -s tests -v
Doar stdlib — requirements rămâne doar `requests`.
"""

import os
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import scanner
import sfp

H4 = 4 * 3600 * 1000


def _bars(n, end_ts, step=H4, price=100.0):
    return [
        {"t": end_ts - (n - 1 - i) * step, "o": price, "h": price, "l": price,
         "c": price, "v": 1.0, "tb": 0.5}
        for i in range(n)
    ]


class TestPrevMonthDir(unittest.TestCase):
    def _series(self, end_dt):
        end_ts = int(end_dt.timestamp() * 1000)
        bars = _bars(200, end_ts)
        # Luna precedentă în creștere: primul open 100, ultimul close 110.
        m_start = datetime(end_dt.year, end_dt.month, 1, tzinfo=timezone.utc).timestamp() * 1000
        prev = [b for b in bars if b["t"] < m_start]
        prev[-1]["c"] = 110.0
        return bars, end_ts

    def test_200_bars_gives_direction_30_bars_gives_zero(self):
        bars, end_ts = self._series(datetime(2026, 12, 5, 20, tzinfo=timezone.utc))
        self.assertEqual(scanner.prev_month_dir(bars, end_ts), 1)
        # Cazul vechi (30 de bare): componenta era moartă.
        self.assertEqual(scanner.prev_month_dir(bars[-30:], end_ts), 0)

    def test_200_bars_cover_prev_month_for_dom_up_to_12(self):
        # Cazul cel mai strâmt: martie, luna precedentă februarie (28 zile).
        for dom in range(1, 13):
            end_dt = datetime(2026, 3, dom, 20, tzinfo=timezone.utc)
            bars, end_ts = self._series(end_dt)
            p_start = datetime(2026, 2, 1, tzinfo=timezone.utc).timestamp() * 1000
            m_start = datetime(2026, 3, 1, tzinfo=timezone.utc).timestamp() * 1000
            n_prev = sum(1 for b in bars if p_start <= b["t"] < m_start)
            self.assertGreaterEqual(n_prev, 100, f"dom={dom}: doar {n_prev} bare din luna precedentă")
            self.assertEqual(scanner.prev_month_dir(bars, end_ts), 1, f"dom={dom}")


class TestSweepThresholdAndMarking(unittest.TestCase):
    def setUp(self):
        scanner.sweep_state.clear()
        scanner.alert_registry.clear()
        self.bars = _bars(200, 1_797_000_000_000)
        self.bar_ts = self.bars[-1]["t"]

    def _run(self, sig, send_ok):
        send = mock.Mock(return_value=send_ok)
        with mock.patch.object(scanner, "get_closed_klines", return_value=self.bars), \
             mock.patch.object(scanner, "sweep_signal", return_value=sig), \
             mock.patch.object(scanner, "news_blackout_active", return_value=(False, None)), \
             mock.patch.object(scanner, "send_telegram", send):
            scanner.scan_symbol_sweep("DOGEUSDT")
        return send

    def test_below_threshold_suppressed_without_marking(self):
        send = self._run({"score": scanner.SWEEP_MIN_SCORE - 1, "dir": 1}, send_ok=True)
        send.assert_not_called()
        st = scanner.sweep_state["DOGEUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)
        self.assertEqual(st["last_alert_ts"], 0)
        self.assertEqual(st["suppressed_bar_ts"], self.bar_ts)

    def test_failed_send_leaves_state_unmarked(self):
        self._run({"score": 90, "dir": 1}, send_ok=False)
        st = scanner.sweep_state["DOGEUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)

    def test_successful_send_marks_state(self):
        self._run({"score": 90, "dir": -1}, send_ok=True)
        st = scanner.sweep_state["DOGEUSDT"]
        self.assertEqual(st["prev_dir"], -1)
        self.assertEqual(st["last_bar_ts"], self.bar_ts)
        self.assertGreater(st["last_alert_ts"], 0)


class TestAlertSymbolMarking(unittest.TestCase):
    def setUp(self):
        scanner.state.clear()
        scanner.alert_registry.clear()
        self.ev = {
            "symbol": "BTCUSDT",
            "cs": {"dir": 1, "score": 90},
            "bar_ts": 1_797_000_000_000,
            "score_adj": scanner.MIN_SCORE + 5,
            "cost_r": 0.05,
            "price": 100.0,
            "live_price": 100.0,
            "kl": _bars(10, 1_797_000_000_000),
        }

    def _run(self, send_ok):
        with mock.patch.object(scanner, "news_blackout_active", return_value=(False, None)), \
             mock.patch.object(scanner, "btc_trend_dir", return_value=0), \
             mock.patch.object(scanner, "bybit_funding_oi", return_value=None), \
             mock.patch.object(scanner, "mexc_funding_current", return_value=None), \
             mock.patch.object(scanner, "build_alert_message", return_value="msg"), \
             mock.patch.object(scanner, "send_telegram", return_value=send_ok):
            scanner.alert_symbol(self.ev, {})

    def test_failed_send_leaves_state_unmarked(self):
        self._run(send_ok=False)
        st = scanner.state["BTCUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)
        self.assertEqual(st["last_alert_ts"], 0)

    def test_successful_send_marks_state(self):
        self._run(send_ok=True)
        st = scanner.state["BTCUSDT"]
        self.assertEqual(st["prev_dir"], 1)
        self.assertEqual(st["last_bar_ts"], self.ev["bar_ts"])
        self.assertGreater(st["last_alert_ts"], 0)


class _Resp:
    def __init__(self, payload, status_code=200, text=""):
        self._payload = payload
        self.status_code = status_code
        self.text = text or str(payload)

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


class TestSendTelegramRetry(unittest.TestCase):
    def setUp(self):
        self._tok = mock.patch.object(scanner, "TG_TOKEN", "test-token")
        self._chat = mock.patch.object(scanner, "TG_CHAT_ID", "123")
        self._tok.start(); self._chat.start()
        self.addCleanup(self._tok.stop); self.addCleanup(self._chat.stop)

    def test_retry_after_429_then_success(self):
        r429 = _Resp({"ok": False, "error_code": 429, "parameters": {"retry_after": 3}}, 429)
        r_ok = _Resp({"ok": True})
        with mock.patch.object(scanner.requests, "post", side_effect=[r429, r_ok]) as post, \
             mock.patch("time.sleep") as sleep:
            self.assertTrue(scanner.send_telegram("x"))
        self.assertEqual(post.call_count, 2)
        sleep.assert_called_once_with(3.0)

    def test_retry_after_capped_at_10s(self):
        r429 = _Resp({"ok": False, "error_code": 429, "parameters": {"retry_after": 60}}, 429)
        r_ok = _Resp({"ok": True})
        with mock.patch.object(scanner.requests, "post", side_effect=[r429, r_ok]), \
             mock.patch("time.sleep") as sleep:
            self.assertTrue(scanner.send_telegram("x"))
        sleep.assert_called_once_with(10.0)

    def test_two_failures_return_false(self):
        with mock.patch.object(scanner.requests, "post", side_effect=ConnectionError("down")) as post, \
             mock.patch("time.sleep"):
            self.assertFalse(scanner.send_telegram("x"))
        self.assertEqual(post.call_count, 2)

    def test_unconfigured_returns_false_without_post(self):
        with mock.patch.object(scanner, "TG_TOKEN", ""), \
             mock.patch.object(scanner.requests, "post") as post:
            self.assertFalse(scanner.send_telegram("x"))
        post.assert_not_called()


class TestMexcFunding(unittest.TestCase):
    def test_parse_and_sort_ascending(self):
        rows = [
            {"fundingRate": "0.0003", "settleTime": 3000},
            {"fundingRate": 0.0001, "settleTime": 1000},
            {"fundingRate": "-0.0002", "settleTime": 2000},
        ]
        resp = _Resp({"data": {"resultList": rows}})
        with mock.patch.object(sfp.requests, "get", return_value=resp):
            out = sfp._funding_mexc("DOGEUSDT", limit=3)
        self.assertEqual([f["t"] for f in out], [1000, 2000, 3000])
        self.assertEqual(out[-1]["r"], 0.0003)
        self.assertEqual(out[0]["r"], 0.0001)

    def test_pagination_until_limit(self):
        page1 = _Resp({"data": {"resultList": [
            {"fundingRate": 0.1, "settleTime": 6000},
            {"fundingRate": 0.1, "settleTime": 5000},
            {"fundingRate": 0.1, "settleTime": 4000},
        ]}})
        page2 = _Resp({"data": {"resultList": [
            {"fundingRate": 0.1, "settleTime": 3000},
            {"fundingRate": 0.1, "settleTime": 2000},
            {"fundingRate": 0.1, "settleTime": 1000},
        ]}})
        with mock.patch.object(sfp.requests, "get", side_effect=[page1, page2]) as get:
            out = sfp._funding_mexc("SOLUSDT", limit=5)
        self.assertEqual(get.call_count, 2)
        self.assertEqual([f["t"] for f in out], [2000, 3000, 4000, 5000, 6000])

    def test_mexc_symbol_format(self):
        self.assertEqual(sfp._mexc_fut_sym("DOGEUSDT"), "DOGE_USDT")
        self.assertEqual(sfp._mexc_fut_sym("SOLUSDT"), "SOL_USDT")

    def test_total_failure_returns_empty_not_exception(self):
        with mock.patch.object(sfp.requests, "get", side_effect=ConnectionError("down")):
            self.assertEqual(sfp.get_funding("DOGEUSDT"), [])
        # Fără funding, gradul e B — alerta nu moare.
        self.assertEqual(sfp.funding_grade([], 1), ("B", 0.0))


class TestSfpMarking(unittest.TestCase):
    def setUp(self):
        sfp._alerted.clear()
        self.bars = _bars(200, 1_797_000_000_000, step=300_000, price=100.0)
        self.sig = {"dir": 1, "level": {"p": 100.0, "kind": "PDL", "side": "low"}, "wick": 99.0}

    def _run(self, send_ok):
        send = mock.Mock(return_value=send_ok)
        with mock.patch.object(sfp, "in_window", return_value=True), \
             mock.patch.object(sfp, "get_klines_5m", return_value=self.bars), \
             mock.patch.object(sfp, "detect_sfp", return_value=self.sig), \
             mock.patch.object(sfp, "get_funding", return_value=[]), \
             mock.patch.object(sfp, "build_sfp_message", return_value="msg"):
            result = sfp.scan_sfp("DOGEUSDT", send)
        return result

    def test_failed_send_leaves_bar_unmarked(self):
        self.assertFalse(self._run(send_ok=False))
        self.assertNotIn("DOGEUSDT", sfp._alerted)

    def test_successful_send_marks_bar(self):
        self.assertTrue(self._run(send_ok=True))
        self.assertEqual(sfp._alerted["DOGEUSDT"], self.bars[-2]["t"])


class TestContextParity(unittest.TestCase):
    """evaluate_symbol trebuie să ceară exact contextul din scan_universe."""

    def _evaluate(self, exec_tf):
        calls = []
        kl_exec = _bars(200, 1_797_000_000_000)
        kl_other = _bars(60, 1_797_000_000_000)

        def fake_get(symbol, interval, limit):
            calls.append((symbol, interval, limit))
            return kl_exec if interval == exec_tf else kl_other

        captured = {}

        def fake_score(price, cls, kl15, kl1h, kl4h, bar_ts=None):
            captured.update({"kl15": kl15, "kl1h": kl1h, "kl4h": kl4h})
            return {"score": 70, "dir": 1, "atr_pct": 0.005}

        with mock.patch.object(scanner, "EXEC_TF", exec_tf), \
             mock.patch.object(scanner, "get_closed_klines", side_effect=fake_get), \
             mock.patch.object(scanner, "get_ticker", return_value=(100.0, 0.0)), \
             mock.patch.object(scanner, "compute_confluence_score", side_effect=fake_score), \
             mock.patch.object(scanner, "estimate_slippage", return_value=0.0):
            ev = scanner.evaluate_symbol("BTCUSDT")
        self.assertIsNotNone(ev)
        return calls, captured, kl_exec, kl_other

    def test_exec_4h_uses_own_series_as_4h_context(self):
        calls, captured, kl_exec, _ = self._evaluate("4h")
        self.assertEqual(calls, [("BTCUSDT", "4h", 200), ("BTCUSDT", "1h", 60)])
        self.assertIs(captured["kl4h"], kl_exec)   # ca în scan_universe: kl4h = kl
        self.assertIsNot(captured["kl1h"], kl_exec)

    def test_exec_15m_fetches_30_bars_4h_and_60_bars_1h(self):
        calls, captured, kl_exec, kl_other = self._evaluate("15m")
        self.assertEqual(calls, [("BTCUSDT", "15m", 200), ("BTCUSDT", "4h", 30), ("BTCUSDT", "1h", 60)])
        self.assertIs(captured["kl4h"], kl_other)
        self.assertIs(captured["kl1h"], kl_other)


if __name__ == "__main__":
    unittest.main()
