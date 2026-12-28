# Pre-înregistrare — Lot AC: volatilitate scăzută → breakout cu volum, pe 4h (2026-12-29)

**Contor cumulat: 121 → 123** (două variante: AC1 = ieșire după 24h, AC2 =
după 48h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („volatilitate scăzută → breakout direcțional cu
confirmare volum”).
- Lotul Q a testat aceeași regulă pe daily și a fost sărit fără rulare: doar
  409 evenimente, MDE 3,8–6,3%.
- Pe bare de 4h, aceleași definiții (în număr de bare) dau mult mai multe
  evenimente.

## Relaxarea pragurilor (declarată, doar după numărul de evenimente)
Pe primele 40 de monede din A, numărând doar evenimentele:

| compresie (percentilă) | volum (× media) | evenimente |
|---:|---:|---:|
| 20% | 2,0 | 613 (pragurile lotului Q) |
| 20% | 1,5 | 932 |
| 30% | 2,0 | 868 |
| **30%** | **1,5** | **1.256 (ales)** |

Am ales varianta cu cele mai multe evenimente. Randamentele nu au fost
privite.

## Ipoteza economică
Volatilitatea vine în valuri: după o perioadă liniștită urmează de regulă o
mișcare mare.
- Când prețul iese din canalul ultimelor zile **cu volum mare**, ieșirea e
  susținută de participanți reali, nu de câteva ordine.
- Deci mișcarea ar trebui să continue în direcția breakout-ului.

## Regula — bare de 4h, jumătatea A (320 de contracte perpetue nevăzute)
- **Bare 4h UTC** (00, 04, 08, 12, 16, 20) construite din bare de 1h
  complete, pe toată istoria disponibilă (până în nov. 2026).
- **Compresie:** volatilitatea realizată pe 10 bare (abaterea standard a
  randamentelor 4h log), măsurată la bara dinaintea breakout-ului, e în cele
  mai joase **30%** din valorile ei pe ultimele 180 de bare (30 de zile;
  minim 120 de valori).
- **Breakout:** close-ul barei peste maximul high-urilor din cele **20 de
  bare** anterioare (~3,3 zile) → **LONG**; sub minimul low-urilor →
  **SHORT**.
- **Volum:** volumul barei ≥ **1,5 ×** media volumului din cele 20 de bare
  anterioare.
- **Intrare:** la open-ul barei 4h următoare.
- **Ieșire:** AC1 după **24h**, AC2 după **48h** (la open-ul barei de 1h).
- O singură poziție pe monedă: moneda e ocupată 48h de la intrare.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=2 în lot; se raportează și Holm m=123 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | tranzacții / zi | cost mediu | parte long | σ fără semn 24h / 48h | MDE 24h: efect de design 3 / ICC 0,2 | MDE 48h: efect de design 3 / ICC 0,2 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 9.831 | 1.604 | 6,1 | 0,27% | 52% | 7,8% / 10,3% | 0,42% / 0,34% | 0,56% / 0,46% |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,60% pe 24h și 0,79% pe 48h.
- Un breakout care merită tranzacționat ar trebui să aducă cel puțin
  0,5–1% net pe 1–2 zile. Testul are putere pentru această mărime.

## Confirmare
Dacă AC1 sau AC2 câștigă, se rulează o dată pe seiful B (`run_lot.py B`)
înainte să fie păstrat pentru discuția din 4 ianuarie.
