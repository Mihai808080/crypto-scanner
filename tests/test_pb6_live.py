"""Teste PB6 live (lane exploratoriu v2): paritate detector/replay cu backtestul, anti-look-ahead,
resolver (CHANNEL la open-ul următor, STOP câștigă, fundingR), jurnalizare (suprimate cu motiv),
sizing 0 fără alerte, porțile n=30 / n=50.

Rulare: python3 -m unittest discover -s tests -v
"""

import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2
import measure
import playbooks
import v2_scan
from backtests.pb3 import data as data3
from backtests.pb3 import sim as sim3
from backtests.pb6 import run as run6
from backtests.pb6 import signals, sim

H4 = signals.H4_MS
MAIN = run6.VARIANTS["main"]


def mk(rows, t0=0):
    return [{"t": t0 + i * H4, "o": r[0], "h": r[1], "l": r[2], "c": r[3], "v": 10.0, "tb": 5.0}
            for i, r in enumerate(rows)]


FLAT = (100.0, 100.5, 99.5, 100.0)
TIGHT = (100.0, 100.1, 99.9, 100.0)   # ATR mic → stop ~0,4% → cost_R > 0,25


def flat(n=230, bar=FLAT):
    return [bar] * n


def live_row(rows, symbol="TST", suppress_extra=()):
    """Rând PB6 din detectorul LIVE pe ultima bară a seriei."""
    bars = mk(rows)
    sig = playbooks.pb6_donchian(symbol, bars)
    assert sig is not None
    return bars, journal2.make_pb6_row(sig, list(sig["context"]["suppress"]) + list(suppress_extra), [], bars[-1]["c"])


def synth(seed, n_days=200, price=100.0):
    return data3.aggregate_4h(data3.synthetic_bars(n_days * 96, seed=seed, price=price))


class TestParitateCuBacktest(unittest.TestCase):
    def test_constantele_live_egale_cu_backtestul(self):
        self.assertEqual(playbooks.PB6_N_ENTRY, MAIN["n_entry"])
        self.assertEqual(playbooks.PB6_N_EXIT, MAIN["n_exit"])
        self.assertEqual(playbooks.PB6_STOP_ATR_MULT, sim.STOP_ATR_MULT)
        self.assertEqual(playbooks.PB6_MIN_STOP_PCT, sim.MIN_STOP_PCT)
        self.assertEqual(playbooks.PB6_COST_GATE_R, sim.COST_GATE_R)
        self.assertEqual(playbooks.PB6_FEE, sim.FEE)
        self.assertEqual(playbooks.PB6_SLIP, sim.SLIP)
        self.assertEqual(playbooks.PB6_MIN_BARS, signals.MIN_BARS)
        self.assertEqual(journal2.PB6_STOP_ATR_MULT, sim.STOP_ATR_MULT)
        self.assertEqual(journal2.PB6_N_EXIT, MAIN["n_exit"])
        self.assertEqual(len(playbooks.PB6_SYMBOLS), 12)

    def test_detector_bara_cu_bara_egal_cu_backtestul(self):
        for seed in (21, 22):
            bars = synth(seed)
            ema, atr = signals.indicators(bars)
            bt = {e["i"]: e for e in signals.detect(bars, 20, ema, atr)}
            self.assertGreater(len(bt), 5)
            for i in range(len(bars)):
                sig = playbooks.pb6_donchian("TST", bars[:i + 1]) if i >= 215 else None
                if i not in bt:
                    self.assertIsNone(sig, f"seed {seed} bara {i}: live are semnal, backtestul nu")
                    continue
                self.assertIsNotNone(sig, f"seed {seed} bara {i}: backtestul are semnal, live nu")
                self.assertEqual(sig["dir"], bt[i]["dir"])
                self.assertEqual(sig["bar_ts"], bt[i]["t"])
                self.assertEqual(sig["context"]["ema_ok"], bt[i]["ema_ok"])
                self.assertEqual(sig["context"]["atr"], bt[i]["atr"])
                self.assertEqual("ema_filter" in sig["context"]["suppress"], not bt[i]["ema_ok"])

    def test_replay_live_egal_cu_simularea_backtestului(self):
        funding = [{"settleTime": t, "fundingRate": 0.0001} for t in range(0, 200 * 86400000, 8 * 3600000)]
        n_cmp = 0
        for seed in (21, 22, 23, 24):
            bars = synth(seed)
            start = bars[300]["t"]
            rows = v2_scan.pb6_replay("TST", bars, start)
            # replay-ul live rezolvă cu istoricul de funding din rând; aici îl dăm și resolverului
            rows = [journal2.resolve_pb6_row(r, bars, funding, slip_pct=sim.SLIP) if r["gates"]["allowed"] else r
                    for r in rows]
            lg, trades = sim.process("TST", bars, funding, MAIN, start, None)
            self.assertEqual([r["t"] for r in lg], [r["barTs"] for r in rows])
            for b, l in zip(lg, rows):
                if "no_entry_bar" in b["reasons"]:
                    continue  # artefact de capăt de date al backtestului (period_end); în live nu există
                bt_reasons = {"cost_gate" if x == "cost" else x for x in b["reasons"]} - {"no_entry_bar"}
                self.assertEqual(bt_reasons, set(l["gates"]["reasons"]), f"seed {seed} t={b['t']}")
            live_tr = {r["barTs"]: r for r in rows if r["gates"]["allowed"] and journal2.is_resolved(r)}
            for t in trades:
                if t["period_end"]:
                    continue
                l = live_tr[t["sig_ts"]]
                self.assertEqual(l["exitReason"], t["exit_reason"])
                self.assertAlmostEqual(l["exitPx"], t["exit_px"], places=9)
                self.assertEqual(l["exitTs"], t["exit_ts"])
                self.assertAlmostEqual(l["rMultiple"], t["r_net"], places=3)
                self.assertAlmostEqual(l["mfeR"], t["mfe_r"], places=3)
                self.assertAlmostEqual(l["maeR"], t["mae_r"], places=3)
                n_cmp += 1
        self.assertGreater(n_cmp, 10)


