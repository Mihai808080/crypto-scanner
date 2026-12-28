# Pre-înregistrare — Lot W: furnizare de lichiditate după șocuri, cu ordin limită (2026-12-28)

**Contor cumulat: 113 → 114** (o variantă).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar semnalele și umplerile și a măsurat dispersia
  randamentului **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

## De unde vine ipoteza
Din loturile J, L și V (jumătatea A): după orice oră mare pe altcoin-uri, prețul
revine cu ~0,1–0,2% în 24h. Revenirea e reală, dar costul de taker (~0,27% dus-întors)
o mănâncă.
- **Ipoteza economică:** cine furnizează lichiditate după un șoc e plătit pentru
  asta (prima de lichiditate crește după mișcări mari). Un ordin limită intră mai
  ieftin (comision maker) și la un preț mai bun decât un ordin la piață.
- **Datele testului:** ideea a apărut pe jumătatea A, deci testul primar se face
  pe **seiful B** (293 de monede), unde această ipoteză nu a fost văzută. Seiful a
  mai fost folosit pentru M1 și F, dar nu pentru această familie.

## Regula — bare de 1h, seiful B
- **Semnal:** bara 1h i cu |close / open − 1| ≥ **4 ×** mediana |randamentului 1h|
  din ultimele 168 de bare. Direcție **contrară** mișcării.
- **Ordin limită:** L = close_i × (1 − d × **0,25** × |randament_i|), adică sub close
  pentru long și peste close pentru short. Valabil **2 ore** (barele i+1 și i+2).
- **Umplere:**
  - dacă open-ul barei i+1 e deja dincolo de L: execuție imediată la open, ca
    taker (comision 0,05% + slippage);
  - altfel, maker (comision **0,02%**, fără slippage), doar dacă prețul **trece**
    de L cu cel puțin 0,1% (low ≤ L × 0,999 la long, high ≥ L × 1,001 la short).
    E o regulă conservatoare față de locul în coada de așteptare.
  - Ordinele neumplute nu intră în rezultate (se raportează rata de umplere).
- **Ieșire:** la open-ul barei de la (bara umplerii + 24h), ca taker
  (comision 0,05% + slippage).
- **Funding** real pe durata poziției.
- O singură poziție pe monedă: moneda e ocupată 24h de la semnal.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacția umplută > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=1 în lot; se raportează și Holm m=114 cumulat.
2. **Null:** 200 de rulări în care fiecare semnal primește o direcție
   aleatorie, cu ordinul limită simulat pe partea aleasă (deci și umplerea se
   schimbă). Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, costurile, rata de umplere, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`, seiful B)
| semnale | umplute | rată de umplere | zile G | cost mediu | σ fără semn 24h | MDE (efect de design 3 / ICC 0,2) | MDE cumulat m=114 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 52.205 | 33.383 | 64% | 2.331 | 0,15% | 9,8% | 0,26% / 0,29% | 0,41% |

## Confirmare
Seiful B e ultimul istoric nevăzut pentru această ipoteză. Dacă W câștigă, nu
mai există istoric curat pentru confirmare: se păstrează pentru 4 ianuarie ca
**candidat la forward test** (cu ordine limită reale), nu ca strategie
confirmată.
