# Lot BN — preînregistrare: șocul de volum, „prima de volum mare” (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea
Pe acțiuni s-a documentat „prima de volum mare” (Gervais, Kaniel și Mingelgrin, 2001): titlurile cu volum
anormal de mare într-o zi, **indiferent de direcția prețului**, au randamente mai bune în perioada următoare,
pentru că primesc mai multă atenție. Cele cu volum secat au randamente mai slabe.

Programul a folosit volumul doar ca pondere între burse (BC, BF, BI) sau în combinație cu prețul (V, J). Șocul de
volum propriu, cu controlul randamentului din aceeași zi, nu s-a testat.

## Semnalul (fără privire în viitor)
- x(i,D) = log(volumul quote al perpetuei Binance în ziua D), doar zile complete de 24 de bare.
- y = x − mediana zilei (≥ 20 de monede). z = (y − media pe cele 30 de zile anterioare) / abatere (≥ 20 valide).
- **H1:** z ≥ 2,5 → **LONG**. **H2:** z ≤ −2,5 → **SHORT**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h sunt descriptive. Pauză de 3 zile.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200, același sens.
- **Null C (același randament, volum normal):** zile din aceeași monedă cu |z| < 1 și randament apropiat în
  ziua D. Separă volumul de mișcarea prețului.
- Criteriul de câștigător are cele 6 condiții obișnuite (Holm pe 2 în lot, null B p95, diferențe față de B și C
  cu p < 0,05, ani 2/3, fără primele 5% > 0).
- Contorul cumulat e **180** (conservator, după BJ = 178).

## Puterea testului
MDE 72h (deff 3, lot) se calculează doar din numărători și dispersie nesemnată. **O ipoteză se rulează doar dacă
MDE ≤ 2%.**

## Etapa MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn: CU PUTERE
- 612 monede, 7.241 de evenimente.
- **H1 (LONG):** 6.104 evenimente în 1.955 de zile-cluster, σ 72h 18,2%, **MDE 1,25%**, deci se rulează.
- **H2 (SHORT):** 1.137 de evenimente în 524 de zile-cluster, σ 72h 9,7%, **MDE 1,54%**, deci se rulează.
