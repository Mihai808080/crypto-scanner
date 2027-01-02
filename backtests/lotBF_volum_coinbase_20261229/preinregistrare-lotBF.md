# Lot BF — preînregistrare: ponderea volumului Coinbase (SUA) → short pe perpetua Binance (29 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare. Null-urile
sunt în aceeași unitate.

## De ce și ce NU este
- **Ce testează:** lotul BC a găsit, pe lot, că un salt al ponderii volumului coreean (Upbit) e urmat de o
  scădere a perpetuei Binance în 72h (+1,26% pentru short; câștigător pe lot, neconfirmat). Mecanismul presupus
  e o piață locală de retail care preia brusc tranzacționarea unei monede, adică manie locală. BF testează
  dacă **același mecanism** există pe o altă piață locală, Coinbase (SUA), cu date independente de cele coreene.
- **Ce NU este:** BF **nu e o confirmare a lui BC**. E o ipoteză nouă, socotită în contor. Dacă BF iese pozitiv,
  mecanismul general devine mai credibil, dar BC rămâne neconfirmat. Dacă iese negativ, efectul e cel mult
  specific Coreei.
- **Direcția și orizontul** sunt preluate din BC (short, 72h), deci ipoteza e informată de BC. Datele
  Coinbase (volum) nu au fost folosite în niciun lot cu semn. Lotul BA a folosit doar **prețul** Coinbase, nu
  volumul.

## Regula (copie a BC H2, alta e doar sursa)
- v = log(volumul Coinbase XXX-USD în ziua D, în USD / volumul quote al perpetuei Binance în aceeași zi UTC).
  Doar zile cu ≥ 0,7 mil. USD pe Coinbase (≈ pragul de 1 mld. KRW din BC).
- y = v − mediana zilei (≥ 10 monede). z = standardizare pe cele 30 de zile anterioare (≥ 20 valide).
- Verificarea „aceeași monedă” se face pe prima de preț, ±20%.
- **Eveniment:** z ≥ 2,5 → **SHORT** la D+1 01:00 UTC, **ieșire după 72h**, pauză de 3 zile.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi, fereastra 1 mar. 2020 – 26 nov. 2026, costurile din
  evkit.
- Ieșirea la 24h se raportează doar descriptiv.

## Ipoteza (una) și contor
**H1:** media netă la 72h > 0. Contorul cumulat crește de la 166 la **167**.

## Null-uri (identice cu BC)
Null B (regim) și null C (aceeași mișcare, volum Coinbase normal).

## Criteriul de câștigător (toate)
1. Media > 0, cu p < 0,05.
2. Bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

Holm cumulat (167) se raportează separat.

## Puterea testului
MDE la 72h (deff 3, calculat conservator cu m = 2), doar din numărători și dispersie nesemnată, înainte de
rularea cu semn. **Se rulează doar dacă MDE ≤ 2%**, același prag ca la BC pe aceleași altcoin-uri.

## Limitări
- Doar produsele Coinbase online azi și doar perpetuele vii azi.
- Volumul Coinbase include fluxuri instituționale și efecte de listare (adăugarea unei monede pe Coinbase).
  Prima lună după listarea pe Coinbase e exclusă automat, pentru că z cere ≥ 20 de zile de istoric.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată): FĂRĂ PUTERE
- 224 de perechi, din care 191 de monede cu z; 47.554 de zile-monedă; **674 de evenimente**.
- σ 72h 10,8%, **MDE 72h 2,22%** (deff 3, m = 2), peste pragul de 2%. **BF sărit**: etapa cu semn nu s-a rulat,
  iar contorul rămâne 166.