class TestAntiLookAhead(unittest.TestCase):
    def test_semnale_pe_serie_trunchiata_egale_cu_seria_completa(self):
        bars = synth(21)
        full = v2_scan.pb6_replay("TST", bars, bars[300]["t"])
        for cut in (350, 800):
            part = v2_scan.pb6_replay("TST", bars[:cut + 1], bars[300]["t"])
            common = [r for r in full if r["barTs"] <= bars[cut]["t"]]
            self.assertEqual([r["barTs"] for r in part], [r["barTs"] for r in common])
            for a, b in zip(part, common):
                self.assertEqual(a["dir"], b["dir"])
                self.assertEqual(a["gates"]["reasons"], b["gates"]["reasons"])
                self.assertEqual(a["context"]["atr"], b["context"]["atr"])

    def test_semnalul_apartine_ultimei_bare_evaluate(self):
        # o bară suplimentară (viitoare) nu schimbă semnalul de pe bara i
        bars = mk(flat() + [(100, 102, 100, 101)])
        s1 = playbooks.pb6_donchian("TST", bars)
        s2 = playbooks.pb6_donchian("TST", bars + mk([(101, 101.5, 100.6, 101.0)], t0=bars[-1]["t"] + H4))
        self.assertIsNotNone(s1)
        self.assertIsNone(s2)  # evaluează doar ultima bară; cea nouă nu e breakout
        self.assertEqual(s1["bar_ts"], bars[-1]["t"])

    def test_sub_min_bare_fara_semnal(self):
        self.assertIsNone(playbooks.pb6_donchian("TST", mk(flat(100) + [(100, 102, 100, 101)])))


