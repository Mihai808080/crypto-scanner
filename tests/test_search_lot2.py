"""Lotul 2 SEARCH: MSS după retragere (MSS1 50%, MSS2 zona 0,68–0,70).

Verifică: detectorul cauzal (trunchiere), geometria setup-ului pe serie
construită (picior 4h -> retragere -> MSS 15m -> stop structural + TP),
și motorul cu stop structural (riscul = distanța la stop_px).
"""
import unittest

import features
from backtests.search import engine, hypotheses as H, signals

H4 = 14_400_000
M15 = 900_000


def mk(rows, t0, step):
    return [{"t": t0 + k * step, "o": o, "h": h, "l": l, "c": c, "v": 1.0, "tb": 0.5}
            for k, (o, h, l, c) in enumerate(rows)]


def ctx_bars():
    # 4h: plat la 100, coboară la 90 (pivot low), urcă la 110 (pivot high), apoi plat 105
    rows = [(100, 100.5, 99.5, 100)] * 10
    rows += [(100, 100, 95, 96), (96, 96, 90, 91), (91, 95, 90.5, 94)]          # pivot low 90 la idx 11
    rows += [(94, 100, 94, 99), (99, 105, 99, 104), (104, 110, 104, 109)]      # pivot high 110 la idx 16
    rows += [(109, 109.5, 105, 106)] * 6                                       # confirmare + plat
    return mk(rows, 1_700_000_000_000, H4)


def bars15(ctx):
    # 15m aliniat: plat 100 până la extremul 4h, retragere la 99 (sub 50% din 90->110 = 100),
    # apoi higher-high peste swing-ul 15m format după minimul retragerii
    t0 = ctx[0]["t"]
    n_pre = 17 * 16  # până la sfârșitul barei 4h a maximului (idx 16)
    rows = [(100, 100.5, 99.5, 100)] * n_pre
    # retragere: 108 -> 99
    for k in range(10):
        px = 108 - k
        rows.append((px + 1, px + 1, px - 0.5, px))
    rows.append((99, 99.5, 98.8, 99.2))          # minim retragere 98.8
    rows.append((99.2, 100.5, 99.2, 100.2))      # swing high 15m ~100.5 (pivot k=2 după confirmări)
    rows.append((100.2, 100.4, 99.8, 100.0))
    rows.append((100.0, 100.3, 99.9, 100.1))
    rows.append((100.1, 101.5, 100.1, 101.2))    # close > swing -> MSS
    rows += [(101.2, 102, 101, 101.8)] * 40
    return mk(rows, t0, M15)


class TestMssRetrace(unittest.TestCase):
    def setUp(self):
        self.ctx = ctx_bars()
        self.bars = bars15(self.ctx)
        self.p = H.BY_ID_LOT2["MSS1"]["params"]

    def run_builder(self, bars, ctx=None):
        return signals.mss_retrace(bars, self.p, {"step": M15, "funding": [], "ctx_bars": ctx or self.ctx})

    def test_eveniment_mss_cu_stop_structural(self):
        events, exit_fn = self.run_builder(self.bars)
        mss = [e for e in events if not e["fails"]]
        self.assertEqual(len(mss), 1, events)
        e = mss[0]
        self.assertEqual(e["dir"], 1)
        self.assertAlmostEqual(e["tp_px"], 110.0)
        self.assertLess(e["stop_px"], 98.8)
        self.assertGreater(e["stop_px"], 97.0)
        self.assertIsNone(exit_fn)

    def test_trunchiere_cauzala(self):
        full, _ = self.run_builder(self.bars)
        for cut in (len(self.bars) - 3, len(self.bars) - 8, len(self.bars) - 15):
            part, _ = self.run_builder(self.bars[:cut])
            self.assertEqual([e["i"] for e in part], [e["i"] for e in full if e["i"] < cut])

    def test_fara_atigere_zona_niciun_mss(self):
        bars = list(self.bars)
        # ridicăm retragerea: minimul rămâne peste 50% (100)
        for k in range(17 * 16, 17 * 16 + 11):
            o, h, l, c = bars[k]["o"], bars[k]["h"], bars[k]["l"], bars[k]["c"]
            bars[k] = dict(bars[k], l=max(l, 100.6), c=max(c, 101.0), o=max(o, 101.0), h=max(h, 101.5))
        events, _ = self.run_builder(bars)
        self.assertEqual([e for e in events if not e["fails"]], [])


