"""Teste SEARCH lot 1: indicatori cauzali, anti-look-ahead pe fiecare timeframe/ipoteză, paritate de rezolvare cu PB6,
reguli de motor (SL-first, TP strict la maker, fill limit, time-stop, costuri), statistici de multiplicitate, registru
înghețat, refuzul etapelor fără registru/MDE, rulare uscată."""

import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import features
from backtests.pb2 import stats
from backtests.pb6 import sim as sim6
from backtests.search import data, engine, hypotheses as H, ind, run, signals, stats2

MIN = 60_000


def mk(rows, step=4 * 3_600_000, t0=0, v=10.0):
    return [{"t": t0 + i * step, "o": r[0], "h": r[1], "l": r[2], "c": r[3], "v": v, "tb": v / 2}
            for i, r in enumerate(rows)]


def hyp(**kw):
    base = {"id": "X", "step": 4 * 3_600_000, "signal": "donchian", "cost_model": "taker", "stop_mult": 2.0,
            "max_bars": None, "reenter_at_exit_open": False,
            "params": {"n_entry": 20, "n_exit": 10, "ema_span": None, "min_idx": 25}}
    base.update(kw)
    return base


class TestIndicatori(unittest.TestCase):
    def test_sma_std_rank(self):
        s = ind.sma([1, 2, 3, 4, 5], 3)
        self.assertEqual(s, [None, None, 2.0, 3.0, 4.0])
        sd = ind.rolling_std([1, 2, 3, 4], 2)
        self.assertEqual(sd, [None, 0.5, 0.5, 0.5])
        r = ind.trailing_rank([5, 3, 4, 1, 2], 3)
        self.assertEqual(r[:2], [None, None])
        self.assertAlmostEqual(r[2], 100 * 2 / 3)  # 4 e ≥ {3,4} din {5,3,4}
        self.assertAlmostEqual(r[4], 100 * 2 / 3)  # 2 e ≥ {1,2} din {4,1,2}

    def test_rsi_extreme(self):
        up = ind.rsi_wilder([float(i) for i in range(1, 40)], 14)
        self.assertEqual(up[14], 100.0)
        self.assertIsNone(up[13])
        dn = ind.rsi_wilder([float(40 - i) for i in range(40)], 14)
        self.assertAlmostEqual(dn[20], 0.0)

    def test_vwap_reset_pe_zi(self):
        day = 86_400_000
        bars = [{"t": day - 900_000, "o": 1, "h": 1, "l": 1, "c": 1, "v": 5, "tb": 0},
                {"t": day, "o": 10, "h": 10, "l": 10, "c": 10, "v": 1, "tb": 0},
                {"t": day + 900_000, "o": 20, "h": 20, "l": 20, "c": 20, "v": 1, "tb": 0}]
        vw, nin = ind.vwap_daily(bars)
        self.assertEqual(nin, [1, 1, 2])
        self.assertAlmostEqual(vw[1], 10.0)
        self.assertAlmostEqual(vw[2], 15.0)  # nu include ziua precedentă


