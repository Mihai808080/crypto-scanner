"""Entrypoint uscat v2: o trecere de scanare, fără Telegram, fără scriere cloud.

Rulează lanțul complet pe date reale — univers perp MEXC (doar log de
stare), bare 4h/1h/5m, regim, funding, PB1, porți de risc, posterior proaspăt
(sizing 0: fără evidență nu expunem capital) — și loghează rândurile de
jurnal v2 ca JSON. E o rulare de verificare a fundației, nu sistemul live:
nimic nu se trimite și nimic nu se persistă.
"""

import json
import logging
import os
import sys
import time

import data2
import features
import journal2
import measure
import playbooks
import regime
import risk
import scanner
import sfp

log = logging.getLogger("v2_scan")

DEFAULT_SYMBOLS = "DOGEUSDT,SOLUSDT,BTCUSDT,ETHUSDT"


def _symbols():
    raw = os.environ.get("V2_SYMBOLS", DEFAULT_SYMBOLS)
    return [s.strip().upper() for s in raw.split(",") if s.strip()]


def main():
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    symbols = _symbols()
    windows_mode = os.environ.get("V2_WINDOWS", "utc")
    log.info(f"v2_scan uscat: simboluri={symbols}, ferestre PB1={windows_mode}")

    universe = data2.mexc_perp_universe(20)
    if universe is None:
        log.info("Univers MEXC perp indisponibil (403/eșec) — continui cu V2_SYMBOLS")
    else:
        log.info(f"Univers MEXC perp (top {len(universe)}): {', '.join(universe)}")

    posterior = measure.PlaybookPosterior()
    sizing_pct = measure.sizing_fraction(posterior) * 100
    log.info(f"Posterior PB1 proaspăt: prior N(0, {measure.PRIOR_SD}) — "
             f"fără evidență, sizing {sizing_pct:.2f}%")

    n_signals = 0
    for symbol in symbols:
        try:
            bars4h, src4h = data2.get_bars(symbol, "4h", 200)
            bars1h, src1h = data2.get_bars(symbol, "1h", 200)
            bars5m, src5m = data2.get_bars_with_forming(symbol, "5m", 900)
            reg = regime.classify_regime(bars4h)
            funding = data2.funding_history(symbol)
            frate = funding[-1]["r"] if funding else None
            fpct = features.funding_percentile(funding, frate) if frate is not None else None
            log.info(f"{symbol}: src 4h={src4h} 1h={src1h} 5m={src5m}, "
                     f"bare 4h={len(bars4h)} 1h={len(bars1h)} 5m={len(bars5m)}, "
                     f"regim={reg['regime']} (ADX {reg['adx']:.1f}, vol% {reg['vol_pctile']}), "
                     f"funding n={len(funding)} curent={frate} percentilă={fpct}")

            if symbol not in sfp.ROUND_STEP:
                log.info(f"{symbol}: în afara ROUND_STEP — PB1 nu rulează")
                continue
            if len(bars5m) < sfp.EQ_LOOKBACK + 10:
                log.info(f"{symbol}: bare M5 insuficiente pentru PB1 ({len(bars5m)})")
                continue

            sig = playbooks.pb1_sfp(symbol, bars5m, funding, windows_mode=windows_mode)
            if not sig:
                log.info(f"{symbol}: fără semnal PB1 pe ultima bară închisă")
                continue

            slip = scanner.estimate_slippage(symbol)
            sl_pct = abs(sig["entry_ref"] - sig["invalidare"]) / sig["entry_ref"]
            cost_r = features.cost_r(2 * slip, scanner.FEE_PER_SIDE, sl_pct)
            ctx = {
                "regime": reg["regime"],
                "adx": reg["adx"],
                "vol_pctile": reg["vol_pctile"],
                "src": src5m,
                "funding_percentile": fpct,
                "cost_r": cost_r,
                "sizing_pct": sizing_pct,
                "now_ms": int(time.time() * 1000),
            }
            gates = risk.evaluate_gates(sig, ctx, [])
            entry_scan = bars5m[-1]["c"]
            row = journal2.make_row(sig, ctx, gates, sizing_pct, entry_scan)
            n_signals += 1
            log.info(f"{symbol}: SEMNAL PB1 dir={sig['dir']} "
                     f"porți allowed={gates['allowed']} motive={gates['reasons']}")
            log.info(f"JURNAL_V2 {json.dumps(row, ensure_ascii=False)}")
        except Exception as e:
            log.warning(f"{symbol}: eșec la scanare ({e}) — continui cu următorul simbol")

    log.info(f"v2_scan încheiat: {n_signals} semnal(e) PB1 jurnalizate (uscat, nimic trimis)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
