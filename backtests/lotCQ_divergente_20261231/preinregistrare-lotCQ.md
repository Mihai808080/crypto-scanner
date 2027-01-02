# Lot CQ (31 dec. 2026): familia divergențelor (lista lui Mihai) — preînregistrare

Regulile sunt fixate în `lotcq.py`. Etapa de putere (fără semn) e în `mde_CQ.json`; rularea cu semn se face numai după
ce acest fișier e publicat pe PR #119.

**Declarație:** un test de funcționare al motorului pe o singură monedă (BTCUSDT) a afișat și medii cu semn înainte de
această preînregistrare (toate ipotezele negative sau în jur de zero pe BTC). Nicio regulă nu a fost schimbată după el;
universul are ~600 de monede, BTC e unul dintre ele.

## Verificarea duplicatelor
| # | Ideea | Stare |
|---|---|---|
| 1 | Divergență RSI clasică + ascunsă, 1h/4h | **parțial duplicat**: clasica pe 4h = lotul AH (divergență RSI la extremă 4h, respins, brut ≈ 0) → **sărită**. Rulează: clasica 1h, ascunsa 1h și 4h |
| 2 | MACD histogramă vs preț | nouă → clasică + ascunsă, 1h + 4h |
| 3 | Stochastic RSI | nouă → clasică + ascunsă, 1h + 4h |
| 4 | OBV vs preț | nouă → clasică + ascunsă, 1h + 4h |
| 5 | CVD spot vs CVD futures | nouă (CP-H1/H2 = CVD spot vs **preț**; „divergența CVD 1h” din runda „ochi noi” = CVD perpetuu vs preț) → 4h |
| 6 | OI vs preț (preț sus, OI jos = acoperire de short-uri) | nouă ca divergență la pivoți (AA = impuls cu OI în creștere, S = lichidări + OI pe 5m; „OI bani noi 4h” = creșterea OI) → 4h, 12 monede mari |
| 7 | Funding vs preț | nouă ca divergență la pivoți (F1/F2 = funding extrem, AK = întoarcerea funding-ului) → 4h, clasică |
| 8 | BTC face maxim mai mare, ETH nu (SMT) | nouă (N/AB/AL = lead-lag, nu divergență la pivot) → 1h + 4h |
| 9 | Volum vs preț la spargere | nouă (AC/B/V = spargere cu volum mare; aici spargere cu volum mic = falsă) → 1h + 4h |
| 10 | Linia A/D | nouă (formula Chaikin, distinctă de OBV) → clasică + ascunsă, 1h + 4h |

## Reguli comune (fără ochi)
- Perpetue Binance USDT-M, universul A ∪ seif, 01.03.2020 – 27.11.2026; bare 1h și 4h (4h din 4 ore complete, aliniate la 00 UTC).
- **Swing mecanic**: pivot = maxim (minim) mai mare (mic) decât cele 3 bare din stânga (≥/≤) și cele 3 din dreapta (strict).
  Două pivoturi consecutive de același tip P1, P2, la 5–60 de bare distanță.
- **Confirmare pe închidere**: semnalul există la închiderea barei P2+3 (când pivotul P2 e confirmat); intrare la open-ul
  barei următoare. Fără privire în viitor (indicatorul se citește la P1 și P2).
- Clasică bearish: preț P2 > P1 (maxime), indicator P2 < P1 → short. Clasică bullish: preț P2 < P1 (minime), indicator
  P2 > P1 → long. Ascunsă bullish: minim P2 > P1, indicator P2 < P1 → long. Ascunsă bearish: maxim P2 < P1, indicator
  P2 > P1 → short. Long și short sunt în aceeași ipoteză („divergența funcționează”).
- **Stop** dincolo de extremă: maximul (minimul) dintre P2 și bara de confirmare ± 0,1 × ATR14. **Țintă fixă 2R.**
  Ieșire forțată după 48 de bare. Dacă stopul și ținta sunt atinse în aceeași bară → stop (cazul cel mai rău); gap peste
  stop/țintă → umplere la open. Riscul trebuie să fie între 0,3% și 10% din preț, altfel nu se intră.
