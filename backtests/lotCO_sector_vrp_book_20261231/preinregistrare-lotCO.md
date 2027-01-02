# Lot CO (31 dec. 2026): rotație sectorială, prima de varianță, registrul de ordine — preînregistrare

Regulile sunt fixate în `lotco.py` înainte de rularea cu semn. Etapa de putere (fără semn) e în `mde_CO*.json`.
Rularea cu semn se face numai după ce acest fișier e publicat pe PR #119.

## Verificarea duplicatelor
| Ideea lui Mihai | Stare |
|---|---|
| 1. Rotație sectorială (momentum relativ L1/DeFi/AI/Meme) | **nouă**. Înrudită cu BR (momentum săptămânal pe monede, sărit fără putere), dar aici clasamentul e pe sectoare, nu pe monede → H1 |
| 2. Volatilitate implicită minus realizată (DVOL − RV) ca filtru de direcție | **nouă**. CB a testat doar saltul zilnic de BVOL, nu distanța față de volatilitatea realizată. DVOL Deribit nu are API istoric; se folosește BVOL Binance (echivalentul, cache-ul lotului CB) → H2 |
| 3. Dezechilibrul persistent al registrului de ordine pe Binance BTC/ETH | **nouă**. AW a testat dezechilibrul tranzacțiilor taker (fluxul agresiv), nu lichiditatea din registru → H3–H6 |

## Date (gratuite)
- CoinGecko `/coins/markets?category=…` (componența de azi a categoriilor `meme-token`, `artificial-intelligence`,
  `decentralized-finance-defi`, `layer-1`, primele 500 pe capitalizare fiecare). Un simbol = moneda cu cea mai mare
  capitalizare din cele patru liste. Prioritate la suprapunere: Meme > AI > DeFi > L1. **Limitări:** etichetele sunt de
  azi (privire în viitor asupra categoriei, nu asupra prețului), iar coliziunile de simbol pun câteva monede greșit
  (BLZ, MASK la Meme; CoinGecko pune DOT, ICP, EGLD la AI). Se acceptă ca zgomot, fără corecții manuale.
- Perpetue Binance USDT-M: cache-ul compact din lotul CL (open 00:00 și 06:00, volum zilnic, funding cumulat).
- BVOL Binance BTC (închiderea zilei, cache lotCB, din 20.06.2023).
- `bookDepth` Binance USDT-M (data.binance.vision), BTCUSDT și ETHUSDT, din 01.01.2023: instantanee la ~30 s.
  Se păstrează doar media zilnică a dezechilibrului (bid − ask)/(bid + ask) pe notionalul la ±1% din preț.

## Ipoteze
- **H1 rotație sectorială.** La fiecare 3 zile, de la 01.01.2021, la 00:00 UTC (ziua D):
  - universul = perpetue fără BTC, stablecoins și active non-crypto, cu mediana volumului zilnic pe 30 de zile
    (până la D−1) ≥ 10 mil. $;
  - scorul sectorului = media randamentului pe 7 zile (open D−7 → open D) a monedelor lui; e nevoie de ≥ 3 monede
    în fiecare dintre cele 4 sectoare, altfel formarea se sare;
  - **long sectorul cu scorul cel mai mare, short sectorul cu scorul cel mai mic**, egal ponderat, 50% / 50% din capital;
    intrare D 06:00 UTC; primar **72h** (formări nesuprapuse), descriptiv 24h și 168h; funding inclus.
  - Null B: 100 de perechi aleatoare de sectoare (long ≠ short) la aceeași formare. Null C: clasamentul vechi
    (randamentul pe săptămâna D−35 … D−28) la aceeași formare: verifică dacă momentum-ul proaspăt contează.
- **H2 prima de varianță.** VRP(D) = BVOL la închiderea zilei D − volatilitatea realizată anualizată pe ultimele 720 de
  ore până la D+1 00:00 (în puncte). Percentila față de cele 180 de zile anterioare (minimum 90). **VRP ≥ p80 → long BTC**
  (prima mare de asigurare = frică plătită peste ce se întâmplă efectiv, compensată de randament). Intrare D+1 01:00 UTC,
  primar **24h**, descriptiv 72h și 168h.
- **H3–H6 registrul de ordine.** Dezechilibrul mediu al zilei D la ±1% (cel puțin 1.440 de instantanee pe zi), percentila
  față de cele 180 de zile anterioare (minimum 90). Intrare D+1 01:00 UTC, primar **24h**.
  - **H3** BTC, bid dominant ≥ p90 → long; **H4** BTC, ask dominant ≤ p10 → short;
  - **H5** ETH ≥ p90 → long; **H6** ETH ≤ p10 → short.
- H2–H6: null B = 100 de zile aleatoare din același an, aceeași parte a EMA200 orare; null C = până la 20 de zile
  „normale” (percentile 0,3–0,7) potrivite pe randamentul zilei D.
- Rezultate nete de cost (2×0,05% + alunecare după lichiditate) și de funding, în bani pe capitalul total alocat.
- Holm în lot m = 6; contor cumulat M_CUM = 230. Câștigător = toate cele 6 criterii din motorul comun (Holm în lot,
  peste 95% din null B, diferența față de null B și față de null C pozitivă cu p < 0,05, ≥ 2/3 din ani pozitivi,
  pozitiv și fără primele 5%).
- Poartă de putere: MDE (deff3, Holm m = 6) ≤ 2% pe orizontul primar, altfel ipoteza e sărită și nu se numără.
- Ce trece rămâne „câștigător pe lot, NECONFIRMAT” până la o singură confirmare preînregistrată (alt univers sau
  altă perioadă); pentru 4 ianuarie.

## Etapa de putere (fără semn)
| Ipoteză | Evenimente | σ primar | MDE primar | Decizie |
|---|---|---|---|---|
| H1 rotație sectorială 72h | 699 formări (2021–2026); monede pe sector azi: Meme 67, AI 91, DeFi 142, L1 70 | 3,18% | 0,72% | **rulează** |
| H2 VRP ≥ p80 → long 24h | 257 (2023–2026) | 2,57% | 0,96% | **rulează** |
| H3 BTC bid dominant ≥ p90 → long 24h | 143 (2023–2026) | 2,19% | 1,10% | **rulează** |
| H4 BTC ask dominant ≤ p10 → short 24h | 151 | 2,10% | 1,03% | **rulează** |
| H5 ETH bid dominant ≥ p90 → long 24h | 156 | 3,06% | 1,48% | **rulează** |
| H6 ETH ask dominant ≤ p10 → short 24h | 151 | 3,35% | 1,64% | **rulează** |

Toate cele 6 ipoteze au putere → toate se rulează cu semn, cu Holm m = 6 (contorul urcă de la 213 la 219).
