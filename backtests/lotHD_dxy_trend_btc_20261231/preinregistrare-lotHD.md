# Lot HD — preînregistrare: trendul dolarului (DXY față de media de 200 de zile) → BTC 72h (31 dec. 2026)

Regulile sunt fixate aici și în cod (`lothd.py`, motorul sig2 din lotul ET) înainte de orice rulare cu semn.
Prima etapă e doar puterea, fără semn (`mde_HD.json`).

**Unitatea:** bani, % din notional, net, o singură intrare (motorul sig2).

## Verificarea registrului
- CN-H1/H2: DXY **și** randamentul pe 10 ani urcă/cad împreună 2 zile → BTC 48h — sărit fără putere.
- FY: yuanul; ET: yenul — respinse. **Trendul** DXY (spargerea mediei lungi) nu apare în niciun lot → idee nouă.

## Mecanismul și direcția (declarate dinainte)
- Dolar puternic = lichiditate globală mai strânsă; BTC e în general invers corelat cu DXY.
- Spargere în sus a mediei de 200 de zile → **SHORT BTC 72h**; spargere în jos → **LONG BTC 72h**.

## Date (gratuite)
- Yahoo, bare zilnice din 2017: `DX-Y.NYB` (închideri; `.cache/lotHD/`).
- BTCUSDT perpetual Binance (evkit), din sept. 2019.

## Regula
- MA(D) = media simplă a ultimelor 200 de închideri DXY, inclusiv D. dist(D) = DXY(D)/MA(D) − 1.
- **H1:** spargere în sus (dist(D) > 0 și dist(ziua anterioară) ≤ 0) → **SHORT BTC 72h**, pauză 3 zile.
- **H2:** spargere în jos (dist(D) < 0 și dist(ziua anterioară) ≥ 0) → **LONG BTC 72h**, pauză 3 zile.
- **H3:** regim permanent: o intrare la fiecare 3 zile, SHORT dacă dist(D) > 0, LONG dacă dist(D) ≤ 0, 72h
  (intrări distanțate ≥ 3 zile).
- Intrarea la D+1 01:00 UTC.

## Null-uri, criterii
- Null B: motorul sig2.
- Null C: H1/H2 — zile cu |dist| ≥ 2% (departe de medie), aceeași direcție; H3 — aceeași direcție în regimul opus,
  potrivite pe randamentul BTC din ziua D (contrastul de regim).
- Câștigător = toate cele 6 criterii sig2 (Holm m = 3), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE 72h ≤ 2% (deff 3, m = 3), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HD.json`)
| Ipoteză | Evenimente | σ 72h | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 spargere în sus → short | 31 | 4,38% | 4,41% | sărit, fără putere |
| H2 spargere în jos → long | 33 | 3,85% | 3,75% | sărit, fără putere |
| H3 regim permanent | 710 (361 short) | 5,26% | **1,11%** | **rulează** |

## Rezultat (`results_lotHD.json`, `run_HD.log`) — RESPINS
- H3, 72h: net **−0,10%** (p 0,62), brut +0,04%, cost 0,14%; față de null B −0,12% (p 0,56); față de null C
  +0,07% (p 0,74); câștig 49%; 4 din 7 ani pozitivi, dar 2021 −0,97%. 0 din 6 criterii. Contorul: +1.
