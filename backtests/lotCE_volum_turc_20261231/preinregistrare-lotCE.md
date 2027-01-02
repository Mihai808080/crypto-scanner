# Lot CE — preînregistrare: confirmarea lui BC pe retailul turc (BtcTurk) (31 dec. 2026)

**Unitatea:** bani reali, o singură intrare fără stop, P&L = % din notional, net de comision, slippage și funding
real (evkit). Null-urile sunt în aceeași unitate.

## De ce acest lot
- BC (#117, ponderea volumului Upbit → short 72h pe perpetua Binance) e singurul candidat pentru 4 ianuarie:
  **câștigător pe lot, neconfirmat**. Confirmările de până acum fie n-au avut putere (BD Bithumb, BE majorele
  coreene), fie au testat alt tip de bursă (BI Bybit, BF Coinbase), iar concluzia a fost „mecanismul pare specific
  Upbit”.
- Mecanismul presupus de BC e general: **mania locală de retail** pe o bursă în monedă fiat locală se vede întâi ca
  volum și se întoarce în zilele următoare. Turcia are un retail crypto mare și speculativ, în lire (TRY), separat de
  Coreea. Dacă mecanismul e real, trebuie să apară și aici.
- Nu e o reutilizare: alte date (BtcTurk), aceeași regulă înghețată. Se socotește în contor.

## Regula (copiată din BC, schimbate doar sursa și pragul de volum)
- v(i,D) = log(valoarea tranzacționată pe BtcTurk în ziua D UTC, în USD / volumul quote al perpetuei Binance în aceeași
  zi, în USDT). Valoarea în USD = volumul (unități de monedă) × închiderea în TRY / închiderea USDTTRY pe BtcTurk.
  Doar zile cu **≥ 100.000 USD** pe BtcTurk (BC a cerut ≥ 1 mld. KRW ≈ 0,7 mil. USD; piața turcă e mai mică).
- y(i,D) = v(i,D) − mediana pe monedele zilei (≥ 10). z(i,D) = (y − media pe 30 de zile anterioare) / abaterea lor
  standard (≥ 20 de zile valide).
- Verificarea „aceeași monedă”: media pe 30 de zile a primei de preț față de mediana zilei, în ±20%.
- **Eveniment:** z ≥ 2,5 → **SHORT** pe perpetua Binance, intrare la D+1 01:00 UTC, pauză de 3 zile pe monedă.
- **H1 (singura ipoteză, primară): ieșire la 72h**, orizontul la care BC a câștigat. 24h se raportează descriptiv.
- Universul: perpetuele din A și seiful B (ca la BC) care au pereche TRY activă azi pe BtcTurk. Fereastra: 1 mar.
  2020 – 26 nov. 2026; lichiditate Binance ≥ 10 mil. USDT/zi.

## Null-uri (identice cu BC)
- **Null B (regim):** 100 de zile aleatoare din aceeași monedă și același an, de aceeași parte a EMA200 1h, la ≥ 14 zile.
- **Null C:** până la 20 de zile din aceeași monedă cu |z| < 1 și randament Binance în ziua D apropiat (± max(1%, 25%)).

## Criteriu, contor
- Cele 6 condiții de la BC, cu Holm pe 1 în lot. Holm cumulat pe **210** (conservator; contorul real e 195 înainte
  de BU, CA și CE).
- Dacă CE iese câștigător, BC devine **confirmat pe date independente**. Dacă pică, BC rămâne ce e (neconfirmat) și
  se notează că mecanismul nu se generalizează la retailul turc.

## Limitări declarate dinainte
- Doar perechile active azi pe BtcTurk și perpetuele vii azi.
- Ziua BtcTurk e aliniată la 00:00 UTC (verificat pe BTCTRY: închiderea / USDTTRY = prețul Binance al zilei).

## Puterea testului
MDE 72h (deff 3, lot, m = 1), nesemnat. **Se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: CU PUTERE (la limită)
- 133 de perechi potrivite, 123 cu z; 64.259 de zile-monedă; 2.045 de zile cu mediană.
- **793 de evenimente** în 576 de zile (2021: 62, 2022: 117, 2023: 149, 2024: 189, 2025: 220, 2026: 56). Cost mediu
  0,25%.
- **H1 (72h):** σ 11,5%, **MDE 1,98%** (ICC 0,2: 1,19%), sub pragul de 2%, deci se rulează. 24h (descriptiv): σ 6,9%,
  MDE 1,19%.

## Rezultatul (rulare cu semn): RESPINS, BC NU se confirmă pe retailul turc
| Ipoteza | n (zile) | net 72h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 short 72h | 793 (576) | +0,52% | 0,29 | +0,22% (p 0,66) | −0,01% (p 0,99) | 4/6 | −0,64% | **RESPINS** |

- Semnul e același ca la BC, dar efectul e de peste două ori mai mic (BC: +1,26% pe 72h) și nu se deosebește de
  control. Zilele cu aceeași mișcare de preț și volum turc normal (null C) dau exact același rezultat, deci vârful de
  volum turc nu adaugă nimic peste „moneda tocmai a urcat”.
- Descriptiv, 24h: +0,40% (p 0,16), toți cei 6 ani pozitivi, +0,49% peste null B (p 0,09), dar nu bate null C
  (p 0,35) și cade fără primele 5%. Nu se promovează.
- **Pentru BC:** statutul rămâne „câștigător pe lot, NECONFIRMAT”. Mecanismul nu se generalizează la retailul turc,
  deci concluzia „specific Upbit” se întărește.
- Contorul cumulat de ipoteze testate: 195 → **196** (fără BU și CA, încă în descărcare).
