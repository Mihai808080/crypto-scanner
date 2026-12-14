# SEARCH-public-mining — rezultate lot 1

> **Reconciliere (14 decembrie 2026):** minarea a rulat în paralel cu lotul 1
> SEARCH; contorul propriu al lotului de minare e 21→38, dar contorul
> cumulativ corect al programului este **62** (45 lotul 1 + 17 minare).
> Holm aplicat per lot, conform brief-urilor; 0 câștigători în ambele loturi.


Data: 14 decembrie 2026. Brief: `docs/briefs/SEARCH-public-mining.md` (în cadrul `SEARCH-program.md`).
Livrabile: `docs/search/mining-lot-1.md` (minare), `docs/search/registry.{md,json}` (comis înainte de orice rulare pe date),
`docs/search/SEARCH-mde.json` (comis înainte de OOS), `docs/search/results/lot-1.md` (raport complet), jurnale de semnale
`docs/search/results/lot-1-signal-log.csv` (+ `…-M17.csv.gz`), `docs/search/cost-probe.json`, cod `backtests/search/`, teste `tests/test_search.py`.

## Verdict pe scurt

- **Ce e popular pe GitHub:** stelele sunt în platforme (QuantDinger 14,4k★, jesse 8,9k★, OctoBot 7,0k★), colecții de strategii
  (quant-trading 11,5k★, freqtrade-strategies 5,7k★) și boturi grid/DCA (binance-trading-bot 5,6k★, opentrader 3,0k★).
  Regulile simple testabile (Donchian, Supertrend, MA-cross) stau în repo-uri cu 28–413★.
- **Contor:** 21 → **38** variante (17 ipoteze minate declarate; N_lot = 17).
- **Minare:** ≈25 repo-uri triate, 17 clonate read-only (cod citit la 8). 17 reguli extrase; 26 elemente respinse/blocate/duplicate, fiecare cu motiv.
- **Screening MDE:** 13 din 17 au trecut (OOS deschis); 4 sub-powered anticipat, OOS neconsumat (M01, M02 Turtle 1d; M07 EMA9/21; M08 EWMA 1d).
- **Test OOS (13 deschise):** **0 câștigători**. Nicio ipoteză nu trece porțile standard; deci nimic nu ajunge la Holm–Bonferroni
  (cel mai mic p pe efect pozitiv: 0,155; prag Holm cel mai strict 0,0029). 11 respinse, 1 sub-powered (M05).
  Fals-pozitive așteptate sub H0: ≈0,33 din 13 la CI95; 0 observate.
- **Candidat real pentru lane-ul exploratoriu v2: niciunul.**

## Ce a supraviețuit și ce a murit (OOS agregat, 4 fold-uri purged, costuri complete, CI95 cluster-zi)

