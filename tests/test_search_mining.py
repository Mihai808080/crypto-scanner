"""Teste SEARCH lot 1: anti-look-ahead pe fiecare timeframe, paritate de rezolvare cu PB6, reguli pe serii construite,
convenții de simulare (SL-first, flip, gating), registru și rulare uscată fără rețea/credențiale."""

import copy
import json
import os
import tempfile
import unittest

import features
from backtests.pb6 import sim as sim6
from backtests.search.mining import data, indicators as ind, report, run, sim, strategies as S

H, DAY = S.H, S.DAY_MS


def mk(t, o, h, l, c, v=100.0):
    return {"t": t, "o": o, "h": h, "l": l, "c": c, "v": v, "tb": None}


class TestLookAhead(unittest.TestCase):
    """Valoarea la indicii comuni pe seria completă = pe seria trunchiată (CLAUDE.md: anti-look-ahead mecanic)."""

    @classmethod
    def setUpClass(cls):
        cls.series = {sd: data.synthetic(seed=sd, days=260, days_5m=25) for sd in (3, 4)}

    def test_all_specs_truncation(self):
        for spec in S.SPECS:
            for sd, ser in self.series.items():
                bars = ser[spec["tf"]]
                full = S.prep(bars, spec)
                for frac in (0.55, 0.8):
                    k = int(len(bars) * frac)
                    cut = S.prep(bars[:k], spec)
                    for key in ("sig", "exl", "exs", "atr"):
                        self.assertEqual(full[key][:k], cut[key], f"{spec['id']} {key} seed={sd} k={k}")
                    if full["stop_px"] is not None:
                        self.assertEqual(full["stop_px"][:k], cut["stop_px"], f"{spec['id']} stop_px")

    def test_indicators_truncation(self):
        bars = self.series[3]["4h"]
        k = len(bars) // 2
        a, b = bars, bars[:k]
        c_a, c_b = [x["c"] for x in a], [x["c"] for x in b]
        pairs = [(ind.rsi(c_a, 14), ind.rsi(c_b, 14)), (ind.sma(c_a, 20), ind.sma(c_b, 20)),
                 (ind.bollinger(c_a)[1], ind.bollinger(c_b)[1]), (ind.supertrend(a)[0], ind.supertrend(b)[0]),
                 (ind.psar(a)[0], ind.psar(b)[0]), (ind.day_vwap(a), ind.day_vwap(b)),
                 (ind.heikin_ashi(a)[1], ind.heikin_ashi(b)[1]), (ind.adx_di(a)[1], ind.adx_di(b)[1])]
        for full, cut in pairs:
            self.assertEqual(full[:k], cut)


class TestIndicators(unittest.TestCase):
    def test_adx_matches_features(self):
        bars = data.synthetic(seed=9, days=60)["4h"]
        self.assertEqual(ind.adx_di(bars, 14)[0], features.adx(bars, 14))

    def test_rsi_extremes_and_sma(self):
        up = [float(i) for i in range(1, 40)]
        self.assertEqual(ind.rsi(up, 14)[-1], 100.0)
        self.assertEqual(ind.rsi(list(reversed(up)), 14)[-1], 0.0)
        self.assertEqual(ind.sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])

    def test_supertrend_flips_on_reversal(self):
        bars, p = [], 100.0
        for i in range(80):
            p += 1.0 if i < 40 else -1.0
            bars.append(mk(i * H, p - 0.5, p + 0.6, p - 0.6, p))
        _, dr = ind.supertrend(bars, 10, 3.0)
        self.assertEqual(dr[39], 1)
        self.assertEqual(dr[-1], -1)

    def test_psar_flips_and_ha_seed(self):
        bars, p = [], 100.0
        for i in range(60):
            p += 1.0 if i < 30 else -1.0
            bars.append(mk(i * H, p - 0.4, p + 0.5, p - 0.5, p))
        _, dr = ind.psar(bars)
        self.assertEqual(dr[25], 1)
        self.assertEqual(dr[-1], -1)
        ho, hc = ind.heikin_ashi(bars[:2])
        self.assertAlmostEqual(ho[0], (bars[0]["o"] + bars[0]["c"]) / 2)
        self.assertAlmostEqual(ho[1], (ho[0] + hc[0]) / 2)

    def test_vwap_resets_each_utc_day(self):
        bars = [mk(0, 10, 10, 10, 10, 1), mk(H, 20, 20, 20, 20, 1), mk(DAY, 30, 30, 30, 30, 1)]
        v = ind.day_vwap(bars)
        self.assertAlmostEqual(v[1], 15.0)
        self.assertAlmostEqual(v[2], 30.0)


