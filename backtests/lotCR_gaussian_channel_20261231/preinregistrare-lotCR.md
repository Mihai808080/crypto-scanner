# Lot CR (31 dec. 2026): Gaussian Channel zilnic (video Michael Automates), regula publică — preînregistrare și putere

Lot aprobat de Mihai. Fără Signum, fără promptul lor: doar regula publică a indicatorului. Regulile sunt în `lotcr.py`,
fixate înainte de orice rulare; s-a rulat doar etapa de putere fără semn (`mde_CR.json`).

## Duplicate
Registrul nu are Gaussian Channel. Cele mai apropiate: T1–T8 / M01–M10 (Donchian, EMA, Supertrend, momentum zilnic),
toate trend-following. Gaussian Channel e un filtru de trend diferit, deci ipoteză nouă; H2 măsoară exact dacă aduce
ceva peste un filtru clasic (EMA200).

## Indicatorul (parametri impliciți publici)
- Sursa hlc3, 4 poli, perioada de eșantionare 144, multiplicator 1,414, fără „reduced lag” și fără „fast response”.
- Filtrul Gaussian Ehlers (implementarea DonovanWall): β = (1 − cos(2π/144)) / (1,414^(2/4) − 1),
  α = −β + √(β² + 2β); f_t = α⁴·s_t + Σ_{k=1..4} (−1)^{k+1}·C(4,k)·(1−α)^k·f_{t−k}, pornit de la 0.
- Banda superioară = filtru(hlc3) + filtru(true range) × 1,414; banda inferioară = filtru − filtru(TR) × 1,414.
- Încălzire: primele 300 de zile ale fiecărei monede nu dau tranzacții (la fel pentru EMA200, pentru o pereche corectă).

## Ipoteze
- **H1 (long-only)**: închidere zilnică (00:00 UTC) peste banda superioară → long la open-ul zilei următoare;
  ieșire simetrică: închidere sub banda superioară → ieșire la open-ul următor. Fără stop; riscul alocat = notionalul,
  deci banii sunt % din notional per tranzacție, net de 2 × (0,05% + alunecare) și de funding real.
- **H2 (decisivă)**: aceeași construcție cu EMA200 zilnic (intrare după închidere peste EMA200, ieșire după închidere sub).
  Diferența pereche = P&L zilnic open→open Gaussian − EMA200 pe aceeași monedă și aceeași zi, pe zilele în care măcar una
  are poziție; grupat pe zi. Dacă Gaussian nu bate EMA200, nu aduce nimic.
- **H3 (opțional, doar cu putere)**: H1 + short simetric (închidere sub banda inferioară → short, ieșire după închidere peste ea).
- Univers fără supraviețuire (monede delistate incluse), perpetue Binance USDT-M, 01.03.2020 – 29.11.2026, lichiditate
  ≥ 10 mil. $/zi la intrare. Jumătăți: A = descoperire, seif = confirmare; câștigător doar dacă trece pe amândouă.
- Null B pentru H1/H3: 50 de intrări aleatoare pe aceeași monedă, același an, aceeași parte a EMA200, aceeași direcție și
  aceeași durată. Criterii: Holm în lot (m = 3), peste 95% din null B, diferența față de null B p < 0,05, ≥ 2/3 ani
  pozitivi, pozitiv fără primele 5% (null C e înlocuit de H2). Contor M_CUM = 260.
- **Porți de putere** (fixate în cod înainte de calcul): MDE (deff3, Holm m = 3) ≤ **2% per tranzacție** (H1, H3, aceeași
  poartă ca în tot programul) și ≤ **0,03% per zi-monedă** (H2, ≈ 11% pe an).

## Etapa de putere (fără semn)
| Ipoteză | A (descoperire) | Seif (confirmare) | Decizie |
|---|---|---|---|
| H1 long-only | 2.049 tranzacții, 198 de monede, σ 37,4%, **MDE 4,63%** | 1.657, 154 de monede, σ 29,5%, **MDE 4,06%** | **sărit** |
| H2 Gaussian − EMA200 zilnic | 37.565 zile-monedă în 2.116 zile, σ 4,59%, **MDE 0,133%/zi** | 31.618 în 2.058 zile, **MDE 0,151%/zi** | **sărit** |
| H3 long + short | 4.630 tranzacții, σ 28,5%, **MDE 2,35%** | 3.807, σ 23,3%, **MDE 2,11%** | **sărit** |

Nicio ipoteză nu are putere: lotul nu se rulează cu semn și **nu se numără**. Pragurile nu se relaxează după calcul.
Un sistem de trend zilnic are tranzacții lungi și foarte volatile (σ 30–37% per tranzacție), iar istoricul perpetuelor are
doar ~6 ani: diferențe de 10–20% pe an între Gaussian și EMA200 nu se pot deosebi de zgomot (MDE ≈ 48–55% pe an).
Pentru informare: A + seif împreună ar da MDE ≈ 3,4% (H1) și ≈ 1,6% (H3), dar fără jumătatea de confirmare, deci nu se
folosește.
