"""Teste unitare pentru P1a „trader" (13 dec 2026).

Acoperă A1–A6: mesaj curățat (fără Leverage/DCA/TP3, politica măsurată,
risc 0,5%, cost_R, funding MEXC best-effort, corelare), titluri + UTC,
dedupe comun watchlist↔univers, livrare garantată a jurnalului (retry +
coadă pending_rows), blackout de știri Faireconomy (jurnal neatins,
fail-open) și skip de alertă la cost mare. A7 are testele lui în
test_weekly_review.py; dedupe-ul pe id din separation_test e testat în
test_separation.py.

Rulare: python3 -m unittest discover -s tests -v
Doar stdlib + mock-uri — niciun apel de rețea real, niciun secret.
"""

import json
import os
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import scanner
import sfp

H4 = 4 * 3600 * 1000
BAR_TS = 1_797_000_000_000


def _bars(n, end_ts, step=H4, price=100.0):
    return [
        {"t": end_ts - (n - 1 - i) * step, "o": price, "h": price, "l": price,
         "c": price, "v": 1.0, "tb": 0.5}
        for i in range(n)
    ]


def _cs(direction=1, score=90):
    return {"dir": direction, "score": score, "atr_pct": 0.005,
            "adx": 30.0, "adx_mult": 1.0,
            "factors": [("MTF EMA Trend", 14, 20, direction),
                        ("RSI Momentum", 5, 10, direction),
                        ("Volume + CVD", 10, 10, direction),
                        ("Fibonacci", 0, 10, 0)]}


def _reset_state():
    scanner.state.clear()
    scanner.sweep_state.clear()
    scanner.uni_state.clear()
    scanner.alert_registry.clear()
    scanner.pending_rows.clear()
    scanner._news_cache.update({"fetched_at": 0, "events": []})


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


# ─────────────────────────────────────────────
# A1 — mesaj curățat
# ─────────────────────────────────────────────
class TestAlertMessage(unittest.TestCase):
    def _msg(self, extras=None, direction=1):
        ex = {"cost_r": 0.05, "score_adj": 86.0, "funding": 0.0001, "btc_dir": 0}
        ex.update(extras or {})
        return scanner.build_alert_message("BTCUSDT", _cs(direction), 100.0,
                                           kl15=_bars(40, BAR_TS), extras=ex)

    def test_no_leverage_no_dca_no_tp3(self):
        msg = self._msg()
        self.assertNotIn("Leverage", msg)
        self.assertNotIn("DCA", msg)
        self.assertNotIn("TP3", msg)
        self.assertNotIn("🛡 DCA", msg)

    def test_measured_policy_and_risk_line(self):
        msg = self._msg()
        self.assertIn("TP1", msg)
        self.assertIn("închide 50%", msg)
        self.assertIn("1,5R", msg)
        self.assertIn("time-stop 6 bare", msg)
        self.assertIn("fără SL→BE", msg)
        self.assertIn("risc sugerat 0,5% din cont; levierul rezultă din stop", msg)
        self.assertIn("Invalidare — SL", msg)

    def test_cost_r_displayed(self):
        self.assertIn("0.05 R", self._msg())

    def test_funding_line_present_and_omitted_when_none(self):
        self.assertIn("funding +0.010%", self._msg())
        msg = self._msg(extras={"funding": None})
        self.assertNotIn("funding", msg)

    def test_risk_pct_env_override(self):
        with mock.patch.dict(os.environ, {"RISK_PCT_MSG": "1"}):
            self.assertIn("risc sugerat 1% din cont", self._msg())

    def test_correlation_warning_from_second_alert(self):
        self.assertNotIn("expunere corelată", self._msg(extras={"corr_count": 1}))
        msg = self._msg(extras={"corr_count": 2})
        self.assertIn("expunere corelată: 2 alerte LONG în bara asta", msg)
        msg_short = self._msg(extras={"corr_count": 3}, direction=-1)
        self.assertIn("expunere corelată: 3 alerte SHORT în bara asta", msg_short)

    def test_time_has_utc_suffix(self):
        self.assertIn(" UTC", self._msg())

    def test_dca_ladder_removed(self):
        self.assertFalse(hasattr(scanner, "dca_ladder"))


