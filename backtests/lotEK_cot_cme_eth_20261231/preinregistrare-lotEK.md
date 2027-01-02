# Lot EK — preînregistrare: poziționarea COT CFTC pe CME Ether → ETH (31 dec. 2026) — SĂRIT fără putere

Regula e copiată neschimbat din DY (CME Bitcoin → BTC), aplicată pe contractul CME Ether. A fost fixată în cod (`lotek.py`,
care diferă de `lotdy.py` doar prin sursă, simbol și începutul ferestrei) înainte de orice calcul. S-a rulat doar etapa de
putere, fără semn.

## Verificarea registrului
- DY a testat COT pe Bitcoin și a fost respins: −0,04% / +0,13%.
- Pe ether nu s-a testat. Contractul ETH are alți participanți (alt raport între managerii de active și fondurile cu
  levier). Ar fi fost un lot nou, cu 2 ipoteze.

## Date (gratuite)
- `publicreporting.cftc.gov`, set gpe5-46if (TFF futures only), cod **146021** (ETHER CASH SETTLED – CME).
- Sunt 300 de rapoarte săptămânale, din apr. 2021 până în dec. 2026.

## Regula
Identică cu DY:
- x = schimbarea săptămânală a (long − short) / OI pentru managerii de active (H1) sau fondurile cu levier (H2);
- x > 0 → LONG ETHUSDT, x < 0 → SHORT;
- intrare în prima luni 21:00 UTC aflată la ≥ 6 zile după data raportului, ieșire la 72h;
- se exclud rapoartele din 30 sept. 2025 – 31 ian. 2026 (shutdown);
- null-urile sunt cele din DY;
- poarta: MDE 72h ≤ 2% (deff 3).

## Etapa MDE (nesemnat) — SĂRIT fără putere
- 280 de săptămâni cu scor, deci 275 de evenimente la fiecare ipoteză.
- Pe ani: 2021: 37, 2022: 52, 2023: 52, 2024: 53, 2025: 39, 2026: 42.
- σ 72h 6,26%, **MDE 72h 2,02%** (deff 3), adică **peste poarta de 2%**. MDE pe clustere ar fi 1,16%, dar poarta e pe deff 3.
- Ca la BW, ipoteza care nu trece puterea se sare fără excepții la limită. **Nu se rulează cu semn și nu se socotește**;
  contorul rămâne 312.
