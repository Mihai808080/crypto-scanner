"""Teste lane DW3: ponderi 1/2/5 pe scara DCA1H, armări identice, doar R-ul diferă.

Regresie: lane-urile existente (DCA1H, DCA1HX) rămân identic la octet —
rândurile și mesajele comparate cu ieșirile codului dinainte de DW3
(tests/data/dca_golden.json, generat pe main 326c784 înainte de modificări).
"""
import json
import os
import random
import unittest
from unittest import mock

import journal2
import measure
import playbooks
import v2_scan
import chart
from analysis import dw3_parity
from backtests.search import signals as search_signals
from tests.test_dca_live import bars1h_series, dca_row

H1 = 3600 * 1000
GOLDEN = os.path.join(os.path.dirname(__file__), "data", "dca_golden.json")


def golden():
    with open(GOLDEN) as f:
        return json.load(f)


def first_ladder_event(bars, ctx):
    return next(e for e in playbooks.dca_events(bars, ctx) if e.get("ladder") and not e.get("fails"))


def synthetic(seed, n1h=1000 + 30 * 24 + 48, vol=0.008):
    """Mers aleator determinist 1h + agregare 4h aliniată (fără look-ahead: 4h din 1h închise)."""
    r = random.Random(seed)
    px = 100.0
    t0 = 1735689600000  # 2025-01-01 00:00 UTC, aliniat 4h
    b = []
    for i in range(n1h):
        o = px
        c = o * (1 + r.gauss(0, vol))
        h = max(o, c) * (1 + abs(r.gauss(0, vol / 3)))
        lo = min(o, c) * (1 - abs(r.gauss(0, vol / 3)))
        b.append({"t": t0 + i * H1, "o": o, "h": h, "l": lo, "c": c, "v": 100.0, "tb": 50.0})
        px = c
    c4 = []
    for k in range(0, len(b) - 3, 4):
        g = b[k:k + 4]
        c4.append({"t": g[0]["t"], "o": g[0]["o"], "h": max(x["h"] for x in g),
                   "l": min(x["l"] for x in g), "c": g[-1]["c"], "v": 400.0, "tb": 200.0})
    return b, c4


class TestDw3Config(unittest.TestCase):
    def test_univers_si_ponderi(self):
        self.assertEqual(playbooks.DW3_SYMBOLS, playbooks.DCA_SYMBOLS)
        self.assertEqual(len(playbooks.DW3_SYMBOLS), 12)
        self.assertEqual(playbooks.DW3_WEIGHTS, (1, 2, 5))
        # aceiași parametri ai builderului ca DCA-1H; doar ponderile scării diferă
        p = dict(playbooks.DW3_PARAMS)
        self.assertEqual(p.pop("ladder_levels"), [[0.5, 1], [0.618, 2], [0.786, 5]])
        self.assertEqual(p, playbooks.DCA_PARAMS)

    def test_ponderi_ca_in_registrul_lotului_8(self):
        from backtests.search import hypotheses as H
        dw3 = H.BY_ID_LOT8["DW3"]["params"]
        self.assertEqual([list(x) for x in dw3["ladder_levels"]],
                         [list(x) for x in playbooks.DW3_LADDER_LEVELS])
        self.assertEqual(dw3["retrace"], playbooks.DCA_PARAMS["retrace"])

    def test_comutatoare_implicit_pornite(self):
        with mock.patch.dict(os.environ, {}, clear=False):
            for k in ("V2_DW3", "V2_DW3_SYMBOLS", "V2_DW3_ALERTS", "V2_DW3_CHARTS"):
                os.environ.pop(k, None)
            self.assertTrue(v2_scan._dw3_enabled())
            self.assertTrue(v2_scan._dw3_charts_enabled())
            self.assertEqual(v2_scan._dw3_symbols(), playbooks.DCA_SYMBOLS)
            with mock.patch.object(v2_scan, "_alerts_enabled", return_value=True):
                self.assertTrue(v2_scan._dw3_alerts_enabled())
        with mock.patch.dict(os.environ, {"V2_DW3": "0", "V2_DW3_ALERTS": "0",
                                          "V2_DW3_SYMBOLS": "btcusdt, ethusdt"}):
            self.assertFalse(v2_scan._dw3_enabled())
            self.assertEqual(v2_scan._dw3_symbols(), ["BTCUSDT", "ETHUSDT"])
            with mock.patch.object(v2_scan, "_alerts_enabled", return_value=True):
                self.assertFalse(v2_scan._dca_lane_alerts_enabled("DW3"))
                self.assertTrue(v2_scan._dca_lane_alerts_enabled("DCA1H"))

    def test_stare_proprie(self):
        st = journal2.default_state()
        for k in ("dw3_seen", "dw3_retry", "dw3_status", "dw3_alerted"):
            self.assertEqual(st[k], {})
        self.assertIn("DW3", journal2.DCA_PLAYBOOKS)


