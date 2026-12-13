"""Teste journal2.py: resolveri generici + SFP, funding, fill, BE, MFE/MAE.

Valori calculate manual: fee 0,05%/leg, sl_pct 2% (generic) → cost/leg
= 0,0005/0,02 = 0,025R; SFP sl_pct 1% → cost/leg = 0,05R.
"""

import os
import sys
import unittest
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2

T0 = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
H4 = 4 * 3600 * 1000
M5 = 300000


def _signal(d=1, entry_ref=100.0, invalidare=98.0, tp1=103.0, tp2=106.0):
    return {"playbook": "PBX", "symbol": "TESTUSDT", "dir": d, "bar_ts": T0,
            "entry_ref": entry_ref, "entry_signal": 100.0,
            "invalidare": invalidare, "tp1": tp1, "tp2": tp2,
            "valid_until_ms": T0 + H4, "context": {"funding_rate": 0.001}}


def _row(**kw):
    return journal2.make_row(_signal(**kw), {"regime": "trend_up"},
                             {"allowed": True, "reasons": []}, 0.5, 100.1)


def _bar(t, o=100.0, h=100.5, l=99.5, c=100.0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": 10.0, "tb": 5.0}


def _after(specs, step=H4):
    return [_bar(T0 + (i + 1) * step, **s) for i, s in enumerate(specs)]


FLAT = {"o": 100.0, "h": 100.5, "l": 99.5, "c": 100.2}


class TestMakeRow(unittest.TestCase):
    def test_schema(self):
        row = _row()
        self.assertEqual(row["id"], f"PBX-TESTUSDT-{T0}")
        self.assertEqual(row["v"], 2)
        self.assertEqual(row["entrySignal"], 100.0)
        self.assertEqual(row["entryScan"], 100.1)
        self.assertIsNone(row["entryExec"])
        self.assertAlmostEqual(row["slPct"], 0.02)
        self.assertEqual(row["band"], "confirmatory")
        self.assertEqual(row["context"]["regime"], "trend_up")


class TestResolveRow(unittest.TestCase):
    def test_long_tp2(self):
        bars = _after([FLAT, {"o": 100.5, "h": 106.5, "l": 100.0, "c": 106.0}])
        out = journal2.resolve_row(_row(), bars, [])
        # banked 0,5*(1,5-0,025)=0,7375; rest 0,5*3=1,5; costuri 0,025+0,0125
        self.assertEqual(out["exitReason"], "TP2")
        self.assertEqual(out["entryExec"], 100.0)
        self.assertAlmostEqual(out["rPrice"], 2.2, places=3)

    def test_long_sl_worst_case_over_tp1(self):
        # Bara atinge și TP1 (103), și SL (98) → SL câștigă, nimic banked.
        bars = _after([{"o": 100.0, "h": 103.5, "l": 97.5, "c": 99.0}])
        out = journal2.resolve_row(_row(), bars, [])
        self.assertEqual(out["exitReason"], "SL")
        self.assertAlmostEqual(out["rPrice"], -1.05, places=3)  # -1 -0,025 -0,025

    def test_time_stop(self):
        out = journal2.resolve_row(_row(), _after([FLAT] * 6), [])
        self.assertEqual(out["exitReason"], "TIME")
        # mișcare (100,2-100)/2 = 0,1R; costuri 0,05R
        self.assertAlmostEqual(out["rPrice"], 0.05, places=3)

    def test_pending_when_no_exit(self):
        out = journal2.resolve_row(_row(), _after([FLAT] * 3), [])
        self.assertIsNone(out["exitReason"])
        self.assertEqual(out["entryExec"], 100.0)

    def test_mfe_mae(self):
        bars = _after([
            {"o": 100.0, "h": 102.0, "l": 99.0, "c": 101.0},
            {"o": 101.0, "h": 103.2, "l": 98.5, "c": 102.0},
            {"o": 102.0, "h": 106.1, "l": 101.0, "c": 106.0},
        ])
        out = journal2.resolve_row(_row(), bars, [])
        self.assertEqual(out["exitReason"], "TP2")
        self.assertAlmostEqual(out["mfeR"], 3.05, places=3)
        self.assertAlmostEqual(out["maeR"], -0.75, places=3)


class TestFunding(unittest.TestCase):
    def _flat6(self, row):
        return _after([FLAT] * 6)

    def test_four_sign_combinations(self):
        # Fereastră: entry T0+4h, exit T0+24h; settle la T0+8h înăuntru,
        # la T0+28h în afară (exclus), la entryTs exact (exclus, interval deschis).
        hist_pos = [{"t": T0 + 8 * 3600 * 1000, "r": 0.001},
                    {"t": T0 + 28 * 3600 * 1000, "r": 0.005},
                    {"t": T0 + 4 * 3600 * 1000, "r": 0.01}]
        hist_neg = [dict(f, r=-f["r"]) for f in hist_pos]
        long_row = _row(d=1)
        short_row = _row(d=-1, invalidare=102.0, tp1=97.0, tp2=94.0)
        out = journal2.resolve_row(long_row, self._flat6(long_row), hist_pos)
        self.assertAlmostEqual(out["fundingR"], -0.05, places=3)   # long plătește +
        self.assertFalse(out["fundingEst"])
        out = journal2.resolve_row(long_row, self._flat6(long_row), hist_neg)
        self.assertAlmostEqual(out["fundingR"], 0.05, places=3)    # long primește -
        out = journal2.resolve_row(short_row, self._flat6(short_row), hist_pos)
        self.assertAlmostEqual(out["fundingR"], 0.05, places=3)    # short primește +
        out = journal2.resolve_row(short_row, self._flat6(short_row), hist_neg)
        self.assertAlmostEqual(out["fundingR"], -0.05, places=3)   # short plătește -

    def test_estimate_when_history_missing(self):
        # funding_rate=0,001 în context; settle-uri 8h în (T0+4h, T0+24h]: 3.
        out = journal2.resolve_row(_row(), self._flat6(_row()), [])
        self.assertTrue(out["fundingEst"])
        self.assertAlmostEqual(out["fundingR"], -0.15, places=3)  # -0,001*3/0,02
        self.assertAlmostEqual(out["rMultiple"], out["rPrice"] - 0.15, places=3)


class TestResolveSfp(unittest.TestCase):
    def _sfp_row(self):
        sig = {"playbook": "PB1", "symbol": "DOGEUSDT", "dir": 1, "bar_ts": T0,
               "entry_ref": 100.0, "entry_signal": 100.3, "invalidare": 99.0,
               "tp1": 101.0, "tp2": 102.0, "valid_until_ms": T0 + 30 * 60 * 1000,
               "context": {"funding_rate": 0.0}}
        return journal2.make_row(sig, {}, {"allowed": True, "reasons": []}, 0.5, 100.2)

    def _m5(self, specs):
        return [_bar(T0 + (i + 1) * M5, **s) for i, s in enumerate(specs)]

    def test_fill_then_tp2(self):
        bars = self._m5([
            {"o": 100.2, "h": 100.4, "l": 99.5, "c": 100.1},   # fill la 100
            {"o": 100.1, "h": 102.2, "l": 100.0, "c": 102.0},  # TP1 + TP2
        ])
        out = journal2.resolve_sfp_row(self._sfp_row(), bars, [])
        self.assertTrue(out["filled"])
        self.assertEqual(out["entryExec"], 100.0)
        self.assertEqual(out["exitReason"], "TP2")
        # banked 0,5*(1-0,05)=0,475; rest 0,5*2=1; costuri 0,05+0,025
        self.assertAlmostEqual(out["rPrice"], 1.4, places=3)

    def test_no_fill_within_6_bars(self):
        bars = self._m5([{"o": 101.0, "h": 101.5, "l": 100.6, "c": 101.0}] * 6 +
                        [{"o": 100.5, "h": 100.6, "l": 99.0, "c": 100.0}])  # atinge la bara 7
        out = journal2.resolve_sfp_row(self._sfp_row(), bars, [])
        self.assertFalse(out["filled"])
        self.assertEqual(out["exitReason"], "NOFILL")
        self.assertEqual(out["rMultiple"], 0.0)

    def test_break_even_after_tp1(self):
        bars = self._m5([
            {"o": 100.2, "h": 100.3, "l": 99.8, "c": 100.1},   # fill
            {"o": 100.1, "h": 101.1, "l": 100.3, "c": 100.9},  # TP1 → BE
            {"o": 100.9, "h": 100.4, "l": 99.9, "c": 100.1},   # revine la entry → BE
        ])
        out = journal2.resolve_sfp_row(self._sfp_row(), bars, [])
        self.assertEqual(out["exitReason"], "BE")
        # restul iese 0R pe preț: 0,475 (banked) - 0,05 - 0,025 (costuri)
        self.assertAlmostEqual(out["rPrice"], 0.4, places=3)

    def test_time_stop_without_half_r(self):
        bars = self._m5([
            {"o": 100.2, "h": 100.3, "l": 99.8, "c": 100.1},   # fill (idx0)
            {"o": 100.1, "h": 100.4, "l": 99.9, "c": 100.2},
            {"o": 100.2, "h": 100.4, "l": 100.0, "c": 100.1},
            {"o": 100.1, "h": 100.4, "l": 99.9, "c": 100.1},   # a 3-a bară după fill
        ])
        out = journal2.resolve_sfp_row(self._sfp_row(), bars, [])
        self.assertEqual(out["exitReason"], "TIME")
        self.assertAlmostEqual(out["rPrice"], 0.0, places=3)  # 0,1R - 0,1R costuri

    def test_sl_on_fill_bar_worst_case(self):
        bars = self._m5([{"o": 100.4, "h": 101.2, "l": 98.9, "c": 99.5}])
        out = journal2.resolve_sfp_row(self._sfp_row(), bars, [])
        self.assertEqual(out["exitReason"], "SL")
        self.assertAlmostEqual(out["rPrice"], -1.1, places=3)  # -1 -0,05 -0,05


if __name__ == "__main__":
    unittest.main()
