# Brief lot 7 — Confluență PB6 × DCA-1H (pre-înregistrare, draft)

> **Stare la 2026-12-27:** aprobat și rulat pe 2026-12-16. CF3 **RESPINS** (+0,067R),
> CF1 și CF2 **SUB-POWERED ANTICIPAT**. Raport: [`lot-7.md`](../search/results/lot-7.md).
> Textul de mai jos e cel original.

Data: 16 decembrie 2026. Origine: ideea lui Mihai (16 dec 2026): „combinăm
cele două variante pe care le avem acum, iar în momentul în care amândouă
dau semnal de short sau long, atunci să se ia trade-ul."

**Stare: draft pentru aprobarea lui Mihai. Nimic implementat, niciun OOS
atins.** Execuția pornește doar la instrucțiunea lui, prin fluxul SEARCH
obișnuit (registru comis înainte de MDE și OOS).

## Ipoteza

Scara DCA-1H câștigă când retragerea Fibonacci după MSS reia direcția
piciorului; pierde când „schimbarea de structură" e zgomot într-un regim
fără direcție persistentă (armările care devin INVALID / SUPERSEDED /
STOP). Starea PB6 (breakout Donchian 20/10 pe 4h + filtru EMA200)
identifică regimuri direcționale persistente. **Ipoteză: armările DCA-1H
care coincid cu starea/semnalul PB6 în aceeași direcție, pe același
simbol, au expectancy net mai mare decât armările DCA-1H nefiltrate.**

**Contra-ipoteza onestă (declarată înainte):** PB6 e el însuși
neconfirmat (respins formal în backtest, CI atinge 0). Filtrul poate
selecta doar regimurile în care DCA merge oricum bine, fără să adauge
nimic în afară de pierdere de frecvență. Testul trebuie să distingă
aceste două cazuri — de aceea comparația cu DCA-1H singur, pe aceleași
fold-uri, e parte din criteriile de decizie, nu un ornament.

**Cine plătește (mecanism):** în regimuri de trend persistent, retragerile
sunt cumpărate/vândute de participanți care se repoziționează lent
(herding, ajustare graduală); contra-trendul plătește. În afara
regimurilor, aceleași retrageri sunt zgomot de range, unde nimeni nu
plătește sistematic — acolo filtrul trebuie să taie.

## Componente înghețate (niciun parametru nou inventat)

**DCA-1H — identic cu lotul 6** (`backtests.search.signals.mss_retrace`):
context 4h (pivot k=3), trigger 1h (pivot k=2), picior minim 1,0×ATR,
armare la MSS (close dincolo de pivotul confirmat), scară limit maker
0,5 / 0,618 / 0,786 cu ponderi 1/2/3, stop dincolo de originea piciorului
∓0,1×ATR, țintă extremul piciorului, ieșiri SUPERSEDED / INVALID ca în
lotul 6, fără expirare/time-stop. Costuri maker ca lotul 6 (fee 0,02%/leg
presupus, slippage doar pe leg-uri market), poartă de cost 0,25,
`stop_too_tight` <0,15%, o poziție per simbol.

**PB6 — identic cu regulile înghețate PB6** (`backtests.pb6.signals.detect`):
breakout 4h peste/sub canalul de 20 bare, filtru EMA200 4h, entry la
open-ul 4h următor, stop 2×ATR (min 0,15%), ieșire pe canalul invers de
10 bare la open-ul următor, stop intrabar prioritar. **În lotul 7, PB6 nu
tranzacționează** — produce doar starea/semnalul folosit ca poartă.

**Cauzalitate:** starea PB6 la momentul armării DCA (close-ul barei 1h de
MSS, notat T) se calculează exclusiv din bare 4h închise la sau înainte de
T (o bară 4h care se închide exact la T e cunoscută la T și contează).
Nicio informație din viitor; testul de trunchiere al harness-ului se aplică
și seriei de stare PB6.

**Semantica porții (fixată 16 dec, după preview-ul MDE):** poarta se aplică
la nivelul evenimentului de armare, înainte de logica de poziție a
motorului. O armare respinsă de poartă e jurnalizată cu motivul
`confluence_gate` și **nu** înființează un setup: nu blochează poziția și
nu înlocuiește (SUPERSEDED) o scară vie anterioară. (Alternativa — setup
respins care tot înlocuiește scara anterioară — a fost măsurată în preview:
diferența e neglijabilă, 131 vs 129 trade-uri de antrenare la CF3; se
păstrează semantica simplă.) Evenimentele de setup mort (fără MSS) nu sunt
armări și nu trec prin poartă; comportamentul lor rămâne ca în lotul 6.

