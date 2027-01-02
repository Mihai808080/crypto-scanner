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

## Completare (30 dec. 2026, adăugată ÎNAINTE de terminarea descărcării HL și de orice rezultat BJ)
**H3 (test de confirmare al observației post-hoc din lotul BL):** z ≥ 2,5 → **LONG**, același semnal ca H1 în sens
opus, ieșire după 72h.
- **De unde vine:** în BL, după zilele cu funding Bybit mult peste Binance, prețul a urcat (short −1,11%,
  p = 0,002). Observația vine de pe Bybit. Datele Hyperliquid ale lui BJ nu au fost văzute, deci H3 e un test
  curat al acelei observații pe altă bursă.
- H1 și H3 au aceleași zile și semne opuse, deci cel mult una dintre ele poate câștiga.
- Holm în lot e acum pe **m = 3**. Contorul cumulat folosit e **178**, conservator (real: 172 după BL, plus 3).
- Criteriile de câștigător sunt aceleași 6 condiții. Pentru „confirmat” se cere și Holm cumulat (178).
- Etapa MDE și regula de putere (≤ 2%) se aplică și lui H3.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- Datele Hyperliquid: 124 de monede, 1.232 de zile cu mediană, 3.818 evenimente, anii 2023–2026.
- Codul MDE folosea încă m = 2 din versiunea de dinainte de H3. L-am corectat la **m = 3**, cum cere completarea de
  mai sus, înainte de orice rezultat cu semn.
- **H1 (SHORT):** 1.443 de evenimente în 695 de zile-cluster, σ 72h 12,7%, **MDE 1,87%**, deci se rulează.
- **H2 (LONG, z ≤ −2,5):** 932 de evenimente în 511 zile-cluster, σ 72h 12,0%, **MDE 2,21%**, deci **sărit**.
- **H3 (LONG, z ≥ 2,5):** aceleași 1.443 de evenimente ca H1, **MDE 1,87%**, deci se rulează.
- Holm în lot rămâne pe m = 3, conservator. Contorul real crește cu 2 (H1, H3), nu cu 3.

## Rezultatul (rulare cu semn, 72h primar): RESPINS, inclusiv H3
| Ipoteza | n (zile) | net 72h | p | − null B | − null C | ani + | mediana | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|---|
| H1 SHORT | 1.443 (695) | −1,04% | 0,044 | −1,40% | −1,35% | 1/4 | +0,19% | −2,26% | **RESPINS** |
| H3 LONG (confirmarea BL) | 1.443 (695) | +0,51% | 0,32 | +1,37% (p 0,007) | +1,28% (p 0,016) | 3/4 | −0,68% | −1,33% | **RESPINS** (4 din 6 criterii) |

- **Direcția observată în BL se repetă pe Hyperliquid:** după zilele cu funding HL mult peste Binance, prețul se
  descurcă mai bine decât în zilele aleatoare de același regim. Diferența față de null B și null C e semnificativă.
- **În bani nu ajunge:** media netă nu se distinge de zero (p 0,32, Holm în lot picat), mediana e negativă, iar fără
  cele mai bune 5% din evenimente rezultatul devine −1,33%. Câștigul vine din câteva salturi mari, nu dintr-o
  deplasare a întregii distribuții.
- **Concluzie:** observația din BL nu se confirmă ca strategie. Nu se păstrează pentru 4 ianuarie și nu se reia cu
  alți parametri.
- Contorul cumulat de ipoteze testate: 178 → **180** (H1, H3; H2 sărit).
