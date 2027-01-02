# Preînregistrare lot IN — lățimea extremă a pieței (% din top 50 peste media de 200 de zile) → coș egal ponderat 72h (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3, lista a zecea).** Când aproape toate monedele mari sunt peste (sau sub) media lor de 200 de zile, piața e în extrem: continuă sau se întoarce în următoarele 72h.

**Registru.** Nu e duplicat: CL = lățimea pe termen scurt (peste SMA20) **combinată** cu schimbarea dominanței, pereche BTC/altcoins 48h; N1 = lățimea (EMA50) ca filtru pentru M1; HT = „altcoin season” (altcoins care bat BTC pe 90 de zile), pereche; EB = stablecoin pe rețele (altă temă). Lățimea pe 200 de zile, singură, pe coșul direct, nu a fost testată.

**Date.** Perpetuele Binance din cache-ul CL (`compact.json`: deschiderile de la 00:00 și 06:00, volum, funding), cu delistate.

**Semnal.** Coșul (D) = top 50 monede (BTC inclus) după mediana volumului zilnic pe D−29..D, minimum 10 mil. $, fără stablecoin-uri și active non-cripto (listele CL). B(D) = proporția din coș cu închiderea zilei D (open D+1 00:00) peste media celor 200 de închideri zilnice D−199..D (doar monedele cu toate cele 200 de valori; ziua e validă cu ≥ 30 de monede). p(D) = percentila lui B(D) față de cele 365 de zile calendaristice anterioare (minimum 250 de valori).

**Tranzacția.** Coșul zilei D, egal ponderat, intrare D+1 06:00 UTC (structura datelor CL), ieșire după 72h; cost 2×(comision + alunecare) pe fiecare monedă, funding inclus; monedele fără preț la ieșire se scot (minimum 30). Pauză 3 zile. De la 2020-06-01 la 2026-12-01 − 8 zile.

| Ipoteză | Eveniment | Coș | Orizont |
|---|---|---|---|
| H1 | p ≥ 0,90 (lățime extrem de mare) | LONG (continuare) | 72h |
| H2 | p ≥ 0,90 | SHORT (supraîncălzire) | 72h |
| H3 | p ≤ 0,10 (lățime extrem de mică) | SHORT (continuare) | 72h |
| H4 | p ≤ 0,10 | LONG (capitulare) | 72h |

m_lot = 4, M_CUM = 500. **Poarta de putere:** MDE (deff 3, Holm m = 4) ≤ 2% la 72h; altfel sărit, nenumărat. Rezultate în bani pe riscul total; criteriile (toate 6) ca la CL; null B = zile aleatoare din același an, BTC de aceeași parte a EMA200; null C = zile cu 0,3 ≤ p ≤ 0,7.