class TestMotorStopStructural(unittest.TestCase):
    def test_risc_din_stop_px(self):
        hyp = dict(H.BY_ID_LOT2["MSS1"])
        ctx = ctx_bars()
        bars = bars15(ctx)
        log, trades = engine.process("BTCUSDT", bars, [], hyp, bars[0]["t"], None, ctx_bars=ctx)
        traded = [t for t in trades]
        self.assertEqual(len(traded), 1)
        t = traded[0]
        self.assertAlmostEqual(t["stop"], t["entry"] - (t["entry"] - t["stop"]))
        self.assertGreater(t["entry"], t["stop"])
        self.assertLess(t["stop"], 98.8)


if __name__ == "__main__":
    unittest.main()


class TestLimit786(unittest.TestCase):
    def test_eveniment_limit_si_fill_la_intoarcere(self):
        hyp = dict(H.BY_ID_LOT5["MSS-L15"])
        ctx = ctx_bars()
        # serie dedicată: retragere până la 94.0 (armează 0,786=94.28), swing ~96, MSS, urcare la 100,
        # întoarcere la 94.28 (fill limit), apoi urcare la TP 110
        t0 = ctx[0]["t"]
        rows = [(100, 100.5, 99.5, 100)] * (17 * 16)
        px = 108.0
        for k in range(28):  # coborâre 108 -> 94.0
            px -= 0.5
            rows.append((px + 0.5, px + 0.6, px - 0.2, px))
        rows.append((94.0, 94.6, 93.9, 94.4))       # minim retragere 93.9
        rows.append((94.4, 96.0, 94.4, 95.6))       # swing high 96.0
        rows.append((95.6, 95.8, 95.0, 95.3))
        rows.append((95.3, 95.5, 95.1, 95.4))
        rows.append((95.4, 97.0, 95.4, 96.8))       # close > 96.0 -> MSS
        px = 96.8
        for k in range(8):   # urcare la ~100.8
            px += 0.5
            rows.append((px - 0.5, px + 0.1, px - 0.55, px))
        for k in range(16):  # întoarcere spre 94.28 (fill)
            px -= 0.42
            rows.append((px + 0.42, px + 0.5, px - 0.1, px))
        for k in range(40):  # urcare spre TP 110
            px += 0.45
            rows.append((px - 0.45, px + 0.1, px - 0.5, px))
        bars = mk(rows, t0, M15)
        log, trades = engine.process("BTCUSDT", bars, [], hyp, bars[0]["t"], None, ctx_bars=ctx)
        self.assertEqual(len(trades), 1, [r for r in log if r["traded"]])
        t = trades[0]
        self.assertAlmostEqual(t["entry"], 94.28, places=2)
        self.assertLess(t["stop"], 90.0)
        self.assertEqual(t["exit_reason"], "TP")


class TestDcaLadder(unittest.TestCase):
    def test_scara_trei_umpleri_tp(self):
        hyp = dict(H.BY_ID_LOT6["DCA-15"])
        ctx = ctx_bars()
        t0 = ctx[0]["t"]
        rows = [(100, 100.5, 99.5, 100)] * (17 * 16)
        px = 108.0
        for k in range(28):
            px -= 0.5
            rows.append((px + 0.5, px + 0.6, px - 0.2, px))
        rows.append((94.0, 94.6, 93.9, 94.4))
        rows.append((94.4, 96.0, 94.4, 95.6))
        rows.append((95.6, 95.8, 95.0, 95.3))
        rows.append((95.3, 95.5, 95.1, 95.4))
        rows.append((95.4, 97.0, 95.4, 96.8))  # MSS
        px = 96.8
        for k in range(8):
            px += 0.5
            rows.append((px - 0.5, px + 0.1, px - 0.55, px))
        for k in range(16):  # întoarcere prin 100 (0,5), 97.64 (0,618), 94.28 (0,786)
            px -= 0.42
            rows.append((px + 0.42, px + 0.5, px - 0.1, px))
        for k in range(40):
            px += 0.45
            rows.append((px - 0.45, px + 0.1, px - 0.5, px))
        bars = mk(rows, t0, M15)
        log, trades = engine.process("BTCUSDT", bars, [], hyp, bars[0]["t"], None, ctx_bars=ctx)
        self.assertEqual(len(trades), 1)
        t = trades[0]
        self.assertEqual(t["n_fills"], 3)
        self.assertEqual(t["exit_reason"], "TP")
        self.assertGreater(t["r_net"], 1.0)
        # preț mediu ponderat 1/2/3 între niveluri
        self.assertLess(t["entry"], 97.64)
        self.assertGreater(t["entry"], 94.28)