class TestResolver(unittest.TestCase):
    def setUp(self):
        self.bars, self.row = live_row(flat() + [(100, 102, 100, 101)])
        self.t = self.row["barTs"]

    def extend(self, rows):
        return self.bars + mk(rows, t0=self.bars[-1]["t"] + H4)

    def test_fara_bara_urmatoare_ramane_pending(self):
        out = journal2.resolve_pb6_row(self.row, self.bars, [])
        self.assertFalse(journal2.is_resolved(out))
        self.assertIsNone(out["entryExec"])

    def test_iesire_pe_canal_la_openul_urmator(self):
        # bara de intrare, apoi o bară care închide sub min10 (fără să atingă stopul), apoi bara m+1
        bars = self.extend([(101, 101.5, 100.8, 101.0), (101, 101.0, 99.0, 99.2), (99.3, 99.9, 99.0, 99.6)])
        out = journal2.resolve_pb6_row(self.row, bars, [])
        self.assertEqual(out["entryExec"], 101.0)
        self.assertEqual(out["exitReason"], "CHANNEL")
        self.assertEqual(out["exitPx"], 99.3)                  # open-ul barei m+1
        self.assertEqual(out["exitTs"], bars[-1]["t"])
        self.assertLess(out["rMultiple"], 0)

    def test_canal_fara_bara_m_plus_1_ramane_deschis(self):
        bars = self.extend([(101, 101.5, 100.8, 101.0), (101, 101.0, 99.0, 99.2)])
        out = journal2.resolve_pb6_row(self.row, bars, [])
        self.assertFalse(journal2.is_resolved(out))   # open-ul m+1 încă nu există

    def test_stop_intrabar_castiga_fata_de_canal_in_aceeasi_bara(self):
        # bara atinge stopul ȘI închide sub canal → STOP la prețul stopului
        bars = self.extend([(101, 101.5, 100.8, 101.0), (101, 101.0, 97.0, 98.0), (98, 99, 97.5, 98.5)])
        out = journal2.resolve_pb6_row(self.row, bars, [])
        self.assertEqual(out["exitReason"], "STOP")
        self.assertAlmostEqual(out["exitPx"], out["invalidare"])
        self.assertAlmostEqual(out["rPrice"] + 2 * (0.0005 + 0.0002) / out["slPct"], -1.0, places=3)
        self.assertEqual(out["exitTs"], bars[-2]["t"] + H4)

    def test_stop_chiar_pe_bara_de_intrare(self):
        bars = self.extend([(101, 101.2, 96.0, 97.0)])
        out = journal2.resolve_pb6_row(self.row, bars, [])
        self.assertEqual(out["exitReason"], "STOP")
        self.assertLessEqual(out["maeR"], -1.0)

    def test_fundingR_semne_long_si_short(self):
        bars = self.extend([(101, 101.5, 100.8, 101.0), (101, 101.0, 99.0, 99.2), (99.3, 99.9, 99.0, 99.6)])
        entry_ts = bars[231]["t"]
        base = journal2.resolve_pb6_row(self.row, bars, [{"settleTime": entry_ts - 1, "fundingRate": 0.01}])
        self.assertEqual(base["fundingR"], 0.0)        # settle ≤ entryTs nu se plătește
        pos = journal2.resolve_pb6_row(self.row, bars, [{"settleTime": entry_ts + 1, "fundingRate": 0.001}])
        self.assertLess(pos["fundingR"], 0)            # long plătește funding pozitiv
        self.assertAlmostEqual(pos["fundingR"], round(-0.001 / pos["slPct"], 4))
        self.assertFalse(pos["fundingEst"])
        self.assertAlmostEqual(pos["rMultiple"], round(pos["rPrice"] + pos["fundingR"], 4), places=3)
        # short: breakout în jos, același funding pozitiv → primește (fundingR > 0)
        sb, srow = live_row(flat() + [(100, 100, 98, 99)])
        self.assertEqual(srow["dir"], -1)
        sbars = sb + mk([(99, 99.4, 98.6, 99.0), (99, 100.9, 98.9, 100.8), (100.9, 101, 100.0, 100.5)],
                        t0=sb[-1]["t"] + H4)
        et = sbars[231]["t"]
        out = journal2.resolve_pb6_row(srow, sbars, [{"settleTime": et + 1, "fundingRate": 0.001}])
        self.assertTrue(journal2.is_resolved(out), out["exitReason"])
        self.assertGreater(out["fundingR"], 0)

    def test_fundingR_estimat_marcat_fara_istoric(self):
        bars = self.extend([(101, 101.5, 100.8, 101.0), (101, 101.0, 99.0, 99.2), (99.3, 99.9, 99.0, 99.6)])
        row = dict(self.row, context=dict(self.row["context"], funding_rate=0.0001))
        out = journal2.resolve_pb6_row(row, bars, [])
        self.assertTrue(out["fundingEst"])

    def test_rand_suprimat_nu_se_rezolva(self):
        _, row = live_row(flat() + [(100, 102, 100, 101)], suppress_extra=["position_open"])
        self.assertEqual(row["exitReason"], "SUPPRESSED")
        self.assertTrue(journal2.is_resolved(row))  # nu rămâne "pending" pe veci
        bars = self.extend([(101, 101.2, 96.0, 97.0)])
        out = journal2.resolve_pb6_row(dict(row, exitReason=None), bars, [])
        self.assertIsNone(out["entryExec"])
        patches, resolved = journal2.resolve_pending([dict(row, exitReason=None)],
                                                     lambda *a: bars, lambda s: [])
        self.assertEqual(resolved, [])

    def test_resolve_pending_ruteaza_pb6(self):
        bars = self.extend([(101, 101.2, 96.0, 97.0)])
        patches, resolved = journal2.resolve_pending([self.row], lambda *a: bars, lambda s: [])
        self.assertEqual(len(resolved), 1)
        self.assertEqual(resolved[0]["exitReason"], "STOP")
        self.assertEqual(patches[0]["exitReason"], "STOP")


