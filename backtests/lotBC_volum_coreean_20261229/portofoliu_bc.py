"""Lot BC, DESCRIPTIV post-hoc (pentru 4 ian.): imaginea de portofoliu a regulii H2 (short 72h la z >= 2,5).
Fiecare semnal = o pozitie cu acelasi notional N; castigul net (dupa comision, slippage, funding) se incaseaza la iesire.
Raporteaza: pozitii simultane, castig pe an si pe luna in multipli de N, scaderea maxima a curbei, luni pozitive.
NU schimba verdictul (neconfirmat) si nu e un test nou."""
import json, os, sys
from datetime import datetime, timezone
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lotbc as B  # noqa
K = B.K; H = K.H
if __name__ == "__main__":
    ev, _ = B.events(); tr = sorted(((e["e0"], e["e0"] + 72 * H, e["r72"] - e["cost"]) for e in ev), key=lambda x: x[1])
    pts = sorted([(a, 1) for a, _, _ in tr] + [(b, -1) for _, b, _ in tr]); cur = mx = 0; hist = {}
    for t, d in pts:
        cur += d; mx = max(mx, cur); hist[cur] = hist.get(cur, 0) + 1
    eq = peak = dd = 0.0; per_y, per_m = {}, {}
    for a, b, v in tr:
        eq += v; peak = max(peak, eq); dd = min(dd, eq - peak)
        dt = datetime.fromtimestamp(b / 1000, timezone.utc)
        per_y[dt.year] = per_y.get(dt.year, 0) + v; per_m[(dt.year, dt.month)] = per_m.get((dt.year, dt.month), 0) + v
    ms = list(per_m.values()); mean_m = sum(ms) / len(ms); sd_m = (sum((x - mean_m) ** 2 for x in ms) / (len(ms) - 1)) ** .5
    srt = sorted(tr, key=lambda x: -x[2]); top = sum(v for _, _, v in srt[:10])
    out = {"tranzactii": len(tr), "pozitii_simultane_max": mx,
           "castig_total_in_N": round(sum(v for _, _, v in tr), 2), "pe_an_in_N": {y: round(v, 2) for y, v in sorted(per_y.items())},
           "scadere_maxima_in_N": round(dd, 2), "luni": len(ms), "luni_pozitive": sum(1 for x in ms if x > 0),
           "luna_cea_mai_rea_in_N": round(min(ms), 2), "luna_cea_mai_buna_in_N": round(max(ms), 2),
           "sharpe_lunar_anualizat": round(mean_m / sd_m * 12 ** .5, 2), "contributia_top10_tranzactii_in_N": round(top, 2),
           "cea_mai_rea_tranzactie": round(min(v for _, _, v in tr), 3), "cea_mai_buna_tranzactie": round(max(v for _, _, v in tr), 3)}
    json.dump(out, open(os.path.join(HERE, "portofoliu_bc.json"), "w"), indent=1); print(json.dumps(out, indent=1))