- O singură tranzacție deschisă pe monedă și ipoteză (semnalele din timpul unei tranzacții se ignoră). Lichiditate ≥ 10 mil. $/zi.
- **Costuri reale**: 2 × 0,05% + alunecare după lichiditate (evkit) + funding real; rezultatul în **R net = bani pe riscul
  total alocat** (o singură intrare: R_bani = R, `money.py`).
- Indicatori: RSI 14 (Wilder); MACD 12/26/9 histograma; Stoch RSI 14/14, %K netezit 3; OBV; A/D (Chaikin, CLV × volum);
  funding = ultima rată decontată până la închiderea barei; OI = valoarea OI (metrics Binance 5 min) la sfârșitul barei.
- (5) CVD spot vs futures, 4h: maxim P2 > P1 și CVD perpetuu P2 > P1, dar CVD spot P2 < P1 → short (urcare făcută de
  futures); oglinda la minime → long. CVD = Σ(2 × cumpărări taker − volum) din lumânări.
- (6) OI: clasică pe 4h cu OI ca „indicator”: preț sus + OI jos → short; preț jos + OI jos → long (lichidarea long-urilor
  s-a terminat). Doar BTC, ETH, SOL, XRP, DOGE, BNB, ADA, AVAX, LINK, LTC, DOT, BCH, din dec. 2021 (arhiva metrics).
- (7) Funding: clasică pe 4h cu funding ca indicator.
- (8) SMT: pivoții pe BTC; maxim BTC P2 > P1, dar maximul ETH în fereastra ±3 bare din jurul P2 < cel din jurul P1 →
  short BTC; oglinda la minime → long BTC.
- (9) Spargere cu volum mic: închidere peste maximul ultimelor 20 de bare cu volum sub mediana lor → short la open-ul
  următor, stop peste maximul barei de spargere + 0,1 ATR; oglinda → long.
- **Null B (regim)**: 5 intrări aleatoare pe aceeași monedă și TF, același an, aceeași parte a EMA200, aceeași direcție,
  același stop în %, aceeași țintă și ieșire. **Null C (control)**: aceeași structură de preț fără divergență (de exemplu
  maxim mai mare cu indicator tot mai mare; la (9) spargere cu volum ≥ mediana), aceeași monedă și direcție, la peste
  7 zile, până la 10, fiecare cu stopul lui. Null C arată dacă divergența adaugă ceva peste „swing confirmat”.
- **Câștigător** = toate 6: Holm în lot (m = 26) pe media R net, peste 95% din mediile null B, diferența față de null B
  pozitivă cu p < 0,05, diferența față de null C pozitivă cu p < 0,05, ≥ 2/3 din ani pozitivi (ani cu ≥ 20 de
  tranzacții), pozitiv fără primele 5%. Holm cumulat M_CUM = 260 raportat separat.
- **Poartă de putere**: MDE = z(0,05/26, putere 80%) × σ_R × √(3/n) ≤ **0,10R**, altfel ipoteza e sărită și nu se numără.
- Ce trece rămâne „câștigător pe lot, NECONFIRMAT” până la o confirmare preînregistrată; pentru 4 ianuarie.

