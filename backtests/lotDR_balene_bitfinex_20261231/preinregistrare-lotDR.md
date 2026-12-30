# Lot DR — preînregistrare: pozițiile pe marjă Bitfinex („balenele BFX”) pe BTC (31 dec. 2026)

Scrisă înainte de orice calcul pe semnal. Datele se descarcă acum (API public Bitfinex, fără cheie).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision, slippage și funding real (evkit), o singură
intrare. Null-urile sunt în aceeași unitate.

## Verificarea registrului
- Bitfinex apare în program doar ca bursă într-o listă de fluxuri (CH) și ca sursă a unui bot Donchian (duplicat).
- CA (top traderi Binance) a folosit raportul long/short al conturilor Binance, nu poziții reale pe marjă.
- Pozițiile pe marjă Bitfinex (BTC împrumutat long / short, urmărite ca „BFX whales”) nu au fost testate. DR e nou și se
  socotește (2 ipoteze).

## Mecanismul invocat
Marja Bitfinex e folosită de jucători mari, cu cost de finanțare mic. Când își măresc brusc longurile (sau shorturile),
s-ar poziționa informat, iar prețul i-ar urma în zilele următoare.

## Regula (fără privire în viitor)
- L(d), S(d) = longurile / shorturile pe marjă BTC (tBTCUSD) la 00:00 UTC în ziua d. Se folosește prima valoare pe 1m din
  fereastra 00:00–00:10.
- ΔL7(d) = ln(L(d) / L(d − 7)); ΔS7 la fel.
- Pragul e percentila 90 a lui ΔL7 (respectiv ΔS7) pe cele 365 de zile anterioare lui d (≥ 300 de valori), deci fără ziua
  d.
- **H1:** ΔL7(d) ≥ pragul → **LONG** BTCUSDT.
- **H2:** ΔS7(d) ≥ pragul → **SHORT** BTCUSDT.
- Intrarea e în ziua d la 01:00 UTC, **ieșirea după 72h (primar)**; 24h e descriptiv. Pauză de 3 zile pe ipoteză.
- Fereastra: ian. 2020 – nov. 2026.

## Null-uri, criterii, contor, putere
- **Null B:** 100 de zile aleatoare din același an, la > 14 zile, de aceeași parte a EMA200 (1h), același sens.
- **Null C:** până la 20 de zile în care Δ7 al aceleiași serii e între percentilele 40 și 60 (fără acumulare), potrivite
  pe randamentul BTC din ziua d−1, același sens. *Corectat înainte de orice calcul pe date: inițial scria „din același
  an”; folosesc potrivirea standard a motorului comun (`sig2.py`), ca în DU–ED.*
- Câștigător = toate 6 (Holm m = 2; anii pozitivi socotiți doar cu ≥ 10 evenimente). Holm cumulat pe 320 (contorul e
  293 înainte de DR).
- **Poarta:** MDE 72h ≤ 2% (deff 3 și cu σ simplu; o singură serie, deci clusterele sunt evenimentele).

## Etapa MDE (nesemnat), înainte de rularea cu semn
(completată după descărcare)
