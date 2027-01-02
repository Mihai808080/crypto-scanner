# Preînregistrare — lot GL (31 dec. 2026): aur zilnic, sistem cu vot 3 din 5 semnale (video Algovibes, piața originală)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgl.py`, `run_gl.py`.

## Verificare în registru
- Aurul ca instrument tranzacționat nu apare în registru. DU a folosit aurul doar ca semnal pentru BTC. Stochastic RSI a fost testat pe crypto (lotul CQ), dar singur, nu într-un vot. **Nu e duplicat.**

## Date
- **GLD** (ETF pe aur), Yahoo zilnic, 18 nov. 2004 – 30 dec. 2026, 5.563 de zile.
- Volumul e real (necesar pentru fluxul de volum). Nu are valori lipsă.

## Parametri (nu sunt dați în video; aleși standard înainte de date)
1. **Stiva EMA:** EMA20 > EMA50 > EMA200 dă +1; ordinea inversă dă −1; altfel 0.
2. **Stochastic RSI:** RSI 14, stochastic 14, %K netezit 3, %D 3. %K > %D dă +1; %K < %D dă −1.
3. **Flux de volum:** Chaikin Money Flow 20. Peste 0 dă +1, sub 0 dă −1.
4. **ATR trailing:** direcția Supertrend (ATR 10, multiplicator 3).
5. **Suport/rezistență:** close față de mijlocul canalului Donchian al celor 20 de zile **anterioare**.

## Reguli de tranzacționare
- **Semnal proaspăt long:** numărul de +1 ajunge la ≥ 3 azi, după ce ieri era < 3. Short: oglinda, pe −1.
- **Intrare:** la open-ul zilei următoare.
- **Stop:** inițial 2×ATR14 (Wilder). Trailing tip chandelier: cel mai mare high de la intrare − 2×ATR14.
- **Țintă:** 1R. Pe o zi care atinge și stopul, și ținta, se ia stopul.
- **Flip:** un semnal opus proaspăt închide la open-ul următor și intră invers.
- După stop sau țintă: plat până la următorul semnal proaspăt.
- **Costuri:** 2 bp pe picior; împrumut 0,5% pe an pe short.
- **H1** = strategia întreagă (long + short). Rezultatul e în R pe riscul planificat.

## Testare
- **Null:** 200 de intrări la zile aleatoare din același an, cu același sens. Aceleași reguli de stop și țintă, cu durata plafonată la cea a tranzacției reale.
- **Criterii de câștigător (toate):**
  - p ≤ 0,05 (m = 1) și medie > 0;
  - peste percentila 95 a null-ului;
  - ≥ 2/3 dintre anii cu ≥ 15 tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - pozitiv înainte de 2016 și din 2016 încoace.
- Holm cumulat cu M_CUM = 500.

## MDE (`mde_GL.json`)
- 559 de tranzacții (268 long, 291 short), rms 0,70R, cost 0,017R, risc median 2,6%.
- **MDE = 0,083R** (poarta 0,15R) → **rulează, contor +1** (402 → 403).