class TestAntiLookAhead(unittest.TestCase):
    """Valorile pe seria completă la indicii comuni = valorile pe seria trunchiată (fiecare ipoteză, pe timeframe-ul ei)."""

    def _check(self, h, bars, funding, cuts):
        ctx = {"step": h["step"], "funding": funding}
        full_ev, full_exit = signals.BUILDERS[h["signal"]](bars, h["params"], ctx)
        for L in cuts:
            tb = bars[:L]
            tctx = {"step": h["step"], "funding": [f for f in funding if f["settleTime"] <= tb[-1]["t"] + h["step"]]}
            tr_ev, tr_exit = signals.BUILDERS[h["signal"]](tb, h["params"], tctx)
            self.assertEqual([e for e in full_ev if e["i"] < L], tr_ev, f"{h['id']} cut {L}")
            if full_exit:
                for m in range(L):
                    for d in (1, -1):
                        self.assertEqual(full_exit(m, d), tr_exit(m, d), f"{h['id']} exit m={m}")
        return len(full_ev)

    def test_toate_ipotezele(self):
        zero = []
        for k, h in enumerate(H.HYPOTHESES):
            bars = data.synthetic_bars(3200, h["step"], seed=100 + k)
            fund = data.synthetic_funding(bars[0]["t"] - 80 * 8 * 3_600_000, bars[-1]["t"] + h["step"], seed=k)
            n = self._check(h, bars, fund, (1500, 2100, 2999))
            if n == 0:
                zero.append(h["id"])
        # ipotezele rare pe date sintetice sunt acoperite de testele craftate de mai jos
        self.assertLessEqual(len(zero), 4, zero)

    def test_craftat_expansiune_si_vwap(self):
        # V1: serie plată cu ATR mic, apoi bară impulsivă care sparge canalul de 5 bare
        rows = [(100, 100.2, 99.8, 100)] * 200 + [(100, 106, 100, 105.8)] + [(105.8, 106, 105.5, 105.7)] * 5
        bars = mk(rows, step=3_600_000)
        h = H.BY_ID["V1"]
        ev, _ = signals.atr_expansion(bars, dict(h["params"], min_idx=130), {"step": h["step"], "funding": []})
        self.assertEqual([(e["i"], e["dir"]) for e in ev], [(200, 1)])
        self._check(dict(h, params=dict(h["params"], min_idx=130)), bars, [], (150, 200, 201, 205))
        # VWAP: zi plată, apoi prăbușire → semnal long, țintă = VWAP, limit = close
        day = 86_400_000
        rows = [(100, 100.1, 99.9, 100)] * 40 + [(100, 100, 94, 94.5)] + [(94.5, 95, 94, 94.8)] * 5
        bars = mk(rows, step=15 * MIN, t0=day * 20)
        p = {"dev_thr": 2.5, "min_into_day": 16, "maker": True, "min_idx": 20}
        ev, _ = signals.vwap_reversion(bars, p, {"step": 15 * MIN, "funding": []})
        self.assertEqual(len(ev), 1)
        self.assertEqual(ev[0]["dir"], 1)
        self.assertAlmostEqual(ev[0]["limit_px"], 94.5)
        self.assertGreater(ev[0]["tp_px"], 94.5)
        self._check(dict(H.BY_ID["M6"], params=p, step=15 * MIN), bars, [], (30, 41, 44))


def run_engine(rows, h, funding=None, ev_start=0):
    bars = mk(rows, step=h["step"])
    return bars, engine.process("TST", bars, funding or [], h, ev_start, None)