def day_bars(days, base=100.0, hours=24):
    out = []
    for d in range(days):
        for h in range(hours):
            out.append(mk((d + 20000) * DAY + h * H, base, base + 0.5, base - 0.5, base))
    return out


class TestRules(unittest.TestCase):
    def test_prevday_breakout_fires_once_per_day(self):
        bars = day_bars(3)
        # ziua 0: interval 10 (high 105, low 95) ; ziua 1 open 100 => prag 105
        for b in bars[:24]:
            b.update(h=105.0, l=95.0)
        d1 = 24
        bars[d1 + 5].update(c=106.0, h=106.5)
        bars[d1 + 9].update(c=107.0, h=107.5)
        spec = copy.deepcopy(S.BY_ID["M11"])
        spec["min_i"] = 2
        ctx = S.prep(bars, spec)
        fires = [i for i, x in enumerate(ctx["sig"]) if x]
        self.assertEqual(fires, [d1 + 5])
        self.assertEqual(ctx["sig"][d1 + 5], 1)

    def test_session_breakout_uses_asia_range_and_window(self):
        bars = day_bars(2)
        for b in bars[:8]:
            b.update(h=101.0, l=99.0)
        bars[9].update(c=101.5, h=101.7)            # 09:00 UTC, în fereastră
        bars[24 + 14].update(c=120.0, h=121.0)      # ziua 2, 14:00 UTC: în afara ferestrei
        spec = copy.deepcopy(S.BY_ID["M12"])
        spec["min_i"] = 2
        ctx = S.prep(bars, spec)
        self.assertEqual([i for i, x in enumerate(ctx["sig"]) if x], [9])

    def test_donchian_event_and_exit(self):
        bars = [mk(i * DAY, 100, 101, 99, 100) for i in range(40)]
        bars[30].update(c=103.0, h=103.5)           # close > max(high 20 anterioare)
        spec = copy.deepcopy(S.BY_ID["M01"])
        spec["min_i"] = 22
        ctx = S.prep(bars, spec)
        self.assertEqual(ctx["sig"][30], 1)
        self.assertEqual(sum(1 for x in ctx["sig"] if x), 1)
        bars[35].update(c=98.0, l=97.5)             # close sub min(low 10 anterioare) => ieșire long
        self.assertTrue(S.prep(bars, spec)["exl"][35])

    def test_rsi2_requires_trend_filter(self):
        bars = [mk(i * DAY, 100 + i * 0.5, 100.5 + i * 0.5, 99.5 + i * 0.5, 100 + i * 0.5) for i in range(260)]
        for k, i in enumerate(range(250, 253)):  # 3 căderi consecutive într-un uptrend
            c = bars[249]["c"] - (k + 1) * 4
            bars[i].update(o=c + 3, h=c + 3.5, l=c - 0.5, c=c)
        spec = copy.deepcopy(S.BY_ID["M13"])
        ctx = S.prep(bars, spec)
        self.assertTrue(any(ctx["sig"][i] == 1 for i in range(250, 253)))

    def test_vwap_reclaim_needs_volume_surge(self):
        bars = day_bars(2)
        for i in range(24, 32):                    # ziua 2: sub VWAP până la 07:00
            bars[i].update(o=99.0, h=99.3, l=98.8, c=98.9)
        bars[32].update(o=99.0, h=101.0, l=98.9, c=100.6, v=400.0)   # reclaim cu volum 4×
        spec = copy.deepcopy(S.BY_ID["M16"])
        spec["min_i"] = 2
        ctx = S.prep(bars, spec)
        self.assertEqual([i for i, x in enumerate(ctx["sig"]) if x], [32])
        bars[32].update(v=100.0)                   # fără surge => fără semnal
        self.assertEqual(sum(1 for x in S.prep(bars, spec)["sig"] if x), 0)

    def test_bb_and_rsi_reentry_directions(self):
        bars = [mk(i * 4 * H, 100, 100.3, 99.7, 100 + (0.2 if i % 2 else -0.2)) for i in range(60)]
        bars[50].update(c=90.0, l=89.5, o=99.0)    # close sub banda inferioară
        bars[51].update(c=99.5, o=91.0, h=99.8)    # revine în bandă
        spec = copy.deepcopy(S.BY_ID["M15"])
        spec["min_i"] = 25
        ctx = S.prep(bars, spec)
        self.assertEqual(ctx["sig"][51], 1)
        spec = copy.deepcopy(S.BY_ID["M14"])
        spec["min_i"] = 20
        down = [mk(i * 4 * H, 100 - i, 100.3 - i, 99.7 - i, 100 - i) for i in range(40)]
        down += [mk((40 + j) * 4 * H, 60 + 3 * j, 60.5 + 3 * j, 59.5 + 3 * j, 60 + 3 * j) for j in range(8)]
        self.assertTrue(any(x == 1 for x in S.prep(down, spec)["sig"]))

    def test_supertrend_signal_has_line_stop_below_entry(self):
        bars, p = [], 100.0
        for i in range(120):
            p += 1.0 if (i < 50 or i >= 90) else -1.0
            bars.append(mk(i * 4 * H, p - 0.5, p + 0.6, p - 0.6, p))
        spec = copy.deepcopy(S.BY_ID["M03"])
        ctx = S.prep(bars, spec)
        fires = [i for i, x in enumerate(ctx["sig"]) if x]
        self.assertTrue(fires)
        for i in fires:
            line = ctx["stop_px"][i]
            self.assertTrue(line < bars[i]["c"] if ctx["sig"][i] == 1 else line > bars[i]["c"])


