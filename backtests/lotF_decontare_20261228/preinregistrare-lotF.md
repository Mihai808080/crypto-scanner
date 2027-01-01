# Pre-înregistrare — Lot F: deriva prețului în jurul decontării funding-ului (2026-12-28)

**Contor cumulat: 93 → 95** (două variante, F1 și F2).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a calculat doar numărul de evenimente și dispersia randamentelor
  pe 2 ore; dispersia nu depinde de direcție, deci nu arată efectul.
- Niciun parametru nu se schimbă după rezultate.

**Notă pentru Mihai:** lotul folosește funding-ul doar ca **semnal de
aglomerare**. **Nu e carry (P5):** nicio poziție nu e deschisă în momentul
decontării, deci nu se plătește și nu se încasează funding.

## Ipoteza economică
Când funding-ul e extrem, partea aglomerată (de exemplu longurile, care
plătesc) are un motiv concret și la oră fixă să-și închidă pozițiile chiar
înainte de decontare, ca să nu plătească.
- **F1:** presiunea de închidere mișcă prețul **împotriva** părții aglomerate
  în cele 2 ore dinainte de decontare.
- **F2:** după decontare, pozițiile se redeschid, deci prețul **revine** în
  favoarea părții aglomerate în următoarele 2 ore.

## Date și evenimente
- **Univers:** jumătatea A (320 de contracte perpetue nevăzute). Seiful B n-a
  fost folosit pentru această ipoteză.
- **Perioada:** până la 2026-12-01.
- **Eveniment:** decontarea T (marcajul real din arhivă, rotunjit la oră),
  când rata decontării **anterioare** are |r| ≥ **0,05%**, adică de 5 ori rata
  de bază.
  - Rata de la T nu e cunoscută dinainte în arhivă; se folosește doar ce e
    publicat înainte de intrare.
- **Direcția:**
  - r > 0 (longurile plătesc): F1 = short, F2 = long;
  - r < 0: invers.
- **Lichiditate:** mediana volumului zilnic pe ultimele 30 de zile încheiate,
  ≥ $2 mil.
- **F1:** intrare la deschiderea barei 1h de la T−2h, ieșire la deschiderea
  barei de la T.
- **F2:** intrare la deschiderea barei de la T, ieșire la deschiderea barei de
  la T+2h.
- **Costuri:** ordine la piață, deci comision 2 × 0,05% plus slippage la
  intrare și la ieșire, după benzile planului. **Costul mediu e 0,34% pe
  trade.**

## Statistica și criteriile (pe variantă; toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randament net mediu pe eveniment > 0.
   - CI 95% grupat pe ziua UTC a decontării, t, p bilateral.
   - **Holm m=2** în lot; se raportează și Holm m=95 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie pe aceleași evenimente.
   Varianta trebuie să depășească ≥ 95% din ele.
3. **Ani:** randament net > 0 în ≥ 2/3 din anii cu ≥ 30 de evenimente.
4. **Coada:** > 0 și fără cele mai bune 5% din evenimente.

**Raportat fără vot:**
- randamentul brut, înainte de costuri;
- benzile de lichiditate și benzile de funding;
- partea long și partea short;
- stres cu costuri dublate.

## MDE (`mde.json`)
| n evenimente | zile G | σ pe 2h | MDE (efect de design 3, Holm m=2) | MDE (ICC 0,2) | MDE cumulat m=95 |
|---:|---:|---:|---:|---:|---:|
| 59.665 | 2.366 | 3,3% | **0,07%** | 0,10% | 0,10–0,14% |

- MDE-ul e mult sub costul mediu (0,34%), deci testul poate vedea orice
  efect relevant economic.
- Dacă brutul iese pozitiv, dar sub cost, raportul spune: **„semnal real,
  neprofitabil”**.

## Confirmare
Dacă o variantă câștigă, ea rulează o dată pe seiful B, cu aceleași reguli
(ca la lotul Z), înainte de orice propunere.
