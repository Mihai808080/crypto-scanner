# Pre-înregistrare — Lot AB: lead-lag BTC → altcoin pe 5 minute (2026-12-29)

**Contor cumulat: 119 → 121** (două variante: AB1 = ieșire după 15 minute,
AB2 = după 1h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Pragul T = 1% a fost ales doar după **numărul** mișcărilor BTC (716
  evenimente separate în 423 de zile). E la fel de rar ca pragul de 2%/1h din
  lotul N.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** a mea, varianta fină a lotului N (ideea lui Mihai „lead-lag
BTC→altcoin”), respins pe 1h.

## Ipoteza economică
Lotul N a arătat că pe 1h altcoin-urile se aliniază cu BTC **în aceeași oră**,
deci ora următoare nu mai aduce nimic (+0,02% brut).

La frecvență mare, corelațiile dintre active scad (efectul Epps): altcoin-urile
mai puțin lichide incorporează mișcarea BTC cu o întârziere de câteva minute.
Dacă întârzierea e de ordinul minutelor, după o bară mare de 5 minute pe BTC
altcoin-urile ar trebui să continue în aceeași direcție.

## Regula — bare de 5 minute, jumătatea A (320 de contracte perpetue nevăzute)
- **Semnal:** bara 5m a perpetuului BTCUSDT cu |close / open − 1| ≥ **1%**
  (dec. 2021 – nov. 2026).
- **Tranzacție:** pe fiecare altcoin din jumătatea A, intrare la open-ul barei
  5m de la **ts + 5m** (imediat după închiderea barei BTC), **în direcția
  mișcării BTC**.
- **Ieșire:** AB1 la open-ul barei 5m de după **15 minute**, AB2 după **1h**.
- O singură poziție pe monedă: moneda e ocupată 1h de la intrare (barele BTC
  ≥ 1% consecutive nu dublează poziția).
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- Dacă bara de intrare sau de ieșire lipsește, evenimentul nu intră.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.
- Date: bare 5m din arhiva publică Binance, doar pe zilele lichide (aceleași
  fișiere ca la S și AA, plus BTCUSDT).

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**: toate altcoin-urile de după
     aceeași mișcare BTC sunt foarte corelate, deci contează ca un singur grup.
   - Holm m=2 în lot; se raportează și Holm m=121 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:**
- brutul, componentele costului, partea long / short, stresul cu costuri
  dublate;
- **sensibilitatea la întârziere:** aceleași evenimente cu intrarea o bară mai
  târziu (ts + 10m, `AB_DELAY=1`). Intrarea fix la închiderea barei BTC e
  optimistă, pentru că în practică ordinul ajunge după câteva secunde;
- separat altcoin-urile care în bara BTC au rămas în urmă (mișcare proprie
  mai mică decât a BTC) și cele care au ținut pasul.

## MDE (`mde.json`)
| n | zile G | tranzacții / zi | cost mediu | σ fără semn 15m / 1h | MDE 15m: efect de design 3 / ICC 0,2 | MDE 1h: efect de design 3 / ICC 0,2 |
|---:|---:|---:|---:|---:|---:|---:|
| 47.366 | 423 | 112 | 0,27% | 1,9% / 3,0% | 0,05% / 0,13% | 0,07% / 0,21% |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,29% pe 15m și 0,46% pe 1h.
- Un efect de întârziere care merită tranzacționat ar trebui să acopere
  costul de 0,27%. Testul are putere pentru câteva zecimi de procent net pe
  15 minute și, în ipoteza realistă de corelație, și pe 1h.

## Confirmare
Dacă AB1 sau AB2 câștigă, descarc datele de 5 minute pentru seiful B și rulez
o singură dată `run_lot.py B` înainte să fie păstrat pentru discuția din
4 ianuarie.
