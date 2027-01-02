# Lot DC — preînregistrare: inflația continuă a ofertei de tokeni, transversal (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile sunt în
aceeași unitate.

## Verificarea registrului
- BM și DA au testat **deblocările bruște** (cliff), ca evenimente. Amândouă au fost sărite fără putere.
- Nimic din program n-a folosit **diluarea continuă**, adică creșterea totală a ofertei deblocate pe 30 de zile (vesting
  liniar + cliff + emisii), ca o caracteristică transversală. DC e nou și se socotește.

## Ideea
Tokenii cu oferta în creștere rapidă au vânzători permanenți: echipa, investitorii și fermierii primesc tokeni noi și îi
vând. Ar trebui să rămână în urma celor cu oferta stabilă, chiar dacă fiecare deblocare e mică.

## Regula (fără privire în viitor, cu o limită declarată)
- Datele: seria zilnică a ofertei deblocate totale din DeFiLlama `emissions` (cache-ul lotului BM, 140 de tokeni
  potriviți cu perpetua Binance).
- **Limita:** seria e calendarul de deblocare *de azi*. Dacă un proiect și-a revizuit calendarul, valorile din trecut pot
  diferi de ce se știa atunci. Aceeași limită a existat la BM.
- Formările sunt la fiecare 3 zile F, la 00:00 UTC, pe aceeași grilă ca CS. Randamentele de după formare vin din
  cache-ul lotului CS (perpetuu lichid ≥ 10 mil. USDT/zi, costurile din evkit).
- INF(F) = oferta deblocată la F−1 / oferta deblocată la F−31 − 1. Chintile pe monedele cu INF definit, cu ≥ 20 de
  monede la formare. Pragul a fost stabilit după numărătorile de acoperire (nesemnate): ≥ 30 de monede există doar în
  2024–2025.
- **H1:** chintila de sus (inflația cea mai mare) → **SHORT**, intrare la F 01:00 UTC, **ieșire după 72h (primar)**; 24h
  și 168h sunt descriptive.

## Null-uri
- **Null B (regim):** 100 de formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200
  orare, același sens.
- **Null C (chintila din mijloc):** monedele din chintila a 3-a la aceeași formare, același sens.

## Criterii, contor, putere
- Câștigător = toate 6 (Holm m = 1 în lot, null B ≥ 95%, diferențele față de null B și față de null C pozitive cu
  p < 0,05, ani pozitivi ≥ 2/3 dintre anii cu ≥ 20 de evenimente, pozitiv fără primele 5%). Clusterele sunt formările.
- Holm cumulat pe **280** (contorul e 265 înainte de DC).
- **Poarta:** MDE 72h nesemnat ≤ 2% în ambele variante (deff 3 și pe clustere-formări).

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 140 de tokeni, 483 de formări cu ≥ 20 de monede eligibile, **3.264 de evenimente** (2022: 192, 2023: 504,
  2024: 1.008, 2025: 1.226, 2026: 334).
- σ 72h 12,3%, **MDE 1,05%** (deff 3) și **1,18%** (pe clustere-formări). Ambele sunt sub poarta de 2%, deci H1 rulează cu
  semn. Contorul urcă de la 265 la 266.

## Rezultat (rulare cu semn, după publicarea etapei de putere): RESPINS
| H1 inflație mare → short | 24h | **72h (primar)** | 168h (descriptiv) |
|---|---|---|---|
| net / tranzacție | −0,05% | **+0,32%** (p 0,47) | +1,45% (p 0,020) |
| față de null B | +0,19% (p 0,46) | +0,27% (p 0,54) | +0,96% (p 0,12) |
| față de null C (chintila din mijloc) | +0,09% (p 0,46) | **+0,00% (p 1,00)** | +0,27% (p 0,38) |
| fără primele 5% | −0,79% | −0,91% | −0,16% |

- Anii la 72h: 2022 +0,92%, 2023 −1,02%, 2024 +0,14%, 2025 +1,15%, 2026 −0,52%. Costul e 0,26%.
- Nicio condiție de câștigător nu e îndeplinită; Holm cumulat (280) nu trece.
- Concluzie: short pe tokenii cu ofertă în creștere câștigă doar cât short pe orice token din mijlocul clasamentului.
  Toată piața acestor tokeni a scăzut în 2024–2025, iar inflația ofertei n-a adăugat nimic peste asta.
