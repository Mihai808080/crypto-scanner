# Pre-înregistrare — Lot AE: ora de deschidere US pe altcoin-uri (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de evenimente și dispersia fără semn (`mde.py`, `mde.json`).
- Testul de funcționare al codului, pe 12 monede, a afișat doar numărul de
  evenimente și cota de zile long a lui AE2 pe acel subset (32%). Nu s-a
  afișat nicio medie de randament.
**Contor 125 → 127.**

## Ideea și raționamentul economic
Lista lui Mihai: „efectul orei de deschidere US pe altcoinuri”.
- **De ce ar putea exista un efect:** la deschiderea bursei din New York intră
  fluxurile instituționale (ETF-uri spot, acoperiri de bază, market-makeri cu
  program fix).
- **Ipoteza populară:** „căderea de la ora 10”, adică presiune de vânzare în
  prima oră completă după deschidere, observată la BTC.
- **Întrebarea:** se transmite această presiune la altcoin-uri, sistematic și
  destul de mare încât să acopere costurile?

## Datele și fereastra
- **Universul:** jumătatea A a perpetuelor Binance (320, fără survivorship),
  **fără BTC și ETH**. Folosim klines 1h, până la 2026-12-01.
- **Fereastra:** 10:00–11:00 ET, prima oră completă după deschiderea de la
  09:30. În UTC, asta înseamnă 14:00–15:00 vara (EDT) și 15:00–16:00 iarna
  (EST).
  - Ora de vară US e calculată după regula oficială: a doua duminică din
    martie până la prima duminică din noiembrie.
  - Ora 09:30–10:30 nu se poate folosi pe bare de 1h.
- **Zilele:** luni–vineri. Sărbătorile NYSE nu sunt scoase; sunt cam 3–4% din
  zile și le declar aici ca zgomot.
- **Intrarea și ieșirea:** intrare la open-ul barei de 10:00 ET, ieșire la
  open-ul barei de 11:00 ET.
- **Costurile:** cele din `evkit`, adică comision 0,05% pe parte și slippage
  pe benzi după lichiditate (0,02 / 0,05 / 0,10 / 0,20%). Lichiditatea minimă
  e de $10 mil (mediana pe 30 de zile).
- **Funding-ul:** real. Decontarea de la 16:00 UTC cade exact la ieșirea de
  iarnă și se include (declarat).

## Variantele (m = 2 în lot)
- **AE1 — short fix în fereastră.** Testează direct ipoteza „căderii de la
  ora 10” pe altcoin-uri.
- **AE2 — semn adaptiv, ca să nu aleg eu semnul.**
  - Direcția = semnul mediei ferestrei, calculată pe un coș egal ponderat din
    toate monedele jumătății, pe ultimele **250 de zile lucrătoare strict
    anterioare**.
  - Primele 250 de zile lucrătoare nu se tranzacționează.
  - Testează dacă există o sezonalitate persistentă de orice semn, învățată
    doar din trecut.

## Puterea (`mde.json`), înainte de rezultate
| | n | zile G | evenimente/zi | σ (1h) | MDE lot (ICC 0,2) | MDE cumulat m=127 (ICC 0,2) | cost mediu |
|---|---:|---:|---:|---:|---:|---:|---:|
| AE1 | 100.798 | 1.785 | 56 | 1,97% | 0,067% | 0,095% | 0,27% |
| AE2 | 99.135 | 1.535 | 65 | 1,98% | 0,072% | 0,102% | 0,27% |

- **Pragul economic:** ca rezultatul net să fie > 0, efectul brut trebuie să
  fie ≥ 0,27%. Asta e de 3–4 ori peste MDE, chiar și cu o corelare mai mare
  între monede (ICC 0,5 dă un MDE de ~0,10%).
- **Concluzie:** testul are putere pentru orice efect tranzacționabil.
- **Ce mă aștept:** un efect de 0,27% pe oră, la aceeași oră, pe toate
  altcoin-urile, în fiecare zi lucrătoare, ar fi enorm. Mă aștept la respingere
  pe net. Brutul e oricum informativ: arată dacă există sau nu o sezonalitate a
  orei US.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
Primar: media netă pe tranzacție, cu CI grupat pe ziua UTC (`evkit.analyze`).
1. **Holm** în lot (m=2), cu media > 0. Se raportează și Holm cumulat, cu
   m=127.
2. **Null:** bate ≥ 95% din null-ul cu direcție aleatorie (200 de
   permutări).
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de evenimente.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Verdicte:**
- CÂȘTIGĂTOR, dacă trec toate cele patru criterii;
- NECONCLUDENT, dacă media e > 0, dar p ≥ 0,05;
- RESPINS, în celelalte cazuri.

Un câștigător se confirmă o singură dată pe seiful B, cu același cod.
Semnul opus nu se adoptă după rezultat.

## Descriptiv (fără vot)
- **Brutul** fiecărei variante.
- **Placebo de oră:** aceeași tranzacție (short, 1h), pentru aceeași monedă și
  zi, la celelalte ore ale zilei UTC. Raportez diferența dintre fereastră și
  placebo, cu CI grupat pe zi. Diferența arată dacă ora US e specială sau e o
  oră oarecare.
- **Separat:** vara (EDT) vs. iarna (EST), pe ani, și doar monedele lichide
  (≥ $50 mil).
- **Pentru AE2:** cota de zile long vs. short.

## Fișiere
- `lotae.py` (evenimentele) și `mde.py` / `mde.json` (puterea);
- `run_lot.py` (rularea), cu rezultatele în `results_lotAE_A.json`.
