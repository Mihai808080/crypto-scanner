# Pre-înregistrare — Lot N: lead-lag BTC → altcoin pe 1h (2026-12-28)

**Contor cumulat: 106 → 108** (două variante: N1 = ieșire după 1h, N2 = după 4h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („lead-lag BTC→altcoin 1h după mișcare ≥±2% BTC”).

## Ipoteza economică
Informația nouă ajunge întâi în BTC, piața cea mai lichidă. Altcoin-urile mai
puțin lichide, urmărite de mai puțini market-makeri, ar ajusta cu întârziere,
deci după o oră mare pe BTC ar continua în aceeași direcție.

## Regula — bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
- **Semnal:** bara 1h a perpetuului BTCUSDT cu |close / open − 1| ≥ **2%**
  (1.029 de ore între sept. 2019 și nov. 2026).
- **Tranzacție:** pe fiecare altcoin din jumătatea A, intrare la open-ul barei
  următoare, **în direcția mișcării BTC**.
- **Ieșire:** N1 după **1h**, N2 după **4h**.
- O singură poziție pe monedă: moneda e ocupată 5h de la semnal (ore BTC
  consecutive ≥ 2% nu dublează poziția).
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**: toate altcoin-urile de după aceeași
     oră BTC sunt foarte corelate, deci contează ca un singur grup.
   - Holm m=2 în lot; se raportează și Holm m=108 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | tranzacții / zi | cost mediu | σ fără semn 1h / 4h | MDE 1h: efect de design 3 / ICC 0,2 | MDE 4h: efect de design 3 / ICC 0,2 |
|---:|---:|---:|---:|---:|---:|---:|
| 37.489 | 555 | 67,5 | 0,26% | 2,9% / 5,0% | 0,08% / 0,17% | 0,14% / 0,30% |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,34% pe 1h și 0,59% pe 4h.
- Testul are deci putere pentru un efect de întârziere de câteva zecimi de
  procent, adică exact mărimea care ar trebui să acopere costul de 0,26%.

## Confirmare
Dacă N1 sau N2 câștigă, se rulează o dată pe seiful B (`run_lot.py B`) înainte
să fie păstrat pentru discuția din 4 ianuarie.