class TestMotor(unittest.TestCase):
    def test_sl_first_si_tp_taker_vs_maker(self):
        # long: semnal (close>max) la i=25; entry open i+1=26; ATR≈1 → stop≈entry-2
        base = [(100, 101, 99, 100)] * 25
        sig = [(100, 103, 100, 102.5)]  # i=25 breakout
        p = {"n_entry": 20, "n_exit": 10, "ema_span": None, "min_idx": 25}

        def case(after, model, tp):
            h = hyp(params=p, cost_model=model, max_bars=10)
            bars = mk(base + sig + after, step=h["step"])
            ev, _ = signals.donchian(bars, p, {"step": h["step"], "funding": []})
            self.assertEqual(ev[0]["i"], 25)
            ev[0]["tp_px"] = tp
            e = 26
            risk = 2.0 * ev[0]["atr"]
            return engine.resolve(1, bars, e, risk, bars[e]["o"], "taker", h, tp, None, [])

        # bară care atinge și stop și țintă → STOP (worst case)
        r = case([(102.5, 120, 95, 100)] * 2, "taker", 110.0)
        self.assertEqual(r["exit_reason"], "STOP")
        # taker: atingerea exactă a țintei = fill; maker: nevoie de trecere strictă
        r = case([(102.5, 110.0, 102, 105)] + [(105, 106, 104, 105)] * 12, "taker", 110.0)
        self.assertEqual(r["exit_reason"], "TP")
        r = case([(102.5, 110.0, 102, 105)] + [(105, 106, 104, 105)] * 12, "maker", 110.0)
        self.assertEqual(r["exit_reason"], "TIME")
        r = case([(102.5, 110.5, 102, 105)] + [(105, 106, 104, 105)] * 12, "maker", 110.0)
        self.assertEqual(r["exit_reason"], "TP")
        self.assertEqual(r["slip_r"], engine.SLIP / r["sl_pct"])  # slippage doar pe leg-ul de intrare... taker intrare
        self.assertAlmostEqual(r["fee_r"], (engine.FEE + engine.MAKER_FEE) / r["sl_pct"])

    def test_time_stop_la_open_urmator_si_period_end(self):
        h = hyp(max_bars=3)
        rows = [(100, 101, 99, 100)] * 25 + [(100, 103, 100, 102.5)] + [(102.5, 103, 102, 102.8)] * 6
        bars, (log, tr) = run_engine(rows, h)
        self.assertEqual(len(tr), 1)
        t = tr[0]
        self.assertEqual(t["exit_reason"], "TIME")
        # bara de intrare e 26; 3 bare deținute (26,27,28) → ieșire la open-ul barei 29
        self.assertEqual(t["exit_idx"], 29)
        self.assertEqual(t["exit_px"], bars[29]["o"])
        # fără destule bare → PERIOD_END
        h2 = hyp(max_bars=50)
        _, (_, tr2) = run_engine(rows, h2)
        self.assertTrue(tr2[0]["period_end"])
        self.assertEqual(tr2[0]["exit_reason"], "PERIOD_END")

    def test_cost_in_r_taker(self):
        h = hyp(max_bars=2)
        rows = [(100, 101, 99, 100)] * 25 + [(100, 103, 100, 102.5)] + [(102.5, 103, 102, 102.8)] * 4
        _, (_, tr) = run_engine(rows, h)
        t = tr[0]
        self.assertAlmostEqual(t["fee_r"], 2 * engine.FEE / t["sl_pct"])
        self.assertAlmostEqual(t["slip_r"], 2 * engine.SLIP / t["sl_pct"])
        self.assertAlmostEqual(t["r_net"], t["r_gross"] - t["fee_r"] - t["slip_r"] + t["funding_r"])

    def test_fill_limit(self):
        bar = {"o": 100, "h": 101, "l": 99, "c": 100, "t": 0, "v": 1, "tb": 0}
        self.assertEqual(engine.entry_fill(1, bar, 99.5), (99.5, "maker"))       # low < limit → maker
        self.assertIsNone(engine.entry_fill(1, bar, 99.0))                        # doar atingere → fără fill
        self.assertEqual(engine.entry_fill(1, bar, 100.5), (100.0, "marketable"))  # open sub limită → taker la open
        self.assertEqual(engine.entry_fill(-1, bar, 100.5), (100.5, "maker"))     # high > limit
        self.assertIsNone(engine.entry_fill(-1, bar, 101.0))
        self.assertEqual(engine.entry_fill(-1, bar, 99.5), (100.0, "marketable"))

    def test_maker_fill_nu_evalueaza_tinta_pe_bara_de_fill(self):
        h = hyp(cost_model="maker", max_bars=3)
        bars = mk([(100, 101, 98, 100), (100, 120, 99, 110), (110, 111, 109, 110), (110, 111, 109, 110),
                   (110, 111, 109, 110)], step=h["step"])
        r = engine.resolve(1, bars, 0, 5.0, 99.0, "maker", h, 110.0, None, [])
        # țeapa de 120 pe bara de fill nu închide pe țintă (ordin necunoscut ca moment) → țintă pe bara următoare nu e trecută strict
        self.assertNotEqual((r["exit_reason"], r["exit_idx"]), ("TP", 0))

    def test_reintrare_la_open_de_iesire(self):
        # flip: tsmom cu reenter → semnalul opus la bara de ieșire intră la același open
        closes = ([100 + i for i in range(30)] + [130 - 2 * i for i in range(30)] + [70 + 2 * i for i in range(30)]
                  + [130 - 2 * i for i in range(30)])
        rows = [(c, c + 0.5, c - 0.5, c) for c in closes]
        base = {"signal": "tsmom", "params": {"lookback": 5, "min_idx": 10}, "stop_mult": 10.0}
        _, (_, tr_yes) = run_engine(rows, hyp(reenter_at_exit_open=True, **base))
        _, (_, tr_no) = run_engine(rows, hyp(reenter_at_exit_open=False, **base))
        self.assertGreater(len(tr_yes), len(tr_no))
        # cu reintrare, a doua poziție intră exact la open-ul la care a ieșit prima
        by_t = {t["entry_ts"]: t for t in tr_yes}
        self.assertTrue(any(t["exit_ts"] in by_t for t in tr_yes[:-1]))


