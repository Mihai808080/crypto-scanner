# Preînregistrare — lot GP (31 dec. 2026): breakout de volatilitate Larry Williams pe Nasdaq (corecția lui Mihai)

Scrisă și urcată **înainte** de rularea cu semn. Cod: `lotgp.py`, `run_gp.py`.

## De ce
- Mihai a revăzut videoclipul cadru cu cadru: regula Larry Williams **nu e calendaristică**, ci un **breakout de volatilitate**.
- Lotul GM (filtrul calendaristic generic) era deja rulat și respins. Rămâne în contor, fiindcă testul s-a făcut, dar nu mai e regula din video.
- **Ce arată videoclipul:** Nasdaq futures, 3.069 de tranzacții, +$31.684, +10,26 puncte pe tranzacție.

## Verificare în registru
- M11 (prevday_breakout_1h) e aceeași idee, dar pe **crypto** (închideri orare, stop 2×ATR). Pe Nasdaq nu există. Piață nouă, cerută explicit → **se numără**.

## Reguli (fixate înainte de date)
- **Ziua:** sesiunea 09:30–16:00 ET.
- **Range-ul de ieri:** high − low al sesiunii anterioare, care trebuie să fie la cel mult 4 zile calendaristice.
- **Ordine:** buy stop la open + 0,5 × range, sell stop la open − 0,5 × range.
  - Primul nivel atins dă tranzacția: maximum una pe zi, fără inversare.
  - Prețul de intrare e nivelul sau, la gap, open-ul barei.
  - O bară de 5m care atinge ambele niveluri fără ordine clară → ziua se sare. Au fost 0 astfel de zile.
- Fără stop și fără țintă; ieșire la închiderea de la 16:00.
- **Costuri:** 1,5 bp pe picior.
- **Date:** indicele Nasdaq 100, HistData 1m → bare de 5m, nov. 2010 – nov. 2026 (aceleași sesiuni ca în GK).
- **Limite:** e un CFD/indice, nu NQ, deci fără sesiunea de noapte a futures-urilor. 2023 e incomplet.

## Testare
- **H1:** randamentul net mediu pe tranzacție > 0, ambele direcții; m = 1.
- **Null:** 1.000 de permutări ale direcțiilor între tranzacții.
- **Criterii de câștigător (toate):**
  - p ≤ 0,05 și medie > 0;
  - peste percentila 95 a permutărilor;
  - ≥ 2/3 dintre anii cu ≥ 30 de tranzacții pozitivi;
  - fără top 1% încă pozitivă;
  - pozitiv înainte de 2019 și din 2019 încoace.
- Holm cumulat cu M_CUM = 500.
- **Poarta:** MDE ≤ 0,05% pe tranzacție, ca la GM.

## MDE (`mde_GP.json`)
- 2.786 de tranzacții (1.370 long), rms 0,82%.
- **MDE = 0,043%** → **rulează, contor +1** (405 → 406).
- Ce arată videoclipul: 10,26 puncte la un preț mediu de ~9.600 înseamnă ≈ 0,11% pe tranzacție.
