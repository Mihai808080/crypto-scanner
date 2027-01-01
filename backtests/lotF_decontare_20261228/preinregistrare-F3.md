# Pre-înregistrare — F3: revenirea după decontare când funding-ul e foarte extrem, pe SEIF (2026-12-28)

**Contor cumulat: 95 → 96.**

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_f3.py`.
- Pe seiful B s-au **numărat** doar evenimentele (`mde_f3.json`).
- Pe seif nu s-a calculat niciun randament. σ vine din jumătatea A.

## De unde vine
În lotul F, varianta F2 a avut un brut real, dar netul negativ.
- **Descriptiv, ales după rezultate:** banda |funding anterior| ≥ 0,3% a dat
  +0,67% brut și **+0,31% net** pe jumătatea A (n=5.244).
- Fiind aleasă după rezultate, se testează **o singură dată pe date
  nevăzute**: seiful B, cu 293 de contracte perpetue. Seiful a fost folosit
  doar pentru M1 (lotul Z), niciodată pentru o ipoteză F.

## Regula (identică cu F2, plus pragul nou)
- **Eveniment:** decontarea T la care |rata decontării anterioare| ≥ **0,3%**.
- **Direcția:** **cu** partea aglomerată (r > 0 → long, r < 0 → short).
- **Intrare și ieșire:** intrare la deschiderea barei 1h de la T, ieșire la
  deschiderea barei de la T+2h. Nicio poziție nu e ținută peste o decontare.
- **Lichiditate și costuri:** lichiditate ≥ $2 mil (mediana pe 30 de zile);
  ordine la piață, cu comision 2 × 0,05% plus slippage pe benzile planului.
- **Cod:** `lotf.py` neschimbat; `run_f3.py` doar filtrează pragul și
  universul.

## Criterii (toate patru obligatorii)
1. Net mediu > 0, cu **p < 0,05** (cluster pe ziua UTC, t). Un singur test
   de confirmare; se raportează și Holm m=96 cumulat.
2. Depășește ≥ 95% din cele 200 de rulări null cu direcție aleatorie.
3. Net > 0 în ≥ 2/3 din anii cu ≥ 30 de evenimente.
4. Net > 0 și fără cele mai bune 5% din evenimente.

**Dacă netul e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”, nu
„respins”.**

## Putere (`mde_f3.json`)
| n pe seif | zile G | σ (din A) | MDE (α=0,05, efect de design 3) | MDE (ICC 0,2) | MDE cumulat m=96 |
|---:|---:|---:|---:|---:|---:|
| 4.264 | 988 | 4,9% | **0,37%** | 0,27% | 0,42–0,56% |

**Putere modestă:** efectul de pe A (+0,31%) e chiar la marginea MDE-ului,
iar un efect ales după rezultate e de obicei supraestimat.
- Un rezultat pozitiv pe seif ar fi convingător.
- Un rezultat negativ ar închide ideea.
- Un rezultat nul ar rămâne neconcludent.
