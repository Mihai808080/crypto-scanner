# Lot FF — preînregistrare: adrese active, comisioane în scădere, atenție Wikipedia, transversal (31 dec. 2026, idei Mihai)

Regulile au fost fixate în cod (`lotff.py`, `fetch_wiki_xs.py`, `check_wiki.py`, `candidati_wiki.json`) înainte de orice
rulare cu semn. S-a rulat doar etapa de putere, fără semn (`mde_FF.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real (cache-ul CS), o singură intrare.

## Verificarea registrului
- **Ideea 1 (adrese active, creștere 30 de zile, transversal):** BV a folosit adresele active în serie de timp (anomalii pe
  propria istorie), sărit fără putere; ER a folosit nivelul NVM (capitalizare / adrese²). Clasamentul transversal după
  creșterea pe 30 de zile n-a fost testat. **Nou: H1, H2.**
- **Ideea 2 (comisioane DeFiLlama, creștere 30 de zile):** EA a testat exact această creștere, dar **doar partea long**
  (quintila de sus → long, respins). Partea long e **duplicat, nenumărat**. Partea short (quintila de jos) e nouă: **H3**.
  TVL-ul era cerut doar dacă taxele n-au acoperire; au (115 tokenuri, ≥ 20 la formare din 2023), deci TVL nu se testează.
- **Ideea 3 (Wikipedia, transversal):** BY a testat doar BTC și ETH în serie de timp. Transversal e nou, dar **acoperirea
  pică**: potrivirea mecanică prin Wikidata (cod de criptomonedă P5810 / CoinMarketCap P5777) dă 15 monede din universul
  nevăzut; lista fixă de 95 de articole, verificată automat (pagina există, nu e dezambiguizare, descrierea e crypto),
  lasă 32, iar după scoaterea redirectărilor spre alt subiect (BAT → Brave, AR → Odysee, MEME/FARTCOIN → „Meme coin”,
  MELANIA → „$Trump”, USTC → articolul Terra comun cu LUNA) rămân 26. **Cel mult 19 au date în același timp**, sub minimul
  de 20 de monede la formare folosit în toate loturile transversale. H4 (w7 sus → short) și H5 (w30 sus → short) sunt
  **sărite fără acoperire, nenumărate**.

## Date (gratuite)
- CoinMetrics community AdrActCnt, cele 37 de active din EJ/ER (`.cache/lotER/cap.json`).
- DeFiLlama dailyFees, sursele și potrivirea din lotul EA (importate direct din `lotea.py`).
- Wikimedia REST pageviews (utilizatori), `.cache/lotFF/wiki.json` — descărcat, dar nefolosit (fără acoperire).

## Regula
La fiecare formare F a cache-ului CS (la 3 zile), D = ziua lui F − 2 zile.
- **a** = ln(media AdrActCnt D−29..D / media D−59..D−30), ≥ 20 de zile în fiecare fereastră.
- **g** = log((Σ comisioane F−31..F−2 + 1) / (Σ F−61..F−32 + 1)), ≥ 25 de zile în fiecare fereastră (identic cu EA).
- Quintile la fiecare formare, ≥ 20 de monede.
- **H1:** a sus (rețeaua crește) → **LONG**. **H2:** a jos (rețeaua se golește) → **SHORT**. **H3:** g jos (comisioane în
  scădere) → **SHORT**.
- Ieșire **72h (primar)**; 24h și 168h (7 zile) descriptive.

## Null-uri, criterii, contor
- **Null B:** 100 de formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200.
- **Null C:** quintila din mijloc, aceeași formare, același sens.
- Câștigător = toate cele 6 criterii (Holm m = 3), plus Holm cumulat pe M_CUM = 400.

## Etapa MDE (nesemnat), înainte de rularea cu semn
| H | evenimente | formări | σ 72h | MDE 72h (deff 3) | MDE pe clustere | ani |
|---|---|---|---|---|---|---|
| H1 | 1.989 | 419 | 12,7% | **1,59%** | 1,47% | 2021–2025 |
| H2 | 2.320 | 419 | 10,7% | **1,24%** | 1,41% | 2021–2025 |
| H3 | 1.764 | 287 | 11,6% | **1,55%** | 1,55% | 2023–2026 |

Toate trei trec poarta de 2%, deci **rulează**. Contorul urcă de la 354 la **357** (H1, H2, H3). H4, H5 și partea long a
comisioanelor nu se numără.
