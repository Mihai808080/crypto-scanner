> **CORECȚIE 2026-12-27 (eroare găsită de Claude Code, verificată
> independent de Muse):** la ieșirea trailing, dacă bara deschide
> dincolo de stop, ieșirea corectă e la open, nu la nivelul stopului.
> Varianta A corectată: **+0,130R** (4,53 R/lună, PF 1,30), diferență
> față de bază **+0,010R, CI95 [−0,006; 0,026]** — nedistinctă de zero.
> Cifrele de mai jos pentru A (+0,141R, diferență +0,021R cu CI excluzând
> zero) sunt GREȘITE și rămân doar ca istoric. Cifra exactă reprodusă
> din scriptul din repo: expectancy 0,13050R, 4,539 R/lună — prezentată
> +0,130R / 4,53 (trunchiere la 3 zecimale; rotunjirea obișnuită ar da
> +0,131 / 4,54, cum scria prima corecție — aceeași cifră, altă
> prezentare). Varianta B neschimbată (+0,078R, RESPINS).
> `trailing_exit` live corectat la fel (gap → open, test dedicat) în
> PR-ul de corecturi din 27 dec. Contorul rămâne 81.

# Trailing stop DCA-1H — raport 2026-12-26

> Copie în repo din 2026-12-27 a raportului primar al testului (cifrele și metoda neschimbate; artefactele de rulare rămân locale la Muse).

Variante pre-înregistrate în `variante-preregistrate-2026-12-26.md` înainte de
orice cifră. Test local, producția neatinsă, nimic spre Claude/GitHub.

**Verdict simplu: varianta A (jumătate la țintă + trailing pe rest) e mai
bună decât baza pe ambele criterii decisive; varianta B (trailing de la
intrare, fără țintă) e mai rea.** Ideea lui Mihai prinde exact continuarea
de după extremul piciorului, fără să atingă restul strategiei.

## Metoda

Baza reprodusă **exact**: n=1002, +0,120R, CI [0,030; 0,211], PF 1,28,
4,19 R/lună (fereastra lot 6, 12 monede core, convenții SEARCH). Aceleași
1002 setup-uri OOS în ambele variante; s-a re-simulat doar ieșirea.
Distanța trailing: 1×ATR14(1h) la bara de semnal, fixă. Costuri identice,
inclusiv fee/slippage pe ieșirile parțiale și funding pe fiecare jumătate
până la ieșirea ei. Efectul de blocare (rest ținut mai mult → setup-uri
următoare sărite pe același simbol) **nu** e modelat — declarat.

- **A:** până la țintă identic cu baza. La țintă: jumătate iese (maker),
  restul cu trailing 1×ATR de la extremul favorabil (inițial ținta), activ
  din bara următoare, stop verificat din extremul barelor anterioare
  înainte de actualizare (conservator), ieșire taker+slippage; invalidarea
  rămâne activă; fără cap de superseded după țintă.
- **B:** fără țintă; extrem favorabil urmărit de la bara primei umpleri;
  stop efectiv = cel mai strâns dintre stopul inițial (origine ∓0,1×ATR)
  și trailing (extrem ∓1×ATR); invalidare/superseded ca în bază.

Corecție metodologică în timpul testului (declarată): prima rulare a lui B
lua umplerile barei înaintea verificării trailing-ului; cum trailing-ul e
deasupra nivelurilor scării, asta dădea profit instant pe unități umplute
sub trailing (PF 2,37, artefact). Ordinea corectată conservator: dacă
trailing-ul e dincolo de nivelul neumplut, ieșirea se ia înaintea umplerilor
noi. Cifrele de mai jos sunt cu ordinea corectată. A nu e afectată (non-TP
identic cu baza la virgulă: 669 setup-uri, −364,06R în ambele).

## Rezultate (OOS, aceleași 1002 setup-uri)

| Variantă | n | win% | PF | expectancy R [CI95] | ΣR | R/lună | maxDD R |
|---|---:|---:|---:|---|---:|---:|---:|
| B0 bază (țintă fixă) | 1002 | 50,2% | 1,28 | +0,120 [0,030; 0,211] | 120,7 | 4,19 | 17,6 |
| **A jumătate la țintă + trailing** | 1002 | 50,2% | 1,33 | **+0,141 [0,046; 0,236]** | **141,7** | **4,92** | 18,1 |
| B trailing de la intrare | 1002 | 48,0% | 1,65 | +0,078 [0,042; 0,113] | 77,9 | 2,70 | 5,4 |

### A vs bază

Câștigă pe ambele criterii decisive: expectancy +0,141 vs +0,120,
R/lună 4,92 vs 4,19 (+17%). Diferența pereche setup-cu-setup:
+0,021R/trade, CI95 cluster-day [0,004; 0,037] — exclude zero.
Îmbunătățirea e uniformă: toate cele 4 fold-uri cresc (0,082→0,128;
0,122→0,137; 0,178→0,195; 0,098→0,103), toți anii (2024 0,142→0,188;
2025 0,063→0,082; 2026 0,174→0,185), ambele direcții (long 0,122→0,149;
short 0,119→0,134). Mecanismul: din 333 de TP-uri, 153 ies mai bine
(continuarea plătește), 180 dau înapoi o parte (maxim −0,57R pe trade,
pentru că jumătate e deja închisă la țintă), câștigul maxim +3,04R.
TP-urile: 484,8R → 505,7R. Prețul: maxDD ușor mai mare (18,1 vs 17,6R),
win% neschimbat.

### B vs bază

Pierde pe ambele criterii decisive: expectancy +0,078 vs +0,120,
R/lună 2,70 vs 4,19 (−36%); diferența pereche −0,043R, CI [−0,124; 0,038].
Trailing-ul strâns taie pierderile (non-TP: −364,1R → −21,0R; maxDD doar
5,4R; PF 1,65), dar taie și mai mult câștigătorii: TP-urile bazei dau
484,8R → 98,8R. Fără ținta la extremul piciorului, strategia își pierde
coada lungă — exact de unde vine edge-ul DCA-1H.

## Onestitate

Două variante noi; contorul SEARCH ar crește la înregistrare formală
(78 + 15 M1/MM/M2/variante + 2 MSS extern + 2 stop-buffer + 2 SFP-origin +
2 aici = 101 dacă s-ar înregistra toate). A e candidat legitim pentru lane
pe hârtie sizing 0 (decizia lui Mihai) — nu dovadă pentru capital real:
aceleași date OOS văzute deja de multe variante, blocarea setup-urilor
următoare nemodelată, o singură distanță trailing testată (1×ATR, fără
tuning după rezultate, conform pre-înregistrării). B se respinge pe
criteriile decisive, în ciuda drawdown-ului mic. Nimic trimis spre
Claude/Crypto Intel/GitHub, producția neatinsă.

Artefacte: `variante-preregistrate-2026-12-26.md`, `backtest_trailing.py`,
`results_backtest.json` (același folder).
