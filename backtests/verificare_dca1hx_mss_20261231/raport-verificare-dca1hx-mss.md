# Verificare DCA1HX contra varianta MSS a lui Mihai (31 dec. 2026)

**Atenție: verificare pe aceleași date, NU dovadă.** Sunt 16 zile de lane, setup-uri reconstruite, fără preînregistrare a unei ipoteze și fără putere statistică. Nu se numără în contor și nu justifică nicio schimbare de lane.

## Cum s-a făcut
- **Setup-uri reconstruite:** jurnalul live DCA1HX nu poate fi citit fără cheia CryptoIntel (n-am căutat-o). Am rulat detectorul lane-ului (DCA-1H, lotul 6, neschimbat) pe 1h Binance USDT-M public (PEPE = 1000PEPEUSDT), pe cele 38 de monede, de la 15 dec. 2026, 06:44 UTC (deploy-ul lane-ului) până pe 31 dec. Pot diferi de alertele reale (sursă de date, momentul rulării, porți).
- **Rezultatul „lane”:** rezolvarea motorului scannerului (scara 0,5 / 0,618 / 0,786 cu 1/2/3 unități, TP integral la extremul piciorului, stop dincolo de origine, închidere la setup-ul următor).
- **Varianta Mihai, pe același picior și la același moment de MSS:**
  - 30/30/40 la 0,618 / 0,786 / 0,886, același stop;
  - TP jumătate la extremul piciorului + trailing pe rest (a = swing 1h, b = 2×ATR14 1h, c = 3%, d = Fib 0,382);
  - scara neumplută se anulează la setup-ul următor, iar o poziție cu umpleri continuă;
  - activarea la 0,5 e deja îndeplinită, fiindcă DCA1HX armează abia după 0,786.
- **Costuri:** maker 0,02% la umpleri și TP, taker 0,05% + 0,02% la stop/trailing/invalidare, funding real Binance.
- **Unitate:** bani pe riscul total alocat.
- **Pozițiile încă deschise** sunt marcate la ultimul close; totalurile se dau și fără ele.

## Totaluri
- **Lane DCA1HX (reconstruit):** 47 tranzacții, suma **-0.36** (medie -0.008); doar cele închise: 45 tranzacții, suma -0.38
- **Mihai, trailing a (swing 1h):** 32 tranzacții, suma **+3.34** (medie +0.105); doar cele închise: 26 tranzacții, suma -3.20
- **Mihai, trailing b (2×ATR):** 32 tranzacții, suma **+4.51** (medie +0.141); doar cele închise: 26 tranzacții, suma -2.03
- **Mihai, trailing c (3%):** 32 tranzacții, suma **+3.90** (medie +0.122); doar cele închise: 26 tranzacții, suma -2.64
- **Mihai, trailing d (Fib 0,382):** 32 tranzacții, suma **-0.37** (medie -0.012); doar cele închise: 28 tranzacții, suma -1.56

## Pe setup

