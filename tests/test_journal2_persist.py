"""Teste persistență jurnal v2 + gardă resolver v1.

Acoperă: push cu retry/coadă/dedupe (mock HTTP), pull cu filtru v=2,
patch compatibil v1 + câmpuri v2, resolver de lot PB1/generic (fill
30 min, funding cu semne, MFE/MAE, entryExec), auto-reparare patch
parțial, posterioare doar din fill-uri, stare roundtrip și regresia
gardei v1 (rândurile v1 se rezolvă identic cu și fără rânduri v2 în
jurnal; rândurile v2 sunt sărite, nu sparg resolverul v1).

Rulare: python3 -m unittest discover -s tests -v
Doar stdlib + mock-uri — niciun apel de rețea real, niciun secret real.
"""

import os
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2
import scanner

T0 = int(datetime(2026, 1, 1, tzinfo=timezone.utc).timestamp() * 1000)
H4 = 4 * 3600 * 1000
M5 = 300000
ENV = {"SIGNALS_URL": "https://example.test/api/signals", "ALERTS_KEY": "test-key"}


class _Resp:
    def __init__(self, data=None, status=200):
        self._data = data
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._data


def _pb1_signal(d=1, bar_ts=T0):
    return {"playbook": "PB1", "symbol": "DOGEUSDT", "dir": d, "bar_ts": bar_ts,
            "entry_ref": 100.0, "entry_signal": 100.4,
            "invalidare": 99.0 if d == 1 else 101.0,
            "tp1": 101.0 if d == 1 else 99.0,
            "tp2": 103.0 if d == 1 else 97.0,
            "valid_until_ms": bar_ts + 1800000,
            "context": {"funding_rate": 0.001, "funding_grade": "B"}}


def _pb1_row(d=1, bar_ts=T0):
    return journal2.make_row(_pb1_signal(d, bar_ts), {"regime": "range"},
                             {"allowed": True, "reasons": []}, 0.5, 100.2)


