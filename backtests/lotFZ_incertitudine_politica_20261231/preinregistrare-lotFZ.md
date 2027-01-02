# Preînregistrare — lot FZ (31 dec. 2026): incertitudinea politicii economice (EPU) → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotfz.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Nici „incertitudine", nici „EPU", nici „policy uncertainty" nu apar în registru. Nu e duplicat.
- Cel mai apropiat e FR (tonul știrilor despre bitcoin, GDELT). Acela măsoară sentimentul despre crypto, nu incertitudinea economică generală.

## Sursă și literatură
- Indicele zilnic EPU pentru SUA (Baker, Bloom & Davis, `policyuncertainty.com`, `All_Daily_Policy_Data.csv`), gratuit, din 1985.
- Indicele numără articolele din presă despre incertitudinea politicii economice. Valoarea pentru ziua D apare a doua zi.
- Demir, Gozgor, Lau & Vigne (2018, *Finance Research Letters*): EPU are putere predictivă asupra randamentelor bitcoin. Asocierea medie cu creșterea EPU e negativă.

## Semnal
- E7(D) = media EPU pe zilele D−6 … D.
- Procentila lui E7 față de cele 90 de zile anterioare (minimum 60).

## Ipoteze (BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, răcire 3 zile, iunie 2020 – noiembrie 2026)
- **H1:** p ≥ 0,9 (vârf de incertitudine) → **SHORT**.
- **H2:** p ≤ 0,1 (incertitudine minimă) → **LONG**.
- **Intrare** la D+2 00:00 UTC, după publicarea indicelui pentru ziua D.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile cu p între 0,4 și 0,6, potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = 2) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FZ.json`)
| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 258 | 129 | 1,995% | 1,55% |
| H2 | 320 | 160 | 1,97% | 1,53% |

Ambele trec poarta, H1 la limită → contor +2.