class TestMexcFundingCurrent(unittest.TestCase):
    def test_parses_funding_rate_and_symbol_format(self):
        resp = _Resp({"success": True, "data": {"fundingRate": "0.000123"}})
        with mock.patch.object(scanner.requests, "get", return_value=resp) as get:
            self.assertAlmostEqual(scanner.mexc_funding_current("BTCUSDT"), 0.000123)
        url = get.call_args[0][0]
        self.assertIn("funding_rate/BTC_USDT", url)

    def test_http_403_returns_none_without_retry(self):
        with mock.patch.object(scanner.requests, "get", return_value=_Resp({}, 403)) as get:
            self.assertIsNone(scanner.mexc_funding_current("BTCUSDT"))
        self.assertEqual(get.call_count, 1)

    def test_exception_returns_none(self):
        with mock.patch.object(scanner.requests, "get", side_effect=ConnectionError("down")):
            self.assertIsNone(scanner.mexc_funding_current("BTCUSDT"))


# ─────────────────────────────────────────────
# A2 — titluri + UTC
# ─────────────────────────────────────────────
class TestTitles(unittest.TestCase):
    def test_sweep_title_and_utc(self):
        msg = scanner.build_sweep_message("DOGEUSDT", {"dir": 1, "score": 80}, 0.12)
        self.assertIn("🧲 <b>SWEEP 4H</b>", msg)
        self.assertIn(" UTC", msg)

    def test_sfp_title_and_utc(self):
        bars = _bars(200, BAR_TS, step=300_000)
        sig = {"dir": 1, "level": {"p": 100.0, "kind": "PDL", "side": "low"}, "wick": 99.0}
        msg = sfp.build_sfp_message("DOGEUSDT", sig, bars, 199, [])
        self.assertIn("🎯", msg)
        self.assertIn("SETUP — SFP", msg)
        self.assertIn(" UTC", msg)