def _bar(t, o=100.0, h=100.5, l=99.5, c=100.0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": 10.0, "tb": 5.0}


class TestPush(unittest.TestCase):
    def test_retry_then_success_clears_queue_and_dedupes(self):
        state = journal2.default_state()
        state["pending_rows"] = [{"id": "A", "v": 2}]
        sleeps = []
        calls = []

        def fake_post(url, headers=None, json=None, timeout=None):
            calls.append((url, json))
            if len(calls) < 3:
                raise RuntimeError("rețea")
            return _Resp({})

        with mock.patch.dict(os.environ, ENV), \
                mock.patch.object(journal2.requests, "post", fake_post):
            ok = journal2.push_rows([{"id": "A", "v": 2}, {"id": "B", "v": 2}],
                                    state, sleep=sleeps.append)
        self.assertTrue(ok)
        self.assertEqual(len(calls), 3)
        self.assertEqual(sleeps, [2, 4])
        self.assertIn("mode=append", calls[0][0])
        self.assertEqual([r["id"] for r in calls[0][1]], ["A", "B"])  # coada veche întâi, dedupe
        self.assertEqual(state["pending_rows"], [])

    def test_failure_keeps_queue_capped(self):
        state = journal2.default_state()
        rows = [{"id": f"R{i}", "v": 2} for i in range(journal2.PENDING_MAX + 5)]
        with mock.patch.dict(os.environ, ENV), \
                mock.patch.object(journal2.requests, "post",
                                  side_effect=RuntimeError("jos")):
            ok = journal2.push_rows(rows, state, sleep=lambda s: None)
        self.assertFalse(ok)
        self.assertEqual(len(state["pending_rows"]), journal2.PENDING_MAX)

    def test_no_credentials_queues_locally_without_http(self):
        state = journal2.default_state()
        with mock.patch.dict(os.environ, {"SIGNALS_URL": "", "ALERTS_KEY": ""}), \
                mock.patch.object(journal2.requests, "post") as post:
            ok = journal2.push_rows([{"id": "A", "v": 2}], state, sleep=lambda s: None)
        self.assertFalse(ok)
        post.assert_not_called()
        self.assertEqual([r["id"] for r in state["pending_rows"]], ["A"])


class TestFetchPatch(unittest.TestCase):
    def test_fetch_filters_v2_and_dedupes(self):
        data = [{"id": "v1-1", "sym": "BTCUSDT"},
                {"id": "PB1-DOGEUSDT-1", "v": 2},
                {"id": "PB1-DOGEUSDT-1", "v": 2, "dup": True},
                {"id": "PB1-SOLUSDT-2", "v": 2}]
        seen = {}

        def fake_get(url, headers=None, timeout=None):
            seen["url"] = url
            return _Resp(data)

        with mock.patch.dict(os.environ, ENV), \
                mock.patch.object(journal2.requests, "get", fake_get):
            rows = journal2.fetch_rows(pending_only=True)
        self.assertIn("pending=1", seen["url"])
        self.assertIn("v=2", seen["url"])  # doar jurnalul v2, nu și cel v1
        self.assertEqual([r["id"] for r in rows], ["PB1-DOGEUSDT-1", "PB1-SOLUSDT-2"])
        self.assertNotIn("dup", rows[0])  # primul câștigă

    def test_patch_retry_and_fields(self):
        resolved = _pb1_row()
        resolved.update({"exitReason": "TP2", "exitPx": 103.0, "exitTs": T0 + M5,
                         "rMultiple": 1.9, "entryExec": 100.0, "filled": True,
                         "rPrice": 2.0, "fundingR": -0.1, "fundingEst": False,
                         "mfeR": 3.0, "maeR": -0.4})
        patch = journal2.make_patch(resolved)
        # Nucleul v1, aceeași formă ca patch-urile resolverului v1:
        self.assertEqual(patch["res"], "TP2")
        self.assertEqual(patch["exitPx"], 103.0)
        self.assertEqual(patch["rMultiple"], 1.9)
        # Câmpurile v2:
        self.assertEqual(patch["fundingR"], -0.1)
        self.assertEqual(patch["mfeR"], 3.0)
        calls = []

        def fake_post(url, headers=None, json=None, timeout=None):
            calls.append(url)
            if len(calls) == 1:
                raise RuntimeError("rețea")
            return _Resp({})

        with mock.patch.dict(os.environ, ENV), \
                mock.patch.object(journal2.requests, "post", fake_post):
            ok = journal2.patch_rows([patch], sleep=lambda s: None)
        self.assertTrue(ok)
        self.assertEqual(len(calls), 2)
        self.assertIn("mode=patch", calls[0])


class TestResolvePending(unittest.TestCase):
    def _bars_fn(self, bars_by_iv):
        return lambda sym, iv, lim: bars_by_iv.get(iv, [])

    def test_pb1_fill_tp1_be_mfe_mae(self):
        bars = [
            _bar(T0 + M5, o=100.3, h=100.4, l=99.9, c=100.2),        # fill la 100
            _bar(T0 + 2 * M5, o=100.2, h=102.5, l=100.1, c=102.0),   # TP1, MFE 2.5R
            _bar(T0 + 3 * M5, o=102.0, h=102.1, l=98.8, c=99.0),     # BE (SL mutat la 100)
        ]
        patches, resolved = journal2.resolve_pending(
            [_pb1_row()], self._bars_fn({"5m": bars}), lambda s: [])
        self.assertEqual(len(resolved), 1)
        out = resolved[0]
        self.assertEqual(out["exitReason"], "BE")
        self.assertEqual(out["exitPx"], 100.0)
        self.assertEqual(out["entryExec"], 100.0)
        self.assertTrue(out["filled"])
        self.assertAlmostEqual(out["mfeR"], 2.5)
        self.assertAlmostEqual(out["maeR"], -1.2)
        self.assertEqual(patches[0]["res"], "BE")

    def test_pb1_nofill_after_30min(self):
        bars = [_bar(T0 + (i + 1) * M5, o=101.0, h=101.5, l=100.5, c=101.0)
                for i in range(8)]  # limitul 100 nu e atins
        patches, resolved = journal2.resolve_pending(
            [_pb1_row()], self._bars_fn({"5m": bars}), lambda s: [])
        self.assertEqual(resolved[0]["exitReason"], "NOFILL")
        self.assertEqual(resolved[0]["rMultiple"], 0.0)
        self.assertFalse(resolved[0]["filled"])

    def test_funding_signs_generic(self):
        # Long: settle +0,2% în fereastră → plătește: fundingR = -0,002/0,02 = -0,1
        # Short: același settle → primește: +0,1. Entry la open-ul barei următoare.
        settle = {"t": T0 + 8 * 3600 * 1000, "r": 0.002}
        bars_long = [_bar(T0 + H4, o=100.0, h=100.5, l=99.5, c=100.0),
                     _bar(T0 + 2 * H4, o=100.0, h=100.5, l=99.5, c=100.0),
                     _bar(T0 + 3 * H4, o=100.0, h=106.5, l=100.0, c=106.0)]
        sig = {"playbook": "PBX", "symbol": "TESTUSDT", "dir": 1, "bar_ts": T0,
               "entry_ref": 100.0, "entry_signal": 100.0, "invalidare": 98.0,
               "tp1": 103.0, "tp2": 106.0, "valid_until_ms": T0 + H4, "context": {}}
        row_long = journal2.make_row(sig, {}, {"allowed": True, "reasons": []}, 0.5, 100.0)
        _, res_long = journal2.resolve_pending(
            [row_long], self._bars_fn({"4h": bars_long}), lambda s: [settle])
        self.assertEqual(res_long[0]["entryExec"], 100.0)
        self.assertAlmostEqual(res_long[0]["fundingR"], -0.1)
        self.assertFalse(res_long[0]["fundingEst"])

        sig_s = dict(sig, dir=-1, invalidare=102.0, tp1=97.0, tp2=94.0)
        row_short = journal2.make_row(sig_s, {}, {"allowed": True, "reasons": []}, 0.5, 100.0)
        bars_short = [_bar(T0 + H4, o=100.0, h=100.5, l=99.5, c=100.0),
                      _bar(T0 + 2 * H4, o=100.0, h=100.5, l=99.5, c=100.0),
                      _bar(T0 + 3 * H4, o=100.0, h=100.0, l=93.5, c=94.0)]
        _, res_short = journal2.resolve_pending(
            [row_short], self._bars_fn({"4h": bars_short}), lambda s: [settle])
        self.assertAlmostEqual(res_short[0]["fundingR"], 0.1)

    def test_partial_patch_row_is_re_resolved(self):
        # Endpoint-ul a aplicat doar nucleul v1 (rMultiple), fără exitReason:
        row = _pb1_row()
        row["rMultiple"] = 0.0
        self.assertFalse(journal2.is_resolved(row))
        bars = [_bar(T0 + (i + 1) * M5, o=101.0, h=101.5, l=100.5, c=101.0)
                for i in range(8)]
        patches, resolved = journal2.resolve_pending(
            [row], self._bars_fn({"5m": bars}), lambda s: [])
        self.assertEqual(len(patches), 1)
        self.assertEqual(resolved[0]["exitReason"], "NOFILL")

    def test_posteriors_only_filled(self):
        rows = []
        for i in range(3):
            r = _pb1_row(bar_ts=T0 + i * H4)
            r.update({"filled": True, "exitReason": "TP2", "rMultiple": 0.3})
            rows.append(r)
        nofill = _pb1_row(bar_ts=T0 + 9 * H4)
        nofill.update({"filled": False, "exitReason": "NOFILL", "rMultiple": 0.0})
        rows.append(nofill)
        posts = journal2.posteriors_from_rows(rows)
        self.assertEqual(posts["PB1"].n, 3)


class TestState(unittest.TestCase):
    def test_roundtrip_and_corrupt(self):
        with tempfile.TemporaryDirectory() as td:
            path = os.path.join(td, "v2_state.json")
            state = journal2.default_state()
            state["pending_rows"] = [{"id": "A", "v": 2}]
            state["alerted"] = {"PB1-DOGEUSDT-1": T0}
            journal2.save_state(path, state)
            loaded = journal2.load_state(path)
            self.assertEqual(loaded["pending_rows"], [{"id": "A", "v": 2}])
            self.assertEqual(loaded["alerted"], {"PB1-DOGEUSDT-1": T0})
            with open(path, "w") as f:
                f.write("{corupt")
            fresh = journal2.load_state(path)
            self.assertEqual(fresh["pending_rows"], [])


class TestV1GuardRegression(unittest.TestCase):
    """Garda v2 din resolverul v1: rândurile v1 se rezolvă identic."""

    def _v1_row(self, sym="BTCUSDT", bar_ts=T0):
        return {"id": f"{sym}-{bar_ts}-conf", "sym": sym, "ts": bar_ts,
                "barTs": bar_ts, "tf": "4h", "strat": "conf", "dir": 1,
                "score": 80, "scoreAdj": 80.0, "costR": 0.1, "slipEst": 0.001,
                "entry": 100.0, "slPct": 0.02, "tp1Pct": 0.03, "tp2Pct": 0.06,
                "tp3Pct": 0.1, "rank": 1, "uniTotal": 10, "uniPct": 90.0,
                "uniMedian": 20.0}

    def _run_resolver(self, pending):
        bars = [_bar(T0 + H4, o=100.0, h=100.5, l=99.5, c=100.0),
                _bar(T0 + 2 * H4, o=100.0, h=107.0, l=100.0, c=106.0)]
        captured = {}
        with mock.patch.object(scanner, "SIGNALS_URL", "https://example.test/s"), \
                mock.patch.object(scanner, "ALERTS_KEY", "test-key"), \
                mock.patch.object(scanner, "load_signals", return_value=pending), \
                mock.patch.object(scanner, "get_closed_klines", return_value=bars), \
                mock.patch.object(scanner, "patch_signals",
                                  side_effect=lambda rows: captured.update(rows=rows) or True):
            scanner.resolve_open_signals()
        return captured.get("rows")

    def test_v1_identical_with_v2_rows_present(self):
        v1_only = [self._v1_row(), self._v1_row("ETHUSDT", T0 + H4)]
        mixed = [self._v1_row(), _pb1_row(), self._v1_row("ETHUSDT", T0 + H4),
                 _pb1_row(bar_ts=T0 + 2 * H4)]
        patches_v1 = self._run_resolver(list(v1_only))
        patches_mixed = self._run_resolver(list(mixed))
        self.assertEqual(patches_v1, patches_mixed)
        self.assertTrue(all(not p["id"].startswith("PB1-") for p in patches_mixed))
        self.assertEqual(len(patches_mixed), 2)

    def test_v2_only_journal_does_not_crash_v1(self):
        patches = self._run_resolver([_pb1_row()])
        self.assertIsNone(patches)  # nimic de patch-uit, fără excepție


if __name__ == "__main__":
    unittest.main()
