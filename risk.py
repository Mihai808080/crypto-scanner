"""Motor de risc v2: porți care decid dacă un semnal e acționabil.

Fiecare blocare adaugă motivul în `reasons` — jurnalul loghează și
semnalele suprimate, altfel porțile nu pot fi evaluate contrafactual.
Porțile sunt deliberat simple și auditate: cost, blackout de știri,
expunere corelată, fereastră de sesiune, skip-uri de playbook.
"""

import logging
from datetime import datetime

import requests

log = logging.getLogger("risk")

COST_R_MAX = 0.25            # poartă de cost: peste, costul mănâncă edge-ul
MAX_OPEN_POSITIONS = 3       # expunere corelată: max poziții simultane
MAX_TOTAL_RISK = 0.03        # suma riscurilor deschise + nou <= 3%
BLACKOUT_MS = 30 * 60 * 1000  # ±30 min în jurul evenimentelor High USD
CACHE_TTL_MS = 3600 * 1000   # cache calendar 1h

# Feed-ul public Forex Factory (Faireconomy), fără cheie.
FAIRECONOMY_URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"

_news_cache = {}


def _fetch_high_usd_events():
    """Momentele (ms) evenimentelor USD cu impact High din calendarul săptămânii."""
    r = requests.get(FAIRECONOMY_URL, timeout=10)
    r.raise_for_status()
    events = []
    for item in r.json() or []:
        if item.get("country") != "USD" or item.get("impact") != "High":
            continue
        dt = datetime.fromisoformat(item["date"])
        events.append(int(dt.timestamp() * 1000))
    return sorted(events)


def news_blackout_active(now_ms, cache=None):
    """True dacă suntem la ±30 min de un eveniment High USD (Faireconomy).

    Cache 1h în dict-ul pasat (sau cache-ul modulului). Fail-open: la eșec
    de rețea/parsing întoarcem False — un calendar picat nu are voie să
    blocheze sistemul (blackout-ul e o poartă de prudență, nu de siguranță).
    """
    if cache is None:
        cache = _news_cache
    fetched_at = cache.get("fetched_at_ms")
    if fetched_at is None or now_ms - fetched_at >= CACHE_TTL_MS:
        try:
            cache["events"] = _fetch_high_usd_events()
            cache["fetched_at_ms"] = now_ms
        except Exception as e:
            log.warning(f"Calendar Faireconomy indisponibil ({e}) — blackout fail-open")
            return False
    return any(abs(now_ms - ev) <= BLACKOUT_MS for ev in cache.get("events") or [])


def _position_risk_frac(pos):
    """Riscul unei poziții deschise ca fracțiune (acceptă sizingPct % sau sizing fracțiune)."""
    if "sizingPct" in pos:
        return float(pos["sizingPct"]) / 100
    if "sizing_pct" in pos:
        return float(pos["sizing_pct"]) / 100
    return float(pos.get("sizing") or 0.0)


def evaluate_gates(signal, context, open_positions):
    """Evaluează porțile pentru un semnal. Întoarce {allowed, reasons}.

    Contextul efectiv = contextul semnalului suprascris de `context`
    (regime, cost_r, sizing_pct, now_ms, in_window, skipped...).
    """
    ctx = dict(signal.get("context") or {})
    ctx.update(context or {})
    reasons = []

    skipped = ctx.get("skipped")
    if skipped:
        reasons.append(f"skipped:{skipped}")

    cost_r = ctx.get("cost_r")
    if cost_r is None:
        reasons.append("cost_necunoscut")
    elif cost_r > COST_R_MAX:
        reasons.append("cost_r_peste_0.25")

    now_ms = ctx.get("now_ms") or signal.get("bar_ts")
    if now_ms is not None and news_blackout_active(now_ms, ctx.get("news_cache")):
        reasons.append("blackout_stiri")

    open_positions = open_positions or []
    if len(open_positions) >= MAX_OPEN_POSITIONS:
        reasons.append("prea_multe_pozitii_deschise")
    new_risk = _position_risk_frac(ctx) if ("sizingPct" in ctx or "sizing_pct" in ctx
                                            or "sizing" in ctx) else 0.0
    total_risk = sum(_position_risk_frac(p) for p in open_positions) + new_risk
    if total_risk > MAX_TOTAL_RISK:
        reasons.append("expunere_corelata_peste_3pct")

    if "in_window" in ctx and ctx["in_window"] is False:
        reasons.append("in_afara_ferestrei_sesiunii")

    return {"allowed": not reasons, "reasons": reasons}
