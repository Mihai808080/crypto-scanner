# Pre-înregistrare — Lot AP: DW3 și DCA-1H față de null-ul de REGIM (2026-12-29)

**Scrisă și publicată înainte de rulare.** Null-ul de regim pentru DW3 și
DCA-1H n-a fost calculat niciodată.

## De ce
Lotul AO (PR #104) a arătat că M1 bate null-ul de regim, adică o intrare la
întâmplare în același trend cu aceeași geometrie, cu ~0,17R. Loturile AM/AN
(#102, #103) au arătat că alte strategii nu-l bat.

DW3 și DCA-1H sunt lane-urile live ale lui Mihai:
- **Lotul AD (#95):** sunt pozitive pe 613 monede nevăzute (DW3 +0,127R pe A,
  +0,116R pe seif). Au bătut doar null-ul cu direcție aleatorie, de ≈ −0,05R.
- **Coada:** pică la criteriul „fără top 5%”.

**Întrebarea pentru 4 ianuarie:** declanșatorul lor (MSS 1h după un picior
4h + scara Fibonacci) adaugă ceva peste „intră în direcția trendului cu stopul
și ținta asta”?

## Tranzacțiile reale
Sunt exact cele din lotul AD:
- același motor `backtests/search`, neschimbat;
- aceleași ipoteze înghețate;
- aceleași filtre (lichiditate ≥ $10 mil., fără PERIOD_END);
- aceleași costuri: maker 0,02% pe umpleri și TP, taker 0,05% plus banda de
  slippage după lichiditate pe stop.

În memorie se adaugă doar `tp_px` la rezultatul `resolve_ladder`; logica nu
se atinge.

**Control:** n trebuie să fie identic cu lotul AD.
- **A:** DCA-1H 14.526, DW3 14.524.
- **B:** 12.605 / 12.605.

Dacă diferă, lotul se oprește și raportez cauza.

## Null-ul B (fix)
Pentru fiecare tranzacție reală se fac **200 de replici**. Fiecare replică:
- **Aceeași direcție.** Stopul și ținta sunt la **aceeași distanță în %** față
  de intrarea medie reală.
- **Intrarea** e la open-ul unei bare 1h. Bara se alege la întâmplare din
  **aceeași monedă și același an**, doar dintre barele cu închiderea de
  aceeași parte a **EMA200 pe 4h** (ultima bară 4h închisă) ca direcția
  tranzacției. Asta e regimul, ca în lotul AN.
- **Ieșirea**, cu ordinea motorului (TP verificat înaintea stopului; TP-ul nu
  se ia pe bara de intrare):
  - la TP;
  - la stop;
  - la close-ul barei la care se împlinește **durata tranzacției reale**.
    Ultima variantă e echivalentul ieșirii SUPERSEDED / la invalidare.
- **Costurile:**
  - intrarea e taxată ca o limită (maker 0,02%, fără slippage), la fel ca
    umplerile reale, ca să nu penalizez null-ul;
  - TP-ul e maker;
  - stopul și ieșirea la timp sunt taker, cu 0,05% plus banda de slippage;
  - funding-ul e real, prin aceeași formulă ca motorul (verificat: 0
    diferențe din 2.000).
- **Null B0 (descriptiv):** la fel, dar fără filtrul EMA.

## Criteriile (aceeași formă ca lotul AO)
1. **Primar:** media R netă reală bate ≥ 95% din cele 200 de medii null B,
   **pe A și pe seiful B**. Se aplică separat pentru DW3 și DCA-1H.
2. **Raportat:** diferența pereche pe tranzacție (R real − media replicilor
   ei), clusterizată pe zi, ca la lotul AD. Se raportează pe A, pe B și pe
   A+B.
   - **Puterea:** din erorile standard ale lotului AD (≈ 0,015R pe jumătate),
     **MDE ≈ 0,04R pe jumătate și ≈ 0,03R pe A+B**.
   - Avantajul DW3 față de null-ul vechi a fost ≈ 0,18R.
3. **Descriptiv:** null-ul B pe long și pe short; null-ul B0.

## Ce înseamnă (decis acum)
- **Trece pe A și pe B:** declanșatorul adaugă valoare peste regim. DW3
  rămâne „informație” (tot pică la coadă, asta nu se schimbă).
- **Pică:** avantajul mediu al DW3/DCA-1H e beta de regim + geometrie. Se
  raportează pentru 4 ian. ca atare, fără alt null și fără schimbări de
  reguli.

**Contorul** rămâne 146 (test de falsificare, nu creează câștigători).
