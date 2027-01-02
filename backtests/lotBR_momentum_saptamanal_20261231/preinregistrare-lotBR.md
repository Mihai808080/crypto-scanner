# Lot BR — preînregistrare: momentum săptămânal transversal pe tot universul (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt
în aceeași unitate.

## Ideea
Liu, Tsyvinski și Wu (2022) găsesc momentumul pe 1–4 săptămâni ca factor principal pe cripto. În program, „rotația
forței relative” s-a testat doar pe 10 monede mari, iar lotul X a testat efectul MAX, nu momentumul. **Momentumul
săptămânal transversal pe cele ~613 perpetue nu s-a testat.**

## Regula (fără privire în viitor)
- În fiecare luni M, la 00:00 UTC: r = open(M) / open(M − 7 zile) − 1, pentru monedele cu bare și lichiditate
  ≥ 10 mil. USDT/zi. Se cer ≥ 50 de monede.
- Monedele se împart pe decile după r.
- **H1:** decila de sus → **LONG**. **H2:** decila de jos → **SHORT**.
- Intrarea e luni la 01:00 UTC, **ieșirea după 168h (primar)**; 72h e descriptiv.
- Universul A ∪ seif, fereastra 2 mar. 2020 – 23 nov. 2026, costurile din evkit.

## Null-uri
- **Null B (regim):** alte zile de luni din aceeași monedă și același an, de aceeași parte a EMA200 1h, același
  sens.
- **Null C (piața din aceeași săptămână):** media monedelor din decilele 5–6 în aceeași săptămână, în același
  sens. Diferența față de null C e randamentul factorului, fără mișcarea pieței.

## Criterii, contor
Criteriul de câștigător are cele 6 condiții obișnuite, la 168h, cu Holm pe 2 în lot. Contorul cumulat e **187**
(conservator).

## Puterea testului
Toate evenimentele dintr-o săptămână au aceeași zi de intrare, deci clusterul e săptămâna. Calculez MDE pe 168h
(deff 3) și **varianta pe clustere săptămânale**: 2,8 × RMS-ul nesemnat (în jurul lui 0) al mediilor săptămânale / √(numărul de săptămâni).
**O ipoteză se rulează doar dacă AMBELE variante dau MDE ≤ 2%.**

## Rezultatul etapei MDE (nesemnat): FĂRĂ PUTERE
- 613 monede, 352 de săptămâni, 7.224 de evenimente, dar doar **302 săptămâni-cluster** pe ipoteză.
- **H1 (LONG):** 3.474 de evenimente, σ 168h 32%, MDE 2,93% (deff 3) / 2,62% (clustere). Fără putere.
- **H2 (SHORT):** 3.750 de evenimente, σ 168h 21%, MDE 1,81% (deff 3) / **2,08% (clustere) > 2%**. Fără putere.
- **BR sărit**: etapa cu semn nu s-a rulat, iar contorul nu crește.
