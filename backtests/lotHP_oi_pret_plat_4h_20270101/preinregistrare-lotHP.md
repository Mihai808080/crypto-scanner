# Lot HP — preînregistrare: salt de open interest pe 4h cu prețul plat → breakout sau fade 24h (BTC, ETH, SOL) (1 ian. 2027)

Ideea 2 a lui Mihai din 1 ian. (noaptea). Regulile sunt fixate aici și în cod (`lothp.py`, motorul orar `sigh.py` din lotul HO)
înainte de orice rulare cu semn. Prima etapă e doar puterea (`mde_HP.json`).

**Unitatea:** bani, % din notional, perpetuele BTCUSDT, ETHUSDT, SOLUSDT Binance, net de comision, slippage și funding real,
o singură intrare, pauză 24h pe monedă (fără suprapunere).

## Verificarea registrului (înainte de MDE)
- **FC** = cadranele preț × OI pe **7 zile** (transversal, 447 de monede); **EW** = OI pe 7 zile + funding; **EX** = migrarea OI
  între burse; **FB** = OI / volum; **S/AA** = OI pe 5m la lichidări / impuls cu OI în creștere (prețul se mișcă).
- **CQ** avea „divergența OI pe 4h" (OI contra prețului, la swing-uri), sărită fără putere.
- În runda exploratorie „ochi noi" (22 dec., fără preînregistrare, date scurte), „OI bani noi 4h" a ieșit negativ; nu e un test
  din contor.
- Aici evenimentul e **OI în salt cu prețul plat** (poziționare fără mișcare), direcția luată din fluxul taker al ferestrei.
  Nu e duplicat; se numără.

## Date
- OI: arhiva publică Binance `metrics` (5 min), ultima valoare din fiecare oră, 1 dec. 2021 – 30 nov. 2026 (cache lotCQ).
  `sum_open_interest_value` e în dolari; se împarte la închiderea barei → OI în monede (ca variația prețului să nu umfle OI-ul).
- Prețul și fluxul taker: barele orare Binance (evkit).

## Regula (pragurile pe percentile, fixate acum)
- La sfârșitul fiecărei bare t: dOI = OI(t)/OI(t−4h) − 1; m = |close(t)/close(t−4h) − 1|.
- pO, pM = percentilele lui dOI și m față de cele 720 de ore anterioare (≥ 500), fără t.
- **Eveniment:** pO ≥ 0,90 (OI crește puternic) **și** pM ≤ 0,30 (prețul aproape nemișcat).
- **Sensul poziționării:** semnul (Σ taker_buy_quote / Σ quote_vol − 0,5) pe cele 4 bare ale ferestrei (cine a deschis agresiv).
- **H1 breakout:** tranzacție în sensul poziționării, **24h**. **H2 fade:** tranzacție contra poziționării, **24h**.
- Intrarea la open-ul barei următoare. Fereastra: 1 ian. 2022 – 29 nov. 2026 (după 30 de zile de istoric OI).
- 4h e raportat descriptiv, nu e ipoteză.

## Null-uri, criterii
- Null B: ore din același an, aceeași parte a EMA200 orare, > 3 zile distanță, același sens. Null C: ore cu OI normal
  (0,3 ≤ pO ≤ 0,7) și aceeași mișcare pe 4h (banda motorului).
- Câștigător = cele 6 criterii sig2 (Holm m = 2 în lot), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere
MDE 24h ≤ 2% (deff 3, m = 2), nesemnat. Ce nu trece se sare și nu se numără.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HP.json`)
| Ipoteză | Evenimente (BTC / ETH / SOL) | zile-cluster | σ 24h | MDE deff 3 (m = 2) | Decizie |
|---|---|---|---|---|---|
| H1 breakout 24h | 1.348 (432 / 450 / 466) | 981 | 4,19% | **0,61%** | **rulează** |
| H2 fade 24h | 1.348 (aceleași) | 981 | 4,19% | **0,61%** | **rulează** |

Ambele rulează. Contorul urcă cu 2.

## Rezultat (etapa cu semn, `results_lotHP.json`, `run_HP.log`): RESPINS pe ambele
- **H1 breakout 24h:** −0,05% net pe tranzacție (p 0,67), brut +0,09%; nu bate null B (pct 0,81) / null C; 2 din 5 ani pozitivi.
- **H2 fade 24h:** −0,23% (p 0,05), brut −0,09%.
- Brutul e practic zero în ambele sensuri (și la 4h, descriptiv: +0,01% / −0,01%): saltul de OI cu prețul plat nu spune încotro
  pleacă prețul, nici după fluxul taker. Costul de 0,14% face ambele variante negative.