| id | ipoteză (tf) | n OOS | expectancy R net | CI95 | brut R | verdict |
|---|---|---|---|---|---|---|
| M10 | ADX/DI trend start (4h) | 924 | +0,236 | [−0,090; +0,562] | +0,284 | respins (CI atinge 0; top-5 trade-uri = 72% din ΣR) |
| M05 | HLHB EMA5/10+RSI+ADX (4h) | 765 | +0,163 | [−0,270; +0,596] | +0,195 | sub-powered (n < 784 necesar); un singur trade XRP (nov 2024→ian 2025) = +126R din ΣR=124R |
| M03 | Supertrend 10×3 (4h) | 1426 | +0,072 | [−0,086; +0,230] | +0,093 | respins; top-5 = 92% din ΣR |
| M09 | Parabolic SAR (4h) | 5113 | +0,052 | [−0,022; +0,126] | +0,086 | respins (cel mai „curat" trend: top-5 = 33% din ΣR) |
| M04 | Supertrend 10×3 (1h) | 5999 | +0,011 | [−0,072; +0,094] | +0,054 | respins |
| M06 | EMA20/50 + Heikin-Ashi (1h) | 4292 | +0,009 | [−0,138; +0,156] | +0,085 | respins |
| M13 | Connors RSI(2) + SMA200 (1d) | 527 | −0,009 | [−0,103; +0,086] | +0,003 | respins (≈0) |
| M14 | RSI14 re-intrare (4h) | 1549 | −0,047 | [−0,141; +0,047] | −0,018 | respins |
| M15 | Bollinger re-intrare (4h) | 3354 | −0,047 | [−0,106; +0,012] | −0,015 | respins |
| M11 | Breakout interval zi anterioară (1h) | 6202 | −0,033 | [−0,111; +0,045] | +0,039 | respins |
| M12 | Asia→Londra breakout (1h) | 4515 | −0,088 | [−0,163; **−0,012**] | −0,013 | respins, CI integral sub zero |
| M16 | VWAP reclaim (1h) | 4776 | −0,070 | [−0,116; **−0,023**] | +0,001 | respins, CI integral sub zero |
| M17 | EMA20/50 + HA (5m, Strategy001) | 32055 | −0,224 | [−0,272; **−0,176**] | −0,029 | respins clar: costul (0,19R) mănâncă tot |
| M01, M02, M07, M08 | Turtle 1d ×2, EMA9/21+ADX 4h, EWMA 1d | — | — | — | — | sub-powered anticipat (proiecție/necesar 0,22–0,32), OOS neconsumat |

Citire: familiile de trend au expectancy brut pozitiv mic (+0,05…+0,28R) pe care costurile îl reduc la 0…+0,24R și care nu se distinge de zero;
mean reversion, sesiuni și VWAP au brut ≈ 0 și devin negative net; scalpingul 5m pierde clar. Rezultatele de trend depind de coada dreaptă
(câteva mișcări: XRP/ADA nov 2024), la fel ca PB6 (top-5 = 44,6% din ΣR).

## Limite (fapte, nu scuze)

- Perioadă fixă de 36 de luni: pe 1d, Donchian/EWMA/MA-cross produc prea puține tranzacții pentru un verdict (de aceea M01, M02, M07, M08 n-au fost deschise);
  absența unui verdict nu înseamnă lipsă de edge.
- R-uri extreme (până la +126R) vin din stopuri strânse (minim 0,15%, convenția PB6): R-ul e o unitate de risc, nu garanție că poziția e
  executabilă la acel levier. Concentrarea top-5 e raportată per ipoteză.
- Funding MEXC real doar din 2025-06; restul estimat și marcat (număr raportat per ipoteză, impact mediu ≤ 0,005R).
- Ipotezele s-au citit din cod public; regulile de „filtru" specifice acțiunilor s-au omis și sunt declarate în registru.
- Registrul a avut o corecție înainte de orice rulare pe semnale: prima versiune susținea greșit că 5m e structural dezavantajat; sonda de cost a infirmat (5m: cost_R 0,18),
  M17 adăugat (contor 21→38). Detaliat în `mining-lot-1.md` §5.

## Reproducere

```bash
python3 -m backtests.search.run --stage registry   # registru
python3 -m backtests.search.run --stage mde        # descarcă + MDE (doar antrenare)
python3 -m backtests.search.run --stage oos        # OOS + raport + jurnal (refuză fără registru/MDE; verifică amprente)
python3 -m unittest discover -s tests              # 388 teste, inclusiv anti-look-ahead pe 1h/4h/1d/5m și paritate cu PB6
```
Rulare uscată fără rețea: `python3 -m backtests.search.run --synthetic`. A doua rulare a etapei `oos` a reprodus identic raportul.

## Recomandare pentru lotul 2 (decide Mihai)

1. Lane de istorie lungă pe 1d (Binance spot din 2017–2019 pentru BTC/ETH/LTC/XRP/ADA/LINK/DOT…) ca M01/M02/M07/M08 să primească un verdict, cu aceleași porți.
2. Variantă maker pentru 5m/1m doar după ce există simulare de fill de limit (nu aproximare).
3. Harness pentru perechi (stat-arb) și, separat, sursă verificabilă pentru funding multi-bursă/lichidări înainte de a testa arbitrajul de funding.
4. Nu mai investi în mean reversion/sesiuni/VWAP la costuri taker: brut ≈ 0.
