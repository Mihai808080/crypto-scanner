# Backtest PB5 — crowding fade pe funding extrem

Brief: `docs/briefs/PB5-backtest.md`. Rezultate: `docs/briefs/results/PB5-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), măsoară acoperirea funding/OI, simulează DOAR antrenarea,
#    scrie PB5-mde.json (σ, n necesar, proiecție OOS) — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb5.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB5-mde.json; verifică amprenta datelor)
python3 -m backtests.pb5.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb5.run --synthetic
```

Rețea: `data-api.binance.vision` (bare), `contract.mexc.com` (funding real, paritate, fallback bare;
ticker pentru sonda OI) și `fapi.binance.com` (doar sonda OI, o încercare/simbol; de obicei 403/451).
Fără credențiale. Cache în `backtests/pb5/.cache/` (ignorat de git). Etapa `oos` citește `end_ms` și
sonda OI din `PB5-mde.json` (aceeași perioadă și aceleași date înghețate).

## Module

- `data.py` — funding real, perioadă ancorată la acoperire (start = primul settle + 540), eligibilitate,
  sonda OI + poarta de acoperire (≥80% din zile la ≥8 simboluri).
- `signals.py` — percentila de funding (540 settle-uri reale, cauzală), episoade de aglomerare, detectorul
  sweep/reclaim pe pivoturi 4h confirmate.
- `sim.py` — porți, rezolvare (reutilizează `backtests.pb3.sim.resolve_trade`, time-stop 48), excludere
  pentru funding în afara acoperirii reale, jurnal orb.
- `report.py`, `run.py` — raport și CLI (date bare, statistici și formula MDE reutilizate din PB2/PB3).

Variante: `main` (≥95% / ≤5%) și `b_p90` (≥90% / ≤10%). Varianta (a) cu OI rulează doar dacă poarta de
acoperire trece; altfel raportul o declară „nerulabilă pe date” (fără proxy-uri). Dacă poarta ar trece,
`run.py` se oprește explicit: încărcătorul de istoric OI nu e implementat (nu se aproximează).
Contor cumulativ în proiect: PB2 3 + PB3 3 + PB4 3 + PB5 3 = 12.
