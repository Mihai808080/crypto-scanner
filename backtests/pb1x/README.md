# Backtest PB1X — extinderea SFP pe 12 monede, long și short

> **Nu a trecut testele** (notat 2026-12-27): PB1X nu a trecut testele (13 dec. 2026, PR #17: niciun simbol acceptat, −0,547R pe univers; alertele SFP oprite 14 dec., PR #19). Fără decizie de abandon a lui Mihai găsită în repo — formularea corectată 2026-12-27.
> Verdictul în [`docs/INDEX.md`](../../docs/INDEX.md). Comanda de
> backtest nu mai pornește: import circular `backtests/pb3/sim.py` →
> `journal2.py` → `backtests/search/engine.py` → `backtests/pb3/sim.py`.
> Nereparat la cererea lui Mihai. Codul rămâne în repo: scannerul live
> folosește fișiere din `backtests/pb3` și `backtests/pb6`.


Brief: `docs/briefs/PB1X-backtest.md` (pre-înregistrare: `docs/playbooks/PB1X.md`).
Rezultate: `docs/briefs/results/PB1X-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), calculează pașii ROUND_STEP din primele 30 de zile, simulează DOAR
#    antrenarea pe seria TĂIATĂ la granița antrenare/OOS, scrie PB1X-mde.json (σ, n necesar, proiecție)
#    — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb1x.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB1X-mde.json; verifică amprenta datelor, pașii ROUND_STEP
#    și reproduce n de antrenare per simbol)
python3 -m backtests.pb1x.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb1x.run --synthetic
```

Rețea: `data-api.binance.vision` (M5 cu taker-buy real) și `contract.mexc.com` (funding real, paritate,
fallback bare). Fără credențiale. Cache în `backtests/pb1x/.cache/` (ignorat de git). Etapa `oos` citește
`end_ms` din `PB1X-mde.json` (aceeași perioadă și aceleași date înghețate).

## Module

- `data.py` — bare M5 (mirror + fallback MEXC cu CVD proxy declarat), funding MEXC, paritate 30 de zile, cache gz.
- `signals.py` — regula ROUND_STEP, gradare funding cauzală (≥91 de settle-uri reale anterioare, altfel B +
  `funding_missing`), apelul detectorului `sfp.detect_sfp` NESCHIMBAT pe fereastră glisantă de 700 bare
  (adaptare de performanță, echivalență verificată în `tests/test_pb1x.py`).
- `sim.py` — porți (`stop_too_tight`, `position_open`, `grade_b`, `unresolved_end`), rezolvare prin
  `journal2.resolve_sfp_row` (neatins), costuri și funding (`backtests.pb3.sim.funding_r`), jurnal orb.
- `report.py`, `run.py` — raport (per simbol, long/short, replicare DOGE/SOL, grad A/B, costuri, suprimări) și CLI;
  statisticile (CI cluster-zi, MDE, purge/embargo) sunt reutilizate din `backtests/pb2/stats.py` fără modificări.

Variante: `main`, `a_gradeA` (doar grad A), `b_doge_sol` (doar DOGE+SOL). Contor cumulativ: 21.
`sfp.py` și `journal2.py` nu sunt modificate.
