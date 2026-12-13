"""Teste playbooks.py PB1: structurare, ferestre UTC vs locale, skip fees."""

import os
import sys
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import playbooks
import sfp

M5 = 300000


def _bars_ending_at(bar_ts):
    """200 de bare M5 cu bars[-2].t == bar_ts (ultima = în formare)."""
    start = bar_ts - 198 * M5
    return [{"t": start + i * M5, "o": 100.0, "h": 100.5, "l": 99.5, "c": 100.0,
             "v": 10.0, "tb": 5.0} for i in range(200)]


def _ts(dt):
    return int(dt.replace(tzinfo=timezone.utc).timestamp() * 1000)


SIG = {"dir": 1, "level": {"p": 100.0, "kind": "PDL", "side": "low"}, "wick": 99.0}


class TestPb1Structure(unittest.TestCase):
    def setUp(self):
        self.bars = _bars_ending_at(_ts(datetime(2026, 7, 15, 7, 15)))

    def _run(self, sig=SIG, funding=None, pool=None, **kw):
        with mock.patch.object(sfp, "detect_sfp", return_value=sig), \
             mock.patch.object(sfp, "opposite_pool", return_value=pool):
            return playbooks.pb1_sfp("DOGEUSDT", self.bars, funding or [], **kw)

    def test_signal_structure_and_tp_math(self):
        out = self._run()
        stop = 99.0 * (1 - sfp.BUFFER)
        risk = 100.0 - stop
        self.assertEqual(out["playbook"], "PB1")
        self.assertEqual(out["dir"], 1)
        self.assertEqual(out["entry_ref"], 100.0)
        self.assertAlmostEqual(out["invalidare"], stop)
        self.assertAlmostEqual(out["tp1"], 100.0 + risk)          # 1R
        self.assertAlmostEqual(out["tp2"], 100.0 + 2 * risk)      # fallback 2R
        self.assertEqual(out["context"]["level_kind"], "PDL")
        self.assertEqual(out["context"]["funding_grade"], "B")    # fără funding
        self.assertNotIn("skipped", out["context"])
        self.assertEqual(out["valid_until_ms"], out["bar_ts"] + 30 * 60 * 1000)

    def test_tp2_uses_opposite_pool_when_far_enough(self):
        out = self._run(pool=105.0)
        self.assertEqual(out["tp2"], 105.0)

    def test_no_detection_returns_none(self):
        self.assertIsNone(self._run(sig=None))

    def test_unknown_symbol_returns_none(self):
        with mock.patch.object(sfp, "detect_sfp", return_value=SIG):
            self.assertIsNone(playbooks.pb1_sfp("XRPUSDT", self.bars, []))

    def test_fees_skip_is_marked_not_dropped(self):
        sig = {"dir": 1, "level": {"p": 100.0, "kind": "PDL", "side": "low"},
               "wick": 99.95}  # stop ~0,10% < MIN_STOP_PCT 0,15%
        out = self._run(sig=sig)
        self.assertIsNotNone(out)
        self.assertEqual(out["context"]["skipped"], "fees")


class TestPb1Windows(unittest.TestCase):
    def _run(self, dt, mode):
        bars = _bars_ending_at(_ts(dt))
        with mock.patch.object(sfp, "detect_sfp", return_value=SIG), \
             mock.patch.object(sfp, "opposite_pool", return_value=None):
            return playbooks.pb1_sfp("DOGEUSDT", bars, [], windows_mode=mode)

    def test_winter_morning_utc_vs_local_differ(self):
        # 07:15 UTC iarna: în fereastra UTC (07:00–08:30), dar Londra locală
        # deschide la 08:00 GMT → în afara ferestrei locale.
        dt = datetime(2026, 1, 15, 7, 15)
        self.assertIsNotNone(self._run(dt, "utc"))
        self.assertIsNone(self._run(dt, "local"))

    def test_winter_ny_utc_vs_local_differ(self):
        # 14:45 UTC iarna: în afara ferestrei UTC (13:00–14:30), dar NY local
        # e 09:45 EST → în fereastra locală 09:30–11:00.
        dt = datetime(2026, 1, 15, 14, 45)
        self.assertIsNone(self._run(dt, "utc"))
        self.assertIsNotNone(self._run(dt, "local"))

    def test_outside_both_windows(self):
        dt = datetime(2026, 1, 15, 3, 0)
        self.assertIsNone(self._run(dt, "utc"))
        self.assertIsNone(self._run(dt, "local"))


if __name__ == "__main__":
    unittest.main()
