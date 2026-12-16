"""Preview de putere lot 8 (rulare: python3 -m backtests.search.lot8_preview) — DOAR blocul de antrenare al ferestrei lotului 6 (serie tăiată la bounds[1]).
Raportează doar n_train, σ, n necesar, proiecție/raport. Nicio medie/CI, nicio cifră OOS.

Builder-ele de preview sunt wrappere locale peste mss_retrace / mss_retrace_cf (codul din repo neschimbat). Pentru
candidatul 5, definiția aleasă de Mihai (16 dec 2026) e trailing-ul cu ATR-ul barei de semnal, fix (L8-5); L8-5b
(ATR curent) a fost doar sensibilitate de definiție și NU e candidat. Nimic din lotul 8 nu e în registru.
"""
import json, sys
import os
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)
import journal2  # noqa: F401
from backtests.pb2 import stats
from backtests.pb6 import sim as pb6sim, signals as pb6s
from backtests.pb6.run import VARIANTS
from backtests.search import data, run, signals, hypotheses as H

END = 1797206400000
DCA = H.BY_ID_LOT6["DCA-1H"]
ds = {tf: data.load_tf(tf, END, run.CACHE) for tf in ("1h", "4h")}
fp6 = run.read_json(os.path.join(ROOT, "docs", "search", "SEARCH-mde.json"))["lot6"]["fingerprint"]
assert all(json.loads(json.dumps(data.fingerprint(ds[tf]))) == fp6[tf] for tf in ds), "amprente != lotul 6"
fund = data.load_funding(END, run.CACHE)
bars1 = {s: data.to_bars(d["rows"]) for s, d in ds["1h"].items()}
bars4 = {s: data.to_bars(d["rows"]) for s, d in ds["4h"].items()}
st, b = run.hyp_window(DCA, END)
train_days, oos_days = (b[1] - b[0]) / stats.DAY_MS, (b[-1] - b[1]) / stats.DAY_MS


def power(n_train, rs):
    _, sd = stats.mean_sd(rs)
    src = "bloc antrenare"
    if n_train < stats.MIN_TRAIN_N or sd is None:
        sd, src = stats.SD_FALLBACK, "fallback documentat σ=1,2R (antrenare <30 trade-uri)"
    n_req = stats.mde_n(sd)
    need = max(100, n_req)
    proj = n_train / train_days * oos_days
    return {"n_train": n_train, "sd": sd, "sd_source": src, "n_req": n_req, "n_needed_for_verdict": need,
            "projected_oos_n": proj, "projection_ratio": proj / need,
            "power_verdict": "trece (consumă OOS)" if proj >= run.CONSUME_RATIO * need else "SUB-POWERED ANTICIPAT"}


def dca_preview(h):
    lg, tr = run.run_hyp(h, bars1, fund, st, END, cut_ms=b[1], ctx_by_sym=bars4)
    m = run.mde_entry(h, lg, tr, b, st)
    out = power(m["n_train"], [t["r_net"] for t in stats.assign_folds(tr, b)[0][0]])
    assert abs(out["sd"] - m["sd"]) < 1e-12 and out["n_req"] == m["n_req"]
    arm = [x for x in lg if "ladder" in x["info"]]
    out.update({"n_signals_train": len(lg), "armings_train": len(arm),
                "suppressed_train": m["suppressed_train"]})
    return out


# --- builder-e de preview (wrappere peste mss_retrace / mss_retrace_cf; codul din repo neschimbat)
def relevel(levels, retrace):
    def builder(bars, p, ctx):
        evs, ex = signals.mss_retrace(bars, dict(p, retrace=retrace), ctx)
        for ev in evs:
            if ev.get("ladder"):
                inf = ev["info"]
                hgt = abs(inf["leg_extreme"] - inf["leg_origin"])
                lad = [(inf["leg_extreme"] - ev["dir"] * r * hgt, w) for r, w in levels]
                ev["ladder"] = inf["ladder"] = lad
        return evs, ex
    return builder


_orig_gate = signals.pb6_gate_ok
def gate_wide(state, gate, d, T, window_ms=None):
    if gate == "pb6_position_or_closed24":
        return (_orig_gate(state, "pb6_position", d, T)
                or any(pd == d and T - 24 * signals.HOUR_MS < ex <= T for pd, en, ex in state["positions"]))
    return _orig_gate(state, gate, d, T, window_ms)
signals.pb6_gate_ok = gate_wide

cands = {}
specs = [
    ("L8-1 CF1-lărgit (poziție deschisă SAU închisă în (T−24h, T])", "cf_wide", None),
    ("L8-2 ponderi 1/1/1 (0,5/0,618/0,786)", "w111", relevel(((0.5, 1), (0.618, 1), (0.786, 1)), 0.786)),
    ("L8-3 ponderi 1/2/5 (0,5/0,618/0,786)", "w125", relevel(((0.5, 1), (0.618, 2), (0.786, 5)), 0.786)),
    ("L8-4 scară 0,382/0,5/0,618 (1/2/3), armare 0,618", "shallow", relevel(((0.382, 1), (0.5, 2), (0.618, 3)), 0.618)),
    ("L8-6 scară 0,618/0,786/0,886 (1/2/3), armare 0,886", "deep", relevel(((0.618, 1), (0.786, 2), (0.886, 3)), 0.886)),
    ("L8-7 scară 0,5/0,618/0,786/0,886 (1/2/3/4), armare 0,886", "four",
     relevel(((0.5, 1), (0.618, 2), (0.786, 3), (0.886, 4)), 0.886)),
]
cands["DCA-1H (referință, lotul 6)"] = dca_preview(DCA)
for name, key, bld in specs:
    if bld is None:
        h = dict(H.BY_ID_LOT7["CF1"], id=key, params=dict(H.BY_ID_LOT7["CF1"]["params"], cf_gate="pb6_position_or_closed24"))
    else:
        signals.BUILDERS["_l8_" + key] = bld
        h = dict(DCA, id=key, signal="_l8_" + key)
    cands[name] = dca_preview(h)
    print(name, {k: cands[name][k] for k in ("n_train", "sd", "n_needed_for_verdict", "projection_ratio")}, flush=True)


