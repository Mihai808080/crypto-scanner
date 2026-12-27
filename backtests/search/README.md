# SEARCH — program de căutare sistematică (lotul 1)

> **ARHIVAT (notat 2026-12-27):** strategie abandonată — verdictul în
> [`docs/INDEX.md`](../../docs/INDEX.md). Comanda de backtest nu mai
> pornește: import circular `backtests/pb3/sim.py` → `journal2.py` →
> `backtests/search/engine.py` → `backtests/pb3/sim.py`. Nereparat la
> cererea lui Mihai. Codul rămâne în repo: scannerul live folosește
> fișiere din `backtests/pb3` și `backtests/pb6`.


Brief: `docs/briefs/SEARCH-program.md`. Registru: `docs/search/registry.md` / `registry.json`. Raport: `docs/search/results/lot-1.md`.

## Rulare (în ordine; fiecare etapă se comite înainte de următoarea)

```bash
python3 -m backtests.search.run --stage registry          # scrie registrul (fără date) → COMITE
python3 -m backtests.search.run --stage fetch --end-ms N  # doar descarcă datele în cache (opțional, nu produce cifre)
python3 -m backtests.search.run --stage mde  --end-ms N   # simulează DOAR antrenarea → SEARCH-mde.json → COMITE
python3 -m backtests.search.run --stage oos               # refuză fără registru + MDE; OOS doar pentru ipotezele care trec regula de consum
python3 -m backtests.search.run --synthetic               # rulare uscată fără rețea (rezultatele NU sunt piață)
```

`N` = începutul zilei UTC (ms), același în `mde` și `fetch`; `oos` îl citește din `SEARCH-mde.json`.
Rețea: `data-api.binance.vision` (bare 1m/5m/15m/1h/4h/1d) și `contract.mexc.com` (funding real, paritate, fallback bare). Fără credențiale.

## Module

- `hypotheses.py` — grila (sursa registrului), `ind.py` — indicatori cauzali, `signals.py` — constructori de semnale (12 familii),
  `engine.py` — porți, fill (taker/limit), stop/TP/time-stop, costuri, jurnal orb, `stats2.py` — t exact, p-valori, Holm,
  `data.py` — descărcare/cache compact, `run.py` — etape, `report.py` — registru + raport.
- Reutilizează fără modificări: `backtests.pb2.stats` (CI cluster-zi, MDE, purge/embargo), `backtests.pb3.sim.funding_r`, `features`.
- Teste: `tests/test_search.py` (anti-look-ahead pe fiecare ipoteză/timeframe, paritate de rezolvare cu PB6, reguli de motor, registru înghețat).