## Etapa de putere (fără semn)
| Ipoteza | tranzacții | zile | σ R | MDE (R) | decizie |
|---|---|---|---|---|---|
| rsi-1h-reg | 50,841 | 2,333 | 1,352 | 0,041 | **rulează** |
| rsi-1h-hid | 59,585 | 2,374 | 1,403 | 0,039 | **rulează** |
| rsi-4h-hid | 15,131 | 1,978 | 1,412 | 0,078 | **rulează** |
| macd-1h-reg | 71,904 | 2,351 | 1,367 | 0,035 | **rulează** |
| macd-1h-hid | 73,405 | 2,368 | 1,391 | 0,035 | **rulează** |
| macd-4h-reg | 14,763 | 1,901 | 1,400 | 0,079 | **rulează** |
| macd-4h-hid | 17,736 | 1,935 | 1,418 | 0,073 | **rulează** |
| srsi-1h-reg | 80,030 | 2,386 | 1,365 | 0,033 | **rulează** |
| srsi-1h-hid | 87,084 | 2,410 | 1,393 | 0,032 | **rulează** |
| srsi-4h-reg | 16,605 | 1,999 | 1,409 | 0,075 | **rulează** |
| srsi-4h-hid | 20,901 | 2,044 | 1,411 | 0,067 | **rulează** |
| obv-1h-reg | 59,886 | 2,383 | 1,373 | 0,038 | **rulează** |
| obv-1h-hid | 55,575 | 2,398 | 1,396 | 0,040 | **rulează** |
| obv-4h-reg | 11,959 | 1,983 | 1,393 | 0,087 | **rulează** |
| obv-4h-hid | 14,008 | 2,080 | 1,424 | 0,082 | **rulează** |
| ad-1h-reg | 68,861 | 2,377 | 1,358 | 0,035 | **rulează** |
| ad-1h-hid | 75,981 | 2,426 | 1,399 | 0,035 | **rulează** |
| ad-4h-reg | 13,625 | 1,982 | 1,393 | 0,082 | **rulează** |
| ad-4h-hid | 18,596 | 2,110 | 1,420 | 0,071 | **rulează** |
| cvdsp-4h-reg | 4,940 | 1,591 | 1,370 | 0,133 | sărită (fără putere) |
| oi-4h-reg | 1,190 | 682 | 1,374 | 0,272 | sărită (fără putere) |
| fund-4h-reg | 11,553 | 2,046 | 1,386 | 0,088 | **rulează** |
| smt-1h-reg | 448 | 418 | 1,332 | 0,430 | sărită (fără putere) |
| smt-4h-reg | 129 | 128 | 1,313 | 0,789 | sărită (fără putere) |
| volf-1h-reg | 47,663 | 2,294 | 1,524 | 0,048 | **rulează** |
| volf-4h-reg | 20,199 | 1,999 | 1,455 | 0,070 | **rulează** |

- Poarta e MDE ≤ 0,10R. **21 de ipoteze rulează**; sar CVD spot vs futures 4h (0,13R), OI 4h (0,27R), SMT 1h (0,43R) și
  SMT 4h (0,79R). Contorul crește doar cu cele 21 (227 → 248). Holm în lot rămâne pe m = 26, cum s-a preînregistrat.
- **Corecție înainte de rularea cu semn (descoperită la etapa de putere):** prima rulare a dat 0 evenimente pentru OI și
  SMT, pentru că universul A ∪ seif exclude monedele mari, iar aceste ipoteze sunt definite chiar pe cele 12 majore
  (OI) și pe BTC contra ETH (SMT). Am adăugat `add_majors()`, care rulează doar aceste trei ipoteze pe cele 12 monede
  și nu atinge celelalte 23. Prima variantă a tabelului e păstrată în `mde_CQ_v1_fara_majore.json`. Nicio cifră cu semn
  nu s-a văzut în afara testului de fum pe BTC menționat mai sus.


## Rezultatul (rulare cu semn, 21 de ipoteze): RESPINSE TOATE
- Nicio divergență nu e câștigătoare: niciuna nu are media netă pozitivă semnificativă și niciuna nu bate null-urile.
- Pe 1h toate sunt negative net (−0,07 … −0,13R, p < 0,001): câștigul brut (+0,03 … +0,07R) e mai mic decât costul
  (0,14–0,17R, stopurile de pe 1h sunt strânse, deci comisionul și slippage-ul cântăresc mult într-un R).
- Pe 4h stau în jur de zero net (−0,05 … +0,03R): brutul e +0,06 … +0,11R, iar costul 0,07–0,09R. Diferența față de
  intrările la întâmplare (null B) și față de swing-urile fără divergență (null C) nu e semnificativă (cel mai bun:
  OBV ascunsă 4h, +0,05R față de null B, p 0,10; A/D ascunsă 4h, p 0,09).
- Spargerea pe volum mic (fade): −0,56R (1h) și −0,42R (4h); bate null B, dar pierde clar față de spargerile cu volum
  normal (null C). Ani pozitivi: 0 din 7.
- Concluzie: divergențele de oscilator la swing-uri mecanice nu aduc nimic peste un swing oarecare cu același stop și
  aceeași țintă. Brutul ușor pozitiv pe 4h există și la intrările aleatoare (null B), deci vine din forma ordinului
  (stop la extrem, țintă 2R), nu din divergență.
- Contorul cumulat de ipoteze testate: 227 → **248**.
