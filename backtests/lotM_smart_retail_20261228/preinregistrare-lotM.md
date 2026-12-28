# Pre-înregistrare — Lot M: top traderi vs. toți utilizatorii pe Binance (2026-12-28)

**Contor cumulat: 104 → 106** (două variante: M-24 = ieșire după 24h, M-72 = după 72h).
Nu se confundă cu M1 din lotul A; aici „M” e doar litera lotului.

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** din secțiunea Smart Money / Dumb Money a lui Mihai, testată pe datele
publice Binance, unde există istoric de 5 ani (colectorul Hyperliquid are doar
câteva zile).

## Ipoteza economică
Binance publică separat poziționarea **top traderilor** (cele mai mari conturi,
după poziții) și a **tuturor conturilor**. Dacă marii jucători știu ceva mai
mult, atunci când poziționarea lor se desparte neobișnuit de mult de a
mulțimii, prețul ar trebui să meargă în direcția lor.

## Regula — zilnic, jumătatea A (320 de contracte perpetue nevăzute)
- **Date:** `metrics` din arhiva publică Binance (altcoin-urile din dec. 2021).
- **Zilnic la 00:00 UTC:**
  D = ln(raport long/short pe **poziții** la top traderi) − ln(raport long/short
  pe **conturi** la toți utilizatorii).
- z = (D − media D din cele 30 de zile anterioare) / abaterea lor standard
  (cel puțin 25 de zile disponibile).
- **Semnal:** |z| ≥ **1,5** → **urmăm top traderii**: z > 0 → long, z < 0 → short.
- **Intrare:** la 01:00 UTC (o oră de siguranță).
- **Ieșire:** M-24 după **24h**, M-72 după **72h**.
- O singură poziție pe monedă: după un semnal, moneda e ocupată 72h.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

**Notă despre prag:** pragul inițial |z| ≥ 2 a dat 6.198 de evenimente, cu MDE
0,60% (24h) / 0,97% (72h). L-am relaxat la 1,5 **doar după numărul de
evenimente** (11.563), fără vreun randament cu semn calculat.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=2 în lot; se raportează și Holm m=106 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | parte long | cost mediu | σ fără semn 24h / 72h | MDE 24h (efect de design 3) | MDE 72h (efect de design 3) | MDE cumulat m=106, 24h / 72h |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 11.563 | 1.457 | 54% | 0,28% | 8,2% / 13,3% | 0,41% | 0,66% | 0,57% / 0,93% |

## Confirmare
Dacă M-24 sau M-72 câștigă, se descarcă `metrics` pentru seiful B și se rulează
o dată (`run_lot.py B`) înainte să fie păstrat pentru discuția din 4 ianuarie.
