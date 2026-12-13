"""Strat de date v2: univers perp MEXC + bare prin lanțul v1 dovedit.

Principii:
- Universul v2 e perp-nativ (tickers MEXC futures), nu proxy spot (I9).
- Barele vin prin scanner.get_closed_klines (mirror Binance spot → MEXC
  spot → MEXC futures), singurul lanț dovedit funcțional pe Actions.
- Sursa (`src`) se întoarce mereu alături de bare: fără ea, măsurarea nu
  poate stratifica (I2). Când src != binance, tb=None — MEXC nu expune
  taker-buy real, deci CVD-ul e marcat lipsă, nu fabricat.
- MEXC contract API poate răspunde 403 (Akamai) de pe unele rețele:
  o singură încercare, log, fallback — fără retry agresiv.
"""

import logging

import requests

import scanner
import sfp

log = logging.getLogger("data2")

MEXC_TICKER_URL = "https://contract.mexc.com/api/v1/contract/ticker"


def mexc_perp_universe(limit=100):
    """Top simboluri perp MEXC după amount24 (fallback volume24).

    Întoarce simboluri în format Binance (BTCUSDT) sau None la orice eșec
    (inclusiv 403) — apelantul cade pe lista lui de rezervă. O singură
    încercare, timeout 10s.
    """
    try:
        r = requests.get(MEXC_TICKER_URL, timeout=10)
        r.raise_for_status()
        rows = r.json().get("data") or []
        scored = []
        for row in rows:
            sym = row.get("symbol") or ""
            if not sym.endswith("_USDT"):
                continue
            amount = row.get("amount24")
            if amount is None:
                amount = row.get("volume24")
            try:
                amount = float(amount or 0)
            except (TypeError, ValueError):
                amount = 0.0
            scored.append((amount, sym[:-5] + "USDT"))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [sym for _, sym in scored[:limit]]
    except Exception as e:
        log.warning(f"Univers MEXC perp indisponibil ({e}) — fallback la lista locală")
        return None


def get_bars(symbol, interval, limit):
    """Bare închise + sursa lor: (bars, src), src în {binance, mexc_spot, mexc_fut}.

    Dacă src != binance, tb e setat None pe fiecare bară (copii, nu mutăm
    obiectele scannerului): CVD-ul devine onest indisponibil.
    """
    src = scanner._resolve_src(symbol)
    bars = scanner.get_closed_klines(symbol, interval, limit)
    if src != "binance":
        bars = [dict(b, tb=None) for b in bars]
    return bars, src


def get_bars_with_forming(symbol, interval, limit):
    """Bare închise + bara în formare la coadă (convenția sfp: ultima = în curs).

    Playbook-urile moștenite din sfp evaluează bara len-2 ca ultimă închisă;
    get_bars întoarce doar bare închise, deci fără bara în formare semnalul
    ar fi cu o bară întârziere. Aici adăugăm bara curentă din lanțul brut.
    Dacă lanțul brut nu dă o bară mai nouă (momentul exact al închiderii),
    duplicăm ultima bară închisă ca placeholder — detectoarele folosesc
    doar barele <= len-2, deci placeholder-ul nu influențează semnalul.
    """
    bars, src = get_bars(symbol, interval, limit)
    if not bars:
        return bars, src
    try:
        raw = scanner.get_klines(symbol, interval, 2)
    except Exception as e:
        log.warning(f"{symbol}: bara în formare indisponibilă ({e}) — folosesc placeholder")
        raw = []
    if raw and raw[-1]["t"] > bars[-1]["t"]:
        forming = dict(raw[-1])
        if src != "binance":
            forming["tb"] = None
        return bars + [forming], src
    return bars + [dict(bars[-1])], src


def funding_history(symbol):
    """Istoric funding best-effort (sfp.get_funding: MEXC → Binance → [])."""
    return sfp.get_funding(symbol)
