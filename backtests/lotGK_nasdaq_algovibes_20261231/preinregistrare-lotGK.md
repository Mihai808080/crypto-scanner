# Preînregistrare — lot GK (31 dec. 2026): strategiile Algovibes pe piața originală (Nasdaq 100, sesiunea US)

Scrisă și urcată **înainte** de rularea cu semn. Decizia lui Mihai: strategiile se testează și pe piața originală, nu doar adaptate la crypto, fiindcă poate tranzacționa și altceva. Cod: `nqdata.py`, `lotgk.py`, `mde.py`, `run_lot.py`.

## Date (gratuite, fără cont) și limitele lor, declarate cinstit
- **Sursa:** HistData.com, NSXUSD = indicele Nasdaq 100 (cotație CFD/indice), bare de 1 minut, câte un fișier pe an (2026 pe luni).
  - Ora e New York, cu DST: vârful de volatilitate cade la 09:30 tot anul (verificat iarnă/vară pe 2019 și 2024).
  - Nu e QQQ și nici futures NQ, dar urmărește același indice în sesiune.
- **Fără volum:** HistData dă volumul mereu 0. Filtrul de volum al lui Fabio e **scos** (decizia lui Mihai).
- **Surse încercate:**
  - Dukascopy (are volum de tick-uri de CFD): limitează ritmul, 503 după 17 secunde, 2 zile descărcate în 75 de secunde. Am oprit-o, n-am forțat.
  - Yahoo: 5m doar pe ultimele 60 de zile.
  - Alpha Vantage și Polygon cer cont.
- **Acoperire:** 3.716 sesiuni, 15 nov. 2010 – 13 nov. 2026.
  - O sesiune intră doar dacă are bara de 09:30 și ≥ 74 din 78 de bare de 5m.
  - **Goluri:** 2023 are doar 134 de sesiuni, 2010 doar 31; restul anilor au 227–251.
- **Costuri:** 1,5 bp pe picior (comision + spread + slippage, nivel futures NQ/MNQ sau QQQ), 3 bp dus-întors. Raportez și varianta cu costul dublu (3 bp pe picior).
  - Fără finanțare overnight: totul se închide în aceeași sesiune.
  - Risc minim 0,05% din preț.
- **Rezultat în R pe riscul planificat** (intrarea e mereu completă), plus randamentul net în % pe tranzacție.

## Ipoteze
Sesiunea e 09:30–16:00 ET, 78 de bare de 5m; indicatorii se calculează pe seria de sesiuni concatenate. Toate pozițiile se închid la close-ul ultimei bare.

- **K1 — banda de zgomot (Algovibes), long:** aceleași reguli ca lotul GI.
  - Banda: σ(τ) = media pe 14 sesiuni a |close(τ)/open − 1|.
  - Intrare când toate sunt adevărate: close > open·(1+σ(τ)); close peste maximul a 8 bare; close > SMA16 crescătoare; ER20 > 0,40.
  - Intrare la open-ul barei următoare. Stop 2×ATR14, trailing 3,5×ATR14, reintrare permisă.
- **Fabio Valentini, comun A/B/C:**
  - Range = primele 15 minute (3 bare).
  - Intrare la închiderea unei bare de 5m dincolo de range și dincolo de maximul (minimul) sesiunii anterioare.
  - Stop la capătul opus al range-ului, țintă 1R.
  - Max. o tranzacție pe sens pe zi și o singură poziție deschisă.
  - Pe o bară care atinge și stopul, și ținta, se ia stopul.
- **FA:** doar long, fără filtru de range.
- **FB:** ambele sensuri, range-ul de azi **mai mic** decât media ultimelor 10 sesiuni.
- **FC:** ca FB, dar cu range-ul **mai mare** decât media.
- **ORB — Zarattini–Aziz, varianta „survivor" din video (nu regula din lucrare):**
  - Direcția primei bare de 5m (doji = fără tranzacție), intrare la open-ul barei a doua.
  - Stop = 10% din media range-ului de sesiune pe 14 zile.
  - Fără țintă, ținut până la închidere.
- **Descriptiv (fără vot):** oglinda short a lui K1.
- **(4) ETH momentum 30d** rămâne pe crypto: lotul GJ, deja sărit fără putere.

## Testare
- **Null:** 200 de intrări la bare aleatoare din sesiunile aceluiași an, cu același sens și aceleași reguli de ieșire.
  - K1: stop și trailing pe ATR.
  - Fabio și ORB: același risc în % și aceeași țintă.
- **Criterii de câștigător (toate):**
  - Holm în lot (m = ipotezele care trec poarta) și medie > 0;
  - peste percentila 95 a null-ului;
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - pozitiv și înainte de 2019, și din 2019 încoace.
- **Holm cumulat:** contorul trece de 400 cu acest lot, deci se aplică regula fixată pe 31 dec.: **M_CUM = 500**.
- **Poarta:** MDE în lot (ICC 0,2, m = 5) ≤ 0,15R.

## MDE (`mde_GK.json`, fără semn)
| Ipoteză | n | zile | cost mediu | risc median | MDE lot (m = 5) |
|---|---|---|---|---|---|
| K1 | 1.520 | 1.361 | 0,125R | 0,27% | **0,118R** → rulează |
| FA | 1.651 | 1.651 | 0,069R | 0,48% | **0,068R** → rulează |
| FB | 1.709 | 1.620 | 0,069R | 0,48% | **0,068R** → rulează |
| FC | 1.197 | 1.157 | 0,044R | 0,73% | **0,078R** → rulează |
| ORB | 3.661 | 3.661 | 0,256R | 0,12% | **0,193R** → **sărit** |
| K1 short (descriptiv) | 1.463 | 1.235 | 0,10R | 0,32% | 0,141R |

- **ORB:** stopul de 10% din range-ul zilnic e doar ~0,12% din preț, deci R-ul are o dispersie foarte mare (rms 3,4R). **Sărit fără putere, nenumărat.** Unitatea de măsură (R) nu s-a schimbat după MDE.
- **K1, FA, FB și FC trec poarta → contor +4**, Holm în lot cu m = 4 (Fabio = 3 dintre ele).
- **Contorul cumulat:** 398 → **402**. Holm cumulat cu M_CUM = 500.
- FA și FB se suprapun parțial (ambele conțin long-uri pe breakout). Nu sunt independente.
- Rulare: `python run_lot.py ORB`.