class TestSim(unittest.TestCase):
    SPEC = {"id": "T", "tf": "4h", "stop_k": 2.0, "flip_ok": False}

    def _ctx(self, n, sig=None, exl=None, exs=None, atr=1.0):
        c = {"sig": [0] * n, "exl": [False] * n, "exs": [False] * n, "stop_px": None, "atr": [atr] * n}
        for i, d in (sig or {}).items():
            c["sig"][i] = d
        for i in (exl or []):
            c["exl"][i] = True
        for i in (exs or []):
            c["exs"][i] = True
        return c

    def flat(self, n, step=4 * H, px=100.0):
        return [mk(i * step, px, px + 0.2, px - 0.2, px) for i in range(n)]

    def test_stop_wins_over_rule_exit_same_bar(self):
        spec = dict(self.SPEC)
        bars = self.flat(12)
        bars[7].update(l=97.0)                       # atinge stop (100 − 2×1 = 98) pe bara 7
        ctx = self._ctx(12, sig={5: 1}, exl=[7])
        _, tr = sim.process("X", bars, ctx, spec, [], 0)
        self.assertEqual(len(tr), 1)
        self.assertEqual(tr[0]["exit_reason"], "STOP")
        self.assertAlmostEqual(tr[0]["r_gross"], -1.0)
        self.assertEqual(tr[0]["entry_ts"], bars[6]["t"])

    def test_rule_exit_at_next_open_and_costs(self):
        spec = dict(self.SPEC)
        bars = self.flat(12)
        for i in range(8, 12):
            bars[i].update(o=104.0, h=104.2, l=103.8, c=104.0)
        ctx = self._ctx(12, sig={5: 1}, exl=[7])
        _, tr = sim.process("X", bars, ctx, spec, [], 0)
        t = tr[0]
        self.assertEqual(t["exit_reason"], "RULE")
        self.assertEqual(t["exit_px"], bars[8]["o"])
        self.assertAlmostEqual(t["r_gross"], 2.0)    # (104−100)/2
        self.assertAlmostEqual(t["fee_r"], 2 * 0.0005 / (2.0 / 100.0))
        self.assertAlmostEqual(t["slip_r"], 2 * 0.0002 / (2.0 / 100.0))
        self.assertAlmostEqual(t["r_net"], t["r_gross"] - t["fee_r"] - t["slip_r"] + t["funding_r"])

    def test_position_open_and_flip(self):
        bars = self.flat(14)
        ctx = self._ctx(14, sig={3: 1, 5: -1}, exl=[], exs=[])
        lg, tr = sim.process("X", bars, ctx, dict(self.SPEC), [], 0)
        self.assertIn("position_open", lg[1]["reasons"])
        # cu flip_ok și ieșire programată pe aceeași bară, intrarea opusă e permisă la același open
        ctx = self._ctx(14, sig={3: 1, 5: -1}, exl=[5])
        spec = dict(self.SPEC, flip_ok=True)
        lg, tr = sim.process("X", bars, ctx, spec, [], 0)
        self.assertEqual(lg[1]["reasons"], [])
        self.assertEqual([t["dir"] for t in tr], [1, -1])
        self.assertEqual(tr[0]["exit_ts"], tr[1]["entry_ts"])

    def test_gates_and_period_end(self):
        bars = self.flat(8)
        ctx = self._ctx(8, sig={7: 1})
        lg, tr = sim.process("X", bars, ctx, dict(self.SPEC), [], 0)
        self.assertEqual(lg[0]["reasons"], ["no_entry_bar"])
        ctx = self._ctx(8, sig={2: 1}, atr=0.05)     # stop 0,1% < 0,15%
        lg, _ = sim.process("X", bars, ctx, dict(self.SPEC), [], 0)
        self.assertIn("stop_too_tight", lg[0]["reasons"])
        ctx = self._ctx(8, sig={2: 1}, atr=0.2)      # sl 0,4% => cost_R = 0,00114/0,004 ... >0,25
        lg, _ = sim.process("X", bars, ctx, dict(self.SPEC), [], 0)
        self.assertIn("cost", lg[0]["reasons"])
        ctx = self._ctx(8, sig={2: 1})
        _, tr = sim.process("X", bars, ctx, dict(self.SPEC), [], 0)
        self.assertTrue(tr[0]["period_end"])
        self.assertEqual(tr[0]["exit_reason"], "PERIOD_END")

    def test_time_stop_and_day_limit(self):
        bars = self.flat(20)
        spec = dict(self.SPEC, max_hold=3)
        _, tr = sim.process("X", bars, self._ctx(20, sig={4: 1}), spec, [], 0)
        self.assertEqual(tr[0]["exit_reason"], "TIME")
        self.assertEqual(tr[0]["exit_idx"], 5 + 3)   # entry la bara 5, a 3-a bară = 7 => ieșire la open-ul barei 8
        spec = dict(self.SPEC, max_per_day=1, max_hold=1)
        bars = [mk(i * H, 100, 100.2, 99.8, 100) for i in range(30)]
        spec["tf"] = "1h"
        lg, tr = sim.process("X", bars, self._ctx(30, sig={2: 1, 6: 1}), spec, [], 0)
        self.assertEqual(len(tr), 1)
        self.assertIn("day_limit", lg[1]["reasons"])


