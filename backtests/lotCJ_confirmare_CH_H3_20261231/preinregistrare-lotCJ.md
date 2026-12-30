# Lot CJ — preînregistrare: confirmarea lui CH-H3 (retragerile de stablecoin de pe burse → short) (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## De ce
CH-H3 (soldurile USDT+USDC ale burselor scad anormal → short BTC 24h) a ieșit +0,33% (p 0,045), cu 5 din 6
condiții, dar a picat la Holm. Se face **o singură** confirmare, preînregistrată înainte de orice calcul pe noile
serii. Dacă pică, H3 rămâne neconcludent și nu se mai caută alte variante.

## Ipotezele (aceleași reguli ca CH-H3: p ≤ 0,10 față de 90 de zile anterioare, intrare la D+1 06:00 UTC, 24h primar,
72h descriptiv, pauză 1 zi, din 1 feb. 2023 până pe 23 nov. 2026, null B și null C identice)
- **H1 (testul de confirmare, date independente):** semnalul calculat **fără Binance**, doar din soldurile OKX, Bybit,
  Bitfinex, KuCoin, Gate, HTX, Crypto.com și Bitget. Binance avea ~70% din sold, deci CH-H3 era în mare parte un
  semnal Binance; aici sunt alte portofele. → **SHORT BTC**.
- **H2 (sprijin):** semnalul original CH-H3 (toate bursele) → **SHORT ETH** (ETHUSDT).

## Regula de decizie (fixată acum)
- CH-H3 se consideră **confirmat** doar dacă **H1 e CÂȘTIGĂTOR** (cele 6 condiții, Holm pe 2 în lot). H2 se raportează
  ca sprijin și nu poate confirma singur.
- Holm cumulat pe **220** (contorul real e 205 înainte de CJ).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.** Se raportează și cât de mult se
suprapun zilele-eveniment din H1 cu cele din CH-H3 (nesemnat).

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
| Ipoteza | evenimente (2023–2026) | σ 24h | MDE 24h | decizie |
|---|---|---|---|---|
| H1 fără Binance → short BTC | 164 (37 / 41 / 46 / 40) | 2,1% | 0,88% | se rulează |
| H2 CH-H3 → short ETH | 162 (32 / 46 / 38 / 46) | 3,0% | 1,25% | se rulează |
- Suprapunerea zilelor-semnal: 79 din cele ~165 (≈ 48%) sunt comune, deci H1 e în mare parte un set nou de zile.
