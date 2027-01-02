# Lot CI — preînregistrare: skew 25-delta Deribit înainte de expirarea zilnică (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## Verificarea registrului
- Skew-ul opțiunilor n-a fost testat niciodată. CB a folosit nivelul volatilității implicite (BVOL), nu asimetria
  put/call. Ideea vine de la Mihai (31 dec.) și se socotește în contor.
- **Pinning la max-pain: fără date.** Max-pain cere open interest pe fiecare strike în trecut. Deribit nu-l dă
  istoric, iar arhiva Binance de opțiuni (EOHSummary) acoperă doar mai–oct. 2023 (~20 de expirări săptămânale,
  fără putere). Nu se testează și nu se numără.

## Datele
- Tranzacțiile publice de opțiuni BTC Deribit (`history.deribit.com`, `get_last_trades_by_currency_and_time`):
  fiecare tranzacție are instrumentul, volatilitatea implicită (iv), prețul indexului și cantitatea. Se descarcă
  doar fereastra 06:00–08:00 UTC a fiecărei zile, cele două ore dinaintea expirării zilnice de la 08:00. Arhiva
  publică începe la sfârșitul lui nov. 2024. Cache în `.cache/lotCI/trades.jsonl`.
- BTCUSDT perpetual Binance (evkit).

## Semnalul (fără privire în viitor)
- Pentru fiecare tranzacție din ziua D, 06:00–08:00 UTC: scadența (din numele instrumentului, la 08:00 UTC) trebuie
  să fie la 5–45 de zile. Delta Black-Scholes (r = 0) se calculează din iv, strike, prețul indexului și timpul rămas.
- Skew(D) = media IV a put-urilor cu delta între −0,35 și −0,15, minus media IV a call-urilor cu delta între 0,15 și
  0,35, ponderată cu cantitatea. Ziua e validă cu minimum 5 tranzacții pe fiecare parte.
- p(D) = proporția din cele 60 de zile valide anterioare (minimum 40) cu Skew < Skew(D).
- **H1:** p ≥ 0,90 (put-uri scumpe, frică) → **LONG BTC** (contrarian).
- **H2:** p ≤ 0,10 (call-uri scumpe, euforie) → **SHORT BTC**.
- Intrarea e la D 08:00 UTC (imediat după expirare și după fereastra de măsurare), **ieșirea după 24h (primar)**;
  72h descriptiv. Pauza e de 1 zi. Fereastra: de la prima zi cu percentilă până pe 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare din același an, la mai mult de 14 zile distanță, cu BTC de aceeași parte a
  EMA200 orare, aceeași direcție și aceeași oră (08:00).
- **Null C (potrivit):** până la 20 de zile cu skew normal (0,25 ≤ p ≤ 0,75), la mai mult de 7 zile distanță, cu
  randamentul BTC în ziua calendaristică anterioară (D−1) apropiat (bandă max(1%, 25% din |ret|)), aceeași direcție.

## Criterii, contor
- Cele 6 condiții, Holm pe 2 în lot. Holm cumulat pe **220** (contorul real e 207 înainte de CI).

## Puterea testului
MDE 24h (deff 3, lot, m = 2), nesemnat. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn: AMBELE CU PUTERE
- 696 de zile cu skew valid, din 21 nov. 2024 (prima zi cu tranzacții în arhivă). Skew median +3,2 puncte de
  volatilitate (put-urile mai scumpe), p10 −1,9, p90 +8,8. 656 de zile cu percentilă.
| Ipoteza | evenimente (2025 / 2026) | σ 24h | MDE 24h | decizie |
|---|---|---|---|---|
| H1 put-uri scumpe → long | 119 (70 / 49) | 2,4% | 1,19% | se rulează |
| H2 call-uri scumpe → short | 84 (35 / 49) | 2,4% | 1,39% | se rulează |
- Sunt doar 2 ani, deci criteriul „ani pozitivi ≥ 2/3” cere ca ambii ani să fie pozitivi.

## Rezultatul (rulare cu semn): RESPINS, ambele
| Ipoteza | n | net 24h | p | − null B | − null C | ani + | fără top 5% | verdict |
|---|---|---|---|---|---|---|---|---|
| H1 put-uri scumpe → long | 119 | +0,06% | 0,80 | +0,24% (p 0,28) | +0,49% (p 0,055) | 1/2 | −0,22% | **RESPINS** |
| H2 call-uri scumpe → short | 84 | −0,44% | 0,10 | −0,45% (p 0,09) | −0,52% (p 0,06) | 0/2 | −0,78% | **RESPINS** |

- Frica din opțiuni (put-uri scumpe) nu anunță o revenire, iar pe 72h (descriptiv) rezultatul e −0,36%.
- H2 are semn opus: după zile cu call-uri scumpe, BTC a urcat ușor (+0,44% pentru un long, nesemnificativ, doar 2 ani).
  Nu se promovează: ar fi o ipoteză nouă, aleasă după date.
- Contorul cumulat de ipoteze testate: 207 → **209**.