class TestParityPB6(unittest.TestCase):
    """Harness-ul nou rezolvă identic cu PB6 pe aceeași regulă (Donchian 20/10 + EMA200, 4h, stop 2×ATR)."""

    def test_trades_match_pb6(self):
        checked = 0
        for seed in (1, 2, 3, 4):
            bars = data.synthetic(seed=seed, days=500)["4h"]
            variant = {"n_entry": 20, "n_exit": 10, "ema_filter": True}
            _, ref = sim6.process("X", bars, [], variant, bars[0]["t"])
            spec = {"id": "P", "kind": "donchian", "tf": "4h", "stop_k": 2.0, "flip_ok": False, "min_i": 220,
                    "params": {"n_entry": 20, "n_exit": 10, "ema_filter": 200}}
            ctx = S.prep(bars, spec)
            _, mine = sim.process("X", bars, ctx, spec, [], bars[0]["t"])
            a = [(t["entry_ts"], t["exit_ts"], round(t["r_net"], 9), t["period_end"]) for t in ref]
            b = [(t["entry_ts"], t["exit_ts"], round(t["r_net"], 9), t["period_end"]) for t in mine]
            self.assertEqual(a, b, f"seed {seed}")
            checked += len(a)
        self.assertGreater(checked, 5)


class TestRegistryAndStats(unittest.TestCase):
    def test_registry_consistency(self):
        ids = [s["id"] for s in S.SPECS]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 17)
        for s in S.SPECS:
            self.assertIn(s["kind"], S.PREP)
            self.assertIn(s["tf"], S.TF_MS)
            for k in ("mechanism", "rules", "exit", "dedup", "sources", "params"):
                self.assertTrue(s[k], f"{s['id']} fără {k}")
            self.assertTrue(s["stop_k"] or s["kind"] == "supertrend")
        self.assertEqual(run.spec_hash(), run.spec_hash())

    def test_holm(self):
        r = report._holm({"a": 0.001, "b": 0.02, "c": 0.5, "d": 1.0}, 0.05)
        self.assertTrue(r["a"][2])          # 0,001 <= 0,05/4
        self.assertFalse(r["b"][2])         # 0,02 > 0,05/3
        self.assertFalse(r["c"][2])         # oprire după primul eșec
        r2 = report._holm({"a": 0.001, "b": 0.01, "c": 0.5}, 0.05)
        self.assertTrue(r2["a"][2] and r2["b"][2] and not r2["c"][2])

    def test_stage_refusals(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit):
                run.main(["--stage", "oos", "--out", d])   # fără registru: refuză


class TestDryRun(unittest.TestCase):
    def test_synthetic_end_to_end(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            for f in ("registry.json", "SEARCH-mde.json", "results/mining-results.md", "results/mining-signal-log.csv"):
                self.assertTrue(os.path.exists(os.path.join(d, f)), f)
            with open(os.path.join(d, "results", "mining-results.md")) as f:
                md = f.read()
            self.assertIn("RULARE USCATĂ", md)
            with open(os.path.join(d, "SEARCH-mde.json")) as f:
                mde = json.load(f)
            self.assertEqual(len(mde["hypotheses"]), 17)


if __name__ == "__main__":
    unittest.main()