class TestParitatePB6(unittest.TestCase):
    """Motorul generic reproduce simularea PB6 (aceleași reguli, aceleași costuri) pe aceleași bare."""

    def test_paritate(self):
        H4 = 4 * 3_600_000
        for seed in (1, 2, 3):
            bars = data.synthetic_bars(2400, H4, seed=seed)
            for variant, (n_in, n_out, ema) in {"main": (20, 10, 200), "a_noema": (20, 10, None), "b": (55, 20, 200)}.items():
                v6 = {"n_entry": n_in, "n_exit": n_out, "ema_filter": ema is not None}
                lg6, tr6 = sim6.process("TST", bars, [], v6, 0, None)
                h = hyp(params={"n_entry": n_in, "n_exit": n_out, "ema_span": ema, "min_idx": 220})
                lg, tr = engine.process("TST", bars, [], h, 0, None)
                self.assertEqual(len(lg6), len(lg), f"{variant} seed {seed} jurnal")
                self.assertEqual(len(tr6), len(tr), f"{variant} seed {seed} trade-uri")
                for a, b in zip(tr6, tr):
                    self.assertEqual((a["entry_ts"], a["exit_ts"], a["exit_px"], a["dir"]),
                                     (b["entry_ts"], b["exit_ts"], b["exit_px"], b["dir"]))
                    self.assertAlmostEqual(a["r_net"], b["r_net"], places=12)
                self.assertGreater(len(tr), 3)


class TestStatistici(unittest.TestCase):
    def test_t_si_holm(self):
        self.assertAlmostEqual(stats2.t_ppf(0.975, 10), 2.228139, places=5)
        self.assertAlmostEqual(stats2.t_two_sided_p(2.0, 30), 0.054625, places=5)
        self.assertAlmostEqual(stats.t_quantile(0.975, 400), stats2.t_ppf(0.975, 400), places=3)
        self.assertEqual(stats2.holm({"a": 0.001, "b": 0.04, "c": 0.5}, 0.05, 3), {"a": True, "b": False, "c": False})
        # m mai mare (ipotezele netestate) înăsprește pragul
        self.assertEqual(stats2.holm({"a": 0.01}, 0.05, 24), {"a": False})
        self.assertEqual(stats2.holm({"a": 0.001}, 0.05, 24), {"a": True})

    def test_p_si_ci_consistente(self):
        vals = [1.0, -0.5, 2.0, 0.3, 0.8, -0.2, 1.1, 0.4] * 10
        ci = stats.cluster_ci(vals, list(range(len(vals))))
        p = stats2.p_from_ci(ci)
        self.assertEqual(ci["lo"] > 0, p < 0.05)
        self.assertAlmostEqual(stats2.ci_lower(ci, 0.05), ci["lo"], places=3)


