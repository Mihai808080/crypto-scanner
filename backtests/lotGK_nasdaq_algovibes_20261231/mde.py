"""MDE lot GK inainte de rezultate (fara semn): rms al R brut, ICC 0,2 pe zile, m = 5. Poarta: MDE lot <= 0,15R."""
import os, sys, json, math, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lotgk as K
if __name__ == "__main__":
    S = K.sessions(); Z = st.NormalDist().inv_cdf; out = {}
    for nm, e in K.all_hyps(S).items():
        n = len(e); G = len({x["day"] for x in e}); mb = n / G; rms = math.sqrt(sum(x["gross"] ** 2 for x in e) / n); deff = 1 + (mb - 1) * 0.2
        out[nm] = {"n": n, "zile": G, "rms_R": rms, "cost_mediu_R": sum(x["cost_r"] for x in e) / n, "risc_median_pct": sorted(x["risk_pct"] for x in e)[n // 2] * 100,
                   "mde_lot_m5": (Z(1 - 0.05 / 10) + Z(0.8)) * rms * math.sqrt(deff / n), "mde_cum_m500": (Z(1 - 0.05 / 1000) + Z(0.8)) * rms * math.sqrt(deff / n)}
        print(nm, {a: (round(b, 4) if isinstance(b, float) else b) for a, b in out[nm].items()}, flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mde_GK.json"), "w"), indent=1)
