"""Paritatea armărilor DW3 = DCA1H: aceleași setup-uri, doar R-ul diferă.

Simulează bucla de producție (`v2_scan._scan_dca` și `v2_scan._scan_dw3`,
cod neschimbat) pe o fereastră de timp, cu bare servite trunchiat la
momentul fiecărei scanări (doar bare închise — exact ce vede producția),
jurnal uscat în memorie. La final fiecare rând se rezolvă cu resolverul
de producție (`journal2.resolve_dca_row`) pe seria completă.

Comparația: pe perechi (aceeași monedă, aceeași bară de semnal) —
direcție, stop, TP, prețurile scării, suprimări, alerte de armare trebuie
să fie identice; diferă doar ponderile scării și, prin ele, R-ul.

Folosit de `tests/test_dw3_lane.py` (serie sintetică, offline) și, ca
verificare unică pe date reale (30 de zile, cele 12 monede core, mirror-ul
spot data-api.binance.vision), cu `python3 -m analysis.dw3_parity --real`.
Raportul real se scrie în docs/search/dw3-parity-30d.json.
"""
import json
import sys
import time
from unittest import mock

import journal2  # primul: rupe ciclul journal2 → backtests.search
import playbooks
import v2_scan

H1 = 3600 * 1000
H4 = 4 * H1
DAY = 24 * H1


def _closed(bars, step, now_ms, limit):
    """Barele închise la `now_ms` (t + pas <= now), ultimele `limit`."""
    out = [b for b in bars if b["t"] + step <= now_ms]
    return out[-limit:]


def simulate(bars1h_by_sym, bars4h_by_sym, start_ms, end_ms, step_ms=H1):
    """Rulează ambele lane-uri (DCA1H, DW3) la fiecare `step_ms` în [start, end].

    Întoarce (rânduri_DCA1H, rânduri_DW3, alerte_trimise). Rândurile sunt
    rezolvate la final pe seria completă (ca resolverul de producție).
    """
    syms = sorted(bars1h_by_sym)
    state = journal2.default_state()
    sent = []

    def fake_get_bars(sym, iv, lim):
        if iv == "1h":
            return _closed(bars1h_by_sym[sym], H1, now[0], lim), "test"
        return _closed(bars4h_by_sym[sym], H4, now[0], lim), "test"

    def fake_push(rows, st):
        st["pending_rows"].extend(rows)
        return True

    now = [start_ms]
    with mock.patch.object(journal2, "push_rows", side_effect=fake_push), \
         mock.patch.object(journal2, "journal_configured", return_value=False), \
         mock.patch.object(v2_scan.data2, "get_bars", side_effect=fake_get_bars), \
         mock.patch.object(v2_scan, "_dca_symbols", return_value=syms), \
         mock.patch.object(v2_scan, "_dw3_symbols", return_value=syms), \
         mock.patch.object(v2_scan.scanner, "send_telegram",
                           side_effect=lambda t: sent.append(("txt", t)) or True), \
         mock.patch.object(v2_scan.scanner, "send_telegram_photo",
                           side_effect=lambda p, t: sent.append(("png", t)) or True), \
         mock.patch.object(v2_scan, "_dca_lane_charts_enabled", return_value=False), \
         mock.patch.object(v2_scan, "_alerts_enabled", return_value=True), \
         mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False):
        t = start_ms
        while t <= end_ms:
            now[0] = t
            v2_scan._scan_dca(state, t, {})
            v2_scan._scan_dw3(state, t, {})
            t += step_ms
    rows = state["pending_rows"]
    resolved = []
    for r in rows:
        sym = r["sym"]
        out = journal2.resolve_dca_row(r, bars1h_by_sym[sym], bars4h_by_sym[sym], [])
        resolved.append(out)
    dca = [r for r in resolved if r["playbook"] == "DCA1H"]
    dw3 = [r for r in resolved if r["playbook"] == "DW3"]
    return dca, dw3, sent


SAME_KEYS = ("dir", "invalidare", "tp1", "entrySignal", "entryScan")


