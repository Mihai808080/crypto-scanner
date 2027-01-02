# Preînregistrare — lot GR2 (31 dec. 2026): strategia MSS a lui Mihai cu DOUĂ intrări (50% la 0,618, 50% la 0,786)

Scrisă și urcată **înainte** de MDE-ul acestui lot și de orice rulare cu semn. Regulile sunt identice cu lotul GR (`../lotGR_mss_mihai_ondo_20261231/lotgr.py`, varianta de scară „B”), fără nicio schimbare de cod:
- sweep la un extrem evident (30 de bare 4h), displacement ≥ 1,0 × ATR 4h + FVG neumplut, MSS 4h în max. 12 bare, picior sweep → displacement;
- activare la 0,5 (înainte nimic, piciorul se extinde până atunci);
- **intrări 50% la 0,618 și 50% la 0,786** (fără 0,886);
- stop la origine ± 0,1 × ATR14(1h), iar o închidere 1h dincolo de origine înseamnă idee moartă;
- TP: jumătate la extremul piciorului (maker), restul cu trailing;
- simetrică long/short; execuție pe 1h, context pe 4h.

## Familia (m = 4, Holm în lot)
| Id | Trailing |
|---|---|
| B_a | sub ultimul swing 1h (pivot k = 2 confirmat după TP) |
| B_b | 2 × ATR14(1h) de la maximul de după TP (= varianta B din GR) |
| B_c | 3% de la maximul de după TP |
| B_d | Fib 0,382 al mișcării de după TP |

## Date, costuri, bani, criterii
- Identice cu GR:
  - core-12 primar;
  - dacă B_b pe core-12 nu trece poarta, familia se rulează pe universul A nevăzut (fără core-12, ≥ $10M/zi), cu core-12 descriptiv;
  - costurile motorului + funding + slippage după lichiditate;
  - **bani pe risc total alocat**.
- Poarta: MDE ≤ 0,15 (ICC 0,2 pe zi, putere 80%, Holm m = 4).
- Criteriile de câștigător sunt aceleași ca la GR. Holm cumulat cu M_CUM = 500.

## Transparență (important)
- **B_b este exact varianta B din GR, al cărei MDE e deja cunoscut:** 0,358 pe core-12 și 0,161 pe universul A, calculat cu m = 7.
  - Cu m = 4, factorul z scade de la 3,53 la 3,34, deci MDE-ul lui B_b pe univers va fi ≈ 0,152. **Știu asta dinainte.**
  - Lotul e cerut explicit de Mihai, nu e o reformulare a mea după MDE. Poarta rămâne 0,15, fără nicio relaxare.
- **„Mai multe trade-uri umplute” nu se confirmă dinainte:**
  - În GR, A (30/30/40) și B (50/50) au practic același număr de tranzacții (929 față de 929 pe univers), fiindcă prima treaptă e 0,618 în ambele.
  - Același lucru apare la verificarea DCA1HX: 32 de setup-uri umplute în ambele variante.
  - Scara 50/50 schimbă ponderile, nu numărul de umpleri.
- Verificarea DCA1HX cu 50/50 a fost făcută înainte (16 zile, aceleași date, nu se folosește aici).

## MDE (`mde_GR2.json`, fără semn) — după urcarea preînregistrării
| Variantă | core-12: tranz. / MDE | universul A (220 de monede): tranz. / MDE |
|---|---|---|
| B_a | 164 / 0,333 | 928 / 0,1555 |
| B_b | 164 / 0,338 | 929 / 0,1525 |
| B_c | 164 / 0,337 | 930 / 0,1536 |
| B_d | 164 / 0,329 | 930 / **0,1503** |

- Pe core-12 nu trece nimic, deci s-a aplicat extensia declarată (universul A). Nici acolo nu trece nimic.
- B_d ratează la limită (0,1503 > 0,15), dar poarta nu se relaxează.
- **Lot sărit în întregime, fără rulare cu semn, nenumărat.**
- Numărul de tranzacții e identic cu GR (prima treaptă e tot 0,618), deci scara 50/50 n-a adus mai multe umpleri.
