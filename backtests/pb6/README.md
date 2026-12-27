# Backtest PB6 — Donchian HTF breakout cu filtru EMA200

> **ARHIVAT / RETRAS (decizia lui Mihai, 2026-12-25, PR #48):** lane-urile PB6/PB6X oprite complet — verdictul în
> [`docs/INDEX.md`](../../docs/INDEX.md). Comanda de backtest nu mai
> pornește: import circular `backtests/pb3/sim.py` → `journal2.py` →
> `backtests/search/engine.py` → `backtests/pb3/sim.py`. Nereparat la
> cererea lui Mihai. Codul rămâne în repo: scannerul live folosește
> fișiere din `backtests/pb3` și `backtests/pb6`.


Brief: `docs/briefs/PB6-backtest.md`. Rezultate: `docs/briefs/results/PB6-backtest-results.md`.

## Rulare (o singură comandă per etapă)

```bash
# 1) descarcă datele (cache), simulează DOAR antrenarea pe seria TĂIATĂ la granița antrenare/OOS,
#    scrie PB6-mde.json (σ, n necesar, proiecție OOS) — de comis ÎNAINTE de cifrele OOS
python3 -m backtests.pb6.run --stage mde
# 2) OOS + raport + jurnal de semnale (refuză fără PB6-mde.json; verifică amprenta datelor și
#    reproduce n de antrenare din MDE)
python3 -m backtests.pb6.run --stage oos
# rulare uscată fără rețea:
python3 -m backtests.pb6.run --synthetic
```

Rețea: `data-api.binance.vision` (bare 4h; M15 doar ultimele 30 de zile, pentru paritate) și
`contract.mexc.com` (funding real, paritate, fallback bare). Fără credențiale. Cache în
`backtests/pb6/.cache/` (ignorat de git). Etapa `oos` citește `end_ms` din `PB6-mde.json`
(aceeași perioadă și aceleași date înghețate).

## Module

- `data.py` — bare 4h (mirror + fallback MEXC), funding MEXC, paritate 30 de zile; serie tăiată strict la `end_ms`;
  încălzire 100 de zile (≈600 bare 4h; brief cere ≥220).
- `signals.py` — canale Donchian (fără bara curentă), EMA200 + ATR(14) cauzale, detector brut de breakout,
  condiția de ieșire pe canalul invers.
- `sim.py` — poziție unică per simbol, porți (`ema_filter`, `position_open`, `stop_too_tight`, `cost`,
  `no_entry_bar`), rezolvare (stop 2×ATR intrabar câștigă; ieșire pe canal la open-ul următor; `period_end`),
  jurnal orb.
- `report.py`, `run.py` — raport (inclusiv distribuția R, top-5/best-worst, concentrare) și CLI (statistici,
  formula MDE și purge/embargo reutilizate din PB2/PB3 fără modificări).

Variante: `main` (20/10 + EMA200), `a_noema` (fără filtru), `b_55_20` (canale 55/20 + EMA200).
Contor cumulativ în proiect: PB2–PB6 câte 3 = 15.
