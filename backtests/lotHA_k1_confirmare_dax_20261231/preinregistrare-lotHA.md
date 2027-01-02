# Lot HA — preînregistrare: confirmarea lui GK-K1 (banda de zgomot, long) pe altă piață, DAX (31 dec. 2026)

Scris **înainte** de descărcarea datelor DAX. Pe DAX n-am rulat nimic din familia GK/GI.

## De ce
GK-K1 e unul dintre cei 4 candidați pentru 4 ianuarie: pe Nasdaq 100 a trecut toate criteriile din lot (+0,088R,
p 0,009), dar e **neconfirmat** și nu trece Holm cumulat. Confirmarea cinstită e aceeași regulă, neschimbată, pe o piață
pe care n-am văzut-o. DAX are altă sesiune (Frankfurt) și alți participanți, deci e mai independent decât S&P 500, care
se mișcă aproape la fel cu Nasdaq în timpul zilei.

## Regula (identică cu K1 din GK, doar ora sesiunii diferă)
- Date: HistData.com GRXEUR (indicele DAX, 1 minut, gratuit, fără cont), toți anii disponibili până în nov. 2026.
- Sesiunea Xetra e 09:00–17:30, ora Berlinului, adică 102 bare de 5m. Ora din fișiere (EST fix, fără DST, după
  documentația HistData) se convertește la Berlin; verific empiric că vârful de volatilitate cade la 09:00.
- O sesiune intră dacă are bara de 09:00 și ≥ 97 din 102 bare (același prag relativ ca 74/78).
- K1 long, neschimbat:
  - banda σ(τ) e media pe 14 sesiuni a |close(τ)/open − 1|;
  - intrarea cere close > open·(1+σ(τ)), close peste maximul a 8 bare, close > SMA16 crescătoare și ER20 > 0,40;
  - intrarea e la open-ul barei următoare;
  - stop 2×ATR14, trailing 3,5×ATR14, reintrare permisă, flat la ultima bară.
- Cost 1,5 bp pe picior (nivel FDAX/FDXM); raportez și 3 bp pe picior.
- Rezultatul e în R pe riscul planificat (intrarea e mereu completă, deci R = bani pe risc total) și în % pe tranzacție.

## Criteriul de confirmare (toate, ca la GK)
1. Media netă > 0, cu p < 0,05 (o singură ipoteză, m = 1).
2. Peste percentila 95 a null-ului (200 de intrări aleatoare din același an, aceleași ieșiri).
3. ≥ 2/3 dintre anii cu ≥ 30 de tranzacții sunt pozitivi.
4. Fără primele 1% tranzacții, media e încă pozitivă.
5. Pozitiv în ambele jumătăți ale perioadei (punctul de tăiere e anul median al datelor).

## Poarta (fixată ACUM)
MDE (ICC 0,2, m = 1) ≤ **0,15R**, ca la GK. Dacă nu trece, confirmarea nu rulează și nu se numără.

## Contor
+1 dacă rulează. Holm cumulat (M_CUM 500) doar informativ.

## Date și putere (31 dec. 2026)
- HistData GRXEUR: 2010 (parțial) – nov. 2026, **3.939 de sesiuni**. 2023 are doar 139 (goluri în sursă, ca la NSX).
- Fusul orar, verificat empiric: ora din fișiere e New York **cu** DST, ca la GK. Doar așa vârful de volatilitate cade la
  09:00 Berlin și iarna, și vara. Varianta „EST fix” l-ar muta vara la 10:00.
- 2.010 tranzacții K1 în 1.621 de zile, rms 1,42R, cost mediu 0,138R, risc median 0,24%.
- **MDE (ICC 0,2, m = 1) = 0,091R** ≤ 0,15R → rulează. Contor: 424 → **425**.

## Rezultat: **NECONFIRMAT**
- **Net −0,039R** (IC [−0,102; +0,023], p 0,22), adică −0,001% pe tranzacție. Câștigă 37% din tranzacții. Cu costul
  dublu: −0,177R.
- Brut +0,098R, peste null (−0,104R net, percentila 99). Regula are deci ceva informație de timing înainte de cost,
  dar costul de 0,138R o anulează.
- Anii: doar 44% pozitivi (7 din 16 cu ≥ 30 de tranzacții). Fără top 1%: −0,105R. Înainte de 2018 +0,052R; din 2018
  **−0,106R**.
- Criterii: 1 din 5 (doar null-ul). **K1 nu se confirmă pe altă piață.** Pe Nasdaq a mers, pe DAX nu. Rămâne
  candidat neconfirmat; slăbiciunea lui la cost se vede și aici.