# --- L8-5: PB6 cu ieșire trailing 2×ATR de la extremul favorabil (înlocuiește canalul invers)
def make_trailing(atr_mode):
    def resolve(d, bars, e, atr, n_exit, funding):
        entry = bars[e]["o"]
        risk_px = pb6sim.STOP_ATR_MULT * atr
        stop = entry - d * risk_px
        sl_pct = risk_px / entry
        ext = entry
        atr_ser = trailing_atr[0]
        reason = px = exit_idx = exit_ts = None
        period_end = False
        for m in range(e, len(bars)):
            x = bars[m]
            if (x["l"] <= stop) if d == 1 else (x["h"] >= stop):  # stopul curent (din barele < m)
                reason, px, exit_idx, exit_ts = "STOP", stop, m, x["t"] + pb6s.H4_MS
                break
            ext = max(ext, x["h"]) if d == 1 else min(ext, x["l"])  # extremul se actualizează DUPĂ verificare
            a = atr if atr_mode == "signal" else atr_ser[m]
            new = ext - d * pb6sim.STOP_ATR_MULT * a
            stop = max(stop, new) if d == 1 else min(stop, new)
        if reason is None:
            m = len(bars) - 1
            reason, px, exit_idx, exit_ts, period_end = "PERIOD_END", bars[m]["c"], m, bars[m]["t"] + pb6s.H4_MS, True
        r_gross = d * (px - entry) / risk_px
        fee_r, slip_r = 2 * pb6sim.FEE / sl_pct, 2 * pb6sim.SLIP / sl_pct
        f_r, f_est = pb6sim.s3.funding_r(d, bars[e]["t"], exit_ts, funding, sl_pct)
        return {"entry": entry, "stop": stop, "entry_ts": bars[e]["t"], "exit_idx": exit_idx, "exit_ts": exit_ts,
                "exit_reason": reason, "exit_px": px, "period_end": period_end, "sl_pct": sl_pct, "r_gross": r_gross,
                "fee_r": fee_r, "slip_r": slip_r, "funding_r": f_r, "funding_est": f_est,
                "r_net": r_gross - fee_r - slip_r + f_r, "hold_ms": exit_ts - bars[e]["t"]}
    return resolve

trailing_atr = [None]
orig_resolve = pb6sim.resolve
def pb6_preview(resolver):
    trs = []
    for s, bb in bars4.items():
        cb = [x for x in bb if x["t"] + pb6s.H4_MS <= b[1]]
        trailing_atr[0] = pb6s.indicators(cb)[1]
        pb6sim.resolve = resolver
        try:
            _, tr = pb6sim.process(s, cb, fund.get(s, []), VARIANTS["main"], st, b[1])
        finally:
            pb6sim.resolve = orig_resolve
        trs += [t for t in tr if not t["period_end"]]
    f0 = stats.assign_folds(trs, b)[0][0]
    return power(len(f0), [t["r_net"] for t in f0])

cands["PB6 main (referință: ieșire canal invers 10)"] = pb6_preview(orig_resolve)
cands["L8-5 PB6 trailing 2×ATR (ATR-ul barei de semnal, fix)"] = pb6_preview(make_trailing("signal"))
cands["L8-5b PB6 trailing 2×ATR (ATR curent al barei) — sensibilitate de definiție"] = pb6_preview(make_trailing("current"))

out = {"what": "Preview de putere lot 8 (decizia lui Mihai, 16 dec 2026). DOAR blocul de antrenare al ferestrei lotului 6; "
               "doar n_train, σ, n necesar, proiecție OOS și raport. Nicio cifră de performanță, nicio cifră OOS. "
               "Nimic înregistrat în registru.",
       "window": {"end_ms": END, "start_ms": st, "bounds": b, "train_days": train_days, "oos_days": oos_days,
                  "data_fingerprint_equals_lot6": True,
                  "funding_note": "funding MEXC curent (fereastră mobilă), ca în verificările lotului 7"},
       "rule": f"consumă OOS dacă proiecție >= {run.CONSUME_RATIO} × max(100, n_req); n_req = ((z.975+z.80)·σ/0,15)²",
       "candidates": cands}
json.dump(out, open(os.path.join(ROOT, "docs", "search", "lot8-preview.json"), "w"), indent=1, ensure_ascii=False, sort_keys=True)
for k, v in cands.items():
    print(f"{k:85s} n={v['n_train']:4d} σ={v['sd']:.3f} n_nec={v['n_needed_for_verdict']:4d} "
          f"proj={v['projected_oos_n']:6.0f} raport={v['projection_ratio']:.2f} {v['power_verdict']}")