## Variantele (3; contor cumulativ 72 → 75)

Armarea DCA care nu trece poarta e suprimată și jurnalizată cu motivul
`confluence_gate` (jurnal orb, ca toate suprimările). Restul porților
(`cost`, `stop_too_tight`, `position_open`, `no_fill`, `bad_geometry`)
rămân neschimbate.

- **CF1 — poartă de stare.** Armarea contează doar dacă PB6 are o poziție
  deschisă în aceeași direcție, pe același simbol, la momentul T.
  (Poziția PB6: deschisă la entry-ul ei — open-ul 4h de după semnal,
  inclusiv dacă entry-ul e exact la T — închisă la ieșirea ei, inclusiv
  închiderea prin stop intrabar, la timestamp-ul barei 4h în care stopul e
  atins; intervalul e [entry_ts, exit_ts).)
- **CF2 — poartă de eveniment, 24h.** Armarea contează doar dacă un
  eveniment brut de breakout PB6 care trece filtrul EMA200 (`ema_ok` din
  `detect`, indiferent dacă PB6 avea deja o poziție deschisă) în aceeași
  direcție și pe același simbol s-a închis în ultimele 24h (6 bare 4h)
  înainte de T, inclusiv la T.
- **CF3 — poartă de eveniment, 7 zile.** Ca CF2, cu fereastra de 7 zile
  (42 bare 4h).

(Definiția „eveniment brut `ema_ok`" vs „doar semnale care au deschis
poziție PB6" a fost măsurată în preview: la 7 zile ambele trec poarta de
putere — 131 vs 107 trade-uri de antrenare. Se înregistrează definiția
brută, mai simplă; cealaltă nu devine variantă separată.)

Univers: cele 12 simboluri core (ca verdictul DCA-1H). Universul extins
X e o întrebare separată, ulterioară — nu se amestecă aici.

## Protocol (identic cu loturile 1–6)

- Date: 36 luni 1h + 4h (+800 bare încălzire), spot Binance; sfârșitul
  ferestrei = începutul zilei UTC a rulării MDE, înghețat în
  `SEARCH-mde.json`.
- Walk-forward purged: 5 blocuri cronologice egale; blocul 1 =
  antrenare (doar σ, rată, cost_R); 4 fold-uri OOS; purge + embargo 1 zi;
  CI95 cluster-robust pe zi.
- **Etapa MDE e decisivă și vine prima:** n necesar =
  max(100, ((z₀,₉₇₅+z₀,₈₀)·σ/0,15)²), σ din blocul de antrenare. O
  variantă consumă OOS doar dacă proiecția ≥ 0,8 × n necesar; altfel
  **SUB-POWERED ANTICIPAT** și nicio cifră OOS nu se calculează pentru
  ea. Așteptare declarată a priori (nu măsurată): DCA-1H a avut n=250 în
  antrenare; submulțimile de confluență vor fi mai mici, CF1 probabil cea
  mai strânsă. Dacă toate trei cad la MDE, lotul se închide fără OOS și
  raportul spune asta — varianta de rezervă (analiză de confluență pe
  jurnalul forward live, după acumulare de date) rămâne o decizie
  separată a lui Mihai.
- Verdict: ca PB2–PB6 (`stats.decide`): SUB-POWERED dacă n_OOS <
  max(100, n necesar); ACCEPTAT dacă mean>0 ȘI CI95 jos>0 ȘI
  mean > MDE_R(n); altfel RESPINS.
- Multiplicitate: Holm–Bonferroni pe lot (m=3, FWER 0,05) + sensibilitate
  cumulativă (m=75) raportată. Contorul 75 se declară în raport.

## Criterii de decizie (scrise înainte de rezultate)

Un câștigător de lot trebuie să treacă porțile standard + Holm (m=3).
În plus, raportul compară fiecare variantă cu **DCA-1H singur pe
aceleași fold-uri OOS** și raportează: expectancy/trade, ΣR total și
R/lună, maxDD, n, rata de armări suprimate de poartă.

- **Îmbunătățire reală** = expectancy peste DCA-1H pe aceleași fold-uri,
  fără prăbușirea ΣR/lună. Doar media mai mare cu ΣR/lună mult mai mic
  înseamnă filtru care taie ocazii, nu edge adăugat — se raportează ca
  atare.
- Câștigătorul intră **doar** în lane exploratoriu nou, separat (jurnal
  propriu, sizing 0, porți n≥50 + P(edge>0)≥0,90 pentru promovare,
  pauză la P<0,6 la n≥30). Nu se amestecă niciodată în verdictul DCA1H.
  Decizia de lane e a lui Mihai.
