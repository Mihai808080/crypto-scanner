# Pre-înregistrare — Lot AF: Naked Point of Control, daily și weekly (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de evenimente și dispersia fără semn (`mde.json`).
**Contor 127 → 130.**

## Sursa și raționamentul
Tema e din cursul gratuit al lui Jayson Casper (playlistul trimis de Mihai).
În lista lui Mihai din transcrieri, e regula (1): „naked POC daily/weekly,
reversie la prima atingere”.
- **Ce e POC-ul:** prețul cu cel mai mare volum tranzacționat într-o
  perioadă.
- **Ce susține teoria:**
  - un POC încă neatins („naked”) atrage prețul;
  - la prima atingere, prețul reacționează.
- **Raționamentul economic:** la POC s-au construit cele mai multe poziții.
  La revenire, acei participanți ies pe zero sau își apără poziția.

## Definiții (jumătatea A, 1h Binance, până la 2026-12-01)
- **POC-ul, aproximat din bare 1h:**
  - intervalul perioadei se împarte în 50 de căsuțe;
  - volumul fiecărei bare se împarte uniform pe căsuțele dintre low și high;
  - POC-ul e mijlocul căsuței cu volumul maxim.
  - E o aproximare față de un profil pe tick-uri și o declar aici.
- **Perioadele:**
  - daily = ziua UTC, 24 de bare;
  - weekly = de luni 00:00 UTC, 168 de bare.
- **Naked:** POC-ul e neatins de la începutul perioadei următoare până la prima
  bară 1h cu low ≤ POC ≤ high. Se urmăresc POC-urile daily de cel mult 30 de
  zile și cele weekly de cel mult 12 săptămâni.
- **AF1 — reacție daily:**
  - la prima atingere a unui POC daily naked, direcția e contra venirii (bara
    a deschis peste POC → long; sub → short);
  - intrare la open-ul barei următoare, ieșire după 24h.
- **AF2 — magnet daily:**
  - semnalul e prima bară 1h care închide la ≤ 1% de un POC daily încă neatins,
    fără să-l atingă;
  - direcția e spre POC;
  - intrare la open-ul barei următoare, ieșire fixă după 24h.
- **AF3 — reacție weekly:** la fel ca AF1, dar pe POC-ul săptămânal.
- **Limitare:** cel mult un eveniment de fiecare fel pe monedă și bară (se ia
  POC-ul cel mai recent).
- **Costuri și funding:** cele din `evkit`, adică comision 0,05% pe parte,
  slippage pe benzi și funding real. Lichiditatea minimă e de $10 mil.
- **Ieșirea:** fixă, la 24h. Managementul cu parțial ≥ 2R și break-even din
  curs nu e testat aici; e alt lot.

## Puterea (înainte de rezultate)
| | n | zile G | σ 24h | MDE lot m=3 (ICC 0,2) | MDE cumulat m=130 (ICC 0,2) | cost |
|---|---:|---:|---:|---:|---:|---:|
| AF1 | 129.686 | 2.486 | 8,1% | 0,25% | 0,33% | 0,27% |
| AF2 | 43.983 | 2.387 | 5,9% | 0,19% | 0,26% | 0,27% |
| AF3 | 17.344 | 1.848 | 8,6% | 0,35% | 0,47% | 0,27% |

- **Ce ar trebui să vadă testul:** un efect tranzacționabil are nevoie de un
  brut de 0,3–0,5% sau mai mult.
- **Puterea:** pentru AF1 și AF2 e la limită, dar suficientă. AF3 vede doar
  efecte mai mari, de ≥ 0,35%.

## Criteriile
Aceleași patru, toate obligatorii:
1. Holm m=3 cu media > 0;
2. bate ≥ 95% din null-ul cu direcție aleatorie;
3. > 0 în ≥ 2/3 din ani;
4. > 0 fără top 5%.

Se raportează și Holm cumulat, cu m=130. Un câștigător se confirmă o singură
dată pe seiful B. Semnul opus nu se adoptă după rezultat.

**Descriptiv (fără vot):**
- brutul;
- POC recent (≤ 1 zi, respectiv ≤ 1 săptămână) vs. POC mai vechi;
- doar monedele lichide (≥ $50 mil).
