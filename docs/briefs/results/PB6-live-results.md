# PB6 live — rezultate integrare (brief `PB6-live-integration.md`)

## Rezumat

PB6 (Donchian 20/10 pe 4h + EMA200, stop 2×ATR) e integrat în lane-ul
exploratoriu v2: adaptor, resolver, jurnalizare orbă, porți forward. Detectorul
e `backtests.pb6.signals.detect` refolosit fără modificări de reguli. **Sizing 0,
zero alerte.** Paritatea live ↔ backtest e confirmată pe date reale și pe fixture.

## Metodă

- Cod: `playbooks.pb6_donchian`, `journal2.{make_pb6_row,resolve_pb6_row,pb6_position_open}`,
  `v2_scan._scan_pb6` + replay uscat, `measure.promotion_status`.
- Test uscat: `RUN_ONCE=1 python3 v2_scan.py` fără credențiale, 12 simboluri,
  bare 4h Binance spot (mirror `data-api.binance.vision`, `src=binance` pe toate
  12), 800 de bare/simbol, replay bară cu bară al funcțiilor LIVE pe ultimele 30 de
  zile (început 2026-11-14). Nimic trimis, nimic persistat.
- Paritate pe date reale: aceleași bare, `backtests.pb6.sim.process` (varianta
  `main`) vs replay-ul live, pe 30 și 120 de zile.

## Cifre

| Test uscat (30 zile, 12 simboluri) | Valoare |
|---|---|
| Breakout-uri detectate (rânduri jurnal) | 209 (≈209/lună) |
| Suprimate | 155 (`position_open` 114, `ema_filter` 46; rândurile pot avea 2 motive) |
| **Tranzacționate în jurnal (sizing 0)** | **54 (≈54/lună)** — așteptat din backtest ≈50/lună |
| Rezolvate / încă deschise | 49 / 5 |
| `max(sizingPct)` | 0,0 |
| Alerte trimise | 0 |

| Paritate live vs backtest (date reale) | 30 zile | 120 zile |
|---|---|---|
| Semnale (set identic de bare) | 209 = 209 | 790 = 790 |
| Diferențe de motive de suprimare | 0 | 0 |
| Trade-uri live / backtest | 54 / 54 | 201 / 201 |
| Ieșiri rezolvate comparate (tip + preț) | 49, toate identice | 196, toate identice |
| Max |ΔR net| | 4,8e-5 | 5,0e-5 (rotunjire la 4 zecimale) |

Ratele de 54/lună sunt pe o singură fereastră de 30 de zile; 201 trade-uri în
120 zile ≈ 50/lună.

## Limitări

- Fereastra uscată e scurtă (30 zile) — rata variază cu regimul de piață.
- Poarta de cost/stop minim se evaluează la semnal cu close ca proxy pentru entry
  (vezi `docs/playbooks/PB6-live.md`); 0 diferențe pe 790 de semnale.
- MEXC perp (`contract.mexc.com`) nu a fost necesar: toate cele 12 simboluri au
  venit din mirror-ul Binance spot; fallback-ul MEXC e cel al lanțului v1.
- Backtestul tratează `period_end` la capăt de date; în live nu există.

## Verdict față de cerințele brief-ului

- Paritate detector + replay vs backtest: **trecut** (teste + date reale).
- Anti-look-ahead (trunchiere): **trecut** (teste).
- Resolver (CHANNEL la open-ul următor, STOP câștigă, fundingR): **trecut** (teste).
- Jurnalizare cu motive pentru suprimate: **trecut**.
- Sizing 0, fără alerte PB6: **trecut** (testat cu posterior „candidat" seed-uit).
- n=30 / n=50: vezi `docs/playbooks/PB6-live.md` (pauză la P(edge>0)<0,6;
  candidat la n≥50, P≥0,90, expectancy>0 — sizing rămâne 0 până decide Mihai).
