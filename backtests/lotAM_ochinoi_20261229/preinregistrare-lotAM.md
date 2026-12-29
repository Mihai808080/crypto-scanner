# Pre-înregistrare — Lot AM: finalistele „ochi noi" din 22 dec. pe universul nevăzut (2026-12-29)

**Scrisă și publicată înainte de orice randament cu semn.** S-au calculat doar
numărul de tranzacții și dispersia simetrică, fără semn (`mde.json`).
**Contor 140 → 145.**

## Sursa
Pe 22 dec. 2026, la cererea lui Mihai („ochi noi”), am rulat în `trader-lab`
o căutare mare:
- 27.648 de variante pe 10 perpetue Binance: BTC, ETH, SOL, XRP, DOGE, BNB,
  ADA, LINK, AVAX, SUI;
- selecție ian.–aug. 2026, confirmare sept.–dec. 2026 (pe 4h);
- 1.287 de variante au trecut, iar opt finaliste (F1–F8) au intrat pe lista
  „pozitivelor de revăzut”.

**De ce trebuie testul decisiv:**
- Finalistele sunt alese dintre mii de variante, pe 10 monede.
- Au fost alese într-o piață în scădere (BTC ~90k → 45k).
- Majoritatea sunt doar-short.

Regula lui Mihai din 28 dec.: un test decisiv pe istoric nevăzut, înainte de
orice lane.

## Regulile
Regulile sunt copiate exact din `trader-lab/lab3.py` (`entries`, `simulate`)
și `lab.py` (`ind`):
- **Indicatori:** ATR14 Wilder, RSI14, EMA 20/50/100/200, Bollinger 20 · 2σ.
- **Intrarea:** semnalul e pe bara închisă; intrarea e la open-ul barei
  următoare.
- **Ieșirea:** stop la k·ATR, TP la rr·k·ATR, ieșire la închidere după tx
  bare. Dacă stopul și TP-ul cad în aceeași bară, contează stopul.
- **O singură poziție deschisă pe monedă.**

| | TF | familie | trend | stop | TP | max bare | direcție | efect pretins la selecție / confirmare |
|---|---|---|---|---:|---:|---:|---|---|
| F1 | 4h | RSI pullback 40/60 | EMA100 | 1,5 ATR | 1,5R | 12 | short | +1,25% / +2,30% |
| F2 | 4h | sweep 12 bare | EMA100 | 3 ATR | 1,5R | 12 | short | +1,41% / +2,39% |
| F3 | 4h | breakout 40 | stack 50/200 | 2 ATR | 0,75R | 42 | short | +0,89% / +1,16% |
| F4 | 4h | RSI pullback 35/65 | EMA200 | 2 ATR | 1R | 12 | ambele | +1,34% / +1,49% |
| F8 | 4h | revenire în banda Bollinger | EMA200 | 1,5 ATR | 1R | 12 | ambele | +0,27% / +1,84% |

**Diferențe față de `trader-lab`:**
- **Datele:** jumătatea A a universului (320 de perpetue Binance, cu
  delistate, fără cele 10 monede de selecție), 2020 → 2026-11.
- **Barele 4h:** construite din 1h, doar bare complete aliniate UTC.
- **Costurile din `evkit`:**
  - comision 0,05% pe parte;
  - slippage după lichiditate;
  - **funding real** pe durata poziției.

  `trader-lab` folosea un cost fix de 0,07% pe parte și fără funding.
- **Lichiditatea:** intrări doar la cel puțin $10 mil. pe zi (mediana pe 30 de
  zile).

## Puterea (înainte de rezultate)
Clusterele sunt pe săptămână, pentru că pozițiile țin până la 7 zile. σ e
dispersia simetrică: media pătratelor dintre direcția reală și cea opusă, fără
semn.

