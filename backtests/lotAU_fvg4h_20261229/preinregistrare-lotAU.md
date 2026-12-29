# Lot AU — Fair Value Gap (ICT/SMC) pe 4h — preînregistrare, 29 dec. 2026

Scrisă și urcată înainte de orice rezultat cu semn. Rulat până acum: numărarea și costul mediu
(`mde_A.json`).

## De ce e nou
FVG (golul de 3 lumânări lăsat de o lumânare de impuls) e conceptul central din materialele SMC/ICT pe
care Mihai le urmărește. În program nu a fost testat niciodată: nu apare în registru, în loturile C–AT
sau în finalistele F1–F8. E înrudit cu M1 (retragere după impuls, în direcția trendului), dar are alt
declanșator: golul de preț, nu ruperea structurii pe swing-uri, și nicio grilă Fibonacci.

## Mecanismul invocat
Impulsul lasă un dezechilibru de ordine: o zonă tranzacționată într-o singură direcție, fără
contrapartidă. Teoria spune că prețul revine să „umple” zona, unde ordinele rămase ale participanților
informați reintră în direcția impulsului. Plătesc cei care intră contra impulsului la retragere. Lotul
verifică dacă intrarea la mijlocul golului adaugă ceva peste simpla intrare în direcția regimului (null B).

## Reguli (fixe, canonice ICT, fără optimizare)
- **Date:** bare 4h (din 1h, aliniate la 00:00 UTC, doar barele complete), jumătatea A (320 de
  contracte), 2020 → 2026-11, inclusiv delistatele. Lichiditate ≥ 10 mil. USDT/zi.
- **FVG bullish la bara i:**
  - low[i] > high[i−2];
  - lumânarea i−1 e verde, cu corpul ≥ 1 × ATR14;
  - close[i] > EMA200 (4h).
- **FVG bearish:** simetric (high[i] < low[i−2], lumânare roșie, sub EMA200).
- **Ordin limită** la mijlocul golului, CE = (high[i−2] + low[i]) / 2. E activ în barele i+1 … i+12 și se
  anulează dacă ținta e atinsă înainte de umplere.
- **Stop:** low[i−2] (high[i−2] la short). **Țintă:** 2R de la CE.
- **Ieșiri:** stopul are prioritate în aceeași bară, ținta nu se poate atinge în bara umplerii, stopul pe
  gap se execută la open, ieșire de timp după 30 de bare.
- **Poziții:** o singură poziție pe monedă; un FVG apărut cât poziția e deschisă e ignorat.
- **Costuri:** comision 0,05% pe parte (și la limită), slippage după lichiditate la stop/timp, funding
  real.

## Null B (regim, obligatoriu din lotul AM)
Pentru fiecare tranzacție reală fac 200 de extrageri: aceeași direcție, același stop și aceeași țintă în
% față de intrare, intrare la piață la open-ul barei de după o bară 4h aleatorie din aceeași monedă și
același an, de aceeași parte a EMA200. Ieșirile și costurile sunt identice.

## Criterii (CÂȘTIGĂTOR = toate)
1. R net mediu > 0 cu p < 0,05 (o ipoteză, Holm în lot m = 1; CI grupat pe lună);
2. bate ≥ 95% din cele 200 de medii null B;
3. pozitiv în ≥ 2/3 din anii cu ≥ 30 de tranzacții;
4. > 0 fără cele mai bune 5% din tranzacții.

Descriptiv: diferența pereche real − null B, long/short, componentele costului, motivele de ieșire,
Holm cumulat m = 155. Contor 154 → **155**. Dacă e CÂȘTIGĂTOR pe A, urmează o confirmare pe seif B, cu
aceleași reguli. Altfel seiful nu se atinge.

## MDE (`mde_A.json`)
- n = 16.903 tranzacții, 2.109 zile; 42% long.
- Cost mediu 0,038R; riscul median e 4,7% din preț.
- σ declarat 1,35R (braket −1/+2R).
- MDE (putere 80%, α = 0,05): **0,05R** cu efect de design 3 și **≈ 0,12R** cu efectul de design 16
  măsurat la M1 în lotul A. Pentru Holm cumulat m = 155: 0,08R (deff 3).
- Un edge de mărimea lui M1 (+0,17R) s-ar detecta.

## Ce NU fac
Fără lane, fără merge, fără variante (alt interval, alt prag de corp, CE vs marginea golului) în acest
lot. Date publice Binance.
