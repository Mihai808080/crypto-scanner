# Pre-înregistrare — Lot L: basis spot–perp (2026-12-28)

**Contor cumulat: 100 → 102** (două variante: L1 = ieșire după 24h, L2 = după 4h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („basis spot-perp”).

## Ipoteza economică
Când contractul perpetuu e mult peste spot, cumpărătorii cu levier plătesc
scump ca să fie long: e cerere înghesuită, care de obicei se descarcă (prețul
perpetuului revine spre spot și, adesea, prețul scade). Invers, un perpetuu mult
sub spot arată vânzare forțată sau short-uri înghesuite, care se acoperă.
- Legătură cu lotul F (funding extrem la decontare, respins): acolo semnalul era
  rata de funding la ora decontării. Aici semnalul e **premiumul orar** (prețul
  perpetuului față de indicele spot), măsurat oricând, și ținem 4h / 24h.

## Regula — bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
- **Date:** `premiumIndexKlines` 1h din arhiva publică Binance
  (premium = (perp − index spot) / index).
- **Semnal:** premiumul la închiderea barei de 1h, |p| ≥ **0,3%**.
  - p > 0 → **SHORT**; p < 0 → **LONG**.
- **Intrare:** la open-ul barei următoare.
- **Ieșire:** L1 după **24h**, L2 după **4h** (la open-ul barei respective).
- O singură poziție pe monedă: după un semnal, moneda e ocupată 24h.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage la intrare și la ieșire pe benzile
  planului (după lichiditate); funding real pe durata poziției.

Pragul de 0,3% e valoarea inițială din `lotl.py`; nu a fost schimbat.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=2 în lot (L1, L2); se raportează și Holm m=102 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | evenimente / zi | cost mediu | σ fără semn 24h / 4h | MDE 24h (efect de design 3) | MDE 4h (efect de design 3) | MDE cumulat m=102, 24h / 4h |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 13.518 | 2.229 | 6,1 | 0,27% | 13,2% / 6,7% | 0,61% | 0,31% | 0,85% / 0,43% |

Puterea e suficientă: un perpetuu la 0,3%+ peste / sub spot care revine complet
aduce singur ~0,3–0,5% brut, plus orice mișcare de preț care urmează.

## Confirmare
Dacă L1 sau L2 câștigă, se descarcă premiumul pentru seiful B și se rulează o
dată (`run_lot.py B`) înainte să fie păstrat pentru discuția din 4 ianuarie.
