"""Lot AD: DCA-1H si DW3 (lane-urile live ale lui Mihai) pe jumatatea A a universului de perpetue nevazute.
Motorul e cel din backtests/search (engine.process + signals.mss_retrace), NESCHIMBAT, cu ipotezele inghetate
hypotheses.BY_ID_LOT6["DCA-1H"] (scara 0,5/0,618/0,786, ponderi 1/2/3) si BY_ID_LOT8["DW3"] (aceeasi scara, ponderi 1/2/5).
Date: klines 1h Binance (perp_univ), context 4h agregat din bare 1h complete, funding real Binance.
Costuri: cele ale motorului (maker 0,02% pe umplerile limita si pe TP, taker 0,05% pe stop/invalidare), dar slippage-ul
taker de 0,02% e inlocuit cu banda planului dupa lichiditate (0,02/0,05/0,10/0,20%). Lichiditate >= $10 mil la semnal.
Reguli: preinregistrare-lotAD.md."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, REPO); sys.path.insert(0, os.path.join(REPO, "backtests", "perp_univ"))
from evkit import *  # noqa
import journal2  # noqa  (inainte de motor: altfel import circular, ca in exits20261226)
from backtests.search import engine, hypotheses as HY, data as sdata  # noqa

VAR = {"1": HY.BY_ID_LOT6["DCA-1H"], "2": HY.BY_ID_LOT8["DW3"]}

# Sensibilitati FARA VOT (addendum de confirmare, publicat inainte de seif). Motorul ramane neschimbat pe disc; aici se
# inlocuiesc in memorie doua functii, doar daca AD_SENS e setat:
#   "fill": ordinul limita se umple doar daca pretul trece de nivel cu >= 0,1% (ca Z2 la M1);
#   "bar":  pe o bara care atinge si TP-ul, si stopul (cu umpleri deja facute), se ia STOPUL (motorul ia TP-ul);
#   "both": amandoua.
SENS = os.environ.get("AD_SENS", "")
if SENS in ("fill", "both"):
    def _fill_pes(d, b, limit_px):
        if d == 1:
            if b["o"] <= limit_px: return b["o"], "marketable"
            return (limit_px, "maker") if b["l"] <= limit_px * 0.999 else None
        if b["o"] >= limit_px: return b["o"], "marketable"
        return (limit_px, "maker") if b["h"] >= limit_px * 1.001 else None
    engine.entry_fill = _fill_pes
if SENS in ("bar", "both"):
    import inspect, textwrap
    _src = textwrap.dedent(inspect.getsource(engine.resolve_ladder))
    _old = 'if fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)):'
    assert _src.count(_old) == 1
    _src = _src.replace(_old, 'if fills and ((b["h"] > tp) if d == 1 else (b["l"] < tp)) and not ((b["l"] <= stop) if d == 1 else (b["h"] >= stop)):')
    exec(compile(_src, engine.__file__, "exec"), engine.__dict__)  # redefineste engine.resolve_ladder
B4 = 4 * H


def bars4(rows):
    g = {}
    for r in rows:
        k = r[0] // B4 * B4
        if k not in g: g[k] = [k, r[1], r[2], r[3], r[4], r[5], r[6], 1]
        else:
            x = g[k]; x[2] = max(x[2], r[2]); x[3] = min(x[3], r[3]); x[4] = r[4]; x[5] += r[5]; x[6] += r[6]; x[7] += 1
    return sdata.to_bars([x[:7] for _, x in sorted(g.items()) if x[7] == 4])


def trades(sym, var):
    c = Coin(sym)
    rows = [r for r in c.rows if r[0] < END_MS]
    if len(rows) < 24 * 60: return []
    b1 = sdata.to_bars([list(r[:7]) for r in rows]); b4 = bars4(rows)
    fund = [{"settleTime": t, "fundingRate": f} for t, f in data.funding(sym)]
    _, tr = engine.process(sym, b1, fund, VAR[var], b1[0]["t"], None, ctx_bars=b4)
    out = []
    for t in tr:
        if t["period_end"] or t["exit_ts"] >= END_MS: continue
        liq = c.liq(t["sig_ts"])
        if liq is None or liq < MIN_LIQ: continue
        slip = t["slip_r"] * slip_for(liq) / engine.SLIP
        d = t["dir"]
        out.append({"symbol": sym, "t": t["entry_ts"], "sig_ts": t["sig_ts"], "exit_ts": t["exit_ts"], "dir": d, "liq": liq,
                    "exit_reason": t["exit_reason"], "n_fills": t["n_fills"], "sl_pct": t["sl_pct"],
                    "fee_r": t["fee_r"], "slip_r": slip, "cost": t["fee_r"] + slip,
                    "u1": d * t["r_gross"], "f1": d * t["funding_r"], "r1": t["r_gross"] + t["funding_r"]})
    return out


def trades1(sym): return trades(sym, "1")
def trades2(sym): return trades(sym, "2")


if __name__ == "__main__":
    import json
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    syms = universe("A")[:n]
    print(json.dumps({"coins": n, "DCA-1H": sum(len(trades1(s)) for s in syms), "DW3": sum(len(trades2(s)) for s in syms)}))
