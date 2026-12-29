# Lot BD — preînregistrare: CONFIRMAREA lotului BC pe Bithumb (29 dec. 2026)

**Contextul:** lotul BC (Upbit) a dat un câștigător **pe lot**: short la 72h după un salt al ponderii volumului
coreean, +1,26% net pe tranzacție, p = 0,0009, toate cele 6 criterii. Nu a trecut însă Holm pe contorul cumulat
166 (prag 0,0003). Conform regulii, rămâne „de confirmat”. Acest lot e testul de confirmare.

Regulile sunt scrise **înainte** de orice analiză suplimentară a rezultatului BC (orizonturi, praguri,
jumătăți) și înainte de colectarea datelor Bithumb.

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## Ce e nou față de BC
- **Altă bursă și altă măsurare:** Bithumb, a doua bursă coreeană, cu propriul volum KRW.
- **Altă graniță a zilei:** ziua Bithumb e 15:00–15:00 UTC (miezul nopții în Coreea), față de 00:00 la Upbit.
  Deci altă oră a semnalului (15:00 UTC) și altă oră de intrare (**16:00 UTC**).
- **Ce NU e nou:** perioada și o mare parte din monede sunt aceleași. Dacă mania coreeană e un fenomen comun,
  multe evenimente vor coincide cu cele din BC. E o **replicare a măsurării**, nu un eșantion independent în
  timp. Pentru asta raportez separat și evenimentele noi (vezi mai jos).

## Regula (copie exactă a BC H2, doar sursa diferă)
- v = log(valoarea tranzacționată pe Bithumb în ziua Bithumb / volumul quote al perpetuei Binance în
  aceeași fereastră de 24h). Doar zile cu ≥ 1 mld. KRW.
- y = v − mediana zilei (≥ 10 monede). z = standardizare pe cele 30 de zile anterioare (≥ 20 valide).
- Verificarea „aceeași monedă” se face pe prima de preț, ±20%, ca la AZ și BC.
- **Eveniment:** z ≥ 2,5 → **SHORT** la open-ul barei Binance 1h de la 16:00 UTC (o oră după închiderea zilei
  Bithumb). **Ieșire după 72h.** Pauză de 3 zile pe aceeași monedă.
- Universul de perpetue e A ∪ seif, lichiditatea ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 26 nov. 2026, iar
  costurile sunt cele din evkit.

## Ipoteza de confirmare (una singură) și contor
**C1:** media netă la 72h > 0. Contorul cumulat crește de la 166 la **167**.

## Null-uri (identice cu BC)
- **Null B (regim):** zile Bithumb aleatorii din aceeași monedă și același an, de aceeași parte a EMA200 1h,
  aceeași oră de intrare, același sens.
- **Null C (aceeași mișcare, volum coreean normal):** zile din aceeași monedă cu |z| < 1 și randament Binance
  apropiat în ziua semnalului.

## Criteriul de CONFIRMARE (toate)
1. Media netă la 72h > 0, cu p < 0,05.
2. Diferența față de null B > 0, cu p < 0,05.
3. Diferența față de null C > 0, cu p < 0,05.
4. ≥ 2/3 dintre anii cu ≥ 20 de evenimente au media pozitivă.
5. Media fără primele 5% cele mai bune evenimente e > 0.

**Dacă BD confirmă,** strategia BC H2 trece pe lista „pentru 4 ianuarie” ca **candidat confirmat pe două burse**,
cu mențiunea că perioada e comună. **Dacă nu confirmă,** BC H2 rămâne „neconfirmat” și nu intră pe listă.

## Raportat obligatoriu (nu schimbă verdictul)
- **Evenimente noi:** evenimentele Bithumb fără un eveniment BC (Upbit) pe aceeași monedă în ±3 zile. Raportez
  media, IC-ul și numărul lor. Arată dacă efectul există și dincolo de zilele deja văzute.
- Suprapunerea: câte evenimente BD coincid cu BC.

## Puterea testului
MDE la 72h calculat doar din numărători și dispersie nesemnată, înainte de rularea cu semn. Dacă MDE (deff 3)
e peste efectul observat în BC, ~1,3%, testul de confirmare nu are putere și se declară „neconcludent prin
construcție”.

## Limitări
- Doar piețele Bithumb active azi și doar perpetuele vii azi.
- Volumele Bithumb au fost, istoric, suspectate de umflare (wash trading) pe unele monede. Mediana zilei și
  standardizarea pe aceeași monedă atenuează nivelul, dar nu și salturile artificiale.
