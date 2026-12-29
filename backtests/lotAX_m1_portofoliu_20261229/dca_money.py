"""Lot AX-b (descriptiv, fara contor): DW3 si DCA-1H masurate in bani.
Motorul DCA (backtests/search/engine.py, resolve_ladder) da R = sum(w*risc*R) / sum(w*risc) DOAR pe nivelurile umplute.
Aici, in memorie, rezultatul primeste in plus den (riscul umplut) si den_full (riscul planificat al scarii complete =
sum(w*|nivel - stop|) pe TOATE nivelurile). Rp = R_net x den / den_full = P&L in unitati de risc planificat (o scara
umpluta complet si oprita pierde 1). Tranzactiile, filtrele si costurile sunt exact cele din lotul AP (verificat pe n si medie).
Null B din lotul AP (intrare unica, aceeasi geometrie) e deja in bani: comparatia corecta e Rp vs null B."""
import inspect, json, os, sys, textwrap
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
import journal2  # noqa
from backtests.search import engine  # noqa

_src = textwrap.dedent(inspect.getsource(engine.resolve_ladder))
_old = '"n_fills": len(fills)}'
assert _src.count(_old) == 1
_src = _src.replace(_old, '"n_fills": len(fills), "den": den, "den_full": sum(_lv[1] * abs(_lv[0] - stop) for _lv in ev["ladder"])}')
exec(compile(_src, engine.__file__, "exec"), engine.__dict__)

sys.path.insert(0, os.path.join(REPO, "backtests", "lotAP_dw3_nullregim_20261229"))
import lotap  # noqa  (inveleste resolve_ladder-ul de mai sus cu tp_px, ca in lotul AP)
from lotap import sdata, bars4, VAR  # noqa


def coin(sym):
    try:
        c = Coin(sym)
    except Exception:
        return None
    rows = c.rows
    if len(rows) < 24 * 60: return None
    b1 = sdata.to_bars([list(r[:7]) for r in rows]); b4 = bars4(rows)
    fund = [{"settleTime": t, "fundingRate": f} for t, f in data.funding(sym)]
    out = {}
    for var, nm in (("1", "DCA-1H"), ("2", "DW3")):
        _, tr = engine.process(c.sym, b1, fund, VAR[var], b1[0]["t"], None, ctx_bars=b4)
        lst = []
        for t in tr:
            if t["period_end"] or t["exit_ts"] >= END_MS: continue
            liq = c.liq(t["sig_ts"])
            if liq is None or liq < MIN_LIQ: continue
            slip = t["slip_r"] * slip_for(liq) / engine.SLIP
            net = t["r_gross"] + t["funding_r"] - (t["fee_r"] + slip)
            lst.append({"t": t["entry_ts"], "dir": t["dir"], "net": net, "ratio": t["den"] / t["den_full"],
                        "n_fills": t["n_fills"], "why": t["exit_reason"]})
        out[nm] = lst
    return out


if __name__ == "__main__":
    from multiprocessing import Pool
    ap = json.load(open(os.path.join(REPO, "backtests", "lotAP_dw3_nullregim_20261229", "results_lotAP.json")))
    res = {}
    for half in ("A", "B"):
        with Pool(4) as p: R = [r for r in p.map(coin, universe(half), chunksize=2) if r]
        for nm in ("DCA-1H", "DW3"):
            T = [t for r in R for t in r[nm]]
            rp = [t["net"] * t["ratio"] for t in T]
            res[f"{half}_{nm}"] = {"n": len(T), "R_net": cl([t["net"] for t in T], [day_key(t) for t in T]),
                                   "Rp": cl(rp, [day_key(t) for t in T]), "Rp_month": cl(rp, [month_key(t) for t in T]),
                                   "by_fills": {k: [sum(1 for t in T if t["n_fills"] == k), mean([t["net"] for t in T if t["n_fills"] == k]),
                                                    mean([t["net"] * t["ratio"] for t in T if t["n_fills"] == k])] for k in (1, 2, 3)}}
            v = res[f"{half}_{nm}"]
            print(half, nm, "n", v["n"], "R net %.3f" % v["R_net"]["mean"], "| Rp %.3f [%.3f;%.3f] p=%.3g (luna p=%.3g)" % (v["Rp"]["mean"], *v["Rp"]["ci"], v["Rp"]["p"], v["Rp_month"]["p"]),
                  "| umpleri 1/2/3:", {k: (a[0], round(a[1], 3) if a[1] is not None else None, round(a[2], 3) if a[2] is not None else None) for k, a in v["by_fills"].items()}, flush=True)
    json.dump(res, open(os.path.join(HERE, "results_dca_money.json"), "w"), indent=1)
    print("chei AP:", list(ap.keys())[:12])
