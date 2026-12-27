# PB2b — Trend continuation SMC, univers extins (brief pre-înregistrat)

> **Stare la 2026-12-27:** testat, **SUB-POWERED** (+0,283R, dar n=51 din 272 necesare).
> Raport: [`PB2b-backtest-results.md`](../briefs/results/PB2b-backtest-results.md).
> Textul de mai jos e cel original.

Data pre-înregistrării: 13 decembrie 2026. Stare: retest al PB2 cu
univers extins. Execuția e specificată executabil în
[docs/briefs/PB2b-backtest.md](../briefs/PB2b-backtest.md).

## De ce PB2b

PB2 (4 simboluri, ~12 luni) a ieșit **sub-powered**: n=21 OOS,
expectancy +0,33R cu CI95 [−0,46; +1,12] — nici acceptat, nici
respins. Frecvența măsurată (~1,5 trade-uri/lună pe 4 simboluri)
face validarea forward imposibilă fără univers mai larg. PB2b
retestează **aceeași rețetă, înghețată**, pe 12 simboluri și 36 de
luni, ca să obțină un verdict decisiv.

## Ipoteză (neschimbată față de PB2)

În regim de trend 4h, un pullback la EMA21 / Fib 0,618–0,786 urmat
de BOS/CHoCH pe M15 cu confirmare CVD continuă trendul cu
expectancy net pozitiv după costuri complete, măsurat
out-of-sample.

## Ce se îngheață din PB2 (fără retunare)

- Detectorul exact din `backtests/pb2/signals.py`, inclusiv
  interpretările documentate acolo (impuls = ultimul higher-high
  confirmat; BOS = închidere peste extremul impulsului; CHoCH =
  închidere peste ultimul lower-high al pullback-ului; pullback
  valid la Fib 0,618 sau EMA21, fără expirare). Orice schimbare a
  acestor definiții = ipoteză nouă, nu PB2b.
- Regim 4h (`regime.classify_regime`), entry la open-ul M15
  următor, stop la invalidare fără buffer, ieșire TP1 1,5R (50%) +
  pool opus sau 3R, time-stop 24 de bare M15, poartă de cost 0,25R,
  un singur trade per simbol.
- Variantele PB2: (a) doar BOS; (b) CVD pe 6 bare.

## Ce se schimbă (declarat dinainte)

- **Univers:** 12 simboluri fixe (aceleași ca PB3–PB6).
- **Perioadă:** 36 de luni.
- **Etapa MDE:** forma PB3–PB6 — `PB2b-mde.json` înghețat și comis
  înainte de cifrele OOS, cu proiecție de eșantion și verificare de
  amprentă/reproducere.

## Plan MDE

σ din blocul de antrenare, n necesar pentru +0,15R, proiecție OOS.
Dacă proiecția iese tot sub-powered, verdictul nu va fi o surpriză —
dar la frecvența PB2 × 3 simboluri × 3 ani, proiecția așteptată e
de câteva sute de trade-uri.

## Porți de validare (identice)

1. Walk-forward purged (purge + embargo 1 zi), minim 4 fold-uri OOS.
2. Acceptare: expectancy OOS >0 cu CI95 jos >0, efect > MDE, n ≥100.
3. Dacă trece: forward journal v2, sizing doar prin poarta bayesiană
   din `measure.py`.
4. Dacă nu trece: PB2 se închide — fără a treia încercare pe aceleași
   reguli.

## Criteriu de oprire

În forward: CI95 live exclude valoarea din backtest sau pauza din
`measure.py` se declanșează → pauză pentru revizuire.

## Contor de variante

PB2 3 + PB3 3 + PB4 3 + PB5 3 + PB6 3 + PB2b 3 = **18**. PB2b e
retest pe date extinse, nu variantă nouă de reguli — dar intră în
contor ca încercare separată, onest.