| Monedă | Armare (UTC) | Sens | Lane | Ieșire lane | Mihai a | Mihai b | Mihai c | Mihai d | Ieșire Mihai (b) |
|---|---|---|---|---|---|---|---|---|---|
| ZECUSDT | 2026-12-20 13:00 | long | -1.06 | STOP | — | — | — | — | RATAT (TP fara umplere) |
| ZECUSDT | 2026-12-25 13:00 | short | -0.09 | SUPERSEDED | -0.80 | -0.80 | -0.80 | -0.80 | STOP |
| ZECUSDT | 2026-12-26 13:00 | long | -1.06 | STOP | -1.08 | -1.08 | -1.08 | -1.08 | STOP |
| ZECUSDT | 2026-12-28 06:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| PEPEUSDT | 2026-12-22 03:00 | long | -0.12 | SUPERSEDED | -0.95 | -0.95 | -0.95 | -0.95 | STOP |
| PEPEUSDT | 2026-12-22 19:00 | long | -1.07 | STOP | — | — | — | — | RATAT (TP fara umplere) |
| PEPEUSDT | 2026-12-25 07:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| UNIUSDT | 2026-12-20 21:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| UNIUSDT | 2026-12-24 19:00 | short | -0.99 | STOP | -1.04 | -1.04 | -1.04 | -1.04 | STOP |
| UNIUSDT | 2026-12-26 15:00 | long | +0.92 | TP | +0.66 | +0.79 | +0.71 | +0.93 | TP1+TRAIL |
| ENAUSDT | 2026-12-15 21:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| ENAUSDT | 2026-12-23 16:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| ENAUSDT | 2026-12-25 13:00 | short | +0.53 | SUPERSEDED | +2.08 | +2.08 | +2.02 | +1.49 | TP1+TRAIL |
| SUIUSDT | 2026-12-23 18:00 | long | +0.04 | SUPERSEDED | — | — | — | — | RATAT (TP fara umplere) |
| SUIUSDT | 2026-12-30 05:00 | long | -1.06 | STOP | -1.08 | -1.08 | -1.08 | -1.08 | STOP |
| AAVEUSDT | 2026-12-31 08:00 | short | +0.00 | PERIOD_END (deschis, marcat) | +0.00 | +0.00 | +0.00 | +0.00 | DESCHIS (marcat la piata) |
| WLDUSDT | 2026-12-17 10:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| WLDUSDT | 2026-12-22 05:00 | long | +0.24 | SUPERSEDED | +0.39 | +0.39 | +0.39 | +0.39 | DESCHIS (marcat la piata) |
| INJUSDT | 2026-12-15 16:00 | short | +0.28 | SUPERSEDED | -1.05 | -1.05 | -1.05 | -1.05 | STOP |
| INJUSDT | 2026-12-19 00:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| INJUSDT | 2026-12-20 13:00 | long | -1.06 | STOP | -1.08 | -1.08 | -1.08 | -1.08 | STOP |
| INJUSDT | 2026-12-22 12:00 | short | -1.04 | STOP | — | — | — | — | RATAT (TP fara umplere) |
| INJUSDT | 2026-12-23 23:00 | long | +0.25 | TP | — | — | — | — | RATAT (TP fara umplere) |
| INJUSDT | 2026-12-30 05:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| ZROUSDT | 2026-12-15 23:00 | short | +0.01 | SUPERSEDED | — | — | — | — | ANULAT (setup nou) |
| ZROUSDT | 2026-12-16 07:00 | long | +2.01 | TP | +3.26 | +4.02 | +4.14 | +2.94 | TP1+TRAIL |
| ZROUSDT | 2026-12-23 07:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| BCHUSDT | 2026-12-20 21:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| BCHUSDT | 2026-12-24 08:00 | long | +0.25 | TP | — | — | — | — | RATAT (TP fara umplere) |
| BCHUSDT | 2026-12-28 02:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| XLMUSDT | 2026-12-19 17:00 | short | +0.88 | TP | +0.95 | +0.92 | +0.84 | +0.74 | TP1+TRAIL |
| XLMUSDT | 2026-12-23 23:00 | long | -0.05 | SUPERSEDED | — | — | — | — | RATAT (TP fara umplere) |
| GRAMUSDT | 2026-12-17 13:00 | short | -0.07 | SUPERSEDED | +1.78 | +1.90 | +1.83 | +1.79 | TP1+TRAIL |
| GRAMUSDT | 2026-12-19 17:00 | short | +1.99 | TP | +3.76 | +3.75 | +3.46 | +3.25 | TP1+TRAIL |
| GRAMUSDT | 2026-12-24 06:00 | long | +0.34 | SUPERSEDED | -1.03 | -1.03 | -1.03 | -1.03 | STOP |
| GRAMUSDT | 2026-12-27 20:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| HBARUSDT | 2026-12-30 14:00 | long | -1.05 | STOP | -1.07 | -1.07 | -1.07 | -1.07 | STOP |
| ASTERUSDT | 2026-12-25 15:00 | short | +0.24 | TP | — | — | — | — | RATAT (TP fara umplere) |
| ASTERUSDT | 2026-12-30 05:00 | long | +1.87 | TP | +2.90 | +2.90 | +2.90 | +1.41 | DESCHIS (marcat la piata) dupa TP1 |
| XPLUSDT | 2026-12-23 11:00 | long | +0.52 | SUPERSEDED | — | — | — | — | RATAT (TP fara umplere) |
| ONDOUSDT | 2026-12-30 11:00 | long | -1.04 | STOP | -1.06 | -1.06 | -1.06 | -1.06 | STOP |
| ONDOUSDT | 2026-12-31 07:00 | short | +0.02 | PERIOD_END (deschis, marcat) | — | — | — | — | fara umplere inca |
| STRKUSDT | 2026-12-22 20:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| STRKUSDT | 2026-12-23 10:00 | short | -0.94 | STOP | -1.01 | -1.01 | -1.01 | -1.01 | STOP |
| FILUSDT | 2026-12-25 05:00 | long | -0.03 | SUPERSEDED | — | — | — | — | ANULAT (setup nou) |
| FILUSDT | 2026-12-25 19:00 | short | +0.86 | TP | +0.60 | +0.56 | +0.47 | +0.63 | TP1+TRAIL |
| TIAUSDT | 2026-12-16 14:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| SKYUSDT | 2026-12-19 21:00 | short | +0.85 | TP | +0.56 | +0.75 | +0.75 | +0.67 | TP1+TRAIL |
| SKYUSDT | 2026-12-24 07:00 | long | -0.02 | SUPERSEDED | +0.83 | +0.83 | +0.83 | +0.83 | DESCHIS (marcat la piata) |
| SKYUSDT | 2026-12-26 12:00 | long | +0.21 | SUPERSEDED | — | — | — | — | RATAT (TP fara umplere) |
| SKYUSDT | 2026-12-28 11:00 | long | +0.80 | TP | — | — | — | — | RATAT (TP fara umplere) |
| SKYUSDT | 2026-12-30 16:00 | short | -0.11 | SUPERSEDED | -0.04 | -0.04 | -0.04 | -0.04 | DESCHIS (marcat la piata) |
| RENDERUSDT | 2026-12-30 05:00 | long | -1.05 | STOP | -1.07 | -1.07 | -1.07 | -1.07 | STOP |
| BNBUSDT | 2026-12-22 20:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| BNBUSDT | 2026-12-30 08:00 | long | -0.14 | SUPERSEDED | +2.46 | +2.46 | +2.46 | +1.36 | DESCHIS (marcat la piata) dupa TP1 |
| BNBUSDT | 2026-12-30 19:00 | short | -1.10 | STOP | -1.14 | -1.14 | -1.14 | -1.14 | STOP |
| FETUSDT | 2026-12-20 02:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| FETUSDT | 2026-12-26 21:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| QNTUSDT | 2026-12-25 05:00 | long | +0.16 | SUPERSEDED | — | — | — | — | ANULAT (setup nou) |
| QNTUSDT | 2026-12-26 09:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| INITUSDT | 2026-12-26 14:00 | short | -1.01 | STOP | -1.01 | -1.01 | -1.01 | -1.01 | STOP |
| INITUSDT | 2026-12-27 10:00 | long | +0.84 | SUPERSEDED | -1.03 | -1.03 | -1.03 | -1.03 | STOP |
| INITUSDT | 2026-12-30 19:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| NIGHTUSDT | 2026-12-18 08:00 | short | -0.26 | SUPERSEDED | -1.03 | -1.03 | -1.03 | -1.03 | STOP |
| NIGHTUSDT | 2026-12-18 21:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| APTUSDT | 2026-12-23 17:00 | long | +0.86 | TP | +0.67 | +0.70 | +0.65 | +0.74 | TP1+TRAIL |
| APTUSDT | 2026-12-26 08:00 | short | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| APTUSDT | 2026-12-30 05:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| PENGUUSDT | 2026-12-23 18:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
| PENGUUSDT | 2026-12-25 23:00 | long | -0.89 | STOP | -0.99 | -0.99 | -0.99 | -0.99 | STOP |
| JSTUSDT | 2026-12-28 20:00 | long | — | neumplut | — | — | — | — | RATAT (TP fara umplere) |
