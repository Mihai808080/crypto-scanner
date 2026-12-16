# Reguli de lucru în repo-ul crypto-scanner

Acest fișier e contractul comun pentru orice agent care lucrează aici —
Muse sau Claude Code. Regulile de mai jos nu sunt sugestii: sunt condițiile
în care munca poate fi verificată și merge-uită de Mihai.

## Cine face ce

- **Muse** — arhitectură, măsurare, verificare independentă.
- **Claude Code** — implementare și backtest pe brief.
- **Mihai** — decizii și merge. Nimeni altcineva nu merge-uiește.

## Flux de lucru

0. **Înainte de orice lucru care atinge alertele, jurnalul sau universul
   de monede, citește `docs/briefs/CRYPTO-INTEL-SYNC.md`** — fișierul de
   sincronizare cu proiectul Crypto Intel al lui Mihai (schimbări recente,
   stare de producție, decizii). Muse îl actualizează la fiecare schimbare.
1. Lucrul pornește dintr-un brief în `docs/briefs/` (vezi
   `docs/briefs/README.md` pentru convenție).
2. Implementarea se face pe branch separat, livrată ca PR (stacked peste
   branch-ul indicat în brief, dacă e cazul). **Niciodată push pe main.**
3. Rezultatele se raportează în `docs/briefs/results/<BRIEF>-results.md`
   + PR. Coordonatorul verifică independent înainte de merge.
4. Merge-ul îl face Mihai, după revizuire.

## Reguli obligatorii

- **Teste înainte de PR:** `python3 -m unittest discover -s tests` — toată
  suita trece, plus o rulare uscată fără credențiale reale pentru orice
  entrypoint nou. Codul nou vine cu teste noi.
- **Anti-look-ahead mecanic:** doar bare închise, pivoturi confirmate,
  test de sanitate pe date trunchiate pentru funcțiile cauzale (valorile
  pe seria completă la indicii comuni = valorile pe seria trunchiată).
  Look-ahead-ul e eroare de cod, nu opinie statistică.
- **Niciun secret** în cod, loguri sau rapoarte. Secretele trăiesc doar în
  GitHub Actions secrets / Netlify. Nicio rulare de test nu folosește
  credențiale reale de trading.
- **Parametrii SFP validați sunt înghețați** (`sfp.py`: BUFFER, TOL,
  PIVOT_K, EQ_LOOKBACK, CVD_WIN, MIN_STOP_PCT, FUNDING_PCTILE, WINDOWS,
  ROUND_STEP). Nu se modifică fără re-backtest documentat în PR.
- **Comentarii și mesaje de commit în română.**
- **Măsurare onestă:**
  - jurnal orb și complet — fiecare semnal logat la momentul semnalului,
    inclusiv cele suprimate de porți, cu motivul suprimării;
  - prețuri executabile (open-ul barei următoare / fill de limit), nu
    close-ul barei de semnal;
  - costuri complete: fees + slippage + funding;
  - criterii de oprire scrise înainte de rezultate;
  - benzi etichetate: exploratoriu (fără size) vs confirmatoriu (date
    forward noi, criterii scrise înainte).

## Constrângeri de date (verificate)

- **Binance futures** (`fapi.binance.com`) răspunde **451** de pe GitHub
  Actions și alte rețele. Mirror-ul spot `data-api.binance.vision`
  funcționează și include taker-buy real (CVD real).
- **MEXC contract API** poate răspunde **403** (Akamai) de pe unele
  rețele: tratare best-effort cu fallback și log, o singură încercare,
  fără retry agresiv.
- **GitHub App-ul Muse nu poate împinge `.github/workflows/`** (lipsește
  permisiunea Workflows). Fișierele de workflow se livrează ca fișiere în
  repo + notă în PR, pentru adăugare manuală de Mihai.
- Când sursa nu expune taker-buy (MEXC), CVD-ul se marchează lipsă
  (`tb=None`), nu se inventează.

## Structura repo-ului

- `scanner.py`, `sfp.py`, `fmt.py` — sistemul v1 (forward test + SFP).
- `features.py`, `regime.py`, `data2.py`, `playbooks.py`, `journal2.py`,
  `measure.py`, `risk.py`, `v2_scan.py` — fundația v2 (regim-întâi,
  playbook-uri măsurate separat).
- `tests/` — teste unitare (doar stdlib; `requirements.txt` = `requests`).
- `docs/playbooks/` — brief-uri pre-înregistrate per playbook.
- `docs/briefs/` — brief-uri de lucru executabile + `results/`.
- `backtests/` — cod de backtest pe brief (creat la prima livrare).
