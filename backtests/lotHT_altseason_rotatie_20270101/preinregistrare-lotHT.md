# Lot HT — preînregistrare: „altcoin season index” extrem → rotație BTC vs coș de altcoins, 72h (1 ian. 2027)

Idea (c) a lui Mihai (a treia listă din 1 ian.). Regulile sunt fixate aici și în `lotht.py` (coșul, perechea și motorul din lotul CL,
neschimbate) înainte de orice rulare cu semn.

**Unitatea:** bani pe capitalul total alocat: 50% BTC + 50% coș egal ponderat de altcoins (perpetue Binance), net de comision, slippage și
funding real.

## Verificarea registrului (înainte de MDE)
- **CL** = schimbarea dominanței BTC pe **7 zile** + lățimea pe termen scurt (peste SMA20), 48h — respins.
- **HM** = raportul ETH/BTC la extrem (o singură monedă). **HL** = dominanța USDT. **FG H1/H2** = momentumul absolut al coșului pe 1/4 săpt.
- Aici: **nivelul** rotației pe termen lung — indicele public „altcoin season” (câte din top 50 altcoins au bătut BTC în ultimele
  90 de zile), cu pragurile lui publice 75% / 25%. Nu e duplicat; se numără ce trece poarta.

## Regula
- A(D) = fracțiunea din top 50 altcoins (lichiditate mediană pe 30 de zile, cu delistate, fără stablecoin/non-crypto) al căror randament pe
  90 de zile bate randamentul BTC (cel puțin 30 de monede cu istoric).
- **Altseason:** A ≥ 0,75. **Bitcoin season:** A ≤ 0,25 (pragurile publice, fixate acum).
- Perechea: intrare D+1 06:00 UTC, **72h primar**, 168h (7 zile) descriptiv. Pauză 3 zile.

| | Tranzacția | |
|---|---|---|
| H1 | altseason → LONG BTC / SHORT coș | revenire |
| H2 | altseason → LONG coș / SHORT BTC | continuare |
| H3 | bitcoin season → LONG coș / SHORT BTC | revenire |
| H4 | bitcoin season → LONG BTC / SHORT coș | continuare |

- Holm m = 4 (ambele sensuri, ca sensul să nu fie ales după rezultat). Fereastra: oct. 2020 – nov. 2026.
- Null B: zile din același an, aceeași parte a EMA200 BTC. Null C: zile cu 0,35 ≤ A ≤ 0,65 și randamentul relativ al zilei D potrivit.
- Câștigător = cele 6 criterii plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe 72h ≤ 2% (deff 3, m = 4). Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.
**Limitare declarată:** indicele pe 90 de zile e foarte persistent, deci evenimentele sunt puține și grupate în câteva episoade.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HT.json`)
Panou: 2.181 de zile, A median 0,42; 196 de zile cu A ≥ 0,75 și 546 cu A ≤ 0,25.

| Ipoteze | Evenimente (pauză 3 zile) | σ 72h | MDE deff 3 (m = 4) | Decizie |
|---|---|---|---|---|
| H1 / H2 altseason | 73 (30 în 2021, 1 în 2023) | 3,06% | 2,07% | **sărite** fără putere (peste 2%) |
| H3 / H4 bitcoin season | 201 | 2,38% | **0,97%** | **rulează** |

Rulează H3 și H4 (Holm rămâne m = 4). Contorul urcă cu 2: 467 + 1 (HS) + 2 = **470**.

## Rezultat (`results_lotHT.json`, `run_HT.log`): RESPINS
| | 72h net (brut) | p | față de null B |
|---|---|---|---|
| H3 bitcoin season → LONG coș / SHORT BTC (revenire) | −0,05% (+0,11%) | 0,75 | +0,19%, p 0,26 |
| H4 bitcoin season → LONG BTC / SHORT coș (continuare) | −0,27% (−0,11%) | 0,10 | −0,23%, p 0,18 |

- Cost pe capitalul total 0,16%. Niciuna nu trece vreun criteriu. H3 are ani amestecați (2021–2022 pozitivi, 2023–2026 negativi).
- Descriptiv, 7 zile: H3 +0,03% net (p 0,92), tot din 2021; H4 −0,35%.
- Altseason (H1/H2) nu a avut putere: doar 73 de episoade, 30 dintre ele în 2021.
