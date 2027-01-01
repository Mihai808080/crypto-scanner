"""N1 (2026-12-28): M1 (MSS 8h + Fibonacci, reguli inghetate din backtests/m1mm2) filtrat cu latimea pietei.
Reguli: preinregistrare-2026-12-28.md (in acest folder). Breadth e IDENTIC cu backtests/regime20261228/filters.py (P3)."""
import bisect, importlib.util, os
from common import *  # noqa  (p2_data, LOT6_START, CACHE ...)

DAY = 86400000; H8 = 8 * 3600000
_spec = importlib.util.spec_from_file_location("m1mm2", os.path.join(REPO, "backtests", "m1mm2", "backtest_m1_mm_m2.py"))
m1 = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(m1)
SPLIT = LOT6_START  # 2023-12-14 00:00 UTC: decisiv inainte, confirmare de semn dupa


def m1_trades():
    """Toate trade-urile M1 pe cele 12 monede, 2020-01-01 -> 2026-12-24 (exact ca verificarea din 24 dec.)."""
    out = []
    for sym in m1.SYMBOLS:
        bars = m1.to_8h(m1.download(sym))
        for t in m1.run_symbol(sym, bars, m1.VARIANTS["M1"]):
            t["known_ts"] = t["signal_ts"] + H8  # semnalul e cunoscut la inchiderea barei 8h de semnal
            out.append(t)
    return out


def split(trades):
    """(decisiv, confirmare): decisiv = semnal si iesire inainte de SPLIT; confirmare = semnal dupa SPLIT."""
    dec = [t for t in trades if t["known_ts"] < SPLIT and t["exit_ts"] < SPLIT]
    conf = [t for t in trades if t["known_ts"] >= SPLIT]
    straddle = len(trades) - len(dec) - len(conf)
    return dec, conf, straddle


class Breadth:
    """Copie identica a P3: cota din cele 12 monede cu inchiderea daily peste EMA50 (seed SMA50), ultima bara daily inchisa."""
    def __init__(self):
        self.ser = {}
        for s, d in p2_data().items():
            rows = d["rows"]
            if len(rows) < 50: continue
            cl = [r[4] for r in rows]; k = 2 / 51; e = sum(cl[:50]) / 50; above = {}
            for i in range(49, len(rows)):
                if i > 49: e = cl[i] * k + e * (1 - k)
                above[rows[i][0]] = cl[i] > e
            ts = sorted(above); self.ser[s] = (ts, [above[x] for x in ts])

    def at(self, t):
        day_open = (t // DAY) * DAY - DAY
        n = up = 0
        for ts, ab in self.ser.values():
            j = bisect.bisect_right(ts, day_open) - 1
            if j < 0 or ts[j] < day_open - 3 * DAY: continue
            n += 1; up += ab[j]
        return up / n if n else None


def keep(t, br):
    b = br.at(t["known_ts"])
    if b is None or b == 0.5: return False
    return (t["dir"] == 1 and b > 0.5) or (t["dir"] == -1 and b < 0.5)


# ---------------------------------------------------------------- eșantion mărit (decizia lui Mihai, varianta B)
# Universul DCA1HX (38) minus monedele din grila MSS a laboratorului din 23 dec. (BTC ETH SOL XRP DOGE BNB ADA LINK
# AVAX SUI LTC DOT NEAR APT ARB OP INJ TIA WIF 1000PEPE) => nevăzute pentru M1. Doar cele cu bare 1h pe Binance spot
# (aceeași sursă și același downloader ca verificarea M1); celelalte se raportează ca indisponibile.
LAB_GRID = {"BTC", "ETH", "SOL", "XRP", "DOGE", "BNB", "ADA", "LINK", "AVAX", "SUI", "LTC", "DOT", "NEAR", "APT",
            "ARB", "OP", "INJ", "TIA", "WIF", "PEPE", "1000PEPE"}


def extra_symbols():
    import playbooks
    return [s[:-4] for s in playbooks.DCA1HX_SYMBOLS if s[:-4] not in LAB_GRID]


def m1_trades_extra():
    out, missing, cover = [], [], {}
    for sym in extra_symbols():
        try:
            rows = m1.download(sym)
        except Exception as e:  # simbol absent pe Binance spot
            missing.append(sym); continue
        bars = m1.to_8h(rows)
        if len(bars) < 300:
            missing.append(sym); continue
        cover[sym] = bars[0][0]
        for t in m1.run_symbol(sym, bars, m1.VARIANTS["M1"]):
            t["known_ts"] = t["signal_ts"] + H8
            if t["exit_ts"] < m1.END_MS:
                out.append(t)
    return out, missing, cover
