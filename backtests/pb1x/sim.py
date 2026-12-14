"""Simulare PB1X: porți, rezolvare PB1 (`journal2.resolve_sfp_row`, neatins), jurnal orb complet.

Convenții (brief §3–§4; interpretările alese sunt scrise aici, înainte de rezultate):

- Intrare: limit la nivelul SFP; fill dacă o bară M5 din următoarele 6 atinge nivelul, altfel `no_fill`.
  Stop = wick ± BUFFER; sub MIN_STOP_PCT → `stop_too_tight`. TP1 1R (50%, SL→entry), TP2 = pool opus ≥1,5R
  altfel 2R, time-stop și worst-case exact ca în `journal2.resolve_sfp_row` (apelat, nu reimplementat).
- Costuri: fee 0,05%/leg + slippage 0,02%/leg (convenția journal2: 2 leg-uri efective ⇒ 2·(fee+slip)/slPct în R,
  indiferent de TP1). Descompunere: fee_r = 2·fee/slPct, slip_r = 2·slip/slPct, r_gross = rPrice + fee_r + slip_r.
  Funding: `backtests.pb3.sim.funding_r` (real MEXC dacă entry ≥ primul settle, altfel estimare marcată
  `funding_est` cu rata mediană a simbolului) — resolverul e apelat fără istoric, funding-ul se aplică aici.
- Poziție unică per simbol (alegere a implementării; brief tace): un semnal cu bara t < `occupied_until` e
  `position_open`. Ordin limit rămas fără fill ocupă simbolul 6 bare (până la expirare); un trade fill-uit îl
  ocupă până la bara de ieșire (semnalul de pe bara de ieșire e valid: se închide după ieșire).
- Varianta (a) `a_gradeA`: semnalele de grad B se suprimă (`grade_b`), restul identic; (b) = main restrâns la DOGE+SOL.
- Trade nerezolvat până la sfârșitul datelor → `unresolved_end` (exclus; în etapa mde pe serie tăiată e exact
  trade-ul care în rularea completă traversează granița și ar fi purge-uit).
"""

import journal2
from backtests.pb3 import sim as s3

import sfp

FEE, SLIP = 0.0005, 0.0002
M5_MS = 5 * 60 * 1000
HORIZON = 2000   # bare M5 date resolverului; dacă nu rezolvă și mai există date, se extinde la toate
REASONS = ("stop_too_tight", "position_open", "grade_b", "unresolved_end")


def _row(ev, sym):
    return {"playbook": "PB1", "symbol": sym, "bar_ts": ev["t"], "dir": ev["dir"], "entry_ref": ev["limit"],
            "invalidare": ev["stop"], "tp1": ev["tp1"], "tp2": ev["tp2"]}


def _fill_ts(ev, after):
    """Bara de fill: aceeași regulă ca în resolver (prima din primele 6 care atinge limitul) — pentru entry_ts."""
    for bar in after[:6]:
        if (ev["dir"] == 1 and bar["l"] <= ev["limit"]) or (ev["dir"] == -1 and bar["h"] >= ev["limit"]):
            return bar["t"]
    return None


def resolve(ev, sym, bars, funding):
    """(status, trade|None): status ∈ filled | no_fill | unresolved_end."""
    n_after = len(bars) - ev["i"] - 1
    row = journal2.make_row(_row(ev, sym), {}, {"allowed": True}, 0.0, ev["limit"])
    h = HORIZON
    while True:
        after = bars[ev["i"] + 1: ev["i"] + 1 + h]
        res = journal2.resolve_sfp_row(row, after, [], fee_per_side=FEE, slip_pct=SLIP)
        if res["exitReason"] is not None or len(after) >= n_after:
            break
        h = n_after
    if res["exitReason"] == "NOFILL":
        return ("no_fill" if n_after >= 6 else "unresolved_end"), None
    if res["exitReason"] is None:
        return "unresolved_end", None
    d = ev["dir"]
    entry_ts = _fill_ts(ev, after)
    sl_pct = abs(ev["limit"] - ev["stop"]) / ev["limit"]
    f_r, f_est = s3.funding_r(d, entry_ts, res["exitTs"], funding, sl_pct)
    fee_r, slip_r = 2 * FEE / sl_pct, 2 * SLIP / sl_pct
    r_price = res["rPrice"]
    return "filled", {"sym": sym, "dir": d, "side": "long" if d == 1 else "short", "sig_ts": ev["t"],
                      "entry_ts": entry_ts, "exit_ts": res["exitTs"] + M5_MS, "exit_reason": res["exitReason"],
                      "r_gross": r_price + fee_r + slip_r, "fee_r": fee_r, "slip_r": slip_r,
                      "funding_r": f_r, "funding_est": f_est, "r_net": r_price + f_r, "sl_pct": sl_pct,
                      "grade": ev["grade"], "kind": ev["kind"], "mfe_r": res["mfeR"], "mae_r": res["maeR"]}


def process(sym, bars, funding, events, variant):
    """Porți + simulare: (jurnal complet, trade-uri). `events` vin din `signals.detect` (deja cauzale)."""
    log, trades, occupied_until = [], [], -1
    for ev in events:
        reasons = []
        row = {"sym": sym, "t": ev["t"], "dir": ev["dir"], "side": "long" if ev["dir"] == 1 else "short",
               "kind": ev["kind"], "level": ev["limit"], "step": ev["step"], "stop": ev["stop"], "tp2": ev["tp2"],
               "sl_pct": ev["sl_pct"], "grade": ev["grade"], "funding_rate": ev["funding_rate"],
               "funding_missing": ev["funding_missing"], "reasons": reasons, "outcome": None,
               "traded": False, "exit_reason": None, "r_net": None}
        log.append(row)
        if ev["sl_pct"] < sfp.MIN_STOP_PCT:
            reasons.append("stop_too_tight")
        if variant.get("grade_a_only") and ev["grade"] != "A":
            reasons.append("grade_b")
        if ev["t"] < occupied_until:
            reasons.append("position_open")
        if reasons:
            row["outcome"] = "suppressed"
            continue
        status, tr = resolve(ev, sym, bars, funding)
        row["outcome"] = status
        if status == "unresolved_end":
            reasons.append("unresolved_end")
            occupied_until = float("inf")
        elif status == "no_fill":
            occupied_until = ev["t"] + 7 * M5_MS
        else:
            occupied_until = tr["exit_ts"] - M5_MS  # bara de ieșire (t) — semnalul de pe ea e valid
            row["traded"], row["exit_reason"], row["r_net"] = True, tr["exit_reason"], tr["r_net"]
            trades.append(tr)
    return log, trades
