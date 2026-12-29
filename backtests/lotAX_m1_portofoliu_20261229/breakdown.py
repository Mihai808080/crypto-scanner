"""Lot AX, descriptiv: rezultatul M1 dupa adancimea umplerii (0,3 / 0,6 / 1,0 din pozitie)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lotax as X
T = X.load()
for cap in (20, 10 ** 9):
    tk = X.simulate(T, cap)
    print("cap", cap if cap < 1e9 else "inf", "n", len(tk))
    for tw in (0.3, 0.6, 1.0):
        s = [t for t in tk if abs(t["tw"] - tw) < 1e-6]
        if not s: continue
        win = sum(1 for t in s if t["net"] > 0) / len(s)
        why = {w: round(sum(1 for t in s if t["why"] == w) / len(s), 2) for w in ("target", "stop", "time")}
        print("  umplere %.1f: cota %.0f%%, R net %.3f, Rp %.3f, castig %.0f%%, iesiri %s" % (tw, 100 * len(s) / len(tk), X.mean([t["net"] for t in s]), X.mean([t["rp"] for t in s]), 100 * win, why))
    oth = [t for t in tk if all(abs(t["tw"] - w) > 1e-6 for w in (0.3, 0.6, 1.0))]
    print("  alte ponderi:", len(oth))
