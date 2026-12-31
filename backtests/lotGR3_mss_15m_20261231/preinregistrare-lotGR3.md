# Preînregistrare — lot GR3 (31 dec. 2026): strategia MSS a lui Mihai, timeframe coborât o treaptă (context 1h, execuție 15m)

Mihai: „Încearcă ce crezi tu”. Scrisă și urcată **înainte** de MDE și de orice rulare cu semn.

## De ce acest design (o singură schimbare)
- GR și GR2 au picat doar pe putere: ~930 de tranzacții, MDE 0,150–0,18.
- Lanțul complet (sweep evident → displacement + FVG → MSS → retragere la 0,5) apare rar pe 4h. Coborând **întregul** sistem o treaptă (4h → 1h context, 1h → 15m execuție), regulile rămân aceleași în bare, iar numărul de setup-uri crește de câteva ori.
- „Timeframe-ul mare câștigă” rămâne valabil relativ: contextul e de 4 ori execuția.
- Nu am relaxat nicio regulă: sweep, displacement, FVG, MSS, activare, scară, stop și TP sunt identice.
- Am ales scara 50/50 (ultima cerere a lui Mihai) și cele 4 trailing-uri, adică exact familia GR2.

## Reguli
- Codul e `lotgr3.py`, copie a `lotgr.py` (GR) în care doar constantele de timp sunt mutate o treaptă (4h → 1h, 1h → 15m). Încărcarea folosește barele de 5m agregate în 15m, iar 15m în 1h. Toate lungimile în bare rămân aceleași, deci în timp sunt de 4 ori mai scurte:
  - extremul evident = ultimele 30 de bare de 1h;
  - fereastra până la MSS = 12 bare de 1h;
  - displacement ≥ 1,0 × ATR14(1h);
  - stop = origine ± 0,1 × ATR14(15m); închidere 15m dincolo de origine = idee moartă;
  - TP: jumătate la extremul piciorului, restul cu trailing pe 15m:
    - a: ultimul swing 15m (pivot k = 2);
    - b: 2 × ATR14(15m);
    - c: 3%;
    - d: Fib 0,382.
- Scara: 50% la 0,618 și 50% la 0,786, activare la 0,5. Simetrică long/short.

## Familia (m = 4): B_a, B_b, B_c, B_d (trailing a–d)

## Date, costuri, bani, criterii
- **Universul A nevăzut** (perp, fără core-12, ≥ $10M/zi, cu fișiere de 5m), dec. 2021 – nov. 2026.
  - Core-12 nu are date de 5m (în afară de BTC/ETH), deci nu se folosește.
  - Simbolurile cu < 12.000 de bare de 15m se exclud.
- Costuri: aceleași convenții ca la GR (maker 0,02% la umpleri și TP, taker + slippage după lichiditate la stop/trailing/invalidare, funding real). Pe 15m stopurile sunt mai strânse, deci costul în R e mai mare. E intenționat realist.
- **Bani pe risc total alocat.**
- Poarta: MDE ≤ 0,15 (ICC 0,2 pe zi, putere 80%, Holm m = 4).
- Criteriile de câștigător sunt aceleași ca la GR. Holm cumulat cu M_CUM = 500.

## Transparență
- La construirea codului am văzut **doar numărul** de setup-uri și de tranzacții pe două monede: XMR (74 de setup-uri, 55 de tranzacții) și ANKR (49 de setup-uri; 0 tranzacții înainte de reparația de mai jos, 27 după). Nicio medie.
- **Eroare găsită și reparată:** în fișierele de 5m, coloana 5 e deja volumul în dolari.
  - Lotul GQ (`lotgq.py`) calcula lichiditatea zilnică ca volum × preț. Monedele ieftine erau excluse greșit, iar cele scumpe treceau mereu filtrul de $10M.
  - Rezultatele GQ (A −0,063, B15 −0,108, referința DCA-1H −0,042, toate negative) au deci un univers de lichiditate greșit. Se notează în raport. GR3 folosește volumul corect (verificat: identic cu fișierele 1h pe ANKR).
