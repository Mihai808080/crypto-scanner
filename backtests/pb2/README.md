# Backtest PB2 — trend continuation SMC

Brief: `docs/briefs/PB2-backtest.md`. Rezultate: `docs/briefs/results/PB2-backtest-results.md`.

## Rulare

```bash
# 1) date + simulare + MDE din blocul de antrenare (scrie PB2-mde.json)
python3 -m backtests.pb2.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB2-mde.json)
python3 -m backtests.pb2.run --stage oos
# rulare uscată, fără rețea:
python3 -m backtests.pb2.run --synthetic
```

Rețea necesară: `data-api.binance.vision` (bare M15/4h cu taker-buy) și
`contract.mexc.com` (funding + paritate). Fără credențiale. Cache în
`backtests/pb2/.cache/` (ignorat de git); `--end-ms` fixează sfârșitul
perioadei pentru reproducere exactă.

## Module

- `data.py` — descărcare + cache + date sintetice.
- `signals.py` — regim, detector cauzal (BOS/CHoCH, CVD).
- `sim.py` — porți, rezolvare trade, jurnal orb.
- `stats.py` — CI cluster-robust, MDE, purge/embargo, verdict.
- `report.py`, `run.py` — raport și CLI.
