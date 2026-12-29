# Lot BL — preînregistrare: diferența de funding Bybit − Binance pe aceeași monedă (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real Binance, o singură intrare. Null-urile
sunt în aceeași unitate.

## Ideea
Aceeași ipoteză ca BJ (aglomerarea poziționării pe o altă bursă), cu Bybit în locul lui Hyperliquid. Bybit are
istoric din 2020 și aproape tot universul, deci mult mai multă putere.

- Mecanismul presupus: când longii de pe Bybit plătesc pentru o monedă mult peste longii de pe Binance (față de
  celelalte monede și de propria istorie), pozițiile long sunt aglomerate acolo, iar prețul revine.
- BL e o ipoteză **separată** de BJ, socotită separat în contor. Nu e o confirmare a lui BJ: loturile se rulează
  independent și ambele s-au preînregistrat înainte de orice rezultat cu semn. Datele de funding Bybit nu au fost
  folosite niciodată.

## Regula (identică cu BJ, alta e doar sursa)
- f_BY(i,D) = suma ratelor de funding Bybit din ziua D, 00–24 UTC, același simbol (`fetch_bybit_funding.py`).
- f_BN(i,D) = suma ratelor Binance din aceeași zi.
- s = f_BY − f_BN. y = s − mediana zilei (≥ 10 monede). z = standardizare pe 30 de zile anterioare (≥ 20 valide).
  Contează doar zilele cu ≥ 3 decontări Bybit.
- **H1:** z ≥ 2,5 → **SHORT**. **H2:** z ≤ −2,5 → **LONG**.
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**, cu pauză de 3 zile. Universul A ∪ seif, fereastra
  1 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Ipoteze, contor, null-uri, criterii
- Familia lotului are 2 ipoteze, cu Holm pe 2 în lot. Contorul cumulat e **175** (după BK = 173).
- Null B (regim) și null C (aceeași mișcare, diferență normală), identice cu BJ.
- Criteriul de câștigător e cel din BJ (6 condiții). Holm cumulat se raportează separat.

## Puterea testului
MDE 72h (deff 3, lot) se calculează doar din numărători și dispersie nesemnată. **O ipoteză se rulează doar dacă
MDE ≤ 2%.**

## Limitări
- Bybit și Binance au clientelă asemănătoare, deci diferențele de funding pot fi doar zgomot de arbitraj.
- Pasul de decontare diferă între burse (8h, 4h sau 1h). Suma pe zi normalizează asta.

## Etapa MDE (doar numărători și dispersie nesemnată), înainte de rularea cu semn: CU PUTERE
- 568 de monede cu funding Bybit (563 cu z), 441.603 zile-monedă, 8.738 de evenimente.
- **H1 (SHORT):** 4.761 de evenimente în 1.391 de zile-cluster, σ 72h 14,3%, **MDE 1,11%**, deci se rulează.
- **H2 (LONG):** 3.977 de evenimente în 1.309 zile-cluster, σ 72h 15,0%, **MDE 1,27%**, deci se rulează.

## Rezultat (etapa cu semn): RESPINS pe ambele ipoteze
- **H1 SHORT:** −1,11% net pe tranzacție, IC [−1,83; −0,40], p = 0,002. Față de null B −1,21% (p = 0,001), față
  de null C −1,49% (p = 6e-5). Toți anii sunt negativi. Semnul e **opus** ipotezei.
- **H2 LONG:** +0,30% (p = 0,50). Față de null B +1,03% (p = 0,025), față de null C +1,06% (p = 0,023). Dar fără
  primele 5% media e −1,81%, deci rezultatul vine din coadă. Respins.
- **Observație post-hoc, NEDECLARATĂ:** după zilele cu funding Bybit mult peste Binance, prețul urcă (un short
  pierde brut 0,84%). Direcția inversă nu se poate declara pe aceleași date. Singurul test curat e pe alte date,
  cu preînregistrare nouă. Lotul BJ (Hyperliquid), preînregistrat înainte de acest rezultat cu ipoteza SHORT,
  e o verificare independentă a semnului pe altă bursă.
