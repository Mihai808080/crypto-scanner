# Lot BJ — preînregistrare: diferența de funding Hyperliquid − Binance pe aceeași monedă (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real Binance, o singură intrare. Null-urile
sunt în aceeași unitate.

## Ideea (nouă; nu e funding carry)
Hyperliquid e o bursă on-chain cu altă clientelă decât Binance. Când, pentru aceeași monedă, longii de pe
Hyperliquid plătesc într-o zi **mult mai mult** funding decât longii de pe Binance (față de celelalte monede și
față de propria istorie), presupun că pozițiile long on-chain sunt aglomerate. Asta ar duce la o revenire a
prețului. În cazul simetric (Hyperliquid mult sub Binance) ar duce la o creștere.

- Testul e **direcțional**: poziția e doar pe perpetua Binance, iar funding-ul Binance intră în cost. Nu e
  carry (P5 rămâne exclus).
- Lotul „squeeze funding” a folosit doar nivelul funding-ului Binance. **Diferența între burse** și datele
  Hyperliquid de funding nu au fost folosite niciodată.

## Date și semnal (fără privire în viitor)
- Istoricul de funding Hyperliquid vine din API-ul public `/info` `fundingHistory` (`fetch_hl_funding.py`).
- Potrivirea pe nume: kX ↔ 1000X. E validată prin preț: închiderea zilnică HL e în ±10% din cea Binance în
  aceeași zi.
- f_HL(i,D) = suma ratelor de funding HL din ziua D, 00–24 UTC. f_BN(i,D) = suma ratelor Binance din aceeași zi.
- s = f_HL − f_BN. y = s − mediana zilei (≥ 10 monede). z = (y − media pe 30 de zile anterioare) / abatere
  (≥ 20 de zile valide).
- **H1:** z ≥ 2,5 → **SHORT**. **H2:** z ≤ −2,5 → **LONG**.
- Intrarea e la open-ul barei 1h de la D+1 01:00 UTC. **Ieșirea e după 72h (primar)**; 24h și 168h sunt
  descriptive. Pauză de 3 zile pe monedă și ipoteză.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra până la 23 nov. 2026, costurile din evkit.

## Ipoteze și contor
Familia lotului are 2 ipoteze (H1, H2 la 72h). Holm pe 2 în lot. Contorul cumulat e **171** (după BH = 168 și
BI = 169, în varianta conservatoare).

## Null-uri
- **Null B (regim):** 100 de zile aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h,
  același sens.
- **Null C (aceeași mișcare, diferență normală):** până la 20 de zile din aceeași monedă cu |z| < 1 și randament
  apropiat în ziua D (± max(1%, 25%)), cu același sens.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media > 0.
2. Bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

Holm cumulat (171) se raportează separat.

## Puterea testului
MDE la 72h (deff 3, lot), doar din numărători și dispersie nesemnată, înainte de rularea cu semn. **O ipoteză se
rulează doar dacă MDE ≤ 2%.**

## Limitări
- Hyperliquid există doar din 2023, deci fereastra e scurtă și anii sunt puțini.
- Funding-ul HL e plafonat. La monedele mici, prețul HL poate urmări greu indexul.
- Lista de monede HL e cea de azi, inclusiv monedele scoase, cu tot istoricul lor de funding.
