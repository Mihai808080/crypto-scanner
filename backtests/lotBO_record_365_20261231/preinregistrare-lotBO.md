# Lot BO — preînregistrare: primul record pe 365 de zile (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea
Pe acțiuni, titlurile care ating maximul pe 52 de săptămâni continuă să urce (George și Hwang, 2004). Explicația
propusă e ancorarea: investitorii vând prea devreme la un reper vizibil. Simetric, minimele pe un an continuă să
scadă. Programul a testat numere rotunde, figuri clasice, ORB și inversarea după zile extreme, dar **nu** recordul
pe un an.

## Semnalul (fără privire în viitor)
- Închiderea zilnică c(D) e open-ul de la 00:00 UTC din ziua D+1 al perpetuei Binance. Se cere un istoric continuu
  de ~365 de zile.
- **H1:** c(D) > maximul închiderilor din cele 365 de zile anterioare și niciun maxim nou în ultimele 30 de zile
  → **LONG**.
- **H2:** c(D) < minimul pe 365 de zile, cu aceeași condiție de 30 de zile → **SHORT**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h sunt descriptive. Pauză de 3 zile.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Null-uri, criterii, contor
- **Null B (regim):** zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200, același sens.
- **Null C (același randament, fără record):** zile din aceeași monedă fără record nou și cu randament apropiat
  în ziua D. Separă recordul de mișcarea zilei.
- Criteriul de câștigător are cele 6 condiții obișnuite. Contorul cumulat e **182** (conservator, după BN = 180).

## Puterea testului
MDE 72h (deff 3, lot) se calculează doar din numărători și dispersie nesemnată. **O ipoteză se rulează doar dacă
MDE ≤ 2%.**

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată): FĂRĂ PUTERE
- 544 de monede cu istoric pe 365 de zile, 848 de evenimente.
- **H1:** 234 de evenimente, **MDE 6,28%**. **H2:** 614 evenimente, **MDE 2,75%**. Ambele sunt peste prag.
- **BO sărit**: etapa cu semn nu s-a rulat, iar contorul nu crește.
