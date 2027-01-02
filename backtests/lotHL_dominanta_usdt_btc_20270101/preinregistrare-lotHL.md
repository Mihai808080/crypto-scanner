# Lot HL — preînregistrare: dominanța USDT (USDT.D) pe 7 zile → BTC (1 ian. 2027)

Ideea 1 a lui Mihai din 1 ian. Regulile sunt fixate aici și în cod (`lothl.py`, motorul sig2 din lotul ET) înainte de
orice rulare cu semn. Prima etapă e doar puterea, fără semn (`mde_HL.json`).

**Unitatea:** bani, % din notional, perpetua BTCUSDT Binance, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului (înainte de MDE)
- **HH** = oferta USDT+USDC pe 7 zile; **CH/CJ** = soldurile de pe burse; **BW** = emisiunea zilnică; **DV** = cota USDC;
  **CL** = dominanța **BTC** (stablecoin-urile excluse din numărător). Dominanța USDT n-a fost testată.
- Suprapunerea cu HH (`dup_HL.json`): Jaccard 0,05–0,10 în toate combinațiile → **nu e duplicat**, se numără.
- **Limitare declarată:** 74% (H1) / 61% (H2) dintre zilele cu USDT.D extrem coincid cu extremele randamentului BTC pe
  7 zile în sens opus (USDT.D urcă mult ≈ piața a scăzut mult). Testul măsoară deci în mare parte **momentumul pe termen
  scurt al BTC**. Nu există un lot anterior exact pe asta (CW = serii de zile verzi/roșii, M1 = RSI14 cu revenire, semn
  opus), deci nu e duplicat; rezultatul trebuie citit așa.

## Mecanismul și direcția (ale lui Mihai, declarate dinainte)
USDT.D urcă puternic = banii fug din cripto în stablecoin → **SHORT BTC**. USDT.D scade puternic = banii ies din
stablecoin în cripto → **LONG BTC**.

## Date (gratuite)
- Capitalizările zilnice Coin Metrics community din cache-ul lotului CL (`cm_caps.json`), aceleași **18 active** cu serie
  completă (btc, eth, usdt, usdc, xrp, ada, doge, ltc, bch, link, xlm, xmr, etc, dai, cro, algo, busd, tusd).
- USDT.D (aproximare) = cap. USDT / suma celor 18. Lipsesc SOL, BNB, TRX etc. (nu sunt în Coin Metrics community), deci
  nivelul diferă de CRYPTOCAP:USDT.D, dar schimbarea pe 7 zile e dominată de aceleași componente (BTC, ETH, USDT).
  TradingView dă prin MCP doar 500 de bare, prea puțin pentru istoric.
- Prețul: BTCUSDT perpetual Binance.

## Regula
- d(D) = USDT.D; x(D) = d(D)/d(D−7) − 1; p(D) = percentila lui x față de cele 365 de zile anterioare (≥ 250), fără ziua D.
- **H1:** p ≥ 0,90 → **SHORT 72h**, pauză 3 zile. **H2:** p ≤ 0,10 → **LONG 72h**, pauză 3 zile (orizontul cerut).
- **H3:** p ≥ 0,90 → **SHORT 24h**, pauză 1 zi. **H4:** p ≤ 0,10 → **LONG 24h**, pauză 1 zi (ca în HH, declarate acum,
  înainte de MDE, pentru cazul în care 72h nu are putere).
- Intrarea la D+1 01:00 UTC, din 20 nov. 2020 (primul an complet de istoric al celor 18 active) până la ultima zi din cache.

## Null-uri, criterii
- Null B: motorul sig2 (același an, aceeași parte a EMA200). Null C: zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul zilei D.
- Câștigător = toate cele 6 criterii sig2 (Holm m = 4 în lot), plus Holm cumulat pe M_CUM = 500.

## Poarta de putere (fixată înainte de MDE)
MDE pe orizontul primar ≤ 2% (deff 3, m = 4), nesemnat. Ce nu trece se sare și nu se numără. Designul nu se schimbă după MDE.

## Etapa MDE (nesemnat), înainte de rularea cu semn (`mde_HL.json`)
| Ipoteză | Evenimente | σ primar | MDE deff 3 | Decizie |
|---|---|---|---|---|
| H1 USDT.D ≥ p90 → short 72h | 99 | 5,57% | 3,24% | sărit, fără putere |
| H2 USDT.D ≤ p10 → long 72h | 92 | 5,28% | 3,18% | sărit, fără putere |
| H3 USDT.D ≥ p90 → short 24h | 220 | 4,15% | **1,62%** | **rulează** |
| H4 USDT.D ≤ p10 → long 24h | 203 | 3,13% | **1,27%** | **rulează** |

Se rulează H3 și H4 (Holm m = 4 rămâne, ca la HH). Contorul urcă cu 2 (H1, H2 sărite, nenumărate).

## Rezultat (etapa cu semn, `results_lotHL.json`, `run_HL.log`): RESPINS pe ambele
- **H3 (USDT.D sus → short 24h):** −0,17% net pe tranzacție (p 0,54), brut −0,03%; nu bate null B / null C; 2 din 6 ani
  pozitivi. Direcția lui Mihai nu se vede: după o fugă în USDT, BTC nu continuă să scadă.
- **H4 (USDT.D jos → long 24h):** +0,17% (p 0,44), brut +0,31%, mediana −0,13%, negativ fără primele 5%; 0 din 6 criterii
  de putere ating pragul (doar 4 din 7 ani pozitivi). Pe 72h (descriptiv, fără putere) +0,51%, p 0,17.
- Niciun criteriu Holm (lot sau cumulat) nu trece. Contor 440 → **442**.
