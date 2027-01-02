"""Paritate: copia mss_filtered fara filtre == signals.mss_retrace original (DCA-1H) pe cateva simboluri."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotgq as G
for sym in sys.argv[1:]:
    rows, fund, dv = G.load(sym); b1 = G.agg(rows, 3600000); b4 = G.agg(rows, 14400000)
    ctx = {"step": 3600000, "funding": fund, "ctx_bars": b4}; p = G.H.BY_ID_LOT6["DCA-1H"]["params"]
    e0, _ = G.signals.mss_retrace(b1, p, ctx); e1, _ = G.mss_filtered(b1, dict(p), ctx)
    k = lambda E: [(e["i"], e["dir"], tuple(e["fails"]), e.get("stop_px")) for e in E]
    print(sym, len(e0), len(e1), "IDENTIC" if k(e0) == k(e1) else "DIFERIT")