class TestPozitieSiJurnalizare(unittest.TestCase):
    def test_position_open_stop_vs_canal(self):
        base = {"v": 2, "playbook": "PB6", "sym": "X", "barTs": 100 * H4, "gates": {"allowed": True, "reasons": []}}
        unresolved = dict(base, exitReason=None, exitTs=None)
        self.assertTrue(journal2.pb6_position_open([unresolved], "X", 105 * H4))
        self.assertFalse(journal2.pb6_position_open([unresolved], "Y", 105 * H4))
        # STOP pe bara 103: semnal pe 103 valid, pe 102 position_open
        stop = dict(base, exitReason="STOP", exitTs=103 * H4 + H4)
        self.assertTrue(journal2.pb6_position_open([stop], "X", 102 * H4))
        self.assertFalse(journal2.pb6_position_open([stop], "X", 103 * H4))
        # CHANNEL cu exit la open-ul barei 104: semnal pe 103 (bara semnalului de ieșire) = position_open, pe 104 valid
        ch = dict(base, exitReason="CHANNEL", exitTs=104 * H4)
        self.assertTrue(journal2.pb6_position_open([ch], "X", 103 * H4))
        self.assertFalse(journal2.pb6_position_open([ch], "X", 104 * H4))
        sup = dict(base, gates={"allowed": False, "reasons": ["ema_filter"]}, exitReason="SUPPRESSED")
        self.assertFalse(journal2.pb6_position_open([sup], "X", 105 * H4))

    def test_motive_suprimare_in_jurnal(self):
        sub_ema = [(120, 120.5, 119.5, 120)] * 200 + flat(30) + [(100, 102.5, 100, 102)]
        _, r = live_row(sub_ema)
        self.assertEqual(r["gates"], {"allowed": False, "reasons": ["ema_filter"]})
        self.assertEqual((r["v"], r["playbook"], r["sizingPct"], r["band"]), (2, "PB6", 0.0, "exploratory"))
        _, r = live_row(flat(230, TIGHT) + [(100, 100.3, 100, 100.2)])
        self.assertEqual(r["gates"]["reasons"], ["cost_gate"])
        self.assertGreater(r["context"]["cost_r"], 0.25)
        self.assertEqual(r["exitReason"], "SUPPRESSED")

    def test_replay_logheaza_position_open(self):
        # două breakout-uri consecutive: al doilea e position_open, ambele în jurnal
        rows = flat() + [(100, 102, 100, 101), (101, 103.5, 101, 103), (103, 104, 102.5, 103.5)]
        out = v2_scan.pb6_replay("TST", mk(rows), 0)
        self.assertEqual([r["gates"]["reasons"] for r in out][:2], [[], ["position_open"]])
        self.assertEqual(len(out), 2)


