# PB2-backtest — rezultate

## Rezumat

**Verdict varianta principală: SUB-POWERED.** OOS agregat: n=21 trade-uri, expectancy net 0.330 R, CI95 cluster-robust pe zi [-0.461; 1.122] (12 zile-clustere). MDE: 503 trade-uri pentru a distinge +0,15R de 0 (σ=1.20R); la n=21 efectul minim detectabil e 0.734 R. Variante încercate: 3 (principala + 2 rafinări pre-declarate); verdictul oficial e al variantei principale, rafinările sunt raportate separat.

## Metodă

- Simboluri: BTCUSDT, ETHUSDT, SOLUSDT, DOGEUSDT (fixe). Perioadă evaluată: 2025-06-22 00:00 → 2026-12-13 10:00 UTC (+75 zile de încălzire înainte, nefolosite pentru semnale).
- Sursa barelor: mirror Binance spot `data-api.binance.vision` (taker-buy real ⇒ CVD real) pentru toate simbolurile; funding: istoric MEXC contract. Amprente date (sha256 scurt):
  - BTCUSDT: M15 7d45dd51162c96fc (58984 bare), 4h 3d5526e3235b8a9a, funding 1620 settle-uri
  - ETHUSDT: M15 eeede60a71165b13 (58984 bare), 4h 63092b18b051be72, funding 1620 settle-uri
  - SOLUSDT: M15 08657f696b08c7a8 (58984 bare), 4h 436de6f922c79914, funding 1620 settle-uri
  - DOGEUSDT: M15 e9d50283738ed4e0 (58984 bare), 4h e13f56963fe60274, funding 1620 settle-uri
- Comandă: `python3 -m backtests.pb2.run --stage mde` apoi `--stage oos` (vezi `backtests/pb2/README.md`).
- Reguli: brief §3 integral; interpretările alese (impuls, pullback, BOS vs CHoCH) sunt în docstring-ul `backtests/pb2/signals.py`. Parametri înghețați: k=3, Fib 0,618/0,786, EMA21, CVD 12 bare, TP1 1,5R (50%), TP2 pool/3R, time-stop 24 bare, poartă cost 0,25R.
- Costuri: fee 0,05%/leg, slippage 0,02%/leg fix (spread istoric indisponibil; același pentru toate simbolurile), funding real MEXC taxat pe settle-urile din (intrare, ieșire]. Poarta de cost folosește `features.cost_r(2·slip, fee, sl_pct)`.
- Walk-forward: 5 blocuri cronologice egale; blocul 1 = antrenare (doar estimarea σ pentru MDE — nimic nu se retunează), blocurile 2–5 = 4 fold-uri OOS. Purge: trade-urile care traversează o graniță sunt excluse; embargo 1 zi după fiecare graniță. Excluse în varianta principală: 0 purge, 0 embargo.

## MDE (calculat din blocul de antrenare, înainte de cifrele OOS)

n = ((z₀,₉₇₅ + z₀,₈₀) · σ / 0,15)², α=0,05 bilateral, putere 80%. Fișier înghețat: `PB2-mde.json`.

| variantă | n antrenare | σ (R) | sursă σ | trade-uri necesare (+0,15R) |
|---|---|---|---|---|
| main | 13 | 1.200 | fallback v1 (antrenare <30 trade-uri) | 503 |
| a_bos_only | 13 | 1.200 | fallback v1 (antrenare <30 trade-uri) | 503 |
| b_cvd6 | 14 | 1.200 | fallback v1 (antrenare <30 trade-uri) | 503 |

Reguli de verdict (scrise înainte de rezultate): SUB-POWERED dacă n_OOS < max(100, trade-uri necesare); altfel ACCEPTAT dacă expectancy>0 ȘI CI95_jos>0 ȘI expectancy > MDE_R(n_OOS)=(z₀,₉₇₅+z₀,₈₀)·σ/√n; altfel RESPINS.

## Cifre OOS

### Varianta principală — agregat și per fold

| set | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| OOS agregat | 21 | 0.330 | [-0.461; 1.122] | 2.00 | 61.9% | 4.48 |
| fold 1 (2025-10-07 → 2026-01-23) | 0 | — | [—; —] | — | — | 0.00 |
| fold 2 (2026-01-23 → 2026-05-11) | 7 | 0.226 | [-1.997; 2.450] | 1.51 | 57.1% | 2.03 |
| fold 3 (2026-05-11 → 2026-08-27) | 4 | -0.462 | [-3.903; 2.979] | 0.13 | 50.0% | 2.12 |
| fold 4 (2026-08-27 → 2026-12-13) | 10 | 0.720 | [-0.507; 1.948] | 5.21 | 70.0% | 1.05 |

### Per simbol (OOS agregat, varianta principală)

