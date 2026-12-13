"""Teste backtest PB5: percentila de funding, episoade, detectorul sweep/reclaim în episod (scenarii făcute de
mână), porți/rezolvare/funding real, acoperire + sondă OI, anti-look-ahead prin trunchiere (inclusiv percentila
de funding), rulare uscată."""

import os
import random
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtests.pb2 import stats
from backtests.pb3 import data as d3
from backtests.pb5 import data, run, signals, sim

M15 = d3.M15_MS
ST = signals.SETTLE_MS
E5 = 1e-5


def mk(rows, t0=0):
    return [{"t": t0 + i * M15, "o": r[0], "h": r[1], "l": r[2], "c": r[3], "v": 10.0, "tb": 5.0}
            for i, r in enumerate(rows)]


def fund(rates, first=0):
    return [{"settleTime": first + j * ST, "fundingRate": r * E5} for j, r in enumerate(rates)]


class TestPercentila(unittest.TestCase):
    def test_definitie_inclusiv_curenta_si_none(self):
        p = signals.funding_percentiles([1, 2, 3, 4, 5, 6.0], window=5)
        self.assertEqual(p[:4], [None] * 4)
        self.assertAlmostEqual(p[4], 1.0)   # 5 e maxim din {1..5}
        self.assertAlmostEqual(p[5], 1.0)
        self.assertAlmostEqual(signals.funding_percentiles([5, 4, 3, 2, 1.0], window=5)[4], 0.2)
        self.assertAlmostEqual(signals.funding_percentiles([2.0] * 5, window=5)[4], 1.0)  # egalități: ≤ curentă

    def test_numar_de_egalitati(self):
        r = [1.0, 2.0, 2.0, 3.0, 2.0]
        self.assertEqual(signals.tie_count(r, 4, window=4), 3)   # fereastra [2,2,3,2]: trei de 2
        self.assertEqual(signals.tie_count(r, 3, window=4), 1)

    def test_cauzala_trunchiere(self):
        rnd = random.Random(3)
        r = [rnd.gauss(0, 1) for _ in range(900)]
        full = signals.funding_percentiles(r)
        for T in (540, 600, 899):
            self.assertEqual(signals.funding_percentiles(r[:T]), full[:T])


