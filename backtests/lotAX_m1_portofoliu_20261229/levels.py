"""Lot AX, corectia unitatii de risc planificat: regenereaza tranzactiile M1 (acelasi motor si aceleasi costuri ca lotul AS)
inregistrand si cele 3 niveluri limita (inghetate la prima umplere). ratio = |avg_umplut - stop| / |avg_complet - stop|,
unde avg_complet = media ponderata (0,30/0,30/0,40) a celor 3 niveluri. P&L in unitati de risc planificat
(o umplere completa pierde exact 1 la stop) = R_net x pondere_umpluta x ratio."""
import json, os, sys
from multiprocessing import Pool
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(REPO, "backtests", "lotAS_m1_executie5m_20261229"))
import lotas  # noqa
from lotas import m1, load, costs, MIN_LIQ, END_MS, CFG  # noqa
OUT = os.path.join(lotas.data.CACHE, "lotAX"); os.makedirs(OUT, exist_ok=True)

_prev = m1.close_trade
def _close(sym, setup, exit_price, reason, exit_i, bars):
    t = _prev(sym, setup, exit_price, reason, exit_i, bars); t["levels"] = list(setup["level_prices"]); return t
m1.close_trade = _close


def coin(sym):
    try:
        D = load(sym)
    except Exception:
        return []
    bars = D["bars"]
    if len(bars) < 300: return []
    out = []
    W = CFG["weights"]
    for t in m1.run_symbol(sym, bars, CFG):
        if t["exit_ts"] >= END_MS: continue
        c = costs(t, D)
        if c["liq"] < MIN_LIQ: continue
        full = sum(w * p for w, p in zip(W, t["levels"])) / sum(W)
        out.append({"symbol": sym, "signal_ts": t["signal_ts"], "exit_ts": t["exit_ts"], "net": c["net"],
                    "tw": t["filled_weight"], "ratio": abs(t["avg_entry"] - t["stop"]) / abs(full - t["stop"])})
    return out


if __name__ == "__main__":
    for half in ("A", "B"):
        syms = lotas.universe(half)
        with Pool(4) as p: res = p.map(coin, syms, chunksize=4)
        tr = [t for r in res for t in r]
        ref = json.load(open(os.path.join(lotas.WORK, f"trades_{half}.json")))
        same = len(ref) == len(tr) and all(a["symbol"] == b["symbol"] and a["signal_ts"] == b["signal_ts"] and a["exit_ts"] == b["exit_ts"]
                                           and abs(a["net"] - b["net"]) < 1e-9 for a, b in zip(ref, tr))
        json.dump(tr, open(os.path.join(OUT, f"levels_{half}.json"), "w"))
        rs = sorted(t["ratio"] for t in tr)
        print(half, len(tr), "identic cu AS:", same, "ratio min/med/max %.3f %.3f %.3f" % (rs[0], rs[len(rs) // 2], rs[-1]), flush=True)
