# Pre-înregistrare — Lot AA: impuls cu open interest în creștere pe 5 minute (2026-12-28)

**Contor cumulat: 117 → 119** (două variante: AA1 = ieșire după 1h, AA2 = după 4h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- Lotul S (aceleași date, OI în **scădere**) a terminat de rulat, dar
  rezultatul lui **nu a fost citit** când am scris acest fișier. Ideea, regula
  și pragurile AA au fost fixate înainte.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Pragurile sunt **aceleași ca la S** (K = 8, Y = 1,5%), deci nu am ales
  nimic nou. Numărarea pe 22 de monede a dat 1.210 evenimente, aproape cât la
  S (1.226).
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** a mea, complementul lotului S (ideea lui Mihai cu lichidările pe
5 minute).

## Ipoteza economică
La S, open interest-ul **scade** în timpul mișcării extreme: pozițiile sunt
închise forțat, deci fluxul nu e informat și prețul ar trebui să revină.

Aici open interest-ul **crește** brusc în timpul mișcării: se deschid poziții
**noi**, agresiv și voluntar.
- Un flux mare și voluntar e mai probabil informat (modelul Kyle, 1985).
- La traderi circulă regula „preț sus + OI sus = trend puternic”.
- Deci aștept **continuare** în direcția mișcării.

## Regula — bare de 5 minute, jumătatea A (320 de contracte perpetue nevăzute)
- **Eveniment** pe bara 5m care începe la ts, ambele condiții:
  - |close / open − 1| ≥ **8 ×** mediana |randamentului 5m| din ultimele
    **288 de bare** (24h, fără goluri);
  - open interest-ul **crește** cu **≥ 1,5%** între instantaneul de la ts și
    cel de la ts + 5m.
- **Direcție:** **în sensul** mișcării (după o urcare → long; după o cădere →
  short).
- **Intrare:** la open-ul barei 5m de la **ts + 10m** (bara de la ts + 5m e
  lăsată ca siguranță pentru publicarea OI).
- **Ieșire:** AA1 la open-ul barei 5m de după **1h**, AA2 după **4h**.
- O singură poziție pe monedă: moneda e ocupată 4h de la intrare.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- Dacă bara de ieșire lipsește, evenimentul nu intră.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.
- Date: bare 5m + open interest 5m din arhiva publică Binance, din
  **dec. 2021**, doar pe zilele lichide (aceleași fișiere ca la S).

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua evenimentului**.
   - Holm m=2 în lot; se raportează și Holm m=119 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | tranzacții / zi | cost mediu | parte long | σ fără semn 1h / 4h | MDE 1h: efect de design 3 / ICC 0,2 | MDE 4h: efect de design 3 / ICC 0,2 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 15.520 | 1.797 | 8,6 | 0,27% | 79% | 7,2% / 8,7% | 0,31% / 0,28% | 0,37% / 0,34% |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,52% pe 1h și 0,63% pe 4h.
- O continuare care merită tranzacționată ar trebui să aducă cel puțin
  0,5–1% brut după o mișcare de 8 × cea obișnuită, adică 0,25–0,75% net.
  Testul are putere pentru această mărime.

## Confirmare
Dacă AA1 sau AA2 câștigă, descarc datele de 5 minute pentru seiful B și rulez
o singură dată `run_lot.py B` înainte să fie păstrat pentru discuția din
4 ianuarie.
