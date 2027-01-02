"""Unitatea de raportare (29 dec. 2026, regula lui Mihai): P&L în BANI pe riscul TOTAL alocat al scării,
nu R pe partea umplută. Fixează backtests/money.py, scara DCA (search/engine.resolve_ladder) și motorul M1
(m1mm2/backtest_m1_mm_m2.close_trade)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import journal2  # noqa: F401  (înainte de motor: ocolește importul circular pb3.sim -> journal2 -> engine)
from backtests import money
from backtests.search import engine
from backtests.m1mm2 import backtest_m1_mm_m2 as m1

H = 3600000
# long: stop 90, scară 100 (1) / 98 (2) / 95 (3) -> risc alocat = 1*10 + 2*8 + 3*5 = 41; TP 110
EV = {"stop_px": 90.0, "tp_px": 110.0, "ladder": [(100.0, 1), (98.0, 2), (95.0, 3)], "info": {"leg_origin": 80.0}}
HYP = {"step": H}


def bar(t, o, h, l, c):
    return {"t": t * H, "o": o, "h": h, "l": l, "c": c}


class TestMoneyHelper(unittest.TestCase):
    def test_allocated_and_conversion(self):
        self.assertAlmostEqual(money.allocated_risk(EV["ladder"], 90.0), 41.0)
        self.assertAlmostEqual(money.filled_risk([(100.0, 1)], 90.0), 10.0)
        self.assertAlmostEqual(money.to_money(1.0, 10.0, 41.0), 10.0 / 41.0)

    def test_single_entry_unchanged(self):
        # o intrare unică: banii = R
        self.assertAlmostEqual(money.to_money(-1.0, 5.0, money.allocated_risk([(100.0, 1)], 95.0)), -1.0)

    def test_zero_risk_refused(self):
        with self.assertRaises(ValueError):
            money.allocated_risk([(90.0, 1)], 90.0)


class TestLadderMoney(unittest.TestCase):
    def test_partial_fill_counts_small(self):
        # umple doar 100, apoi TP: R pe partea umplută = +1, în bani doar 10/41
        bars = [bar(0, 101, 101.5, 99.5, 100.5), bar(1, 101, 111, 100.5, 110.5), bar(2, 110, 111, 109, 110)]
        r = engine.resolve_ladder(1, bars, 0, 2, EV, HYP, [])
        self.assertEqual(r["exit_reason"], "TP")
        self.assertEqual(r["n_fills"], 1)
        self.assertAlmostEqual(r["r_gross_filled"], 1.0)
        self.assertAlmostEqual(r["r_gross"], 10.0 / 41.0)
        self.assertAlmostEqual(r["risk_filled_share"], 10.0 / 41.0)
        self.assertAlmostEqual(r["r_net"], r["r_gross"] - r["fee_r"] - r["slip_r"] + r["funding_r"])

    def test_full_fill_stop_loses_one(self):
        # umple toate trei, apoi stop: exact -1 unitate de risc alocat (brut), în ambele unități
        bars = [bar(0, 101, 101, 94.5, 96), bar(1, 96, 96.5, 89, 89.5), bar(2, 89, 90, 88, 89)]
        r = engine.resolve_ladder(1, bars, 0, 2, EV, HYP, [])
        self.assertEqual(r["exit_reason"], "STOP")
        self.assertEqual(r["n_fills"], 3)
        self.assertAlmostEqual(r["r_gross"], -1.0)
        self.assertAlmostEqual(r["r_gross_filled"], -1.0)
        self.assertAlmostEqual(r["risk_filled_share"], 1.0)


class TestM1Money(unittest.TestCase):
    def test_close_trade_partial(self):
        # M1: niveluri 0,382/0,5/0,618 cu ponderi 0,3/0,3/0,4; doar primul umplut, ieșire la țintă
        cfg = m1.VARIANTS["M1"]
        setup = {"dir": 1, "base": 100.0, "peak": 200.0, "stop": 97.0, "signal": 0, "first_fill": 0, "atr": 10.0,
                 "fills": [(0.3, 161.8, 0)]}
        m1.recompute(setup, cfg)
        bars = [[i * H, 0, 0, 0, 0] for i in range(3)]
        t = m1.close_trade("X", setup, setup["target"], "target", 2, bars)
        alloc = sum(w * (p - 97.0) for w, p in zip(cfg["weights"], setup["level_prices"]))
        self.assertAlmostEqual(t["R"], t["R_filled"] * 0.3 * (161.8 - 97.0) / alloc)
        self.assertLess(t["R"], t["R_filled"])
        self.assertAlmostEqual(t["risk_filled_share"], 0.3 * (161.8 - 97.0) / alloc)


if __name__ == "__main__":
    unittest.main()
