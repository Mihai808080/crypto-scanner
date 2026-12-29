# Pre-înregistrare — Lot AD: DCA-1H și DW3 pe universul nevăzut (2026-12-29)

**Contor cumulat: 123 → 125** (două variante: AD1 = DCA-1H, AD2 = DW3).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar tranzacțiile, motivele de ieșire și dispersia R
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**De ce acest lot:** DCA-1H și DW3 sunt lane-uri live pe hârtie ale lui Mihai
(DCA1H, DCA1HX, DW3; DCA1HT e DCA-1H cu altă ieșire).
- Până acum au fost testate doar pe cele 12 monede de bază (lotul 6, lotul 8)
  și pe timp nevăzut 2020–23 pe aceleași monede: +0,057R, p=0,08.
- **Niciodată pe monede nevăzute, cu costuri reale.** M1, singurul câștigător
  (PR #71, #74), a trecut exact acest test.

## Regula, neschimbată
Motorul e `backtests/search` (`engine.process` + `signals.mss_retrace`),
importat identic, cu ipotezele înghețate:
- **AD1 = `hypotheses.BY_ID_LOT6["DCA-1H"]`:** picior 4h pivot k=3 cu
  înălțime ≥ 1,0 × ATR14(4h), MSS 1h pivot k=2, armare la retragerea 0,786.
  - Scară limită 0,5 / 0,618 / 0,786 cu ponderi **1/2/3**.
  - TP comun la extremul piciorului, stop comun dincolo de origine, fără
    time-stop.
  - Un setup nou îl înlocuiește pe cel vechi (ieșire SUPERSEDED).
- **AD2 = `hypotheses.BY_ID_LOT8["DW3"]`:** identic, dar cu ponderi
  **1/2/5**.
- Porțile motorului rămân: stop prea strâns (< 0,15%), cost estimat > 0,25R.

## Date și univers
- **Univers:** jumătatea A, **320 de contracte perpetue Binance USDT-M**
  nevăzute (inclusiv delistate), aceeași ca la M1.
- **Prețuri:** klines 1h Binance până la 2026-12-01. Contextul 4h e agregat
  din bare 1h complete (00/04/08/12/16/20 UTC).
- Tranzacțiile rămase deschise la capătul datelor (PERIOD_END) se scot.
- **Funding real** Binance, aplicat de motor pe fiecare umplere.
- **Costuri:**
  - ca în motor: maker 0,02% pe umplerile limită și pe TP, taker 0,05% pe
    stop și invalidare;
  - slippage-ul taker fix de 0,02% din motor (gândit pentru cele 12 monede
    de bază) e **înlocuit** cu banda planului după lichiditate:
    0,02 / 0,05 / 0,10 / 0,20%.
- **Lichiditate:** mediana volumului zilnic pe 30 de zile ≥ **$10 mil** la
  semnal.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** R net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua primei umpleri**.
   - Holm m=2 în lot; se raportează și Holm m=125 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie pe aceleași umpleri și
   ieșiri (semnul R brut + funding ales aleator, costul păstrat). Trebuie
   depășite ≥ 95% din ele.
   - Null-ul e mai slab decât cel al lotului A, care recalcula geometria
     setup-ului pe direcția aleatorie. Motorul DCA nu permite asta fără să-l
     modific.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate, R pe motiv de ieșire.

## MDE (`mde.json`)
| | n | zile G | tranzacții / zi | cost mediu | σ R fără semn | MDE: efect de design 3 / ICC 0,2 | MDE cumulat (m=125) |
|---|---:|---:|---:|---:|---:|---:|---:|
| AD1 DCA-1H | 14.526 | 2.212 | 6,6 | 0,051R | 1,08R | 0,048R / 0,040R | 0,068R / 0,057R |
| AD2 DW3 | 14.524 | 2.212 | 6,6 | 0,053R | 1,12R | 0,050R / 0,042R | 0,070R / 0,059R |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,071R (DCA-1H) și 0,073R (DW3).
- Testul poate detecta mărimea de pe lotul 6 (+0,12R) și aproape și pe cea de
  pe timpul nevăzut 2020–23 (+0,057R).
- Ieșiri: TP 30%, stop 34%, înlocuit de setup nou 36%, invalidare < 1%.
- Stopul median e de 3,3% din preț, costul median 0,038R.

## Limitare declarată
Umplerile limită sunt considerate executate la atingerea nivelului, cum face
motorul. La lotul Z, umplerea pesimistă a scăzut M1 doar de la +0,176R la
+0,166R, dar pentru DCA efectul nu e măsurat aici.

## Confirmare
Dacă AD1 sau AD2 câștigă, se rulează o dată pe seiful B (`run_lot.py B`).
- Seiful e deja folosit pentru M1, dar DCA-1H și DW3 nu au rulat niciodată pe
  el.
- Abia apoi rezultatul se păstrează pentru discuția din 4 ianuarie.