def compare(dca, dw3):
    """Compară perechile (sym, barTs). Întoarce raport dict (fără verdict de performanță)."""
    a = {(r["sym"], r["barTs"]): r for r in dca}
    b = {(r["sym"], r["barTs"]): r for r in dw3}
    only_dca = sorted(set(a) - set(b))
    only_dw3 = sorted(set(b) - set(a))
    mism = []
    pairs = []
    for k in sorted(set(a) & set(b)):
        x, y = a[k], b[k]
        diffs = [f for f in SAME_KEYS if x.get(f) != y.get(f)]
        cx, cy = x["context"], y["context"]
        if [p for p, _ in cx["ladder"]] != [p for p, _ in cy["ladder"]]:
            diffs.append("ladder_px")
        if (x.get("gates") or {}).get("reasons") != (y.get("gates") or {}).get("reasons"):
            diffs.append("suppress")
        if [w for _, w in cy["ladder"]] != list(playbooks.DW3_WEIGHTS):
            diffs.append("dw3_weights")
        if diffs:
            mism.append({"sym": k[0], "barTs": k[1], "diffs": diffs})
        pairs.append({"sym": k[0], "barTs": k[1], "dir": x["dir"],
                      "suppress": (x.get("gates") or {}).get("reasons") or [],
                      "filled": x.get("filled"), "exit": x.get("exitReason"),
                      "r_dca1h": x.get("rMultiple"), "r_dw3": y.get("rMultiple")})
    return {"n_dca1h": len(dca), "n_dw3": len(dw3), "pairs": len(pairs),
            "only_dca1h": [list(k) for k in only_dca], "only_dw3": [list(k) for k in only_dw3],
            "mismatches": mism, "rows": pairs}


# ------------------------------------------------------------------ date reale (verificare unică)
BINANCE_KLINES = "https://data-api.binance.vision/api/v3/klines"


def _fetch(sym, interval, start_ms, end_ms):
    import requests
    out, t = [], start_ms
    while t < end_ms:
        r = requests.get(BINANCE_KLINES, params={"symbol": sym, "interval": interval,
                                                 "startTime": t, "endTime": end_ms, "limit": 1000},
                         timeout=20)
        r.raise_for_status()
        k = r.json()
        if not k:
            break
        out += [{"t": int(x[0]), "o": float(x[1]), "h": float(x[2]), "l": float(x[3]),
                 "c": float(x[4]), "v": float(x[5]), "tb": float(x[9])} for x in k]
        t = int(k[-1][0]) + 1
        time.sleep(0.2)
    return out


def run_real(days=30, out_path="docs/search/dw3-parity-30d.json"):
    end_ms = (int(time.time() * 1000) // H1) * H1
    start_ms = end_ms - days * DAY
    warm1h = start_ms - 1000 * H1
    warm4h = start_ms - 400 * H4
    b1, b4 = {}, {}
    for sym in playbooks.DW3_SYMBOLS:
        b1[sym] = _fetch(sym, "1h", warm1h, end_ms)
        b4[sym] = _fetch(sym, "4h", warm4h, end_ms)
    dca, dw3, sent = simulate(b1, b4, start_ms, end_ms)
    rep = compare(dca, dw3)
    armed = [t for kind, t in sent if "EXPLORATORIU —" in t and "MSS 1h" in t]
    rep.update({
        "window": {"start_ms": start_ms, "end_ms": end_ms, "days": days, "step": "1h",
                   "source": "data-api.binance.vision (spot, bare închise)"},
        "symbols": playbooks.DW3_SYMBOLS,
        "armed_alerts": {"DCA1H": sum(1 for t in armed if "DCA bază (DCA1H) EXPLORATORIU" in t),
                         "DW3": sum(1 for t in armed if "DCA ponderi mari (DW3) EXPLORATORIU" in t)},
        "note": "Verificare mecanică de paritate (aceleași armări, doar R-ul diferă). "
                "R-urile sunt pe hârtie, pe o fereastră scurtă — nu sunt dovadă de performanță.",
    })
    with open(out_path, "w") as f:
        json.dump(rep, f, ensure_ascii=False, indent=1)
    return rep


if __name__ == "__main__":
    if "--real" in sys.argv:
        r = run_real()
        print(json.dumps({k: v for k, v in r.items() if k != "rows"}, ensure_ascii=False, indent=1))
