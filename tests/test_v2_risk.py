"""Teste risk.py: fiecare poartă + caz permis + blackout Faireconomy."""

import os
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import risk

T0 = int(datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc).timestamp() * 1000)


def _signal(ctx=None):
    base = {"cost_r": 0.10, "in_window": True, "sizing_pct": 0.5, "now_ms": T0}
    base.update(ctx or {})
    return {"playbook": "PB1", "symbol": "DOGEUSDT", "dir": 1, "bar_ts": T0,
            "context": base}


class TestGates(unittest.TestCase):
    def _eval(self, signal=None, positions=None, blackout=False):
        with mock.patch.object(risk, "news_blackout_active", return_value=blackout):
            return risk.evaluate_gates(signal or _signal(), {}, positions or [])

    def test_allowed_case(self):
        out = self._eval()
        self.assertTrue(out["allowed"])
        self.assertEqual(out["reasons"], [])

    def test_cost_unknown_blocks(self):
        out = self._eval(_signal({"cost_r": None}))
        self.assertFalse(out["allowed"])
        self.assertIn("cost_necunoscut", out["reasons"])

    def test_cost_above_threshold_blocks(self):
        out = self._eval(_signal({"cost_r": 0.30}))
        self.assertIn("cost_r_peste_0.25", out["reasons"])

    def test_blackout_blocks(self):
        out = self._eval(blackout=True)
        self.assertIn("blackout_stiri", out["reasons"])

    def test_too_many_open_positions_blocks(self):
        positions = [{"sizingPct": 0.5}] * 3
        out = self._eval(positions=positions)
        self.assertIn("prea_multe_pozitii_deschise", out["reasons"])
        self.assertNotIn("expunere_corelata_peste_3pct", out["reasons"])

    def test_correlated_exposure_blocks(self):
        positions = [{"sizingPct": 1.4}, {"sizingPct": 1.4}]
        out = self._eval(positions=positions)  # 2,8% + 0,5% nou > 3%
        self.assertIn("expunere_corelata_peste_3pct", out["reasons"])

    def test_outside_session_window_blocks(self):
        out = self._eval(_signal({"in_window": False}))
        self.assertIn("in_afara_ferestrei_sesiunii", out["reasons"])

    def test_skipped_signal_blocks_with_reason(self):
        out = self._eval(_signal({"skipped": "fees"}))
        self.assertFalse(out["allowed"])
        self.assertIn("skipped:fees", out["reasons"])

    def test_multiple_reasons_accumulate(self):
        out = self._eval(_signal({"cost_r": None, "in_window": False}), blackout=True)
        self.assertEqual(set(out["reasons"]),
                         {"cost_necunoscut", "blackout_stiri", "in_afara_ferestrei_sesiunii"})


class _Resp:
    def __init__(self, payload):
        self._payload = payload

    def json(self):
        return self._payload

    def raise_for_status(self):
        pass


def _event(minutes_from_t0, country="USD", impact="High"):
    dt = datetime.fromtimestamp((T0 + minutes_from_t0 * 60000) / 1000, tz=timezone.utc)
    return {"title": "CPI", "country": country, "impact": impact,
            "date": dt.isoformat()}


class TestBlackout(unittest.TestCase):
    def test_event_within_30min_is_active(self):
        cache = {}
        with mock.patch.object(risk.requests, "get",
                               return_value=_Resp([_event(10)])) as get:
            self.assertTrue(risk.news_blackout_active(T0, cache))
            # Al doilea apel folosește cache-ul (1h), fără fetch nou.
            self.assertTrue(risk.news_blackout_active(T0 + 60000, cache))
        self.assertEqual(get.call_count, 1)

    def test_event_outside_window_inactive(self):
        with mock.patch.object(risk.requests, "get", return_value=_Resp([_event(31)])):
            self.assertFalse(risk.news_blackout_active(T0, {}))

    def test_non_usd_and_medium_ignored(self):
        events = [_event(5, country="EUR"), _event(5, impact="Medium")]
        with mock.patch.object(risk.requests, "get", return_value=_Resp(events)):
            self.assertFalse(risk.news_blackout_active(T0, {}))

    def test_fetch_failure_is_fail_open(self):
        with mock.patch.object(risk.requests, "get", side_effect=ConnectionError("down")):
            self.assertFalse(risk.news_blackout_active(T0, {}))


if __name__ == "__main__":
    unittest.main()
