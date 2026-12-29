# Pre-înregistrare — Lot AG: reclaim de Value Area, cu țintă POC (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn și înainte de a citi
rezultatele lotului AF.** S-au calculat doar numărul de evenimente și dispersia
fără semn (`mde.json`). **Contor 130 → 132.**

## Sursa și raționamentul
Regula (2) din transcrierile Jayson Casper (lista lui Mihai): „VAL/VAH reclaim
țintă POC”. În market profile, e echivalentul „regulii de 80%”.
- **Ce susține teoria:** dacă prețul iese din zona de valoare a zilei
  anterioare și apoi revine în ea, ieșirea a fost respinsă. Prețul traversează
  atunci zona până la POC.
- **Raționamentul economic:** ieșirea fără acceptare (fără volum dincolo de
  margine) arată că prețul vechi e încă considerat corect.

## Definiții (jumătatea A, 1h Binance, până la 2026-12-01)
- **Profilul zilei D−1** e construit ca la lotul AF: 24 de bare 1h, 50 de
  căsuțe, volum uniform pe [low, high].
- **Value Area:** pornește de la căsuța POC-ului și se extinde spre vecinul cu
  volum mai mare, până la ≥ 70% din volum. VAL și VAH sunt marginile ei.
- **Evenimentul, în ziua D:**
  - o bară 1h închide în afara VA (sub VAL sau peste VAH);
  - o bară ulterioară din aceeași zi închide înapoi în VA;
  - se ia doar primul reclaim pe monedă și zi.
- **Direcția** e spre POC: de la VAL → long, de la VAH → short.
- **Intrarea** e la open-ul barei următoare. Evenimentul se sare dacă la
  intrare prețul e deja la sau dincolo de POC, ori dincolo de stop.
- **AG1:** ieșire la prima atingere a POC-ului (la prețul POC) sau, dacă nu e
  atins, la open după 24h.
- **AG2:** la fel ca AG1, plus stop la extremul atins în afara VA înainte de
  reclaim.
  - Ieșirea e la stop, dacă stopul e atins primul.
  - Dacă o bară atinge și stopul, și POC-ul, se ia stopul (pesimist).
- **Costuri și funding:** cele din `evkit`, adică comision 0,05% pe parte,
  slippage pe benzi (ieșirea la POC e socotită tot taker) și funding real.
  Lichiditatea minimă e de $10 mil.

## Puterea (înainte de rezultate)
| | n | zile G | σ fără semn | MDE lot m=2 (ICC 0,2) | MDE cumulat m=132 (ICC 0,2) | cost |
|---|---:|---:|---:|---:|---:|---:|
| AG1 | 84.882 | 2.465 | 4,4% | 0,13% | 0,18% | 0,27% |
| AG2 | 84.882 | 2.465 | 2,8% | 0,08% | 0,12% | 0,27% |

Un efect tranzacționabil cere un brut ≥ 0,27%, iar MDE e sub această valoare.
Testul are putere.

## Criteriile
Aceleași patru, toate obligatorii:
1. Holm m=2 cu media > 0;
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Se raportează și Holm cumulat, cu m=132. Un câștigător se confirmă o singură
dată pe seiful B. Semnul opus nu se adoptă după rezultat.

**Descriptiv (fără vot):**
- cota de evenimente în care POC-ul e atins în 24h;
- doar monedele lichide (≥ $50 mil).