class TestDw3Signal(unittest.TestCase):
    def test_paritate_cu_builderul_backtest(self):
        """Ponderile suprascrise = scara builderului cu ladder_levels DW3 (lotul 8)."""
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DW3", weights=playbooks.DW3_WEIGHTS)
        evs, _ = search_signals.mss_retrace(bars, playbooks.DW3_PARAMS,
                                            {"step": H1, "funding": [], "ctx_bars": ctx})
        ev_bt = next(e for e in evs if e["t"] == ev["t"] and e.get("ladder") and not e.get("fails"))
        self.assertEqual([[px, w] for px, w in ev_bt["ladder"]], sig["context"]["ladder"])
        self.assertEqual(ev_bt["stop_px"], sig["invalidare"])
        self.assertEqual(ev_bt["tp_px"], sig["tp1"])

    def test_fara_ponderi_identic(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        a = playbooks.dca_signal_from_event("BTCUSDT", ev)
        b = playbooks.dca_signal_from_event("BTCUSDT", ev, weights=None)
        self.assertEqual(a, b)
        self.assertEqual([w for _, w in a["context"]["ladder"]], [1, 2, 3])

    def test_ponderi_incompatibile(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        with self.assertRaises(ValueError):
            playbooks.dca_signal_from_event("BTCUSDT", ev, weights=(1, 2))

    def test_rand_dw3(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DW3", weights=playbooks.DW3_WEIGHTS)
        row = journal2.make_dca_row(sig, [], [], ev["close"])
        self.assertEqual(row["playbook"], "DW3")
        self.assertTrue(row["id"].startswith("DW3-BTCUSDT-"))
        self.assertEqual(row["sizingPct"], 0.0)
        # media ponderată 1/2/5 (poarta de cost pe media DW3, fidel backtestului)
        lad = sig["context"]["ladder"]
        self.assertAlmostEqual(row["entryRef"], (lad[0][0] + 2 * lad[1][0] + 5 * lad[2][0]) / 8, places=12)


class TestDw3ManualR(unittest.TestCase):
    def test_r_calculat_manual(self):
        """Scara sintetică LONG, stop 89,406…, ieșire TP (maker) la 110,5, fără funding.

        Prețul trece de E1 (100) și E2 (97,522) înainte de armare → E1/E2 se
        umplu marketable la open-ul barei următoare (96,8; taker 0,0005 +
        slippage 0,0002); E3 (93,994) se umple maker (0,0002).
        R = Σ w·risc_i·R_i / Σ w·risc_i, R_i = (TP − px_i)/risc_i − costuri_i/sl_i
        ⇒ R = Σ w·(TP − px_i − c_i·px_i) / Σ w·(px_i − stop),
        c_i = intrare + ieșire maker (0,0002, fără slippage).
        """
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DW3", weights=playbooks.DW3_WEIGHTS)
        row = journal2.make_dca_row(sig, [], [], ev["close"])
        out = journal2.resolve_dca_row(row, bars, ctx, [])
        self.assertEqual(out["exitReason"], "TP")
        self.assertEqual(out["exitPx"], 110.5)
        fills = out["context"]["fills"]
        self.assertEqual([(f[1], f[2], f[3]) for f in fills],
                         [(96.8, "marketable", 1), (96.8, "marketable", 2), (93.994, "maker", 5)])
        stop = 89.40629383493558
        self.assertEqual(out["invalidare"], stop)
        # calcul de mână:
        # E1+E2 (w=3): 110,5 − 96,8 − 0,0009·96,8   = 13,61288
        # E3   (w=5): 110,5 − 93,994 − 0,0004·93,994 = 16,4684024
        # num = 3·13,61288 + 5·16,4684024 = 40,83864 + 82,342012 = 123,180652
        # den = 3·(96,8 − stop) + 5·(93,994 − stop) = 3·7,39370616506442 + 5·4,58770616506442
        #     = 22,18111849519326 + 22,9385308253221 = 45,11964932051536
        # R = 123,180652 / 45,11964932051536 ≈ +2,730089R
        num = 3 * 13.61288 + 5 * 16.4684024
        den = 3 * 7.39370616506442 + 5 * 4.58770616506442
        self.assertAlmostEqual(num, 123.180652, places=9)
        self.assertAlmostEqual(den, 45.11964932051536, places=9)
        self.assertAlmostEqual(out["rMultiple"], num / den, places=9)
        self.assertAlmostEqual(out["rMultiple"], 2.730089, places=5)
        # același setup pe DCA1H (ponderi 1/2/3): (90,2438472 / 35,94423699038652) ≈ +2,510662R
        r_dca = (3 * 13.61288 + 3 * 16.4684024) / (3 * 7.39370616506442 + 3 * 4.58770616506442)
        self.assertAlmostEqual(golden()["resolved"]["rMultiple"], r_dca, places=9)
        self.assertAlmostEqual(out["entryExec"], (3 * 96.8 + 5 * 93.994) / 8, places=12)


class TestRegresieLaneExistente(unittest.TestCase):
    """DCA1H/DCA1HX: rânduri și mesaje identice la octet cu codul dinainte de DW3."""

    def setUp(self):
        self.g = golden()
        bars, ctx = bars1h_series()
        self.row, _ = dca_row(bars, ctx)
        self.out = journal2.resolve_dca_row(self.row, bars, ctx, [])
        self.post = measure.PlaybookPosterior().update([(1, 0.5), (2, -0.3)])
        self.fills = [tuple(x) for x in self.out["context"]["fills"]]

    def test_rand_si_rezolvare_identice(self):
        # PR #53/#54 au adăugat intenționat context.atr (trailing/flip au nevoie
        # de ATR-ul semnalului) și context.exits (ieșiri parțiale/flip) pe toate
        # rândurile DCA. Le declarăm și le verificăm explicit; restul rândului
        # și rezolvarea rămân identice la octet cu golden-ul pre-DW3.
        row = json.loads(json.dumps(self.row))
        out = json.loads(json.dumps(self.out))
        atr_row = row["context"].pop("atr")
        atr_out = out["context"].pop("atr")
        exits = out["context"].pop("exits")
        self.assertGreater(atr_row, 0)
        self.assertEqual(atr_out, atr_row)
        self.assertEqual(len(exits), 1)
        self.assertEqual(exits[0][0], 1.0)          # toată poziția iese o dată
        self.assertEqual(exits[0][1], out["exitPx"])
        self.assertEqual(exits[0][3], "maker")
        self.assertEqual(row, self.g["row"])
        self.assertEqual(out, self.g["resolved"])

    def test_mesaje_identice(self):
        for pb in ("DCA1H", "DCA1HX"):
            g = self.g[pb]
            self.assertEqual(v2_scan.build_dca_armed_message(self.row, self.post, "exploratory", pb), g["armed"])
            self.assertEqual(v2_scan.build_dca_fill_message(self.row, self.fills[0], self.fills[:1], self.post,
                                                            "exploratory", pb), g["fill"])
            self.assertEqual(v2_scan.build_dca_exit_message(self.out, self.post, "exploratory", pb), g["exit"])
            self.assertEqual(v2_scan.build_dca_status_message("pause", self.post, pb), g["status"])

    def test_etichete_grafic_identice(self):
        self.assertEqual(chart.dca_level_names(self.row["context"]["ladder"]),
                         ["E1 · 0,5 (1u)", "E2 · 0,618 (2u)", "E3 · 0,786 (3u)"])

    def test_comutatoare_lane_existente(self):
        with mock.patch.object(v2_scan, "_dca_alerts_enabled", return_value="dca"), \
             mock.patch.object(v2_scan, "_dcax_alerts_enabled", return_value="dcax"), \
             mock.patch.object(v2_scan, "_dw3_alerts_enabled", return_value="dw3"):
            self.assertEqual(v2_scan._dca_lane_alerts_enabled("DCA1H"), "dca")
            self.assertEqual(v2_scan._dca_lane_alerts_enabled("DCA1HX"), "dcax")
            self.assertEqual(v2_scan._dca_lane_alerts_enabled("DW3"), "dw3")


class TestDw3Mesaje(unittest.TestCase):
    def setUp(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DW3", weights=playbooks.DW3_WEIGHTS)
        self.row = journal2.make_dca_row(sig, [], [], ev["close"])
        self.out = journal2.resolve_dca_row(self.row, bars, ctx, [])
        self.post = measure.PlaybookPosterior()

    def test_armare_eticheta_onesta(self):
        msg = v2_scan.build_dca_armed_message(self.row, self.post, "exploratory", "DW3")
        self.assertIn("DCA ponderi mari (DW3) EXPLORATORIU — ponderi 1/2/5, câștigător lot 8 pe date suprapuse, "
                      "neconfirmat forward; sizing 0", msg)
        self.assertIn("E3 · 0,786 (5u)", msg)
        self.assertIn("E2 · 0,618 (2u)", msg)
        self.assertNotIn("+0,120R", msg)

    def test_iesire_din_8u(self):
        msg = v2_scan.build_dca_exit_message(self.out, self.post, "exploratory", "DW3")
        self.assertIn("8u umplute din 8u", msg)
        self.assertIn("DCA ponderi mari (DW3) EXPLORATORIU — ieșire", msg)


class TestDw3Scan(unittest.TestCase):
    def test_scan_jurnal_si_alerta_proprii(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        idx = next(i for i, b in enumerate(bars) if b["t"] == ev["t"])
        bars = bars[:idx + 30]
        state = journal2.default_state()
        state["dw3_seen"]["BTCUSDT"] = bars[idx - 1]["t"]
        sent = []

        def fake_push(rows, st):
            st["pending_rows"].extend(rows)
            return True

        with mock.patch.object(journal2, "push_rows", side_effect=fake_push), \
             mock.patch.object(journal2, "journal_configured", return_value=False), \
             mock.patch.object(v2_scan.data2, "get_bars",
                               side_effect=lambda s, iv, lim: (bars if iv == "1h" else ctx, "test")), \
             mock.patch.object(v2_scan, "_dw3_symbols", return_value=["BTCUSDT"]), \
             mock.patch.object(v2_scan.scanner, "send_telegram", side_effect=lambda t: sent.append(t) or True), \
             mock.patch.object(v2_scan.scanner, "send_telegram_photo",
                               side_effect=lambda p, t: sent.append(t) or True), \
             mock.patch.object(v2_scan, "_alerts_enabled", return_value=True), \
             mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False):
            n = v2_scan._scan_dw3(state, ev["t"] + H1, {})
            n2 = v2_scan._scan_dw3(state, ev["t"] + H1, {})  # dedupe: a doua trecere nu re-trimite
        self.assertEqual(n, 1)
        self.assertEqual(n2, 0)
        rows = state["pending_rows"]
        self.assertEqual([r["playbook"] for r in rows], ["DW3"])
        self.assertEqual([w for _, w in rows[0]["context"]["ladder"]], [1, 2, 5])
        armed = [t for t in sent if "MSS 1h" in t]
        self.assertEqual(len(armed), 1)
        self.assertIn("DCA ponderi mari (DW3) EXPLORATORIU", armed[0])
        self.assertIn(f"{rows[0]['id']}:armed", state["dw3_alerted"])
        self.assertEqual(state["dca_alerted"], {})
        self.assertEqual(state["dca_seen"], {})

    def test_era_fara_backfill(self):
        bars, ctx = bars1h_series()
        state = journal2.default_state()
        with mock.patch.object(v2_scan.data2, "get_bars",
                               side_effect=lambda s, iv, lim: (bars if iv == "1h" else ctx, "test")), \
             mock.patch.object(v2_scan, "_dw3_symbols", return_value=["BTCUSDT"]):
            n = v2_scan._scan_dw3(state, bars[-1]["t"] + H1, {})
        self.assertEqual(n, 0)
        self.assertEqual(state["dw3_seen"]["BTCUSDT"], bars[-1]["t"])
        self.assertEqual(state["pending_rows"], [])

    def test_loop_iteration_ruleaza_dw3(self):
        state = journal2.default_state()
        calls = []
        with mock.patch.object(v2_scan, "_prune"), mock.patch.object(v2_scan, "_context_snapshot"), \
             mock.patch.object(v2_scan, "_resolve_cycle", return_value={}), \
             mock.patch.object(v2_scan, "_scan_pb1", return_value=0), \
             mock.patch.object(v2_scan, "_scan_pb6", return_value=0), \
             mock.patch.object(v2_scan, "_scan_pb6x", return_value=0), \
             mock.patch.object(v2_scan, "_scan_dca", side_effect=lambda *a: calls.append("dca") or 0), \
             mock.patch.object(v2_scan, "_scan_dcax", side_effect=lambda *a: calls.append("dcax") or 0), \
             mock.patch.object(v2_scan, "_scan_dw3", side_effect=lambda *a: calls.append("dw3") or 0), \
             mock.patch.dict(os.environ, {"V2_DCA1HT": "0", "V2_DCA1HF": "0"}), \
             mock.patch.object(journal2, "save_state"):
            v2_scan.loop_iteration(state, 0)
            self.assertEqual(calls, ["dca", "dcax", "dw3"])
            calls.clear()
            with mock.patch.dict(os.environ, {"V2_DW3": "0"}):
                v2_scan.loop_iteration(state, 0)
            self.assertEqual(calls, ["dca", "dcax"])

    def test_rezolvare_dispatch_dca(self):
        bars, ctx = bars1h_series()
        ev = first_ladder_event(bars, ctx)
        sig = playbooks.dca_signal_from_event("BTCUSDT", ev, playbook="DW3", weights=playbooks.DW3_WEIGHTS)
        row = journal2.make_dca_row(sig, [], [], ev["close"])
        asked = []

        def bars_fn(sym, iv, lim):
            asked.append(iv)
            return bars if iv == "1h" else ctx

        patches, resolved = journal2.resolve_pending([row], bars_fn, lambda s: [])
        self.assertEqual(asked, ["1h", "4h"])
        self.assertEqual(len(resolved), 1)
        self.assertAlmostEqual(resolved[0]["rMultiple"], 2.730089, places=5)


class TestParitateArmari30Zile(unittest.TestCase):
    """Bucla de producție simulată 30 de zile: DW3 = DCA1H la armări, doar R-ul diferă.

    Offline, serii sintetice deterministe; scanare la 3h (catch-up-ul de 48
    de bare acoperă golurile, ca la sloturile sărite de GitHub) ca testul să
    rămână rapid. Verificarea orară pe date reale (12 monede core, 30 de
    zile) e în docs/search/dw3-parity-30d.json (analysis/dw3_parity.py --real).
    """

    def test_paritate(self):
        b1, b4 = {}, {}
        for k, seed in enumerate((6, 13)):
            b1[f"S{k}USDT"], b4[f"S{k}USDT"] = synthetic(seed)
        start = b1["S0USDT"][1000]["t"]
        end = start + 30 * 24 * H1
        dca, dw3, sent = dw3_parity.simulate(b1, b4, start, end, step_ms=3 * H1)
        rep = dw3_parity.compare(dca, dw3)
        self.assertGreaterEqual(rep["pairs"], 10)
        self.assertEqual(rep["n_dca1h"], rep["n_dw3"])
        self.assertEqual(rep["only_dca1h"], [])
        self.assertEqual(rep["only_dw3"], [])
        self.assertEqual(rep["mismatches"], [])
        # aceleași alerte de armare, câte una pe lane pentru fiecare setup nesuprimat
        armed = [t for _k, t in sent if "MSS 1h" in t]
        n_ok = sum(1 for r in rep["rows"] if not r["suppress"])
        self.assertEqual(sum(1 for t in armed if "DCA bază (DCA1H) EXPLORATORIU" in t), n_ok)
        self.assertEqual(sum(1 for t in armed if "DCA ponderi mari (DW3) EXPLORATORIU" in t), n_ok)
        # R-ul diferă pe scările cu umplere la E3 (ponderea 5 vs 3)
        filled = [r for r in rep["rows"] if r["filled"]]
        self.assertTrue(filled)
        self.assertTrue(any(abs(r["r_dca1h"] - r["r_dw3"]) > 1e-9 for r in filled))
        for r in rep["rows"]:
            self.assertEqual(r["r_dca1h"] is None, r["r_dw3"] is None)


if __name__ == "__main__":
    unittest.main()
