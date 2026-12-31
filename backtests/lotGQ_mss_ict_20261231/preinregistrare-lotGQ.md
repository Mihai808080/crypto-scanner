# Preînregistrare — lot GQ (31 dec. 2026): MSS „corect” ICT 2022 contra varianta actuală a scannerului (DCA-1H)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgq.py` (constructori), `sim_gq.py` (simulare), `stats_gq.py` (MDE și rulare), `parity_gq.py`.

## De ce
- Documentarea Muse a lui Mihai descrie modelul ICT 2022: bias pe timeframe mare, sweep de lichiditate în killzone, MSS cu displacement (lumânări mari, FVG rămas), intrare pe retragere în FVG suprapus cu OTE 0,62–0,79 (Fib pe piciorul de displacement), stop dincolo de sweep, țintă lichiditatea opusă.
- Scannerul actual (DCA-1H) are: picior 4h, armare la retragerea de 0,786, MSS 1h **fără** displacement, FVG, sweep sau killzone, scară DCA 0,5 / 0,618 / 0,786.

## Verificare în registru
- MSS1–4, MSS-L*, DCA-* (loturile 2–8) folosesc MSS-ul fără aceste cerințe.
- Lotul AU (FVG) a testat FVG-ul ca semnal de sine stătător, nu ca filtru de MSS, și nu modelul ICT complet.
- **Nou → se numără.**

## Date și motor
- **Universul A din `perp_univ`** (bare de 5m Binance perp → 15m/1h/4h; acoperirea efectivă a ieșit dec. 2021 – nov. 2026, după încălzire), **fără cele 12 simboluri SEARCH** pe care s-a construit DCA-1H. Monedele sunt deci nevăzute la dezvoltarea scannerului.
- **Motorul de execuție e al scannerului** (`backtests.search.engine`), neschimbat:
  - umpleri limit (trecere strictă);
  - costuri maker 0,02% (TP maker; stop/invalidare taker 0,05% + slippage);
  - funding real;
  - unitatea e **BANI pe riscul total alocat** al scării (regula lui Mihai din 29 dec.).
- **Costuri reale suplimentare:**
  - doar tranzacțiile cu o lichiditate mediană pe 30 de zile ≥ $10M/zi;
  - la ieșirile taker, slippage-ul crește după lichiditate (0,02% / 0,05% / 0,10% / 0,20%, ca în evkit) peste cel din motor.
- **Paritate:** copia `mss_filtered` fără filtre dă **aceleași evenimente** ca `signals.mss_retrace` original (verificat pe ACTUSDT și 1000LUNCUSDT).

## Variante
| Id | Ce e |
|---|---|
| **REF** | DCA-1H exact. Referință, descriptivă, nenumărată. |
| **A** | DCA-1H + displacement la MSS: corpul barei de MSS ≥ **1,0 × ATR14(1h)** în sensul piciorului **și** un FVG în același sens în ultimele două triplete de bare. Scara neschimbată. |
| **B15 / B1H** | Modelul ICT 2022 complet pe 15m / 1h (detaliile mai jos). |
| **C** | Scara DCA păstrată, declanșator întărit: condițiile lui A + **sweep** (extremul retragerii a luat un pivot 1h confirmat, k = 2, format în ultimele 48 de bare) + **killzone** (bara de MSS se deschide la 07–10 sau 12–15 UTC). |

**Modelul ICT 2022 complet (B15 / B1H):**
- **Bias:** sensul ultimului picior 4h confirmat (aceeași definiție ca scannerul).
- **Sweep:** în killzone, o bară trece dincolo de ultimul pivot confirmat (k = 2) de pe partea opusă bias-ului.
- **MSS:** în următoarele 12 bare, close dincolo de ultimul pivot de pe partea bias-ului format înainte de sweep, cu corp ≥ 1,0 × ATR14 și un FVG format după sweep.
- **Fib și intrare:** Fib pe piciorul de displacement; OTE 0,62–0,79. Intrare limit la marginea suprapunerii FVG ∩ OTE; fără suprapunere, nu se intră. Limita e valabilă 48 de bare.
- **Stop:** extremul sweep-ului ± 0,1 × ATR14.
- **Țintă:** ultimul pivot de pe partea bias-ului, dinainte de sweep (max. 200 de bare), aflat dincolo de piciorul de displacement; fără un astfel de pivot, nu se intră.
- **Ce n-am inclus:** variantele de bias pe daily/weekly, intervalele exacte de killzone pe ora New York cu DST și filtrul de zi a săptămânii. Sunt alegeri de implementare, declarate aici.

## Testare
- Familia are 4 ipoteze (A, B15, B1H, C); Holm în lot pe cele care trec poarta. Eroarea standard e grupată pe zi.
- **Criterii de câștigător (toate):**
  - Holm în lot și medie > 0 (în bani);
  - **bate REF** (media > media DCA-1H pe aceleași monede);
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - ambele jumătăți cronologice pozitive.
- Holm cumulat cu M_CUM = 500.
- **Poarta de putere:** MDE ≤ 0,15 (bani/risc), ICC 0,2 pe zi, Holm m = 4.

## MDE (`mde_GQ.json`, fără semn)
| Id | Tranzacții | rms | deff | MDE | Decizie |
|---|---|---|---|---|---|
| REF | 6.725 | 0,91 | 1,64 | 0,048 | referință |
| **A** | 803 | 0,84 | 1,10 | **0,104** | rulează |
| **B15** | 3.157 | 1,70 | 1,34 | **0,117** | rulează |
| B1H | 1.007 | 1,70 | 1,13 | 0,191 | **sărit**, nenumărat |
| C | 216 | 0,90 | 1,05 | 0,210 | **sărit**, nenumărat (sweep + killzone lasă prea puține armări) |

- Universul: 315 monede cu date (6 fără bare suficiente, sărite).
- Holm în lot cu m = 2 (A și B15). **Contor +2** (406 → 408). Rulare: `python stats_gq.py run`.

## Corectură (31 dec. 2026, cerută de Mihai) — scrisă ÎNAINTE de re-simulare
- **Eroarea:** în `k5_*.json.gz`, coloana 5 e deja volumul în dolari. `lotgq.load` calcula lichiditatea zilnică ca volum × preț.
  - Filtrul de ≥ $10M/zi și treptele de slippage erau greșite: monedele ieftine erau excluse, iar cele scumpe treceau mereu.
- **Reparația:** doar linia de lichiditate (`dv += r[5]`). Regulile, variantele, costurile și criteriile rămân identice.
- **Rezultatele v1** sunt păstrate în `v1_*.json`/`v1_*.log`, iar cache-ul v1 în `.cache/lotGQ_v1_lichiditate_gresita`.
- **Procedura:**
  - re-simulare completă;
  - MDE recalculat cu aceeași poartă (0,15, Holm m = 4);
  - rulare cu semn pe variantele care trec.
- **Contor:**
  - A și B15 sunt deja numărate (+2), deci nu se mai numără o dată;
  - B1H și C (sărite în v1) se numără doar dacă acum trec poarta;
  - verdictul final e cel corectat.