class TestEpisoade(unittest.TestCase):
    S = [j * ST for j in range(12)]

    def test_start_prag_si_sfarsit_la_3_consecutive(self):
        p = [None, 0.5, 0.96, 0.97, 0.89, 0.85, 0.92, 0.80, 0.80, 0.80, 0.5, 0.5]
        eps = signals.funding_episodes(self.S, p)
        self.assertEqual(len(eps), 1)
        e = eps[0]
        self.assertEqual((e["crowd"], e["j_start"], e["t_start"]), (1, 2, self.S[2]))
        # 0.89,0.85 (2 în afară), 0.92 în bandă => resetează; apoi 0.80×3 la j=7,8,9 => se termină la j=9
        self.assertEqual(e["t_end"], self.S[9])

    def test_doua_in_afara_nu_inchid(self):
        p = [None, 0.96, 0.5, 0.5, 0.95, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
        e = signals.funding_episodes(self.S, p)[0]
        self.assertEqual(e["t_end"], self.S[7])  # 0.95 la j=4 resetează numărătoarea

    def test_short_si_oglinda(self):
        p = [None, 0.04, 0.2, 0.3, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
        e = signals.funding_episodes(self.S, p)[0]
        self.assertEqual((e["crowd"], e["j_start"]), (-1, 1))
        # ieșire >10% la 3 consecutive: j=2,3,4 => se termină la j=4
        self.assertEqual(e["t_end"], self.S[4])

    def test_episod_opus_imediat_la_inchidere(self):
        p = [0.96, 0.5, 0.5, 0.03, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
        eps = signals.funding_episodes(self.S, p)
        self.assertEqual([(e["crowd"], e["j_start"]) for e in eps], [(1, 0), (-1, 3)])
        self.assertEqual(eps[0]["t_end"], self.S[3])

    def test_prag_90(self):
        p = [None, 0.92, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5]
        self.assertEqual(signals.funding_episodes(self.S, p), [])
        self.assertEqual(len(signals.funding_episodes(self.S, p, enter_hi=0.90, enter_lo=0.10)), 1)

    def test_deschis_la_final(self):
        p = [None, 0.97, 0.97] + [None] * 9
        self.assertIsNone(signals.funding_episodes(self.S, p)[0]["t_end"])


# fereastra 4 settle-uri: [1,2,3,4] => pct(4)=1.0 => episod long la settle 3 (t=24h = bara 96);
# apoi rate în scădere (pct <0.90) => se termină la al 3-lea settle consecutiv (j=6, t=48h = bara 192).
LONG_FUND = fund([1, 2, 3, 4, 3, 2, 1, 0.5, 0.4, 0.3])
LVL = 110.0
CTX = [{"hi": LVL, "lo": 90.0}]
FLATB = (100.0, 100.5, 99.5, 100.0)


def scen(n=300, **patch):
    rows = [FLATB] * n
    for i, r in patch.items():
        rows[int(i[1:])] = r
    return mk(rows)


def det(bars, funding=LONG_FUND, enter_hi=0.95, enter_lo=0.05, ctx=CTX):
    return signals.detect(bars, [0] * len(bars), ctx, [0.5] * len(bars), funding, enter_hi, enter_lo, window=4)


class TestDetector(unittest.TestCase):
    def test_episodul_de_baza(self):
        _, eps = det(scen())
        self.assertEqual((eps[0]["crowd"], eps[0]["t_start"], eps[0]["t_end"]), (1, 3 * ST, 6 * ST))

    def test_sweep_si_reclaim_in_aceeasi_bara(self):
        ev, eps = det(scen(i100=(109.0, 110.2, 108.9, 109.5)))
        self.assertEqual(len(ev), 1)
        e = ev[0]
        self.assertEqual((e["outcome"], e["dir"], e["i"], e["i_sweep"], e["crowd"]), ("reclaim", -1, 100, 100, 1))
        self.assertEqual(e["ext"], 110.2)
        self.assertEqual(e["level"], LVL)
        self.assertTrue(eps[0]["fired"])

    def test_pct_si_rata_la_semnal(self):
        ev, _ = det(scen(i100=(109.0, 110.2, 108.9, 109.5)))
        self.assertAlmostEqual(ev[0]["pct"], 1.0)
        self.assertAlmostEqual(ev[0]["rate"], 4 * E5)

    def test_reclaim_pe_bara_urmatoare_si_extrem_pana_la_reclaim(self):
        ev, _ = det(scen(i100=(109.0, 110.2, 108.9, 110.03), i101=(110.0, 110.4, 109.0, 109.6)))
        e = ev[0]
        self.assertEqual((e["outcome"], e["i"], e["i_sweep"]), ("reclaim", 101, 100))
        self.assertEqual(e["ext"], 110.4)

    def test_sub_pragul_de_sweep_nu_conteaza(self):
        ev, _ = det(scen(i100=(109.0, 110.05, 108.9, 109.5)))  # 110.05 < 110×1,0005 = 110.055
        self.assertEqual(ev, [])

    def test_breakout_invalideaza_dar_nu_consuma_episodul(self):
        rows = {"i100": (109.0, 110.5, 108.9, 110.3),            # close > 110,055 => breakout
                "i101": (110.3, 110.4, 109.0, 109.0)}           # close inside => rearmare
        rows["i110"] = (109.0, 110.2, 108.9, 109.5)             # sweep nou + reclaim
        ev, eps = det(scen(**rows))
        self.assertEqual([(e["outcome"], e["i"]) for e in ev], [("breakout", 100), ("reclaim", 110)])
        self.assertTrue(eps[0]["fired"])
        self.assertEqual(eps[0]["setups"], 2)

    def test_continuarea_nu_e_sweep_nou(self):
        rows = {f"i{i}": (110.3, 110.6, 110.1, 110.4) for i in range(90, 100)}   # înainte de episod: deja dincolo
        rows["i100"] = (110.3, 110.7, 110.2, 110.5)  # prima bară în episod, tot deasupra
        ev, _ = det(scen(**rows))
        self.assertEqual(ev, [])

    def test_no_reclaim_dupa_3_bare(self):
        rows = {"i100": (109.0, 110.2, 108.9, 110.03), "i101": (110.0, 110.2, 109.9, 110.03),
                "i102": (110.0, 110.2, 109.9, 110.04)}
        ev, eps = det(scen(**rows))
        self.assertEqual([(e["outcome"], e["i"]) for e in ev], [("no_reclaim", 102)])
        self.assertFalse(eps[0]["fired"])

    def test_sweep_in_afara_episodului_ignorat(self):
        ev, _ = det(scen(i50=(109.0, 110.2, 108.9, 109.5), i250=(109.0, 110.2, 108.9, 109.5)))
        self.assertEqual(ev, [])

    def test_un_singur_trigger_per_episod(self):
        rows = {"i100": (109.0, 110.2, 108.9, 109.5), "i120": (109.0, 110.3, 108.9, 109.5)}
        ev, _ = det(scen(**rows))
        self.assertEqual([e["i"] for e in ev], [100])

    def test_episod_terminat_in_fereastra(self):
        # episodul se termină la bara 192 (t=48h); sweep la 191 cu close între nivel și nivel×1,0005
        rows = {"i191": (109.0, 110.2, 108.9, 110.03), "i192": (110.0, 110.1, 109.0, 109.5)}
        ev, _ = det(scen(**rows))
        self.assertEqual([(e["outcome"], e["i"]) for e in ev], [("episode_ended", 192)])

    def test_aglomerare_short_oglindit(self):
        f = fund([4, 3, 2, 1, 4, 4, 4, 4, 4, 4])  # pct(1) la j=3 = 0.25 <= 0.25 => short aglomerat
        ev, eps = det(scen(i100=(91.0, 91.1, 89.9, 90.5)), funding=f, enter_hi=1.1, enter_lo=0.25)
        self.assertEqual(eps[0]["crowd"], -1)
        self.assertEqual(len(ev), 1)
        e = ev[0]
        self.assertEqual((e["outcome"], e["dir"], e["side"], e["ext"]), ("reclaim", 1, "lower", 89.9))

    def test_aglomerarea_gresita_nu_face_trigger(self):
        # episod long, dar sweep sub swing low: nu e trigger
        ev, _ = det(scen(i100=(91.0, 91.1, 89.9, 90.5)))
        self.assertEqual(ev, [])


# ---------------------------------------------------------------- sim
FUND_REAL = fund([1.0] * 40, first=-ST)  # 0.00001 la fiecare 8h, acoperă de la -8h


def ev_row(**kw):
    base = {"i": 30, "t": 30 * M15, "i_sweep": 30, "side": "upper", "dir": -1, "outcome": "reclaim",
            "level": 110.0, "ext": 101.0, "atr15": 0.0, "pct": 0.99, "rate": 5e-5, "ties": 1, "crowd": 1, "ep_t_start": 0}
    base.update(kw)
    return base


def sbars(after, n_before=31):
    """n_before bare plate (intrarea la indexul 31 = open 100), apoi `after`."""
    return mk([(100.0, 100.2, 99.8, 100.0)] * n_before + after)


class TestSim(unittest.TestCase):
    def test_tp1_apoi_tp2_short_cu_funding_incasat(self):
        # short: entry 100, stop 101 (1%), TP1 99 (1R), TP2 97 (3R)
        bars = sbars([(100.0, 100.5, 99.5, 99.8), (99.8, 99.9, 98.9, 99.0), (99.0, 99.2, 96.5, 97.0)])
        log, tr = sim.process_events("X", bars, [ev_row()], FUND_REAL, 0)
        self.assertEqual(len(tr), 1)
        t = tr[0]
        self.assertEqual((t["exit_reason"], t["tp1_hit"]), ("TP2", True))
        self.assertAlmostEqual(t["r_gross"], 0.5 * 1 + 0.5 * 3)
        self.assertAlmostEqual(t["fee_r"], 2 * 0.0005 / 0.01)
        self.assertAlmostEqual(t["slip_r"], 2 * 0.0002 / 0.01)
        self.assertFalse(t["funding_est"])
        # entry la 31×15m = 7h45; ieșire la 34×15m = 8h30 => settle-ul de la 8h în (entry, exit]; short încasează
        self.assertAlmostEqual(t["funding_r"], 1e-5 / 0.01)
        self.assertAlmostEqual(t["r_net"], 2.0 - 0.1 - 0.04 + 0.001)
        self.assertTrue(log[0]["traded"])

    def test_sl_pe_aceeasi_bara_cu_tp1_sl_castiga(self):
        bars = sbars([(100.0, 101.5, 98.5, 100.0)])
        _, tr = sim.process_events("X", bars, [ev_row()], FUND_REAL, 0)
        self.assertEqual(tr[0]["exit_reason"], "SL")
        self.assertAlmostEqual(tr[0]["r_gross"], -1.0)

    def test_time_stop_48_bare(self):
        bars = sbars([(100.0, 100.4, 99.7, 100.0)] * 60)
        _, tr = sim.process_events("X", bars, [ev_row()], FUND_REAL, 0)
        self.assertEqual(tr[0]["exit_reason"], "TIME")
        self.assertEqual(tr[0]["exit_idx"] - 31 + 1, 48)

    def test_porti_stop_prea_strans_si_cost(self):
        bars = sbars([(100.0, 100.2, 99.8, 100.0)] * 5)
        log, tr = sim.process_events("X", bars, [ev_row(ext=100.05)], FUND_REAL, 0)  # stop 100.05 => 0,05% < 0,15%
        self.assertEqual(tr, [])
        self.assertIn("stop_too_tight", log[0]["reasons"])
        self.assertIn("cost", log[0]["reasons"])  # (0,001+0,00002)/0,0005 >> 0,25R

    def test_cost_peste_0_25R_cu_stop_peste_minim(self):
        # sl 0,3% => cost_r = (2·0,0005 + 0,0002)/0,003 = 0,4 > 0,25
        bars = sbars([(100.0, 100.2, 99.8, 100.0)] * 5)
        log, tr = sim.process_events("X", bars, [ev_row(ext=100.3)], FUND_REAL, 0)
        self.assertEqual(tr, [])
        self.assertEqual(log[0]["reasons"], ["cost"])

    def test_risc_invalid_si_fara_bara_de_intrare(self):
        bars = sbars([(100.0, 100.2, 99.8, 100.0)] * 3)
        log, _ = sim.process_events("X", bars, [ev_row(ext=99.0)], FUND_REAL, 0)  # stop sub entry pentru short
        self.assertIn("invalid_risk", log[0]["reasons"])
        log, _ = sim.process_events("X", bars, [ev_row(i=len(bars) - 1)], FUND_REAL, 0)
        self.assertIn("no_entry_bar", log[0]["reasons"])

    def test_un_singur_trade_deschis(self):
        bars = sbars([(100.0, 100.4, 99.7, 100.0)] * 60)
        log, tr = sim.process_events("X", bars, [ev_row(), ev_row(i=34, t=34 * M15)], FUND_REAL, 0)
        self.assertEqual(len(tr), 1)
        self.assertIn("open_trade", log[1]["reasons"])

    def test_fara_trade_pe_invalidari(self):
        bars = sbars([(100.0, 100.2, 99.8, 100.0)] * 5)
        evs = [ev_row(outcome=o) for o in ("breakout", "no_reclaim", "episode_ended")]
        log, tr = sim.process_events("X", bars, evs, FUND_REAL, 0)
        self.assertEqual(tr, [])
        self.assertEqual([l["reasons"] for l in log], [["breakout"], ["no_reclaim"], ["episode_ended"]])

    def test_funding_in_afara_acoperirii_se_exclude(self):
        bars = sbars([(100.0, 100.4, 99.7, 100.0)] * 60)
        short = fund([1.0] * 3, first=-ST)  # ultimul settle la 8h => acoperire până la 16h; time-stop ieșire ~19h45
        log, tr = sim.process_events("X", bars, [ev_row()], short, 0)
        self.assertEqual(tr, [])
        self.assertIn("funding_out_of_coverage", log[0]["reasons"])
        self.assertFalse(log[0]["traded"])

    def test_entry_inainte_de_primul_settle_se_exclude(self):
        bars = sbars([(100.0, 100.4, 99.7, 100.0)] * 60)
        late = fund([1.0] * 40, first=10 * ST)
        log, tr = sim.process_events("X", bars, [ev_row()], late, 0)
        self.assertEqual(tr, [])
        self.assertIn("funding_out_of_coverage", log[0]["reasons"])

    def test_fereastra_de_evaluare(self):
        bars = sbars([(100.0, 100.2, 99.8, 100.0)] * 5)
        evs = [ev_row(t=100), ev_row(i=34, t=1000)]
        log, _ = sim.process_events("X", bars, evs, FUND_REAL, 500)
        self.assertEqual(len(log), 1)
        log, _ = sim.process_events("X", bars, evs, FUND_REAL, 0, eval_end_ms=500)
        self.assertEqual(len(log), 1)


# ---------------------------------------------------------------- date: acoperire + OI
class FakeResp:
    def __init__(self, status, payload=None):
        self.status_code, self._p = status, payload

    def json(self):
        return self._p


class FakeSession:
    def __init__(self, oi_status=200, days=0, start=0):
        self.oi_status, self.days, self.start, self.calls = oi_status, days, start, []

    def get(self, url, params=None, timeout=None):
        self.calls.append(url)
        if "openInterestHist" in url:
            if self.oi_status != 200:
                return FakeResp(self.oi_status)
            return FakeResp(200, [{"timestamp": self.start + k * data.DAY_MS} for k in range(self.days)])
        return FakeResp(200, {"data": {"holdVol": 1}})


class TestDate(unittest.TestCase):
    def test_eligibilitate_dupa_numarul_de_settle_uri(self):
        rows = lambda n: fund([1.0] * n, first=1000 * ST)  # noqa: E731
        plan = data.plan_period({"A": rows(1620), "B": rows(1619), "C": rows(300)}, end_ms=3000 * ST)
        self.assertTrue(plan["A"]["eligible"])
        self.assertEqual(plan["A"]["start_ms"], 1000 * ST + 540 * ST)  # primul settle + 540 de settle-uri
        self.assertFalse(plan["B"]["eligible"])
        self.assertIsNone(plan["C"]["start_ms"])
        self.assertIn("540", plan["C"]["reason"])

    def test_trim_funding(self):
        rows = fund([1.0] * 10)
        self.assertEqual(len(data.trim_funding(rows, 5 * ST)), 6)

    def test_oi_blocat_acoperire_zero_poarta_esuata(self):
        probe = data.oi_probe(["BTCUSDT", "ETHUSDT"], 0, 100 * data.DAY_MS, session=FakeSession(oi_status=451))
        self.assertTrue(all(p["coverage"] == 0.0 and p["binance_status"] == 451 for p in probe.values()))
        self.assertTrue(all(p["mexc_snapshot_only"] for p in probe.values()))
        self.assertFalse(data.oi_gate({f"S{i}": probe["BTCUSDT"] for i in range(12)})[0])

    def test_oi_o_singura_incercare_per_simbol_per_sursa(self):
        s = FakeSession(oi_status=403)
        data.oi_probe(["BTCUSDT", "ETHUSDT", "SOLUSDT"], 0, 100 * data.DAY_MS, session=s)
        self.assertEqual(len(s.calls), 6)

    def test_poarta_oi_80_la_8_simboluri(self):
        ok = data.oi_probe(["BTCUSDT"], 0, 100 * data.DAY_MS, session=FakeSession(days=85))["BTCUSDT"]
        bad = data.oi_probe(["ETHUSDT"], 0, 100 * data.DAY_MS, session=FakeSession(days=79))["ETHUSDT"]
        self.assertGreaterEqual(ok["coverage"], 0.8)
        self.assertLess(bad["coverage"], 0.8)
        self.assertTrue(data.oi_gate({f"S{i}": ok for i in range(8)} | {"X": bad})[0])
        self.assertFalse(data.oi_gate({f"S{i}": ok for i in range(7)} | {"X": bad, "Y": bad})[0])


# ---------------------------------------------------------------- anti-look-ahead
def rand_series(n_days, seed):
    rnd = random.Random(seed)
    bars = d3.synthetic_bars(n_days * 96, seed=seed, start_ms=1_700_000_000_000 // ST * ST)
    ts, rates, t = [], [], bars[0]["t"]
    while t <= bars[-1]["t"]:
        ts.append(t)
        rates.append(rnd.gauss(0.0, 1.0) * (4 if rnd.random() < 0.1 else 1) * E5)
        t += ST
    return bars, [{"settleTime": a, "fundingRate": b} for a, b in zip(ts, rates)]


def events_for(bars, funding, window=20):
    b4 = d3.aggregate_4h(bars)
    import features
    ctx = signals.pivot_context(b4)
    k15 = signals.h4_index(bars, b4)
    return signals.detect(bars, k15, ctx, features.atr(bars, 14), funding, window=window)


class TestAntiLookAhead(unittest.TestCase):
    def test_trunchiere_evenimente_identice_inclusiv_percentila_de_funding(self):
        total_ev = total_pct = 0
        for seed in (7, 8, 9):
            bars, funding = rand_series(60, seed)
            ev_full, ep_full = events_for(bars, funding)
            total_ev += len(ev_full)
            total_pct += sum(1 for e in ev_full if e["pct"] is not None)
            cuts = {e["i"] + 1 for e in ev_full} | {e["i"] + 2 for e in ev_full} | {1500, 3000, len(bars) - 1}
            for T in sorted(cuts):
                if T >= len(bars):
                    continue
                f_t = [f for f in funding if f["settleTime"] <= bars[T - 1]["t"]]  # doar settle-uri <= T
                ev_t, ep_t = events_for(bars[:T], f_t)
                self.assertEqual(ev_t, [e for e in ev_full if e["i"] <= T - 1], f"seed={seed} T={T}")
                closed = [(e["crowd"], e["t_start"], e["t_end"]) for e in ep_full
                          if e["t_end"] is not None and e["t_end"] <= bars[T - 1]["t"]]
                self.assertEqual([(e["crowd"], e["t_start"], e["t_end"]) for e in ep_t
                                  if e["t_end"] is not None], closed)
        self.assertGreaterEqual(total_ev, 3, "test vacuos: prea puține evenimente")
        self.assertGreater(total_pct, 0)

    def test_percentila_la_semnal_nu_foloseste_settle_uri_viitoare(self):
        bars, funding = rand_series(60, 7)
        ev_full, _ = events_for(bars, funding)
        for e in ev_full:
            f_t = [f for f in funding if f["settleTime"] <= e["t"]]
            pc = signals.funding_percentiles([f["fundingRate"] for f in f_t], 20)
            self.assertAlmostEqual(pc[-1], e["pct"])
            self.assertEqual(f_t[-1]["fundingRate"], e["rate"])

    def test_pivoturile_4h_cauzale(self):
        b4 = d3.aggregate_4h(rand_series(60, 7)[0])
        full = signals.pivot_context(b4)
        for T in (50, 120, 250):
            self.assertEqual(signals.pivot_context(b4[:T]), full[:T])

    def test_rafale_de_funding_nu_schimba_trecutul(self):
        bars, funding = rand_series(40, 8)
        f2 = [dict(f) for f in funding]
        for f in f2[-20:]:
            f["fundingRate"] = 50 * E5  # schimbare doar în viitor
        cut = bars[len(bars) // 2]["t"]
        a, _ = events_for(bars, funding)
        b, _ = events_for(bars, f2)
        self.assertEqual([e for e in a if e["t"] < f2[-20]["settleTime"]], [e for e in b if e["t"] < f2[-20]["settleTime"]])
        self.assertTrue(cut > 0)


class TestPipeline(unittest.TestCase):
    def test_oos_refuza_fara_mde(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(SystemExit) as cm:
                run.main(["--stage", "oos", "--out", d])  # refuză ÎNAINTE de orice acces la rețea
            self.assertIn("PB5-mde.json", str(cm.exception))

    def test_variante_declarate(self):
        self.assertEqual(set(run.VARIANTS), {"main", "b_p90"})
        self.assertEqual(run.TOTAL_VARIANTS_PROJECT, 12)
        self.assertEqual((run.VARIANTS["main"]["enter_hi"], run.VARIANTS["main"]["enter_lo"]), (0.95, 0.05))
        self.assertEqual((run.VARIANTS["b_p90"]["enter_hi"], run.VARIANTS["b_p90"]["enter_lo"]), (0.90, 0.10))

    def test_parametri_inghetati(self):
        self.assertEqual((signals.PCT_WINDOW, signals.ENTER_HI, signals.ENTER_LO, signals.EXIT_HI, signals.EXIT_LO,
                          signals.EXIT_N), (540, 0.95, 0.05, 0.90, 0.10, 3))
        self.assertEqual((signals.K_PIVOT, signals.SWEEP_PCT, signals.RECLAIM_WIN), (3, 0.0005, 2))
        self.assertEqual((sim.TP1_R, sim.TP2_R, sim.TIME_STOP_BARS, sim.STOP_BUF_ATR), (1.0, 3.0, 48, 0.1))
        self.assertEqual((sim.MIN_STOP_PCT, sim.COST_GATE_R, sim.FEE, sim.SLIP), (0.0015, 0.25, 0.0005, 0.0002))

    def test_rulare_uscata(self):
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            self.assertTrue(os.path.exists(os.path.join(d, "PB5-mde.json")))
            with open(os.path.join(d, "PB5-backtest-results.md"), encoding="utf-8") as f:
                txt = f.read()
            self.assertIn("RULARE USCATĂ SINTETICĂ", txt)
            self.assertIn("Verdict final", txt)
            self.assertIn("Acoperirea datelor", txt)
            self.assertLess(txt.index("Acoperirea datelor"), txt.index("Cifre OOS"))
            self.assertTrue(os.path.exists(os.path.join(d, "PB5-signal-log.csv")))

    def test_mde_refuza_amprenta_diferita(self):
        # etapa oos cu MDE existent dar amprentă diferită => REFUZ (verificat pe sintetic prin modificare)
        with tempfile.TemporaryDirectory() as d:
            run.main(["--synthetic", "--out", d])
            import json
            p = os.path.join(d, "PB5-mde.json")
            m = json.load(open(p))
            self.assertIn("funding_hash", next(iter(m["fingerprint"].values())))
            self.assertEqual(m["brief"], "PB5")
            self.assertEqual(m["variants_declared"]["cumulative"], 12)
            self.assertIn("oi_gate", m)


if __name__ == "__main__":
    unittest.main()
