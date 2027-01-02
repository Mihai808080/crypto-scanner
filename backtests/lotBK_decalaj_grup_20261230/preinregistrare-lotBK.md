# Lot BK — preînregistrare: decalajul față de grupul de monede corelate (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## Ideea (nouă în program)
Arbitrajul statistic clasic pe acțiuni: o acțiune care rămâne în urma grupului ei într-o zi tinde să recupereze.
Aici grupul fiecărei monede e format din **cele 10 monede cele mai corelate cu ea**, estimate doar din trecut.
Programul a testat lead-lag-ul pe beta, dar acolo reperul era BTC. Un grup propriu, ales după corelație, nu s-a
testat niciodată.

## Date și semnal (fără privire în viitor)
- Randamentul zilnic r(i,D) se calculează între open-ul de la 00:00 UTC din ziua D și cel din ziua D+1, pe
  perpetuele Binance (cache-ul 1h existent). Universul e A ∪ seif.
- **Grupul** se recalculează în fiecare luni, doar din cele 90 de zile anterioare: cele 10 monede cu cea mai mare
  corelație a randamentelor zilnice. Se cer ≥ 60 de zile comune.
- **Decalajul** g(i,D) = media randamentelor grupului în ziua D − r(i,D). Se cer ≥ 7 membri cu date în ziua D.
- z = (g − media pe cele 60 de zile anterioare) / abaterea lor (≥ 40 de zile valide).
- **H1:** z ≥ 2,5 (grupul a urcat, moneda a rămas în urmă) → **LONG**.
- **H2:** z ≤ −2,5 (moneda a urcat peste grup) → **SHORT**.
- Intrarea e la open-ul barei 1h de la D+1 01:00 UTC. **Ieșirea e după 72h (primar)**; 24h și 168h sunt
  descriptive. Pauză de 3 zile pe monedă și ipoteză.
- Lichiditate ≥ 10 mil. USDT/zi (evkit), fereastra 1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 72h). Holm pe 2 în lot. Contorul cumulat e **173** (după BJ = 171).

## Null-uri
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h,
  același sens.
- **Null C (același randament propriu, decalaj normal):** până la 20 de zile din aceeași monedă cu |z| < 1 și
  r(i,D) apropiat (± max(1%, 25%)), cu același sens. Separă efectul decalajului de simpla revenire după o zi
  mare a monedei.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media > 0.
2. Bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

Holm cumulat (173) se raportează separat.

## Puterea testului
MDE la 72h (deff 3, lot), doar din numărători și dispersie nesemnată, înainte de rularea cu semn. **O ipoteză se
rulează doar dacă MDE ≤ 2%.**

## Limitări
- O singură direcție, doar moneda, fără acoperire pe grup. Testul e mai sever decât arbitrajul clasic pe perechi,
  dar e executabil cu o singură intrare.
- Corelațiile pe 90 de zile se schimbă. Doar perpetuele vii azi.

## Etapa MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn
- 613 monede, 526.462 zile-monedă cu z, 6.500 de evenimente.
- **H1 (LONG, recuperare):** 1.851 de evenimente în 773 de zile-cluster, σ 72h 17,3%, **MDE 2,15% > 2%**, deci
  **sărit, nerulat cu semn**.
- **H2 (SHORT, moneda peste grup):** 4.649 de evenimente în 1.735 de zile-cluster, σ 72h 17,9%,
  **MDE 1,40% ≤ 2%**, deci **se rulează doar H2**.
- Holm în lot rămâne pe m = 2 (prag 0,025, conservator). Contorul cumulat 173 e păstrat (conservator; real
  +1 pentru BK).