class TestRegistruSiEtape(unittest.TestCase):
    def test_grila(self):
        ids = [h["id"] for h in H.HYPOTHESES]
        self.assertEqual(len(ids), 24)
        self.assertEqual(len(set(ids)), 24)
        self.assertEqual((H.COUNTER_START, H.COUNTER_END), (21, 45))
        for h in H.HYPOTHESES:
            self.assertIn(h["signal"], signals.BUILDERS)
            self.assertIn(h["tf"], H.DATASETS)
            self.assertTrue(h["mechanism"].strip() and h["rules"].strip())
            self.assertEqual(h["cost_model"] == "maker", bool(h["params"].get("maker")) or h["cost_model"] == "maker" and h["id"] in ("M6", "X1"))
            self.assertLessEqual(h["months"], H.DATASETS[h["tf"]]["months"])
        self.assertEqual(sorted(h["id"] for h in H.HYPOTHESES if h["cost_model"] == "maker"), ["M6", "X1"])

    def test_registru_comis_corespunde_codului(self):
        path = run.registry_path()
        if not os.path.exists(path):
            self.skipTest("registry.json încă negenerat")
        with open(path) as f:
            disk = json.load(f)
        code = json.loads(json.dumps(run.build_registry(), sort_keys=True))
        # Reconciliere 2026-12-14: registry.json = lotul 1 (din cod, înghețat)
        # + ipotezele de minare M01–M17; contorul cumulativ al programului e 62.
        self.assertEqual(disk["hypotheses"][:len(code["hypotheses"])], code["hypotheses"],
                         "ipotezele lotului 1 diferă de hypotheses.py — registrul e înghețat")
        self.assertEqual(disk["counter_end"], 78)
        self.assertEqual([h["id"] for h in disk["hypotheses"][-9:]],
                         ["DCA-15", "DCA-1H", "DCA-4H", "CF1", "CF2", "CF3", "DW1", "DW2", "DW3"])
        self.assertIn("mining", disk)

    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d, "--end-ms", "1700000000000"])
            self.assertIn("REFUZ", str(cm.exception))  # fără registru sau fără MDE — în ambele cazuri refuză

    def test_dry_run_sintetic(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            for f in ("SEARCH-mde.json", os.path.join("results", "lot-1.md"), os.path.join("results", "signals", "T6.csv.gz")):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            with open(os.path.join(d, "SEARCH-mde.json")) as f:
                mde = json.load(f)
            self.assertEqual(len(mde["hypotheses"]), 24)
            with open(os.path.join(d, "results", "lot-1.md")) as f:
                md = f.read()
            self.assertIn("NU ESTE UN REZULTAT", md)

    def test_mde_pe_serie_taiata_egal_antrenarea_din_rularea_completa(self):
        for hid in ("T6", "M5", "F1"):
            h = H.BY_ID[hid]
            bars = data.synthetic_bars(6000, h["step"], seed=7)
            bs = {"S1": bars}
            fund = {"S1": data.synthetic_funding(bars[0]["t"] - 80 * 8 * 3_600_000, bars[-1]["t"] + h["step"], seed=3)}
            st = bars[800]["t"]
            en = bars[-1]["t"] + h["step"]
            b = stats.fold_bounds(st, en)
            _, tr_full = run.run_hyp(h, bs, fund, st, None)
            _, tr_cut = run.run_hyp(h, bs, fund, st, en, cut_ms=b[1])
            kf, kc = run.train_keys(tr_full, b), run.train_keys(tr_cut, b)
            self.assertGreater(len(kc), 0, hid)
            self.assertTrue(set(kc) <= set(kf), hid)
            last_end = max(x["t"] + h["step"] for x in bars if x["t"] + h["step"] <= b[1])
            for k in set(kf) - set(kc):  # doar ieșiri la open-ul barei nefinalizate la graniță
                self.assertTrue(last_end <= kf[k]["exit_ts"] <= b[1], (hid, k))


if __name__ == "__main__":
    unittest.main()
