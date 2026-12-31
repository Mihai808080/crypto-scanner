# Preînregistrare — lot FP (31 dec. 2026): socurile KOSPI și ale petrolului → BTC/ETH (idee proprie, surse noi)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfp.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Nou. În registru apar doar alte active:
  - FH: acțiunile COIN și NVDA;
  - ET: yenul și HYG;
  - DU: aurul;
  - CN: DXY și randamentul la 10 ani, sărit.
- Bursa coreeană și petrolul nu au fost testate.

## Date
- Yahoo chart, zilnic, din 2018 pentru fereastra de 252 de zile.
- KOSPI (`^KS11`), datat în ora Seulului. Petrolul WTI (`CL=F`), datat în ora New Yorkului.
- **Soc:** |r(D)| ≥ percentila 80 din |r| pe cele 252 de zile de tranzacționare anterioare (minimum 120).

## Ipoteze (BTCUSDT + ETHUSDT, primar 24h, 72h descriptiv, răcire 1 zi, iunie 2020 – noiembrie 2026)
- **H1:** soc KOSPI → BTC și ETH **în aceeași direcție**. Intrare la D 07:00 UTC, după închiderea de la 06:30 UTC. Logica: retailul coreean mută și crypto.
- **H2:** soc în sus al petrolului → **SHORT** (teamă de inflație și dobânzi).
- **H3:** soc în jos al petrolului → **LONG**.
- Intrarea la H2 și H3: la închiderea bursei americane + 1h, ca în lotul FH.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile calme (p < 0,5) cu același semn al mișcării, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 3) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 24h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FP.json`)
| Ipoteză | Zile de soc | Evenimente (BTC + ETH) | MDE 24h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 364 | 718 | 0,76% | 0,60% |
| H2 | ~162 | 324 | 1,01% | 0,79% |
| H3 | ~160 | 320 | 1,07% | 0,83% |

Toate trec poarta → contor 375 → 378.
