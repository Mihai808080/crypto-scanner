"""Alarme de preț Crypto Intel → Telegram (decizia lui Mihai, 2026-12-25).

Mihai pune alarma pe grafic în Crypto Intel (clic/atingere pe nivelul de preț);
alarma stă în Netlify Blobs, legată de cheia lui. Verificatorul de aici rulează
în bucla colectorului Smart Money (smart_money.py), pe un fir separat, o dată
pe minut, fără a încetini iterațiile colectorului (10 min):

1. GET alarmele active de la endpoint-ul Netlify protejat cu ALERTS_KEY
   (același secret ca jurnalul; header `x-ci-key`, ca în scanner.py).
2. Prețuri: MEXC perp (contract ticker, o singură cerere pentru toate
   simbolurile), fallback Binance spot mirror per simbol lipsă — același
   lanț ca restul scannerului. Sursa se loghează.
3. Declanșare: direction "above" → preț >= nivel; "below" → preț <= nivel.
4. La atingere: POST marcare la endpoint; Telegram se trimite DOAR dacă
   răspunsul are `already: false` (prima declanșare). `already: true` =
   declanșată deja (alt fir/repornire) → fără mesaj. 404 = ștearsă între
   timp → fără mesaj, se loghează. Prețul plătit: dacă Telegram eșuează
   după marcare, notificarea se pierde (se loghează), dar nu se dublează.
5. Eșecurile de rețea/endpoint se loghează și se sare minutul — colectorul
   nu cade și nu se trimite spam.

Contractul alarmei (fixat în brief-ul din 2026-12-25):
{id, symbol, price, direction, note, created_at, status, triggered_at,
triggered_price}. Endpoint confirmat în preview-ul Crypto Intel
(2026-12-25): GET /api/alarms-check (doar active), POST /api/alarms-check
{id, triggered_price, triggered_at} → {ok, already, alarm}; header
x-ci-key comparat cu CI_ALERT_KEY din Netlify (aceeași valoare ca
ALERTS_KEY din Actions). Adresa rămâne configurabilă prin PRICE_ALERTS_URL.

Limită declarată: GitHub Actions repornește jobul la ~5h45 și uneori
întârzie pornirea — în ferestrele alea alarma poate veni cu întârziere.
"""
import logging
import os
import threading
import time
from datetime import datetime, timezone

import requests

log = logging.getLogger("price_alerts")

# Endpoint-ul verificatorului (GET active + POST marcare declanșată),
# confirmat în preview-ul Crypto Intel 2026-12-25; se poate schimba din
# env fără modificare de cod.
DEFAULT_URL = "https://cryptointel-mm.netlify.app/api/alarms-check"
MEXC_TICKER_URL = "https://contract.mexc.com/api/v1/contract/ticker"
BINANCE_MIRROR = os.environ.get("BINANCE_BASE", "https://data-api.binance.vision/api/v3")

CHECK_SEC = 60


def _url():
    return os.environ.get("PRICE_ALERTS_URL", DEFAULT_URL)


def _key():
    return os.environ.get("ALERTS_KEY", "")


def enabled():
    return os.environ.get("PRICE_ALERTS", "1") == "1" and bool(_key())


def fetch_active(session=None):
    """Alarmele active de la endpoint. None la orice eșec (se sare minutul)."""
    http = session or requests
    try:
        r = http.get(_url(), headers={"x-ci-key": _key()}, timeout=15)
        r.raise_for_status()
        data = r.json()
    except Exception as e:  # noqa: BLE001 — verificatorul nu trebuie să cadă
        log.warning("alarme: citire endpoint eșuată (%s)", type(e).__name__)
        return None
    rows = data.get("alerts") if isinstance(data, dict) else data
    if not isinstance(rows, list):
        log.warning("alarme: răspuns endpoint neașteptat")
        return None
    return [a for a in rows if isinstance(a, dict) and a.get("status", "active") == "active"]


def fetch_prices(symbols, session=None):
    """{simbol: (preț, sursă)}. MEXC perp întâi (o cerere), Binance mirror
    pentru simbolurile lipsă. Simbol fără preț = absent din rezultat."""
    http = session or requests
    out = {}
    try:
        r = http.get(MEXC_TICKER_URL, timeout=10)
        r.raise_for_status()
        for row in r.json().get("data") or []:
            sym = row.get("symbol") or ""
            if not sym.endswith("_USDT"):
                continue
            plain = sym[:-5] + "USDT"
            if plain in symbols:
                try:
                    out[plain] = (float(row["lastPrice"]), "mexc_perp")
                except (KeyError, TypeError, ValueError):
                    pass
    except Exception as e:  # noqa: BLE001 — 403/rețea: fallback, fără retry agresiv
        log.warning("alarme: MEXC ticker indisponibil (%s) — fallback Binance mirror",
                    type(e).__name__)
    for sym in symbols:
        if sym in out:
            continue
        try:
            r = http.get(f"{BINANCE_MIRROR}/ticker/price", params={"symbol": sym}, timeout=10)
            r.raise_for_status()
            out[sym] = (float(r.json()["price"]), "binance_spot_mirror")
        except Exception as e:  # noqa: BLE001
            log.warning("alarme: preț %s indisponibil (%s)", sym, type(e).__name__)
    return out


def is_triggered(alert, price):
    try:
        level = float(alert["price"])
    except (KeyError, TypeError, ValueError):
        return False
    if alert.get("direction") == "above":
        return price >= level
    if alert.get("direction") == "below":
        return price <= level
    return False