- Nicio cifră din acest lot nu justifică bani reali.

## Plan de execuție (Claude Code, la instrucțiunea lui Mihai)

1. Ipotezele CF1–CF3 în `backtests/search/hypotheses.py` (lot 7);
   builder de semnal = `mss_retrace` existent + seria de stare PB6 din
   `backtests.pb6.signals.detect` (reutilizat, nu rescris).
2. **Test de regresie obligatoriu înainte de MDE:** cu poarta dezactivată,
   builder-ul reproduce jurnalul DCA-1H din lotul 6 pe blocul de
   antrenare (același n, aceleași semnale). Paritate stare PB6 vs
   detectorul live pe 30 de zile (ca la PB6-live: 209=209).
3. `--stage registry` → PR (merge Mihai) → `--stage mde` → commit
   `SEARCH-mde.json` → `--stage oos` → raport `lot-7.md` + hash-urile
   jurnalelor de semnale (jurnalele binare nu se comit, ca la loturile
   anterioare).
4. Raportul urmează formatul lotului 6: rezumat, screening MDE, rezultate
   OOS, multiplicitate, verdict față de porți, limitări, interpretare
   separată de verdict.

## Riscuri și limitări declarate

- PB6 neconfirmat: poarta e construită pe un sistem respins formal —
  testul măsoară exact dacă starea lui adaugă informație peste DCA.
- Corelație de mecanism: ambele sisteme sunt trend-following; independența
  e parțială (timeframe și trigger diferite), nu totală.
- Frecvență: riscul principal e sub-puterea; etapa MDE îl tranșează
  înainte de orice OOS.
- Date spot Binance, execuție perp — aceeași limitare ca lotul 6; fee-ul
  maker 0,02% rămâne presupunere neverificată.

## Anexă — preview MDE (16 dec 2026, doar blocul de antrenare)

Înainte de orice înregistrare, Muse a reprodus etapa MDE pe fereastra
înghețată a lotului 6 (aceleași bounds; paritate exactă pe DCA-1H:
n_train=250, n_signals=2403, σ=1,1063772, n_req=428) și a calculat pentru
CF1–CF3 aceleași cantități pe care le produce etapa MDE oficială. Nu s-a
privit la nicio cifră de performanță (nici OOS, nici media pe antrenare) —
doar n, σ (necesar pentru n_req) și proiecția.

| Variantă | n antrenare | σ (R) | n necesar | proiecție OOS | raport | consumă OOS |
|---|---|---|---|---|---|---|
| CF1 (poziție PB6 deschisă) | 52 | 1,24 | 534 | 208 | 0,39 | **nu** |
| CF2 (eveniment 24h) | 10 | 1,20* | 503 | 40 | 0,08 | **nu** |
| CF3 (eveniment 7 zile) | 131 | 1,12 | 437 | 524 | 1,20 | **da** |

\* σ fallback documentat (antrenare <30 trade-uri).

**Concluzia preview-ului:** așa cum e briefat, lotul 7 testează efectiv
doar CF3. CF1 — forma cea mai pură a ideii („amândouă dau semnal") — cade
la poarta de putere: poziția PB6 e deschisă prea rar în momentul armărilor
DCA ca intersecția să adune destule trade-uri (52 din 250). CF2 e fără
șansă (10). Ambele ar fi declarate SUB-POWERED ANTICIPAT la etapa MDE
oficială, fără consum de OOS; contorul de variante le include cinstit
(72 → 75) dacă se înregistrează toate trei.

Recomandarea Muse (decizia e a lui Mihai): se înregistrează lotul așa cum
e briefat. CF3 primește un test real; CF1/CF2 se închid formal la MDE, cu
raportul spunând asta — fără ferestre noi alese după cifre, fără OOS ars.
Dacă Mihai vrea o formă de CF1 cu mai multă putere (ex. stare PB6 =
„trend activ" definit mai larg), aceea e o ipoteză nouă, cu definiție
scrisă înainte de orice calcul, nu o ajustare a acesteia.

Caveat: preview-ul folosește fereastra lotului 6. Etapa MDE oficială
îngheață `end_ms` la ziua rulării, deci bounds-urile și cifrele se vor
mișca ușor; marjele CF1 (0,39) și CF2 (0,08) față de pragul 0,8 sunt însă
prea mari ca deplasarea ferestrei să le salveze, iar CF3 (1,20) are marjă
reală. Script și cifre brute: `hidden_files/lot7-preview-mde.py` +
`lot7-preview-mde.json` (workspace-ul goal-ului).
