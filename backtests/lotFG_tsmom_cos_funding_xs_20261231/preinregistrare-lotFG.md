# Lot FG — preînregistrare: momentum time-series al coșului și factorul transversal de funding (31 dec. 2026, idei din literatură)

Regulile au fost fixate în cod (`lotfg.py`) înainte de orice rulare cu semn. S-a rulat doar etapa de putere (`mde_FG.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real (cache-ul CS), o singură intrare.

## Verificarea registrului (6 idei primite, 2 se testează)
- **Momentum time-series 1–4 săptămâni (Liu–Tsyvinski):** pe fiecare monedă separat e deja T5 (30 de zile, 1d) și T6
  (15 zile, 4h) din registrul din iulie, pe majore; regula din 31 dec. e să nu reiau indicatorii clasici pe alt univers.
  BR (momentum săptămânal transversal) a fost sărit, P (momentum transversal 14→7 zile) respins, FD a folosit momentumul pe 7
  zile doar condiționat de raportul de varianță. **Forma din articol — momentumul pieței, aici al coșului larg de altcoin-uri,
  ca filtru de direcție — n-a fost testată: H1 (1 săptămână), H2 (4 săptămâni).**
- **Factorul transversal de funding** (long funding mic / short funding mare): FE a folosit volatilitatea funding-ului, EW
  combinația OI + funding, F deriva la decontare, L prima de bază (= carry P5). Nivelul funding-ului ca factor transversal n-a
  fost testat: **H3, H4.** Notă: P5 (funding carry) rămâne exclus de Mihai; dacă H3/H4 ar trece, se confirmă cu Mihai pe
  4 ianuarie înainte de orice lane.
- **Factorul de mărime (Liu–Tsyvinski–Wu):** **duplicat, nenumărat** — lotul ES (respins).
- **Volatilitatea după expirarea Deribit (straddle):** **fără date, nenumărat** — nu există prețuri istorice gratuite pentru
  opțiunile de 12h; arhiva publică de tranzacții Deribit (CI) începe în dec. 2024. Creșterea volatilității realizate după
  expirare singură nu e o strategie în bani (straddle-ul plătește volatilitatea implicită, care o include).
- **Lead-lag fluxuri on-chain spre burse (SOL/ETH, burst):** ETH zilnic = **duplicat** BX (respins); SOL și date orare =
  **fără sursă gratuită**. Nenumărat.
- **Pinning la max-pain în ultimele 48h:** **fără date, nenumărat** — aceeași lipsă ca la lotul max-pain din 30 dec. (OI
  istoric pe strike nu e public); direcția din jurul expirării lunare e deja DO (respins). Nu diferă.

## Regula
La fiecare formare F a cache-ului CS (la 3 zile, 00:00 UTC), universul nevăzut (613 perpetue):
- **Coșul** = media egală a monedelor cu formare la F (≥ 20). m7 / m28 = media pe monede a Σ log(1 + randament zilnic) pe
  zilele F−7..F−1 / F−28..F−1 (≥ 6/7, respectiv ≥ 24/28 zile).
- **H1:** m7 > 0 → coșul LONG, m7 < 0 → coșul SHORT. **H2:** la fel cu m28.
- **fu** = media ratelor de funding Binance decontate în [F − 7 zile, F) (≥ 7 decontări). Quintile (≥ 20 de monede).
- **H3:** quintila cu funding mic → **LONG**. **H4:** quintila cu funding mare → **SHORT**. Funding-ul încasat/plătit e în
  randament (real).
- Ieșire **72h (primar)**; 24h și 168h (rebalansare săptămânală) descriptive.

## Null-uri, criterii, contor
- H1/H2: **null B** = 100 de formări aleatoare ale coșului, același an, la > 14 zile, aceeași parte a EMA200 a indicelui
  coșului, aceeași direcție; **null C** = aceeași direcție la toate formările din același an.
- H3/H4: null B ca în loturile transversale; null C = quintila din mijloc.
- Câștigător = toate cele 6 criterii (Holm m = 4), plus Holm cumulat pe M_CUM = 400.

## Etapa MDE (nesemnat)
| H | evenimente | formări | σ 72h | MDE 72h (deff 3) | MDE pe clustere |
|---|---|---|---|---|---|
| H1 | 733 | 733 | 7,9% | **1,70%** | 0,98% |
| H2 | 733 | 733 | 7,9% | **1,70%** | 0,98% |
| H3 | 17.537 | 762 | 16,3% | **0,71%** | 1,01% |
| H4 | 16.909 | 762 | 17,4% | **0,78%** | 1,05% |

Toate trec poarta de 2%, deci **rulează**. Contorul urcă de la 357 la **361**.
