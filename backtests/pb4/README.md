# Backtest PB4 — volatility expansion după compresie

> **Nu a trecut testele** (notat 2026-12-27): PB4 nu a trecut testele (+0,027R, n=393, RESPINS — costurile mănâncă edge-ul). Fără decizie de abandon a lui Mihai găsită în repo — formularea corectată 2026-12-27.
> Verdictul în [`docs/INDEX.md`](../../docs/INDEX.md). Comanda de
> backtest nu mai pornește: import circular `backtests/pb3/sim.py` →
> `journal2.py` → `backtests/search/engine.py` → `backtests/pb3/sim.py`.
> Nereparat la cererea lui Mihai. Codul rămâne în repo: scannerul live
> folosește fișiere din `backtests/pb3` și `backtests/pb6`.


Brief: `docs/briefs/PB4-backtest.md`. Rezultate: `docs/briefs/results/PB4-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), simulează DOAR antrenarea, scrie PB4-mde.json
#    (σ, n necesar, proiecție OOS) — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb4.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB4-mde.json; verifică amprenta datelor)
python3 -m backtests.pb4.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb4.run --synthetic
```

Rețea: `data-api.binance.vision` (bare + taker-buy) și `contract.mexc.com` (funding,
paritate, fallback bare). Fără credențiale. Cache în `backtests/pb4/.cache/` (ignorat de git);
etapa `oos` citește `end_ms` din `PB4-mde.json` (aceeași perioadă înghețată).

## Module

- `signals.py` — percentila ATR cauzală, contextul de compresie 4h, detectorul de breakout + episoade.
- `sim.py` — porți (volum, CVD, stop minim, cost, trade deschis), rezolvare (reutilizează
  `backtests.pb3.sim.resolve_trade` cu time-stop 32), jurnal orb.
- `report.py`, `run.py` — raport și CLI (date, statistici și formula MDE reutilizate din PB2/PB3).

Variante (3, pre-declarate): `main`, `a_nocvd` (doar volum), `b_p10` (percentila ≤10%).
Contor cumulativ în proiect: PB2 3 + PB3 3 + PB4 3 = 9.
