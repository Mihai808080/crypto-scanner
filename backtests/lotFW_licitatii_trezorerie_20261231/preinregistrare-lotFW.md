# Preînregistrare — lot FW (31 dec. 2026): cererea la licitațiile Trezoreriei SUA → BTC/ETH — **SĂRIT (fără putere)**

Cod: `lotfw.py` (motorul `sig2` din lotul DU). Doar etapa fără semn a fost rulată.

## Verificare în registru
- Licitațiile Trezoreriei nu apar în registru. FS a folosit tot fiscaldata, dar alt set de date (soldul TGA).

## Sursă
- `api.fiscaldata.treasury.gov`, setul `auctions_query`: Note și Bond nominale (fără TIPS și FRN), 610 licitații din iunie 2019 până în octombrie 2026.

## Semnal
- Pentru fiecare licitație se calculează procentila raportului bid-to-cover față de ultimele 12 licitații cu același termen original. Redeschiderile intră la termenul lor: de exemplu, „9 ani 11 luni" contează ca 10 ani. Minimum 8 licitații în istoric.
- Corectura de grupare a fost făcută înainte de orice rulare cu semn; fără ea, redeschiderile formau serii separate și prea scurte.

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+1 01:00 UTC, primar 72h, răcire 2 zile)
- **H1:** licitație slabă (procentila ≤ 0,2) → **SHORT**.
- **H2:** licitație puternică (procentila ≥ 0,8) → **LONG**.

## MDE (`mde_FW.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) |
|---|---|---|---|
| H1 | 204 | 102 | 2,25% |
| H2 | 204 | 102 | 2,06% |

**Concluzie:** niciuna nu trece poarta de 2%. Lotul e **sărit, nenumărat**. Nu am rulat nimic cu semn.