def fmt_price(x):
    """Preț în format românesc: 97.500 / 0,7860 / 3,2145 (fără zerouri inutile)."""
    x = float(x)
    if abs(x) >= 100:
        s = f"{x:,.1f}"
    elif abs(x) >= 1:
        s = f"{x:,.3f}"
    else:
        s = f"{x:,.5f}"
    s = s.rstrip("0").rstrip(".") if "." in s else s
    # 97,500.0 (en) → 97.500 (ro): întâi marcăm miile, apoi virgula zecimală
    return s.replace(",", "§").replace(".", ",").replace("§", ".")


_MONTHS = ["ian", "feb", "mar", "apr", "mai", "iun",
           "iul", "aug", "sep", "oct", "noi", "dec"]


def _fmt_created(created_at):
    """created_at (ISO sau epoch ms/s) → „25 dec 09:20" (ora României nu e
    cunoscută aici; se afișează UTC+2 fix? Nu — se afișează ora din valoare
    dacă e ISO cu offset, altfel UTC). Gol dacă nu se poate citi."""
    try:
        if isinstance(created_at, (int, float)):
            ts = created_at / 1000 if created_at > 1e11 else created_at
            dt = datetime.fromtimestamp(ts, timezone.utc)
        else:
            dt = datetime.fromisoformat(str(created_at).replace("Z", "+00:00"))
    except (TypeError, ValueError, OSError):
        return ""
    return f"{dt.day} {_MONTHS[dt.month - 1]} {dt:%H:%M}"


def format_message(alert, price):
    sym = alert.get("symbol", "?")
    parts = [f"🔔 {sym} a atins {fmt_price(price)} "
             f"(alarmă la {fmt_price(alert.get('price', 0))}"]
    when = _fmt_created(alert.get("created_at"))
    if when:
        parts.append(f", pusă {when}")
    note = (alert.get("note") or "").strip()
    if note:
        parts.append(f", notă: {note}")
    parts.append(")")
    return "".join(parts)


def mark_triggered(alert_id, price, session=None):
    """POST marcare declanșată la /api/alarms-check.

    True DOAR la prima declanșare (răspuns `already: false`) — doar atunci
    se trimite Telegram. `already: true` (declanșată deja) și 404 (ștearsă
    între timp) întorc False fără mesaj. Orice alt eșec: False, se
    reîncearcă minutul următor."""
    http = session or requests
    payload = {
        "id": alert_id,
        "triggered_price": price,
        "triggered_at": datetime.now(timezone.utc).isoformat(),
    }
    try:
        r = http.post(_url(), json=payload,
                      headers={"x-ci-key": _key(), "Content-Type": "application/json"},
                      timeout=15)
        if getattr(r, "status_code", None) == 404:
            log.info("alarme: %s ștearsă între timp (404) — fără Telegram",
                     alert_id)
            return False
        r.raise_for_status()
        data = r.json()
    except Exception as e:  # noqa: BLE001
        log.warning("alarme: marcare %s eșuată (%s) — nu trimit Telegram, "
                    "reîncerc minutul următor", alert_id, type(e).__name__)
        return False
    if isinstance(data, dict) and data.get("already") is False:
        return True
    if isinstance(data, dict) and data.get("already") is True:
        log.info("alarme: %s deja declanșată (already:true) — fără Telegram",
                 alert_id)
        return False
    log.warning("alarme: răspuns marcare neașteptat pentru %s — fără Telegram",
                alert_id)
    return False


def check_once(send_telegram, session=None):
    """O verificare. Întoarce numărul de alarme declanșate și notificate."""
    alerts = fetch_active(session)
    if not alerts:
        return 0
    symbols = {a.get("symbol") for a in alerts if a.get("symbol")}
    prices = fetch_prices(symbols, session)
    sent = 0
    for alert in alerts:
        got = prices.get(alert.get("symbol"))
        if not got:
            continue
        price, src = got
        if not is_triggered(alert, price):
            continue
        if not mark_triggered(alert.get("id"), price, session):
            continue  # Telegram doar la already:false (dedupe strict)
        text = format_message(alert, price)
        if send_telegram(text):
            sent += 1
            log.info("alarmă declanșată: %s la %s (sursă %s)",
                     alert.get("symbol"), fmt_price(price), src)
        else:
            log.error("alarmă %s marcată declanșată, dar Telegram a eșuat — "
                      "notificarea e pierdută (fără dubluri)", alert.get("id"))
    return sent


def run_loop(send_telegram, stop_event=None, interval=CHECK_SEC):
    stop_event = stop_event or threading.Event()
    log.info("verificator alarme pornit (la %ds, endpoint %s)", interval, _url())
    while not stop_event.is_set():
        try:
            check_once(send_telegram)
        except Exception:  # noqa: BLE001 — firul nu trebuie să moară
            log.exception("verificare alarme eșuată")
        stop_event.wait(interval)


def start_background(send_telegram):
    """Pornește firul de verificare dacă e configurat. Întoarce firul sau None."""
    if not enabled():
        log.info("alarme de preț oprite (PRICE_ALERTS=0 sau ALERTS_KEY lipsește "
                 "din mediul jobului)")
        return None
    t = threading.Thread(target=run_loop, args=(send_telegram,),
                         name="price-alerts", daemon=True)
    t.start()
    return t
