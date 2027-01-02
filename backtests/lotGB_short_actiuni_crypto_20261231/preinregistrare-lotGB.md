# Preînregistrare — lot GB (31 dec. 2026): vânzările în lipsă pe acțiunile crypto (FINRA) → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgb.py` (motorul `sig2` din lotul DU) și `fetch_finra.py` (descărcare lentă, ~1 cerere pe secundă).

## Verificare în registru
- FINRA, vânzările în lipsă (short volume) și short interest nu apar în registru. Nu e duplicat.
- FH a testat altceva: randamentul COIN ca indicator înaintea coșului crypto (lead-lag), nu presiunea short.

## Sursă și literatură
- FINRA Reg SHO, fișierele zilnice CNMS (`cdn.finra.org`), gratuite: volumul vândut în lipsă și volumul total pe fiecare acțiune.
- Am descărcat 1.758 de zile de bursă (decembrie 2019 – noiembrie 2026) și am păstrat doar acțiunile legate de crypto.
- Diether, Lee & Werner (2009): un volum short zilnic mare anticipează randamente mai mici, fiindcă vânzătorii în lipsă sunt informați.

## Semnal
- **Coș fix:** COIN (din aprilie 2021), MSTR, MARA, RIOT. Ales înainte de date: cele mai mari acțiuni crypto cu istoric lung.
- Pentru fiecare acțiune: SR(D) = volum short / volum total, procentila față de propriile 252 de zile de tranzacționare anterioare (minimum 120).
- I(D) = media procentilelor (minimum 3 acțiuni).
- p(D) = procentila lui I față de cele 252 de zile anterioare (minimum 200).
- Ziua D este ziua de bursă din SUA. Fișierul apare seara, pe la 18:00 ET.

## Ipoteze (BTCUSDT + ETHUSDT, intrare D+1 01:00 UTC, primar 72h, 24h descriptiv, răcire 2 zile)
- **H1:** p ≥ 0,9 (presiune short mare pe acțiunile crypto) → **SHORT**.
- **H2:** p ≤ 0,1 (presiune short mică) → **LONG**.
- Perioada efectivă: 2021 – noiembrie 2026, din cauza ferestrelor de încălzire.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_GB.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 228 | 114 | 2,23% | 1,75% |
| H2 | 266 | 133 | 1,54% | 1,17% |

- **H1** nu trece poarta, deci e **sărită, nenumărată**.
- **H2** trece poarta → contor +1. Rulez doar H2 (m = 1 în lot).