class TestScanFaraAlerte(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(os.environ, {"V2_PB6_SYMBOLS": "BTCUSDT", "V2_ALERTS": "1"}, clear=False)
        self.env.start()
        for k in ("SIGNALS_URL", "ALERTS_KEY", "TG_TOKEN", "TG_CHAT_ID"):
            os.environ.pop(k, None)
        self.addCleanup(self.env.stop)
        # 230 bare plate (4h) + breakout; "acum" = imediat după închiderea ultimei bare
        self.bars = mk(flat() + [(100, 102, 100, 101)])
        self.now = self.bars[-1]["t"] + H4 + 60_000

    def run_scan(self, state, bars, now, posteriors=None):
        with mock.patch.object(v2_scan.data2, "get_bars", return_value=(bars, "binance")), \
                mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False), \
                mock.patch.object(v2_scan.scanner, "send_telegram") as tg, \
                mock.patch.object(v2_scan.scanner, "send_telegram_photo",
                                  return_value=True) as tg_photo:
            n = v2_scan._scan_pb6(state, now, posteriors or {})
        tg.photo = tg_photo
        return n, tg

    def test_fara_backfill_prima_vedere_doar_inregistreaza(self):
        state = journal2.default_state()
        n, tg = self.run_scan(state, self.bars, self.now)
        self.assertEqual(n, 0)
        self.assertEqual(state["pb6_seen"]["BTCUSDT"], self.bars[-1]["t"])
        self.assertEqual(state["pending_rows"], [])

    def test_semnal_pe_bara_noua_jurnalizat_sizing_zero_cu_alerta_exploratorie(self):
        state = journal2.default_state()
        state["pb6_seen"]["BTCUSDT"] = self.bars[-2]["t"]
        # posterior PB6 foarte puternic: promovarea NU deblochează sizing;
        # alerta rămâne informativă, etichetată exploratoriu (decizia lui
        # Mihai, 2026-12-14)
        post = measure.PlaybookPosterior().update([(i, 1.0 + 0.01 * i) for i in range(60)])
        self.assertEqual(measure.promotion_status(post), "candidate")
        n, tg = self.run_scan(state, self.bars, self.now, {"PB6": post})
        self.assertEqual(n, 1)
        # alerta pleacă o singură dată: poză cu grafic (caption = textul)
        # sau, la eșec de randare, text simplu — în ambele cazuri etichetată
        sent = tg.photo.call_count + tg.call_count
        self.assertEqual(sent, 1)
        caption = (tg.photo.call_args[0][1] if tg.photo.call_count
                   else tg.call_args[0][0])
        self.assertIn("EXPLORATORIU", caption)
        self.assertIn("NEVALIDATĂ", caption)
        row = state["pending_rows"][0]
        self.assertEqual((row["playbook"], row["v"], row["sizingPct"], row["band"]), ("PB6", 2, 0.0, "exploratory"))
        self.assertTrue(row["gates"]["allowed"])
        self.assertEqual(state["pb6_status"]["sizing_pct"], 0.0)
        self.assertEqual(state["pending_alerts"], {})
        self.assertEqual(state["alerted"], {})
        self.assertIn(f"{row['id']}:entry", state["pb6_alerted"])
        # dedupe: a doua trecere pe aceeași bară nu dublează rândul, nici alerta
        n2, tg2 = self.run_scan(state, self.bars, self.now + 60_000)
        self.assertEqual(n2, 0)
        tg2.assert_not_called()
        tg2.photo.assert_not_called()
        self.assertEqual(len(state["pending_rows"]), 1)

    def test_semnalul_suprimat_e_jurnalizat_cu_motiv(self):
        sub_ema = mk([(120, 120.5, 119.5, 120)] * 200 + flat(30) + [(100, 102.5, 100, 102)])
        state = journal2.default_state()
        state["pb6_seen"]["BTCUSDT"] = sub_ema[-2]["t"]
        n, tg = self.run_scan(state, sub_ema, sub_ema[-1]["t"] + H4 + 1000)
        self.assertEqual(n, 1)
        row = state["pending_rows"][0]
        self.assertEqual(row["gates"]["reasons"], ["ema_filter"])
        tg.assert_not_called()
        tg.photo.assert_not_called()

    def test_catchup_dupa_pauza_evalueaza_barele_in_ordine(self):
        rows = flat() + [(100, 102, 100, 101), (101, 101.5, 100.8, 101.0)]
        bars = mk(rows)
        state = journal2.default_state()
        state["pb6_seen"]["BTCUSDT"] = bars[-3]["t"]
        n, _ = self.run_scan(state, bars, bars[-1]["t"] + H4 + 1000)
        self.assertEqual(n, 1)
        self.assertEqual(state["pb6_seen"]["BTCUSDT"], bars[-1]["t"])

    def test_comutator_V2_PB6_oprit(self):
        state = journal2.default_state()
        with mock.patch.dict(os.environ, {"V2_PB6": "0", "V2_PB6X": "0", "V2_DCA": "0",
                                          "V2_DCAX": "0", "V2_DW3": "0",
                                          "V2_DCA1HT": "0", "V2_DCA1HF": "0"}), \
                mock.patch.object(v2_scan, "_scan_pb6") as scan, \
                mock.patch.object(v2_scan, "_context_snapshot"), \
                mock.patch.object(v2_scan, "_resolve_cycle", return_value={}), \
                mock.patch.object(v2_scan, "_scan_pb1", return_value=0), \
                tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"V2_STATE_FILE": os.path.join(d, "s.json")}):
            v2_scan.loop_iteration(state, self.now)
        scan.assert_not_called()

    def test_implicit_oprit_dupa_retragere_2026_12_25(self):
        # PB6/PB6X retrase 2026-12-25 (decizia lui Mihai): implicit oprite,
        # reactivare doar explicită prin V2_PB6=1 / V2_PB6X=1 (rollback).
        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("V2_PB6", None)
            os.environ.pop("V2_PB6X", None)
            os.environ.pop("V2_PB6_SYMBOLS", None)
            self.assertFalse(v2_scan._pb6_enabled())
            self.assertFalse(v2_scan._pb6x_enabled())
            self.assertEqual(len(v2_scan._pb6_symbols()), 12)
        with mock.patch.dict(os.environ, {"V2_PB6": "1", "V2_PB6X": "1"}):
            self.assertTrue(v2_scan._pb6_enabled())
            self.assertTrue(v2_scan._pb6x_enabled())

    def test_alertele_pb6_doar_prin_helperi_informativi(self):
        import inspect
        # detectorul/jurnalizarea nu trimit nimic; alertele PB6 trec doar
        # prin helperii informativi etichetați exploratoriu
        self.assertNotIn("send_telegram", inspect.getsource(v2_scan._pb6_apply_bar))
        scan_src = inspect.getsource(v2_scan._scan_pb6_lane)
        self.assertIn("_pb6_send_entry_alert", scan_src)
        self.assertNotIn("build_pb1_message", scan_src)
        self.assertIn("EXPLORATORIU", inspect.getsource(v2_scan.build_pb6_entry_message))
        self.assertIn("EXPLORATORIU", inspect.getsource(v2_scan.build_pb6_exit_message))


