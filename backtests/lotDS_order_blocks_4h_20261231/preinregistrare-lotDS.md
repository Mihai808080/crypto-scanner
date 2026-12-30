# Lot DS — preînregistrare: Order Block (ICT/SMC) pe 4h (31 dec. 2026)

**Unitatea:** R net pe tranzacție umplută, cu riscul fix pe tranzacție, deci **bani pe riscul alocat**: o intrare unică,
fără umpleri parțiale. Descriptiv apare și media pe semnal, cu semnalele neumplute socotite 0. Null-ul e în aceeași
unitate.

## Verificarea registrului
- AU a testat FVG (golul de 3 lumânări), MSS1–4 ruperea structurii cu Fibonacci, iar M1 retragerea după impuls.
- **Order block-ul** (ultima lumânare opusă dinaintea deplasării care rupe structura) nu apare nicăieri în registru.
- DS e nou și se socotește (1 ipoteză).

## Mecanismul invocat (ICT)
Lumânarea opusă dinaintea deplasării marchează zona unde participanții mari și-au plasat ordinele. Prețul revine acolo
să umple ordinele rămase, apoi pleacă în direcția deplasării.

## Reguli (fixe, varianta canonică simplă, fără optimizare)
- **Date:** bare 4h (din 1h, aliniate la 00:00 UTC, doar bare complete), jumătatea A (320 de contracte), 2020 → 2026-11,
  inclusiv delistatele. Lichiditate ≥ 10 mil. USDT/zi.
- **Deplasare bullish la bara i:**
  - lumânare verde cu corpul ≥ 1 × ATR14;
  - close[i] > maximul barelor i−10 … i−1 (ruperea structurii);
  - close[i] > EMA200 (4h).
- **Order block:** ultima lumânare roșie dintre i−3 … i−1. Dacă nu există, nu e setup.
- **Ordin limită** la high-ul OB (linia proximală), activ în barele i+1 … i+12. Se anulează dacă ținta e atinsă înainte
  de umplere.
- **Stop:** low-ul OB. **Țintă:** 2R.
- **Short:** simetric (lumânare roșie, close < minimul celor 10 bare, sub EMA200, OB = ultima verde, limită la low-ul ei,
  stop la high).
- **Ieșiri, poziții și costuri:** identice cu AU, adică:
  - stopul are prioritate în aceeași bară; ținta nu se poate atinge în bara umplerii; stopul pe gap se execută la open;
    ieșire de timp după 30 de bare;
  - o singură poziție pe monedă;
  - comision 0,05% pe parte, slippage la stop / timp, funding real.

## Null B (regim)
200 de extrageri pe tranzacție: aceeași direcție, același stop și aceeași țintă în % față de intrare, intrare la piață
la open-ul barei de după o bară 4h aleatorie, din aceeași monedă și același an, de aceeași parte a EMA200.

## Criterii (CÂȘTIGĂTOR = toate)
1. R net > 0 cu p < 0,05 (m = 1; CI grupat pe lună);
2. bate ≥ 95% din mediile null B;
3. pozitiv în ≥ 2/3 din anii cu ≥ 30 de tranzacții;
4. > 0 fără cele mai bune 5%.

- Holm cumulat pe 320 (contorul e 292 înainte de DS).
- Dacă iese câștigător pe A, urmează confirmarea pe seiful B cu aceleași reguli. Altfel seiful nu se atinge.

## Poarta de putere
- **MDE ≤ 0,10R** în ambele variante:
  - deff 3, cu σ dintr-o singură extragere null B pe tranzacție, deci fără semnul real;
  - pe clustere-luni, din aceeași extragere null.
- Descriptiv: deff 16, cel măsurat la M1.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 6.756 tranzacții umplute pe A (1.609 zile, 81 de luni), 48% long. Pe ani: 2020: 127, 2021: 1.061, 2022: 1.036, 2023:
  1.091, 2024: 1.616, 2025: 1.368, 2026: 457.
- Cost mediu 0,050R; riscul median e 3,7% din preț. σ (null B, o extragere) 1,46R.
- **MDE 0,086R** (deff 3) și **0,062R** (pe clustere-luni), ambele ≤ 0,10R. Deff 16 dă 0,20R (descriptiv).
- Rulează cu semn pe A. Contorul urcă de la 292 la 293.

## Rezultat pe A (rulare cu semn, după publicarea etapei de putere): RESPINS
| | valoare |
|---|---|
| R net / tranzacție (= bani pe riscul alocat) | **−0,087R**, CI [−0,147; −0,028], p 0,005 (negativ) |
| brut / comision / slippage / funding | −0,035R / 0,031R / 0,019R / −0,003R |
| null B (intrare aleatorie, aceeași geometrie) | −0,040R; realul e la percentila 0,5%, adică **mai rău** decât null-ul |
| real − null B pereche | −0,046R (p 0,13) |
| ani | toți 7 negativi (2020 −0,22R … 2025 −0,02R) |
| fără top 5% | −0,21R |
| ieșiri | 2.046 ținte, 4.466 stopuri, 243 la timp; long −0,097R, short −0,079R |

- Niciun criteriu nu e îndeplinit, iar seiful B nu se atinge.
- Concluzie: retragerea la order block, cu stopul sub el, pierde mai mult decât o intrare oarecare în direcția
  regimului. Zona OB e mai des **străpunsă** decât apărată.
