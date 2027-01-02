# Lot GX2 — preînregistrare: confirmarea semnului opus din GX pe date nevăzute (2015–2019, BTC spot)

Scris **înainte** de descărcarea datelor 2015–2019 (31 dec. 2026). Nimic din perioada asta n-a fost văzut pentru semnalul gap SPY → BTC.

## Ipoteza (una singură)
**H-C: FADE.** gap SPY (ajustat la dividende, ca în GX) > 0 → SHORT BTC; < 0 → LONG BTC. Intrarea e la open-ul barei de 5m
de la 9:35 NY, ieșirea la 13:35 NY (4h). Sunt incluse toate zilele de bursă SUA 2 ian. 2015 – 31 dec. 2019.

## Date
- BTC/USD spot **Bitstamp**, bare de 5 minute (API public OHLC). Perpetua Binance nu exista înainte de sept. 2019.
- SPY zilnic de pe Yahoo, ca în GX.

## Criteriile de confirmare (ambele)
1. **Semnul:** media brută > 0, cu p < 0,05 (bilateral, IC pe zi).
2. **Banii:** media netă > 0, cu un cost presupus de **0,14%** dus-întors (același ca perpetua din GX, fără funding).
   - Pe Bitstamp, în 2015–2019, costul real era mai mare. Asta face criteriul favorabil, nu strict, și o declar.

Descriptiv: chintilele gap-ului, fiecare an, 1h și 24h.

## Puterea (poarta fixată ACUM)
MDE (deff 3, m = 1) ≤ **0,40%** pe 4h, ca la GX. Dacă nu trece, confirmarea nu rulează și nu se numără.

## Limitare declarată dinainte
Corelația BTC–acțiuni a fost aproape zero înainte de 2020. Dacă efectul vine din faptul că BTC se mișcă împreună cu
SPY în timpul zilei (din 2020), o confirmare picată pe 2015–2019 nu exclude complet efectul de după 2020. Dar nici
nu îl confirmă. Atunci rămâne neconfirmat, iar singura cale ar fi observarea înainte (paper).

## Contor
+1 dacă rulează (420 → 421). Holm cumulat pe M_CUM = 500 doar ca informație. Confirmarea e un test separat, la α = 0,05.

## Rezultat (31 dec. 2026): **NECONFIRMAT**
- 1.258 de zile de bursă (2015–2019), σ 4h 1,87%, MDE 0,26% ≤ 0,40% → a rulat. Contor: 423 → **424**.
- Fade pe 4h: **brut −0,03%** (IC [−0,13%; +0,07%], p 0,57); net −0,17%. Pe 1h brut 0,00%, pe 24h −0,07%.
- Anii: 2015 +0,02%, 2016 +0,12%, 2017 −0,23%, 2018 −0,19%, 2019 +0,12% (brut). Fără tipar stabil.
- Chintilele gap-ului nu mai au trepte: BTC 4h −0,05% / +0,02% / +0,02% / +0,13% / +0,05%, de la gap-ul cel mai
  negativ la cel mai pozitiv.
- **Concluzie:** inversarea lui BTC la deschiderea SUA nu exista în 2015–2019. Rămâne un fenomen văzut doar în
  2020–2026, același eșantion în care a fost descoperit, deci **neconfirmat**. Asta era limitarea declarată dinainte:
  corelația BTC–acțiuni era aproape zero înainte de 2020, așa că eșecul nu exclude complet efectul de după 2020.
  Nici nu-l susține. Iar în bani efectul era oricum +0,03% net pe 4h. Nu intră pe lista pentru 4 ianuarie.
