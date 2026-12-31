# Preînregistrare — lot FT (31 dec. 2026): furtunile geomagnetice → BTC/ETH (idee proprie, sursă nouă)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotft.py` (motorul `sig2` din lotul DU).

## Verificare în registru
- Nici „geomagnetic", nici „Kp", nici „activitate solară" nu apar în registru. Nu e duplicat.
- Cea mai apropiată temă este vremea (FM/FN: nori în Seul și New York), dar aceea e altă variabilă, cu alt canal.

## Sursă și literatură
- Indicele Kp de la GFZ Potsdam (`kp.gfz.de`, fișierul `Kp_ap_Ap_SN_F107_since_1932.txt`), gratuit, cu valori la 3 ore din 1932 încoace.
- Kp este publicat aproape în timp real (nowcast), deci maximul zilei D se cunoaște la sfârșitul zilei D.
- Krivelyova & Robotti (2003): după furtunile geomagnetice, randamentele bursiere sunt mai mici. Canalul propus: dispoziție proastă, deci aversiune mai mare la risc.

## Semnal
K(D) = maximul celor 8 valori Kp trihorare din ziua UTC D.

## Ipoteze (BTCUSDT + ETHUSDT, primar 72h, 24h descriptiv, răcire 3 zile, iunie 2020 – noiembrie 2026)
- **H1:** K ≥ 5 (furtună G1 sau mai mare) → **SHORT**.
- **H2:** K ≥ 6 (furtună G2 sau mai mare) → **SHORT**.
- **Intrare** la D+1 01:00 UTC.

## Testare
- **Null B:** zile aleatoare din același an, la peste 14 zile distanță, de aceeași parte a EMA200.
- **Null C:** zile liniștite (K ≤ 3), potrivite pe randamentul monedei din ziua D.
- **Holm:** în lot (m = numărul de ipoteze care trec poarta) și cumulat (M_CUM = 400). Câștigător = toate cele 6 criterii ale motorului.
- **Contor:** +1 pentru fiecare ipoteză care trece poarta de putere (MDE 72h ≤ 2%, deff 3).

## MDE (etapa fără semn, `mde_FT.json`)
| Ipoteză | Evenimente (BTC + ETH) | Zile-cluster | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|
| H1 | 308 | 154 | 1,94% | 1,53% |
| H2 | 114 | 57 | 2,28% | 1,78% |

- **H1** trece poarta → contor 381 → 382 (dacă FR nu s-a rulat înainte; altfel +1 față de contorul de atunci).
- **H2** nu trece poarta, deci e **sărită, nenumărată**. Rulez doar H1 (m = 1 în lot).
