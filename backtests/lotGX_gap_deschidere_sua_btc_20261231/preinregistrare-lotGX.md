# Lot GX — preînregistrare: gap-ul de deschidere US (SPY) → BTC în primele 4h ale sesiunii (31 dec. 2026, idee Mihai)

**Unitatea de raportare:** bani reali. O singură intrare pe zi, fără stop, deci P&L = % din notional = % din riscul
total alocat, net de comision (0,05%/parte), slippage (0,02%/parte la lichiditatea BTC) și funding real.

## Verificarea registrului
- **DW**: gap-ul CME de weekend pe BTC însuși (respins). Alt semnal: acolo e gap-ul lui BTC, aici e gap-ul acțiunilor.
- **FH**: lead-lag acțiuni SUA → crypto la **închidere** (NVDA, COIN, mișcări mari, 24h) — H2 respins. Alt moment
  (închiderea, nu deschiderea) și alt instrument.
- **DU**: zilele cu |S&P 500| ≥ 2% → BTC în direcția aurului, a doua zi (respins). Alt semnal.
- **GI / GK**: banda de zgomot la deschiderea US (aplicată pe BTC, respectiv pe QQQ). Acolo e un breakout intraday,
  nu direcția gap-ului acțiunilor. Niciun lot n-a testat gap-ul SPY → BTC. **Idee nouă.**

## Date
- SPY zilnic de pe Yahoo (aceeași sursă ca loturile GM/FH; Stooq nu e necesar), cu prețul ajustat la dividende.
  Gap-ul brut ar avea un fals gap negativ în fiecare zi ex-dividend (~0,3%, de 4 ori pe an), deci îl ajustez:
  gap(D) = open(D)·f(D) / (close(D−1)·f(D−1)) − 1, cu f = adjclose / close.
- BTC: perpetua Binance BTCUSDT pe 5 minute (cache din dec. 2021; înainte, arhivele lunare publice
  data.binance.vision din sept. 2019). Funding real din cache-ul evkit.
- Ora deschiderii: 9:30 la New York (13:30 UTC vara, 14:30 UTC iarna), cu fusul orar America/New_York.

## Semnalul (fără privire în viitor)
- Prețul de deschidere SPY e cunoscut la 9:30. **Intrarea e la open-ul barei BTC de 5m de la 9:35** (5 minute
  de rezervă). **Ieșirea e la 13:35** (4h).
- **H1 (regula lui Mihai):** gap > 0 → LONG BTC; gap < 0 → SHORT BTC; toate zilele de bursă SUA.
- **H2 (gap mare):** doar zilele cu |gap| ≥ percentila 80 a |gap| din cele 252 de zile anterioare (min. 200), același
  sens.
- Descriptiv (fără test): QQQ în loc de SPY; ieșiri la 1h, la închiderea SUA (15:55) și la 24h.
- Fereastra: 1 oct. 2019 – 27 nov. 2026.

## Null-uri (aceeași unitate)
- **Null A (permutare):** aceleași zile, direcțiile amestecate între zile (păstrează ponderea long/short). Media reală
  trebuie să bată percentila 95 din 200 de permutări.
- **Null C (momentum propriu BTC):** aceleași zile, direcția = semnul randamentului BTC de la închiderea SUA din ziua
  precedentă (16:00) până la 9:30. Gap-ul SPY e corelat cu ce a făcut BTC peste noapte, deci null C arată dacă SPY
  aduce ceva în plus. Diferența pereche H − null C trebuie să fie > 0, cu p < 0,05.

## Criteriul de câștigător (toate, pe ipoteză)
1. Holm pe 2 respins și media netă > 0.
2. Media bate percentila 95 a null-ului A.
3. Diferența față de null C > 0, cu p < 0,05.
4. ≥ 2/3 dintre anii cu ≥ 20 de zile au media pozitivă.
5. Media fără primele 5% cele mai bune zile e încă > 0.

„Pentru 4 ianuarie” cere și Holm cumulat (M_CUM 500). IC pe clustere (ziua = un eveniment; plus deff 3 la putere).

## Puterea (poarta fixată ACUM, înainte de MDE)
**MDE (deff 3, lot) ≤ 0,40%** pe 4h, aceeași poartă ca lotul GV (BTC, 4h). O ipoteză care nu trece nu rulează cu semn
și nu intră în contor. Pragul p80 nu se schimbă după MDE.

## Rezultatul etapei MDE (31 dec. 2026)
- Arhiva publică de 5m a perpetuei începe în **ian. 2020** (nu în sept. 2019), deci fereastra reală e
  ian. 2020 – nov. 2026: **1.724 de zile** de bursă.
- H1: σ 4h 1,77%, **MDE 0,23%** ≤ 0,40% → rulează. H2 (gap ≥ p80): 349 de zile, **MDE 0,62%** → **sărit**, nenumărat.
- Contor: 419 → **420**.

## Rezultatul cu semn: H1 **RESPINS — semn opus, puternic**
| Orizont | Net | p | Brut | − null C (p) | Ani |
|---|---|---|---|---|---|
| **4h (primar)** | **−0,31%** | 7·10⁻¹³ | **−0,17%** | −0,20% (0,0001) | 0 din 7 pozitivi |
| 1h | −0,24% | 2·10⁻²³ | −0,10% | −0,10% | descriptiv |
| până la închidere | −0,32% | 3·10⁻¹⁰ | −0,18% | −0,20% | descriptiv |
| 24h | −0,41% | 2·10⁻⁷ | −0,27% | −0,28% | descriptiv |

- QQQ în loc de SPY (descriptiv): −0,29% net, la fel.
- Regula „gap pozitiv → long BTC” pierde în fiecare an. Nu e câștigător; e respinsă.
- **Ce s-a văzut (descriptiv, NU dovadă):** BTC merge **contra** gap-ului SPY în primele ore ale sesiunii.
  - După gap pozitiv: −0,17% în 4h. După gap negativ: +0,15%.
  - Efectul crește în trepte cu mărimea gap-ului: chintila 1 (gap ≤ −0,36%) +0,25%, chintila 5 (≥ +0,47%) −0,19%.
  - Nu e momentum-ul propriu al lui BTC: semnul lui BTC peste noapte nu prezice nimic (+0,03% brut). E mai puternic
    când BTC a mers peste noapte invers față de SPY (−0,28%).
  - Brut, inversul are t ≈ 4 în eșantion și ar trece Holm cumulat. **Dar** direcția a fost văzută în date, deci
    după regula registrului (ca FM→FN, FP→FQ, BL→BJ) are nevoie de confirmare pe date nevăzute.
  - În bani, chiar și inversul e slab: +0,17% brut − 0,14% cost = **+0,03% net pe 4h** în eșantion.