| simbol | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| BTCUSDT | 7 | 0.379 | [-0.677; 1.435] | 2.29 | 71.4% | 2.06 |
| ETHUSDT | 1 | 2.204 | [—; —] | ∞ | 100.0% | 0.00 |
| SOLUSDT | 6 | -0.008 | [-1.363; 1.347] | 0.98 | 50.0% | 2.07 |
| DOGEUSDT | 7 | 0.304 | [-0.728; 1.336] | 2.25 | 57.1% | 1.05 |

### Variante (fiecare raportată separat; total variante încercate: 3)

| variantă | n | expectancy R net | CI95 cluster-zi | PF | win | maxDD (R) |
|---|---|---|---|---|---|---|
| main: BOS+CHoCH, CVD 12 bare (varianta principală) | 21 | 0.330 | [-0.461; 1.122] | 2.00 | 61.9% | 4.48 |
| a_bos_only: (a) doar BOS, CVD 12 bare | 16 | -0.084 | [-0.664; 0.496] | 0.74 | 37.5% | 3.80 |
| b_cvd6: (b) BOS+CHoCH, CVD 6 bare | 21 | 0.298 | [-0.509; 1.105] | 1.82 | 61.9% | 4.12 |

| variantă | verdict | poarta 1 | poarta 2 | poarta 3 (n≥100) | MDE_R(n) |
|---|---|---|---|---|---|
| main | SUB-POWERED | eșuează | eșuează | eșuează | 0.734 |
| a_bos_only | SUB-POWERED | eșuează | eșuează | eșuează | 0.840 |
| b_cvd6 | SUB-POWERED | eșuează | eșuează | eșuează | 0.734 |

## Suprimări (jurnal orb complet — vezi `PB2-signal-log.csv`)

Motivele nu sunt exclusive (un semnal poate avea mai multe). Numărate pe semnalele din fereastra OOS.

| variantă | semnale | tranzacționate | regime | cvd_missing | cvd_contra | cost | open_trade | invalid_risk | no_entry_bar | unresolved_end |
|---|---|---|---|---|---|---|---|---|---|---|
| main | 31 | 21 | 3 | 0 | 6 | 0 | 2 | 0 | 0 | 0 |
| a_bos_only | 19 | 16 | 0 | 0 | 1 | 0 | 2 | 0 | 0 | 0 |
| b_cvd6 | 31 | 21 | 3 | 0 | 6 | 0 | 2 | 0 | 0 | 0 |

## Costuri (medie per trade OOS, în R; varianta principală)

| R brut | fees | slippage | funding | R net |
|---|---|---|---|---|
| 0.391 | −0.043 | −0.017 | -0.000 | 0.330 |

σ observat al R net OOS: 1.14 (față de σ=1,20 folosit pentru MDE).

Trade-uri cu funding estimat (nu real): 0 din 21.

## Limitări și fapte verificate

**Fapte verificate (în această rulare):**
- Descărcarea s-a făcut în etapa `mde`; nicio eroare 403/451/timeout de la Binance mirror sau MEXC (contract kline + funding). În sesiunea de execuție, hosturile erau inițial refuzate de proxy-ul sandbox-ului (403 al proxy-ului, nu al burselor) și au fost permise printr-un mediu dedicat.
- Paritate close spot (Binance) vs perp (MEXC), ultimele 30 de zile, M15:
  - BTCUSDT: n=2880, mediană 4.6 bps, p95 6.2 bps, max 25.9 bps
  - ETHUSDT: n=2880, mediană 4.7 bps, p95 6.4 bps, max 25.9 bps
  - SOLUSDT: n=2880, mediană 5.6 bps, p95 9.6 bps, max 21.2 bps
  - DOGEUSDT: n=2880, mediană 6.1 bps, p95 10.2 bps, max 23.9 bps

**Presupuneri / limitări:**
- Execuția e simulată pe bare spot Binance, nu pe cartea de ordine a perpului MEXC; paritatea e măsurată doar pe ultimele 30 de zile.
- Slippage 0,02%/leg e fix, nu spread istoric; stopurile strânse (sl_pct mic) sunt cele mai sensibile.
- Un singur trade deschis per simbol; simbolurile se însumează în R fără model de portofoliu (corelația BTC/ETH/SOL/DOGE nu e modelată; clusterele pe zi o acoperă parțial).
- Impulsul/pullback-ul nu au expirare în timp (brief-ul nu definește una); stopul poate fi larg pe setup-uri vechi — poarta de cost taie doar stopurile prea strânse.
- Nivelurile de lichiditate se calculează pe o fereastră de 400 bare M15 (cauzal), nu pe tot trecutul.
- Funding la ieșire ancorat la închiderea barei de ieșire. `journal2.py` nu a fost modificat.

## Verdict față de porți (varianta principală)

1. expectancy>0 și CI95 cluster-zi jos>0: **EȘUAT** (media 0.330, CI jos -0.461)
2. efect observat > MDE: **EȘUAT** (MDE_R la n=21: 0.734; trade-uri necesare pentru +0,15R: 503)
3. n ≥ 100 trade-uri OOS: **EȘUAT** (n=21)

**Verdict final: SUB-POWERED.**

