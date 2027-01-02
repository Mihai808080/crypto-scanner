# Preînregistrare — lot FM (31 dec. 2026): vremea din Seul și New York → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfm.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Nou: nicio ipoteză din registru nu folosește vremea.
- Faza lunii (calendar 28 dec., „efectul lunar V2", mort pe 2020–23) e altă variabilă și n-o refac (duplicat).

## Ipoteza de fond
Efectul de dispoziție: zilele înnorate scad apetitul pentru risc, zilele senine îl cresc (Hirshleifer–Shumway, 2003, pe acțiuni). Seul reprezintă retailul coreean, New York pe cel american.

## Date
- Open-Meteo archive, gratuit și fără cheie: `cloud_cover_mean` zilnic, în ora locală, 2020-01-01 → 2026-11-30 (2.526 de zile, fără lipsuri).
- Desezonalizare: procentila zilei D față de cele 30 de zile anterioare (minimum 25).

## Ipoteze (BTCUSDT + ETHUSDT, primar 24h, 72h descriptiv, răcire 1 zi)
- **H1:** Seul înnorat (p ≥ 0,8) → SHORT, intrare la D 15:00 UTC (miezul nopții în Seul, după ziua D).
- **H2:** Seul senin (p ≤ 0,2) → LONG, aceeași intrare.
- **H3:** New York înnorat (p ≥ 0,8) → SHORT, intrare la D+1 05:00 UTC (după ziua locală D).
- **H4:** New York senin (p ≤ 0,2) → LONG, aceeași intrare.
- Perioada: iunie 2020 – noiembrie 2026. Costuri: comision, slippage și funding real.

## Testare
- **Null B:** zile aleatoare, din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 4) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 24h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FM.json`)
| Ipoteză | Evenimente | Zile-cluster | MDE 24h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 1.032 | 516 | 0,59% | 0,45% |
| H2 | 1.130 | 565 | 0,54% | 0,42% |
| H3 | 1.050 | 525 | 0,58% | 0,45% |
| H4 | 1.116 | 558 | 0,62% | 0,48% |

Toate trec poarta → contor 366 → 370. Urmează rularea cu semn, fără nicio altă schimbare.
