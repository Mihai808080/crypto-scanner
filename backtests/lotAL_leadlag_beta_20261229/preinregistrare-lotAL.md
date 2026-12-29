# Pre-înregistrare — Lot AL: recuperarea întârzierii față de beta, BTC → altcoin pe 1h (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de evenimente, dispersia fără semn și mărimea întârzierii, măsurată în
ora semnalului, deci cunoscută la intrare (`mde.json`). **Contor 138 → 140.**

## Ideea și raționamentul (de la Mihai, 29 dec.)
- **Ipoteza:** după o oră BTC de ≥ ±2%, altcoin-urile care au rămas în urmă
  față de beta lor istoric recuperează o parte din diferență în următoarele
  1–4h. Se intră în direcția BTC.
- **Raționamentul economic:** informația ajunge întâi în BTC. Monedele urmărite
  de mai puțini market-makeri ar ajusta cu întârziere.
- **Diferența față de lotul N** (PR cu `339b66b`, respins): N intra pe **toate**
  altcoin-urile și a găsit brut zero în ora următoare. Ipoteza de acum privește
  **doar** monedele care nu au ajuns din urmă în ora semnalului. N nu a
  condiționat pe asta, deci e o ipoteză nouă.
- **Diferența față de lotul AB** (5m, respins): rezoluția e alta, iar acolo nu
  exista condiția pe beta.

## Definiții (jumătatea A, până la 2026-12-01, fără BTC)
- **Evenimentul:** bara 1h BTCUSDT (perpetuu) cu |close/open − 1| ≥ 2%,
  bara t, închisă.
- **Beta:** OLS al randamentului barei altcoin-ului pe randamentul barei BTC.
  Fereastra e de 720 de bare 1h **dinainte** de t, cu cel puțin 500 de bare
  comune, deci fără lookahead.
- **Rămas în urmă:** beta ≥ 0,3 și captură = r_alt(t) / (beta · r_btc(t)) < 0,5.
  Altfel spus, moneda a făcut mai puțin de jumătate din mișcarea așteptată.
- **Control (descriptiv):** aceleași evenimente, cu captură ≥ 0,5.
- **Intrarea** e la open-ul barei t+1, în direcția BTC.
  - **AL1:** ieșire după 1h.
  - **AL2:** ieșire după 4h.
- **Pauza:** o singură poziție pe monedă, cu pauză de 5h.
- **Costuri:** cele din `evkit`, adică comision 0,05% pe parte, slippage pe
  benzi și funding real. Lichiditatea minimă e de $10 mil.

## Puterea (înainte de rezultate)
| | n | zile G | întârziere mediană | σ fără semn | MDE lot m=2 (ICC 0,2) | MDE cumulat m=140 | cost |
|---|---:|---:|---:|---:|---:|---:|---:|
| AL1 (1h) | 8.438 | 465 | 2,55% | 2,61% | 0,18% | 0,26% | 0,26% |
| AL2 (4h) | 8.438 | 465 | 2,55% | 4,35% | 0,31% | 0,44% | 0,26% |

- **Efectul minim tradabil** e brut ≥ costul de ~0,26%, plus o marjă.
- O recuperare de doar 20% din întârzierea mediană înseamnă ~0,5% brut.
  Asta e peste MDE-ul pe ambele orizonturi, deci **testul are putere**.
- Controlul are 28.722 de evenimente.

## Criteriile
Aceleași patru, pe AL1 și AL2, net de costuri și cu funding:
1. Holm m=2 cu media > 0 (se raportează și Holm cumulat, cu m=140);
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Un câștigător se confirmă o singură dată pe seiful B. Semnul opus nu se adoptă.

**Descriptiv (fără vot):**
- controlul, net și brut;
- diferența brută pe zi, rămase − control;
- fracția recuperată din întârziere;
- doar monedele lichide (≥ $50 mil);
- separat pe BTC în sus și BTC în jos.

## Celelalte două idei din aceeași cerere: sărite, fără rulare (contorul nu crește)
- **(2) Momentum cross-sectional 14z → 7z, long pe cvintila de sus față de
  coșul egal-ponderat.** E deja testat, în lotul P (`28855d9`, respins):
  - neutru: −0,24% pe săptămână net, la mijlocul null-ului;
  - **partea long a fost raportată separat: +0,03% pe săptămână net.**
  - Varianta „doar long” înseamnă aceleași date și aceeași sortare, deci un
    test nou ar alege, după rezultat, partea care a arătat mai bine.
  - MDE-ul lotului P era de 0,62% pe săptămână, mult peste efectul plauzibil
    net de costurile de rotație.
- **(3) Fade la gap-ul CME de weekend ≥ ±1%.** E deja evaluat, în lotul O
  (în `339b66b`), și sărit pentru lipsă de putere:
  - 183 de weekenduri cu |gap| ≥ 1% din sept. 2019, σ fără semn 4,5% pe 24h,
    deci MDE ≈ 0,94% pe 24h;
  - cu prag 0,5% (248 de weekenduri), MDE ≈ 0,74%;
  - numărul de gap-uri nu s-a schimbat, deci verdictul de putere rămâne.
