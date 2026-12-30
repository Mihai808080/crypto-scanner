# Lot CZ — preînregistrare: regimul de dispersie transversală, momentum contra revenire pe 24h (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (risc total alocat =
notionalul). Null-urile sunt în aceeași unitate.

## Verificarea registrului (idee de la Mihai)
- BU a măsurat dispersia de **preț între burse** (Binance / Bybit / OKX) ca indicator de stres, nu dispersia
  randamentelor între monede.
- „Ziua extremă” a luat mișcarea proprie a unei monede, fără regim de piață. BR (momentum săptămânal) și CC/CS
  (transversale la 3 zile) n-au condiționat pe dispersie.
- **Nimic nu a condiționat momentumul / revenirea de o zi pe dispersia transversală a pieței.** CZ e nou și se
  socotește.

## Ideea
În zilele în care monedele se mișcă foarte diferit între ele (dispersie mare), mișcările individuale sunt fie
informație nouă (momentum), fie exces de lichiditate (revenire). Testul spune care dintre ele, net de costuri, iar
controlul pe zilele cu dispersie mică arată dacă regimul contează.

## Regula (fără privire în viitor)
- r(i, D) = open(D+1, 00:00 UTC) / open(D, 00:00 UTC) − 1 pe perpetuu; eligibile sunt monedele cu lichiditate
  ≥ 10 mil. USDT/zi la intrare. DS(D) = abaterea standard transversală a lui r(i, D) (≥ 50 de monede).
- **Dispersie mare:** DS(D) ≥ percentila 80 a lui DS pe D−365 … D−1 (≥ 200 de zile valide). **Dispersie mică:**
  DS(D) ≤ mediana pe aceeași fereastră.
- În zilele cu dispersie mare, monedele se sortează după r(i, D) pe decile.
- **H1:** decila de sus (câștigătoarele zilei) → **SHORT** (revenire).
- **H2:** decila de jos (perdantele zilei) → **LONG** (revenire).
- **H3:** decila de sus → **LONG** (momentum).
- **H4:** decila de jos → **SHORT** (momentum).
- Intrarea e la D+1 01:00 UTC, **ieșirea după 24h (primar)**; 72h descriptiv. Universul A ∪ seif, fereastra 1 mar. 2020 –
  23 nov. 2026, costurile din evkit.
- H3/H4 sunt oglinzile lui H1/H2 (brutul cu semn opus), puse separat pentru că net de costuri nu se pot câștiga ambele;
  Holm pe 4 le penalizează pe toate.

## Null-uri
- **Null B (regim de preț):** 100 de zile aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a
  EMA200 orare, același sens.
- **Null C (dispersie mică):** zilele cu dispersie mică din același an în care aceeași monedă a fost în aceeași decilă,
  la > 7 zile, până la 20, același sens. Răspunde la întrebarea „contează regimul de dispersie?”.

## Criterii, contor
- Câștigător = toate 6 (Holm pe 4 în lot, null B ≥ 95%, diferențele față de null B și față de null C pozitive cu
  p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt zilele.
- Holm cumulat pe **280** (conservator).

## Puterea testului
MDE 24h nesemnat, în două variante: (a) deff 3, Holm pe 4; (b) pe clustere (zile). **O ipoteză se rulează doar dacă
AMBELE variante dau MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 1.918 zile au regim calculabil (de la începutul lui 2021: e nevoie de 200 de zile anterioare și de ≥ 50 de monede);
  **477 de zile cu dispersie mare**, 853 cu dispersie mică.

| Ipoteza | evenimente | zile (clustere) | σ 24h | MDE 24h deff 3 | MDE 24h clustere | null C disponibil | decizie |
|---|---|---|---|---|---|---|---|
| H1 câștigătoare → short | 6.134 | 477 | 13,4% | 0,99% | 0,93% | 5.616 | **rulează** |
| H2 perdante → long | 6.571 | 477 | 13,5% | 0,96% | 0,97% | 6.026 | **rulează** |
| H3 câștigătoare → long | 6.134 | 477 | 13,4% | 0,99% | 0,93% | 5.616 | **rulează** |
| H4 perdante → short | 6.571 | 477 | 13,5% | 0,96% | 0,97% | 6.026 | **rulează** |

- Evenimente pe ani (H1): 2021: 156, 2022: 313, 2023: 1.061, 2024: 1.650, 2025: 2.221, 2026: 733.
- Toate patru au putere → rulează cu semn, Holm m = 4; contorul urcă de la 259 la 263.
- Corecție înainte de prima cifră: prima rulare a etapei de putere s-a oprit pe un câmp lipsă (funding-ul separat, deja
  inclus în brut); l-am pus 0. Nicio cifră cu semn nu s-a văzut.

## Rezultat (rulare cu semn, după publicarea etapei de putere): TOATE RESPINSE
| Ipoteza (24h) | net / eveniment | p | față de null B | null C (dispersie mică) | față de null C | fără top 5% |
|---|---|---|---|---|---|---|
| H1 câștigătoare → short | −0,15% | 0,60 | −0,22% (p 0,45) | −0,41% | +0,21% (p 0,48) | −1,44% |
| H2 perdante → long | +0,09% | 0,74 | +0,38% (p 0,20) | −0,21% | +0,33% (p 0,27) | −1,58% |
| H3 câștigătoare → long | −0,38% | 0,18 | +0,24% (p 0,40) | −0,12% | −0,21% (p 0,48) | −2,31% |
| H4 perdante → short | −0,60% | 0,035 | −0,37% (p 0,21) | −0,31% | −0,33% (p 0,28) | −1,76% |

- Costul mediu e 0,25–0,26% pe tranzacție. Brutul e între −0,35% și +0,35%, adică în jurul lui zero și sub cost.
- La 72h (descriptiv) nimic nu se schimbă: de la −0,72% la +0,21%.
- Niciun criteriu de câștigător nu e îndeplinit în întregime. H2 bate null B (pct 1,00) și are 2/3 ani pozitivi, dar media
  nu e semnificativă și e negativă fără primele 5%. Holm cumulat (280): niciuna.
- Concluzie: în zilele cu dispersie mare între monede, nici momentumul, nici revenirea pe o zi nu acoperă costul. Regimul de
  dispersie nu schimbă nimic față de zilele liniștite.
