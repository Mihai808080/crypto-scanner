# Preînregistrare — lot GR (31 dec. 2026): strategia MSS a lui Mihai (exemplul ONDO)

Scrisă și urcată **înainte** de MDE și de rularea cu semn. Cod: `lotgr.py` (reguli), `sim_gr.py` (simulare), `stats_gr.py` (MDE, rulare).

## Verificare în registru
- Față de DCA-1H/MSS1–4 diferă: sweep obligatoriu la un extrem evident, displacement și FVG obligatorii, piciorul e sweep → displacement (nu piciorul 4h dintre pivoți), activare la 0,5, scară 0,618 / 0,786 / 0,886, TP în două părți cu trailing.
- Față de GQ-B (ICT 2022) diferă prin scară, activare, TP parțial și context 4h. **Nou → se numără.**

## Regulile (precizările lui Mihai din 31 dec. incluse), simetrice long/short
1. **Sweep:** o bară 4h trece dincolo de ultimul pivot 4h confirmat (k = 3) care e și extremul ultimelor 30 de bare 4h (extrem evident). Setup-ul e în sens opus sweep-ului.
2. **Displacement contra sweep-ului:** o bară 4h de la sweep încoace cu corp ≥ 1,0 × ATR14(4h), plus un FVG format după sweep și încă neumplut la MSS.
3. **MSS:** închidere 4h dincolo de swing-ul care a dus prețul în sweep (ultimul pivot 4h confirmat dinainte de sweep), în max. 12 bare 4h de la sweep. Fără displacement și FVG nu e MSS.
4. **Piciorul:** extremul sweep-ului → extremul displacement-ului; Fib pe el.
5. **Activare la 0,5:** înainte de 0,5 nu se plasează nimic. Piciorul se extinde cu fiecare extrem nou și Fib-ul se redesenează.
   - La prima atingere a lui 0,5, nivelurile se îngheață și se plasează ordinele (umpleri de la bara 1h următoare).
   - Intrări în 3 runde: **30% la 0,618, 30% la 0,786, 40% la 0,886.**
6. **Stop:** dincolo de origine ± 0,1 × ATR14(1h). O închidere 1h dincolo de origine = idee moartă (ieșire la open-ul următor).
7. **TP în două părți:**
   - **jumătate** la extremul piciorului (maker), iar nivelurile neumplute se anulează;
   - **restul cu trailing stop**, niciodată sub intrarea medie, mutat doar în favoare la închiderea barei 1h, executat taker la atingere.
- **Execuție pe 1h, context pe 4h.**
- Un setup nou anulează o scară neumplută. Cât timp există umpleri, setup-urile noi se ignoră.

## Variante (familia are 7 ipoteze, Holm m = 7)
| Id | Scară | Filtru suplimentar | Trailing |
|---|---|---|---|
| **A_a** | 30/30/40 | — | sub ultimul swing 1h (pivot k = 2 confirmat după TP) |
| **A_b** | 30/30/40 | — | 2 × ATR14(1h) sub maximul de după TP |
| **A_c** | 30/30/40 | — | 3% sub maximul de după TP |
| **A_d** | 30/30/40 | — | Fib 0,382 al mișcării de după TP |
| **B** | fără 0,886 (50/50 la 0,618 / 0,786) | — | b |
| **C** | 30/30/40 | FVG-ul de displacement suprapus cu OTE (0,618–0,786 din picior) | b |
| **D** | 30/30/40 | sweep-ul făcut de o bară 1h deschisă în killzone (07–10 sau 12–15 UTC) | b |

## Date, costuri, bani
- **Primar, cum a cerut Mihai: core-12** (cele 12 simboluri ale scannerului). Bare 1h Binance perp de la listare până în nov. 2026, 4h agregat.
- **Extensie declarată acum, înainte de MDE:** dacă A_b pe core-12 nu trece poarta de putere, toată familia se rulează pe **universul A nevăzut** (perpetuele din `perp_univ` fără core-12, lichiditate ≥ $10M/zi). Core-12 rămâne atunci descriptiv.
- **Costuri:** convențiile motorului scannerului (umpleri maker 0,02%, TP maker, stop/trailing/invalidare taker 0,05% + slippage), funding real, slippage suplimentar după lichiditate la ieșirile taker.
- **Unitate:** **BANI pe riscul total alocat** (Σ ponderi × |nivel − stop|).

## Testare
- **Criterii de câștigător (toate):**
  - Holm în lot (pe variantele care trec poarta) și medie > 0;
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - ambele jumătăți cronologice pozitive.
- Holm cumulat cu M_CUM = 500.
- **Poarta:** MDE ≤ 0,15, ICC 0,2 pe zi, Holm m = 7.

## Transparență
- La depanarea simulării am văzut **pe BTC** numărul de ieșiri TP/STOP (19 tranzacții) cu regulile vechi, de dinaintea precizărilor. Diagnosticul de umplere pe BTC (23 din 24 de setup-uri făceau un extrem nou înainte de retragere) a dus la regula de extindere a piciorului.
- Nu am calculat nicio medie și niciun câștig înainte de această preînregistrare.

## MDE (`mde_GR.json`, fără semn) — calculat DUPĂ urcarea preînregistrării
| Variantă | core-12: tranz. / MDE | universul A (220 de monede): tranz. / MDE |
|---|---|---|
| A_a | 164 / 0,355 | 928 / 0,179 |
| A_b | 164 / 0,360 | 929 / 0,175 |
| A_c | 164 / 0,358 | 930 / 0,176 |
| A_d | 164 / 0,347 | 930 / 0,172 |
| B | 164 / 0,358 | 929 / 0,161 |
| C | 70 / 0,498 | 415 / 0,254 |
| D | 48 / 0,679 | 247 / 0,312 |

- Pe core-12 nicio variantă nu trece poarta de 0,15, deci s-a aplicat extensia declarată (universul A). Nici acolo nu trece niciuna: cea mai apropiată e B, cu 0,161.
- **Lot sărit în întregime, fără rulare cu semn, nenumărat.**
- Strategia generează prea puține setup-uri complete (sweep evident + displacement + FVG + MSS + retragere la 0,5), iar TP-ul cu trailing face rezultatele foarte împrăștiate.
