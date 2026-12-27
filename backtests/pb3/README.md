# Backtest PB3 — range mean-reversion cu sweep

> **Nu a trecut testele** (notat 2026-12-27): PB3 nu a trecut testele (−0,269R, n=674, sub-powered cu efect negativ clar). Fără decizie de abandon a lui Mihai găsită în repo — formularea corectată 2026-12-27.
> Verdictul în [`docs/INDEX.md`](../../docs/INDEX.md). Comanda de
> backtest nu mai pornește: import circular `backtests/pb3/sim.py` →
> `journal2.py` → `backtests/search/engine.py` → `backtests/pb3/sim.py`.
> Nereparat la cererea lui Mihai. Codul rămâne în repo: scannerul live
> folosește fișiere din `backtests/pb3` și `backtests/pb6`.


Brief: `docs/briefs/PB3-backtest.md`. Rezultate: `docs/briefs/results/PB3-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), simulează DOAR antrenarea, scrie PB3-mde.json
#    (σ, n necesar, proiecție OOS) — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb3.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB3-mde.json)
python3 -m backtests.pb3.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb3.run --synthetic
```

Rețea: `data-api.binance.vision` (bare + taker-buy) și `contract.mexc.com` (funding,
paritate, fallback bare). Fără credențiale. Cache în `backtests/pb3/.cache/` (ignorat de git);
`--end-ms` fixează sfârșitul perioadei; etapa `oos` îl citește din `PB3-mde.json`.

## Module

- `data.py` — descărcare + fallback MEXC (reutilizează `backtests.pb2.data`).
- `signals.py` — contextul de range 4h și detectorul sweep/reclaim (cauzal).
- `sim.py` — porți, rezolvare trade, jurnal orb.
- `report.py`, `run.py` — raport și CLI (statistici reutilizate din `backtests.pb2.stats`).