# ─────────────────────────────────────────────
# A3 + A5 + A6 pe calea watchlist (alert_symbol)
# ─────────────────────────────────────────────
class TestAlertSymbolGuards(unittest.TestCase):
    def setUp(self):
        _reset_state()
        self.ev = {"symbol": "BTCUSDT", "cs": _cs(1), "bar_ts": BAR_TS,
                   "score_adj": scanner.MIN_SCORE + 5, "cost_r": 0.05,
                   "price": 100.0, "live_price": 100.0, "kl": _bars(10, BAR_TS)}

    def _run(self, send_ok=True, blackout=(False, None), ev=None):
        send = mock.Mock(return_value=send_ok)
        with mock.patch.object(scanner, "news_blackout_active", return_value=blackout), \
             mock.patch.object(scanner, "btc_trend_dir", return_value=0), \
             mock.patch.object(scanner, "bybit_funding_oi", return_value=None), \
             mock.patch.object(scanner, "mexc_funding_current", return_value=None), \
             mock.patch.object(scanner, "build_alert_message", return_value="msg"), \
             mock.patch.object(scanner, "send_telegram", send):
            scanner.alert_symbol(ev or self.ev, {})
        return send

    def test_dedupe_blocks_second_send_across_paths(self):
        self._run(send_ok=True).assert_called_once()
        self.assertIn(scanner._alert_key("BTCUSDT", BAR_TS, 1), scanner.alert_registry)
        # Simulează cealaltă cale: anti-spam-ul local e proaspăt, dar
        # registrul comun trebuie să blocheze a doua trimitere.
        scanner.state["BTCUSDT"].update({"prev_dir": 0, "last_bar_ts": 0, "last_alert_ts": 0})
        self._run(send_ok=True).assert_not_called()

    def test_failed_send_leaves_registry_unmarked(self):
        self._run(send_ok=False)
        self.assertNotIn(scanner._alert_key("BTCUSDT", BAR_TS, 1), scanner.alert_registry)

    def test_blackout_suppresses_without_marking_then_recovers(self):
        self._run(blackout=(True, "CPI")).assert_not_called()
        st = scanner.state["BTCUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)
        self.assertIn(f"news|BTCUSDT|{BAR_TS}", scanner.alert_registry)
        # Cheia news| e doar pentru logare: după fereastră alerta pleacă.
        self._run(blackout=(False, None)).assert_called_once()

    def test_cost_skip_suppresses_then_lower_cost_alerts(self):
        ev = dict(self.ev, cost_r=0.30)   # peste pragul implicit 0.25
        self._run(ev=ev).assert_not_called()
        st = scanner.state["BTCUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)
        self.assertIn(f"cost|BTCUSDT|{BAR_TS}", scanner.alert_registry)
        # Aceeași bară, cost mai mic la trecerea următoare → alerta pleacă.
        self._run(ev=dict(self.ev, cost_r=0.10)).assert_called_once()

    def test_cost_skip_logs_once_per_bar(self):
        ev = dict(self.ev, cost_r=0.30)
        with self.assertLogs("confluence", level="INFO") as cm:
            self._run(ev=ev)
            self._run(ev=ev)
        hits = [l for l in cm.output if "Cost prea mare" in l]
        self.assertEqual(len(hits), 1)

    def test_mexc_funding_lands_in_extras(self):
        captured = {}

        def fake_build(symbol, cs, price, kl15=None, live_price=None, extras=None):
            captured.update(extras or {})
            return "msg"

        with mock.patch.object(scanner, "news_blackout_active", return_value=(False, None)), \
             mock.patch.object(scanner, "btc_trend_dir", return_value=0), \
             mock.patch.object(scanner, "bybit_funding_oi", return_value=None), \
             mock.patch.object(scanner, "mexc_funding_current", return_value=0.0002), \
             mock.patch.object(scanner, "build_alert_message", side_effect=fake_build), \
             mock.patch.object(scanner, "send_telegram", return_value=True):
            scanner.alert_symbol(self.ev, {})
        self.assertEqual(captured.get("funding"), 0.0002)


# ─────────────────────────────────────────────
# A3/A5/A6 + corelare pe calea univers (scan_universe)
# ─────────────────────────────────────────────
class TestScanUniverseGuards(unittest.TestCase):
    def setUp(self):
        _reset_state()
        self.bars = _bars(200, BAR_TS)
        self.cs = {"score": 90, "dir": 1, "atr_pct": 0.02, "adx": 30.0,
                   "adx_mult": 1.0, "factors": []}

    def _run(self, symbols=("BTCUSDT",), blackout=(False, None), send_ok=True,
             cs=None, slip=0.0):
        uni = [{"sym": s, "turnover": 1e7, "slip": slip, "funding": None} for s in symbols]
        send = mock.Mock(return_value=send_ok)
        push = mock.Mock(return_value=True)
        captured = []

        def fake_build(symbol, cs_, price, kl15=None, live_price=None, extras=None):
            captured.append((symbol, dict(extras or {})))
            return "msg"

        with mock.patch.object(scanner, "build_universe", return_value=uni), \
             mock.patch.object(scanner, "get_closed_klines", return_value=self.bars), \
             mock.patch.object(scanner, "compute_confluence_score", return_value=cs or self.cs), \
             mock.patch.object(scanner, "news_blackout_active", return_value=blackout), \
             mock.patch.object(scanner, "btc_trend_dir", return_value=0), \
             mock.patch.object(scanner, "mexc_funding_current", return_value=None), \
             mock.patch.object(scanner, "build_alert_message", side_effect=fake_build), \
             mock.patch.object(scanner, "send_telegram", send), \
             mock.patch.object(scanner, "push_signals", push), \
             mock.patch("time.sleep"):
            scanner.scan_universe()
        return send, push, captured

    def test_journal_written_and_alert_sent(self):
        send, push, _ = self._run()
        send.assert_called_once()
        push.assert_called_once()
        rows = push.call_args[0][0]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["id"], f"BTCUSDT-{BAR_TS}-conf")

    def test_blackout_suppresses_alert_but_journal_untouched(self):
        send, push, _ = self._run(blackout=(True, "FOMC"))
        send.assert_not_called()
        push.assert_called_once()
        self.assertEqual(len(push.call_args[0][0]), 1)

    def test_cost_skip_suppresses_alert_but_journal_written(self):
        # slip mare → cost_r≈0.29 > 0.25. Cu MIN_SCORE=80 implicit, un cost
        # peste 0.25 trage oricum score_adj sub prag (adj = scor·(1−cost));
        # gardul de cost contează când pragul de alertare e coborât prin env
        # — de aceea testul coboară MIN_SCORE la 60.
        cs = dict(self.cs, score=100)
        with mock.patch.object(scanner, "MIN_SCORE", 60):
            send, push, _ = self._run(cs=cs, slip=0.006)
        send.assert_not_called()
        push.assert_called_once()
        self.assertIn(f"cost|BTCUSDT|{BAR_TS}", scanner.alert_registry)

    def test_dedupe_registry_blocks_universe_alert(self):
        scanner.alert_registry[scanner._alert_key("BTCUSDT", BAR_TS, 1)] = BAR_TS
        send, push, _ = self._run()
        send.assert_not_called()
        push.assert_called_once()   # jurnalul primește rândul oricum

    def test_failed_send_leaves_registry_unmarked(self):
        self._run(send_ok=False)
        self.assertNotIn(scanner._alert_key("BTCUSDT", BAR_TS, 1), scanner.alert_registry)

    def test_correlation_count_on_second_same_direction(self):
        send, _, captured = self._run(symbols=("BTCUSDT", "ETHUSDT"))
        self.assertEqual(send.call_count, 2)
        self.assertEqual(captured[0][1]["corr_count"], 1)
        self.assertEqual(captured[1][1]["corr_count"], 2)


# ─────────────────────────────────────────────
# A4 — livrare garantată a jurnalului
# ─────────────────────────────────────────────
class TestPushSignals(unittest.TestCase):
    def setUp(self):
        _reset_state()
        self._patches = [
            mock.patch.object(scanner, "SIGNALS_URL", "https://example.invalid/api/signals"),
            mock.patch.object(scanner, "ALERTS_KEY", "test-key"),
        ]
        for p in self._patches:
            p.start()
            self.addCleanup(p.stop)

    def test_failure_queues_rows_after_3_attempts(self):
        rows = [{"id": "a"}, {"id": "b"}]
        with mock.patch.object(scanner.requests, "post", side_effect=ConnectionError("down")) as post, \
             mock.patch("time.sleep") as sleep:
            self.assertFalse(scanner.push_signals(rows))
        self.assertEqual(post.call_count, 3)
        self.assertEqual([c[0][0] for c in sleep.call_args_list], [2, 4])
        self.assertEqual(scanner.pending_rows, rows)

    def test_success_flushes_queue_deduped_by_id(self):
        scanner.pending_rows[:] = [{"id": "a", "v": 1}, {"id": "b"}]
        with mock.patch.object(scanner.requests, "post", return_value=_Resp({"ok": True})) as post:
            self.assertTrue(scanner.push_signals([{"id": "a", "v": 2}, {"id": "c"}]))
        payload = post.call_args[1]["json"]
        self.assertEqual([r["id"] for r in payload], ["a", "b", "c"])
        self.assertEqual(payload[0]["v"], 1)   # păstrează primul (coada veche)
        self.assertEqual(scanner.pending_rows, [])

    def test_retry_then_success_clears_queue(self):
        with mock.patch.object(scanner.requests, "post",
                               side_effect=[ConnectionError("down"), _Resp({"ok": True})]), \
             mock.patch("time.sleep"):
            self.assertTrue(scanner.push_signals([{"id": "a"}]))
        self.assertEqual(scanner.pending_rows, [])

    def test_queue_cap_5000(self):
        scanner.pending_rows[:] = [{"id": f"r{i}"} for i in range(5000)]
        with mock.patch.object(scanner.requests, "post", side_effect=ConnectionError("down")), \
             mock.patch("time.sleep"):
            self.assertFalse(scanner.push_signals([{"id": "new"}]))
        self.assertEqual(len(scanner.pending_rows), 5000)
        self.assertEqual(scanner.pending_rows[0]["id"], "r0")

    def test_unconfigured_returns_false(self):
        with mock.patch.object(scanner, "SIGNALS_URL", ""), \
             mock.patch.object(scanner.requests, "post") as post:
            self.assertFalse(scanner.push_signals([{"id": "a"}]))
        post.assert_not_called()


# ─────────────────────────────────────────────
# A5 — blackout de știri
# ─────────────────────────────────────────────
class TestNewsBlackout(unittest.TestCase):
    def setUp(self):
        _reset_state()
        self.now = datetime(2026, 12, 13, 12, 0, tzinfo=timezone.utc)
        self.now_ms = int(self.now.timestamp() * 1000)

    def _calendar(self, events):
        return mock.patch.object(scanner.requests, "get",
                                 return_value=_Resp(events))

    def _ev(self, minutes_from_now, impact="High", country="USD", title="CPI"):
        dt = self.now + timedelta(minutes=minutes_from_now)
        return {"title": title, "country": country, "impact": impact,
                "date": dt.isoformat()}

    def test_inside_window_suppresses(self):
        with self._calendar([self._ev(10)]):
            active, title = scanner.news_blackout_active(self.now_ms)
        self.assertTrue(active)
        self.assertEqual(title, "CPI")

    def test_outside_window_inactive(self):
        with self._calendar([self._ev(120)]):
            self.assertEqual(scanner.news_blackout_active(self.now_ms), (False, None))

    def test_low_impact_and_other_currency_ignored(self):
        with self._calendar([self._ev(5, impact="Low"), self._ev(5, country="EUR")]):
            self.assertEqual(scanner.news_blackout_active(self.now_ms), (False, None))

    def test_currency_env_and_window_env(self):
        with self._calendar([self._ev(45, country="EUR")]), \
             mock.patch.dict(os.environ, {"NEWS_CURRENCIES": "USD,EUR", "NEWS_BLACKOUT_MIN": "60"}):
            self.assertTrue(scanner.news_blackout_active(self.now_ms)[0])

    def test_fetch_failure_fail_open(self):
        with mock.patch.object(scanner.requests, "get", side_effect=ConnectionError("down")):
            self.assertEqual(scanner.news_blackout_active(self.now_ms), (False, None))

    def test_disabled_by_env_without_fetch(self):
        with mock.patch.object(scanner.requests, "get") as get, \
             mock.patch.dict(os.environ, {"NEWS_BLACKOUT": "0"}):
            self.assertEqual(scanner.news_blackout_active(self.now_ms), (False, None))
        get.assert_not_called()

    def test_iso_offset_parsing(self):
        # 07:10 -05:00 = 12:10 UTC → la 10 minute după now (12:00 UTC).
        ev = {"title": "NFP", "country": "USD", "impact": "High",
              "date": "2026-12-13T07:10:00-05:00"}
        with self._calendar([ev]):
            self.assertTrue(scanner.news_blackout_active(self.now_ms)[0])

    def test_cache_avoids_refetch_within_hour(self):
        with self._calendar([self._ev(10)]) as get:
            scanner.news_blackout_active(self.now_ms)
            scanner.news_blackout_active(self.now_ms + 60_000)
        self.assertEqual(get.call_count, 1)


class TestSweepAndSfpBlackout(unittest.TestCase):
    def setUp(self):
        _reset_state()
        self.bars = _bars(200, BAR_TS)

    def test_sweep_suppressed_in_blackout_without_marking(self):
        send = mock.Mock(return_value=True)
        with mock.patch.object(scanner, "get_closed_klines", return_value=self.bars), \
             mock.patch.object(scanner, "sweep_signal", return_value={"score": 90, "dir": 1}), \
             mock.patch.object(scanner, "news_blackout_active", return_value=(True, "CPI")), \
             mock.patch.object(scanner, "send_telegram", send):
            scanner.scan_symbol_sweep("DOGEUSDT")
        send.assert_not_called()
        st = scanner.sweep_state["DOGEUSDT"]
        self.assertEqual(st["prev_dir"], 0)
        self.assertEqual(st["last_bar_ts"], 0)

    def test_sfp_guarded_send_returns_false_in_blackout(self):
        send = scanner._make_sfp_send("DOGEUSDT")
        with mock.patch.object(scanner, "news_blackout_active", return_value=(True, "CPI")), \
             mock.patch.object(scanner, "send_telegram") as tg:
            self.assertFalse(send("msg"))
        tg.assert_not_called()

    def test_sfp_guarded_send_passthrough_outside_blackout(self):
        send = scanner._make_sfp_send("DOGEUSDT")
        with mock.patch.object(scanner, "news_blackout_active", return_value=(False, None)), \
             mock.patch.object(scanner, "send_telegram", return_value=True) as tg:
            self.assertTrue(send("msg"))
        tg.assert_called_once_with("msg")


# ─────────────────────────────────────────────
# Persistența stării P1a (registru + coadă + cache)
# ─────────────────────────────────────────────
class TestStatePersistence(unittest.TestCase):
    def setUp(self):
        _reset_state()

    def test_roundtrip_and_pruning(self):
        now_ms = int(datetime.now(timezone.utc).timestamp() * 1000)
        scanner.alert_registry[scanner._alert_key("BTCUSDT", now_ms, 1)] = now_ms
        scanner.alert_registry[scanner._alert_key("ETHUSDT", now_ms - 3 * 86_400_000, 1)] = now_ms - 3 * 86_400_000
        scanner.pending_rows[:] = [{"id": "x"}]
        scanner._news_cache.update({"fetched_at": now_ms, "events": [{"title": "CPI"}]})
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "scan_state.json")
            with mock.patch.object(scanner, "STATE_FILE", path):
                scanner.save_state()
                # Intrarea veche (>2 zile) e tăiată la salvare.
                self.assertNotIn(scanner._alert_key("ETHUSDT", now_ms - 3 * 86_400_000, 1),
                                 scanner.alert_registry)
                _reset_state()
                scanner.load_state()
        self.assertIn(scanner._alert_key("BTCUSDT", now_ms, 1), scanner.alert_registry)
        self.assertEqual(scanner.pending_rows, [{"id": "x"}])
        self.assertEqual(scanner._news_cache["fetched_at"], now_ms)
        self.assertEqual(scanner._news_cache["events"], [{"title": "CPI"}])

    def test_saved_file_is_valid_json_with_new_keys(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "scan_state.json")
            with mock.patch.object(scanner, "STATE_FILE", path):
                scanner.save_state()
            data = json.load(open(path))
        for key in ("alert_registry", "pending_rows", "news_cache"):
            self.assertIn(key, data)


if __name__ == "__main__":
    unittest.main()
