## Interpretare (adăugată după rezultate; nu modifică niciun verdict)

**Ce arată cifrele, separat de ce presupun:**

- *Fapt:* toate cele 7 ipoteze cu expectancy net semnificativ sunt **negative** (B3, M4, M5, M6, X1, S1, S2): Holm le respinge în direcția pierderii. Pe timeframe-uri ≤ 1h, R brut e ≈ 0 (ex. M5 −0,006R, M6 maker +0,008R, X1 maker −0,002R) iar costurile (fees −0,07…−0,14R + slippage −0,03…−0,05R pe trade) produc rezultatul net. Nu e un efect de cost pe care maker îl rezolvă: pe 5m/1m maker semnalul brut nu are avantaj.
- *Fapt:* singura ipoteză acceptată la porțile standard este **T6** (momentum time-series 90 bare pe 4h): +0,134R, CI95 [0,020; 0,248], p = 0,021. **Pică corecția Holm** (prag 0,0029; CI Bonferroni jos −0,045) și nu e candidat. Datele ei: top-5 trade-uri = 51% din ΣR (fără ele 0,066R); fold-urile 2–3 ≈ 0 (−0,003 / +0,011), fold-ul 4 = +0,356; funding estimat (nu real) pe 1005 din 2618 trade-uri.
- *Fapt:* ipotezele de trend/breakout pe 4h–1d au expectancy pozitiv dar nesemnificativ (T4 +0,48R p=0,076; B2 +0,24R; T5 +0,09R; T6 +0,13R), în timp ce reversia/sesiunile/volatilitatea pe 1h–1m sunt negative. Direcția seamănă cu PB6 (+0,18R, nesemnificativ), dar aceste ipoteze **nu sunt independente** (aceleași mișcări de piață, 12 simboluri corelate) — nu se adună ca dovadă.
- *Presupunere (de verificat):* un semnal de trend HTF poate exista, dar nu e demonstrat; următorul pas rațional e confirmare forward, nu mai multe variante backtest pe aceleași date.

**Neconcordanță documentată (artefact de tăiere, nu look-ahead):** MDE rulează pe serie tăiată la granița antrenare/OOS (nealiniată la zi). O poziție care iese la open-ul barei încă nefinalizate la graniță devine `period_end` în seria tăiată și se elimină, deși în rularea completă e un trade legitim de antrenare (ex. T5: 217 în `SEARCH-mde.json` vs 219 complet). Verificarea mecanică din etapa `oos` cere: trade-urile MDE ⊆ rularea completă și orice diferență = ieșire la open-ul barei nefinalizate la graniță; altfel refuză. Valorile din `SEARCH-mde.json` (n, σ, proiecție) nu s-au modificat; efectul asupra lor e sub 1%.

**Erată:** mesajul commit-ului `SEARCH-mde.json` spune „17/24 trec screening-ul” și enumeră greșit ipotezele sub-powered; corect: **18/24 consumă OOS**, sub-powered anticipat sunt T1, T2, T7, T8, M1, F2 (fișierul JSON și acest raport sunt corecte).

**Recomandare pentru lotul 2 (decide Mihai):**

1. Nu mai căuta pe ≤ 1h cu aceste familii: brut ≈ 0, costul decide; X1/M6 confirmă că maker nu salvează un semnal fără avantaj brut.
2. Mută efortul pe timeframe-uri 4h–1d unde brutul e pozitiv: variante *pre-declarate* ale unei singure idei (TSMOM/trend), nu un grid nou — fiecare variantă nouă crește N și înăspri Holm.
3. Singura cale spre bani rămâne Faza D: T6 poate fi pus în jurnal forward (sizing 0) *doar dacă Mihai decide*, deși nu e câștigător formal; are cea mai bună dovadă din lot și cost de testare nul.
4. Ipotezele sub-powered anticipat (1d: T1, T2, T7, M1) nu pot fi testate la +0,15R cu 12 simboluri în 36 de luni (cer 500–1200 de trade-uri, proiectate 36–244): fie se renunță, fie se lărgește universul — decizie separată.