| | n | săptămâni G | σ | MDE lot (ICC 0,1 / 0,2) | MDE cumulat m=145 (ICC 0,2) | cost mediu | n înainte de 2024 |
|---|---:|---:|---:|---:|---:|---:|---:|
| F1 | 5.927 | 306 | 6,6% | 0,51% / 0,66% | 0,82% | 0,27% | 2.589 |
| F2 | 7.732 | 323 | 7,8% | 0,57% / 0,74% | 0,93% | 0,27% | 3.393 |
| F3 | 9.073 | 286 | 8,9% | 0,67% / 0,89% | 1,11% | 0,27% | 4.004 |
| F4 | 5.992 | 335 | 7,5% | 0,56% / 0,72% | 0,90% | 0,27% | 2.811 |
| F8 | 11.885 | 351 | 6,0% | 0,40% / 0,54% | 0,67% | 0,27% | 5.490 |

- **MDE-ul e sub efectul pretins** la toate cinci, F3 fiind la limită (0,89%).
- **Ce poate vedea testul:** dacă avantajul de pe cele 10 monede e real, el
  apare.
- **Ce nu poate vedea:** un efect mic, de 0,3–0,5%, nu poate fi separat de
  zero.

**Sărite fără putere, fără să li se calculeze vreodată randamentul:**
- **F5** (breakout 20, zilnic): 2.259 de tranzacții, MDE 1,29–1,61%, peste
  efectul pretins de +1,43–1,48%.
- **F7** (breakout 55, zilnic): 1.525 de tranzacții, MDE 2,31–2,69%, cât
  efectul pretins de +2,13%.
- **F6:** picase deja null-ul la confirmare în `trader-lab` (69%), așa că nu
  intră.

## Ce s-a testat înainte și se suprapune
Programul SEARCH (12 monede, 36 de luni) a testat mecanismele generale, nu
aceste variante:
- **B1/B3 (breakout 1h/15m):** respinse.
- **B2 (breakout 4h):** fără putere.
- **M14/M15 (reintrare RSI/Bollinger pe 4h):** în ambele direcții, fără filtru
  de trend.
- **PB2 (pullback la medie):** rulat pe cele 12 monede.

F1–F8 sunt variantele exacte alese pe 22 dec., majoritatea doar-short, cu
filtru de trend. N-au rulat niciodată pe universul A și nici pe seiful B.

## Criteriile
Toate sunt obligatorii pentru CÂȘTIGĂTOR:
1. **Holm m=5** (p grupat pe săptămână), cu media netă > 0.
2. **Bate ≥ 95% din null-ul A:** aceleași intrări, direcție aleatorie, cu
   stop și TP oglindite.
3. **Bate ≥ 95% din null-ul B (nou, motivat mai jos):** aceeași direcție, pe
   un moment aleatoriu din aceeași monedă și același an, ales doar dintre barele
   în care filtrul de trend al strategiei e îndeplinit.
4. **> 0 în ≥ 2/3 din ani** (anii cu cel puțin 30 de tranzacții).
5. **> 0 fără top 5%.**
6. **Media netă > 0 înainte de 2024-01-01.** E timp pe care căutarea din
   22 dec. nu l-a văzut deloc. Aceasta e lecția efectului lunar: replicarea pe
   timp nevăzut decide.

**De ce null-ul B:** majoritatea finalistelor sunt doar short. Un univers cu
monede delistate, care se prăbușesc, plus filtrul „sub EMA”, pot face o
strategie doar-short să bată direcția aleatorie fără ca declanșatorul să
valoreze ceva. Forward test-ul din nov. 2026 a arătat exact asta: „tot short”
bătea semnalul. Null-ul B separă declanșatorul de regim și de derivă.

**Se raportează și:**
- Holm cumulat cu m=145.
- Un CÂȘTIGĂTOR se confirmă **o singură dată pe seiful B**; pentru aceste
  reguli, seiful e neatins.
- Semnul opus nu se adoptă după rezultat.

**Descriptiv (fără vot):**
- brutul, funding-ul, rata de câștig (criteriul lui Mihai, > 50%) și PF;
- long vs. short la F4 și F8;
- doar monedele lichide (≥ $50 mil.);
- 2024+ separat;
- numărul mediu de bare ținute.

## Fișiere
- `lotam.py`: regulile și simulatorul.
- `mde.py` → `mde.json`: numărători și dispersie, fără semn.
- `run_lot.py A` → `results_lotAM_A.json`, rulat doar după ce acest fișier e
  publicat.