class TestPoartaForward(unittest.TestCase):
    def post(self, rs):
        return measure.PlaybookPosterior().update([(i, r) for i, r in enumerate(rs)])

    def test_n30_pauza_si_n50_candidat(self):
        neg = self.post([-0.5, 0.2] * 14 + [-0.5, -0.5])         # n=30, expectancy negativă
        self.assertEqual(neg.n, 30)
        self.assertLess(neg.p_edge, 0.6)
        self.assertEqual(measure.promotion_status(neg), "pause")
        self.assertEqual(measure.promotion_status(self.post([-0.5, 0.2] * 14 + [-0.5])), "accumulating")  # n=29
        pos = self.post([0.5, 0.3, -0.2] * 17)                    # n=51
        self.assertGreaterEqual(pos.n, 50)
        self.assertGreaterEqual(pos.p_edge, 0.9)
        self.assertEqual(measure.promotion_status(pos), "candidate")
        self.assertEqual(measure.promotion_status(self.post([0.5, 0.3, -0.2] * 16)), "accumulating")  # n=48
        self.assertEqual(measure.sizing_fraction(measure.PlaybookPosterior()), 0.0)
        self.assertEqual(playbooks.PB6_SIZING_PCT, 0.0)

    def test_posterior_din_randuri_rezolvate_pb6(self):
        bars, row = live_row(flat() + [(100, 102, 100, 101)])
        res = journal2.resolve_pb6_row(row, bars + mk([(101, 101.2, 96.0, 97.0)], t0=bars[-1]["t"] + H4), [])
        sup = journal2.make_pb6_row(playbooks.pb6_donchian("TST", bars), ["ema_filter"], [], 1.0)
        post = journal2.posteriors_from_rows([res, sup])["PB6"]
        self.assertEqual(post.n, 1)   # suprimatul nu intră în posterior


if __name__ == "__main__":
    unittest.main()
