# Lot AV — figuri clasice de grafic (cap-umeri, dublu vârf/fund) — preînregistrare, 29 dec. 2026

Scrisă și urcată înainte de orice rezultat cu semn. Până acum am rulat doar numărarea, dispersia fără
semn (RMS al R brut) și costul mediu: `mde_1h_A.json` și `mde_4h_A.json`.

## De ce e nou
Figurile clasice de analiză tehnică nu au fost testate în program. Nu apar în registru, în loturile
C–AU sau în F1–F8. Cele mai apropiate sunt SFP (sweep și revenire la un singur nivel) și M1 (ruperea
structurii + Fib, în direcția trendului). Cap-umeri și dublul vârf sunt figuri de **inversare**, pe 3–5
pivoți, cu intrare la ruperea liniei gâtului. Bază academică: Lo, Mamaysky și Wang (2000, J. Finance)
au găsit conținut informațional în aceste figuri pe acțiunile americane.

## Mecanismul invocat
Trendul slăbește: noul maxim (capul) nu e urmat de altul, iar umărul drept nu mai ajunge la cap, deci
cumpărătorii se epuizează. La ruperea gâtului, cei care au cumpărat la umeri ies pe stop, ceea ce
împinge prețul mai departe. Plătesc cei care cumpără umărul drept.

## Reguli (fixe)
- **Date:** jumătatea A (320 de contracte perpetue), 2020 → 2026-11, inclusiv delistatele. Lichiditate ≥
  10 mil. USDT/zi. **Interval primar 1h**; 4h e doar descriptiv.
- **Pivoți:** maxim (minim) strict pe ±3 bare, confirmat după 3 bare. Zigzag alternant: un pivot de
  același tip îl înlocuiește pe cel vechi doar dacă e mai extrem. Figura e evaluată la bara de
  confirmare, cu lista de pivoți cunoscută atunci.
- **H1, cap-umeri (Lo, Mamaysky, Wang):** 5 pivoți alternanți E1…E5.
  - Cap-umeri: E1 e maxim, E3 > E1 și E3 > E5.
  - Ambele variante: |E1 − E5| ≤ 1,5% din medie și |E2 − E4| ≤ 1,5% din medie.
  - Gât = min(E2, E4). Short. Stop = E5. Țintă = gât − (E3 − gât).
  - Cap-umeri inversat: totul în oglindă, long.
- **H2, dublu vârf/fund:** 3 pivoți E1…E3.
  - Condiții: |E1 − E3| ≤ 1,5% din medie, cel puțin 10 bare între E1 și E3, adâncimea lui E2 ≥ 3% din
    medie.
  - Gât = E2. Stop = cel mai extrem dintre E1 și E3. Țintă = gât ∓ înălțime.
- **Declanșare și execuție:**
  - La confirmare, închiderea trebuie să fie încă de partea corectă a gâtului.
  - Se așteaptă o închidere dincolo de gât, timp de până la 30 de bare. Dacă stopul e atins înainte,
    figura se anulează.
  - Intrare la piață la open-ul barei următoare. Intrarea trebuie să fie între stop și țintă.
- **Ieșiri:** ca în lotul AU (stopul are prioritate, ținta nu se poate atinge în bara intrării, stopul pe
  gap se execută la open, ieșire de timp după 30 de bare).
- **Poziții:** una singură pe monedă și pe ipoteză.
- **Costuri:** comision 0,05% pe parte, slippage după lichiditate la stop/timp, funding real.

## Null B (regim)
Pentru fiecare tranzacție, 200 de extrageri: aceeași direcție, același stop și aceeași țintă în % față de
intrare. Intrarea e la piață, după o bară aleatorie din aceeași monedă și același an, de **aceeași parte
a EMA200 ca bara de declanșare**. Ieșirile și costurile sunt identice.

## Criterii (CÂȘTIGĂTOR = toate), pe fiecare ipoteză, la 1h
1. R net mediu > 0, care trece Holm în lot, m = 2 (CI grupat pe lună);
2. bate ≥ 95% din cele 200 de medii null B;
3. pozitiv în ≥ 2/3 din anii cu ≥ 30 de tranzacții;
4. > 0 fără cele mai bune 5% din tranzacții.

Descriptiv: diferența pereche real − null B, fiecare figură separat (HS/IHS/DTOP/DBOT), motivele de
ieșire, componentele costului, Holm cumulat m = 157, aceleași reguli pe 4h. Contor 155 → **157**. Dacă o
ipoteză e CÂȘTIGĂTOR pe A, urmează o confirmare pe seif B, cu aceleași reguli. Altfel seiful nu se atinge.

## MDE (putere 80%; `mde_1h_A.json`)
| 1h | n | luni G | RMS R | cost | MDE lot (deff 3 / deff 16) | MDE cumulat m=157 |
|---|---:|---:|---:|---:|---|---|
| H1 cap-umeri | 11.021 (HS 5.735, IHS 5.286) | 83 | 0,97 | 0,046R | 0,049R / 0,114R | 0,071R / 0,164R |
| H2 dublu vârf/fund | 20.805 (DTOP 10.701, DBOT 10.104) | 82 | 0,75 | 0,025R | 0,028R / 0,064R | 0,040R / 0,093R |

Pe 4h, H1 ar fi avut doar 861 de tranzacții (MDE 0,18–0,41R, prea slab). De aceea primarul e 1h, ales
înainte de orice cifră cu semn. Un edge de mărimea lui M1 (+0,17R) s-ar detecta pe ambele ipoteze.

## Ce NU fac
Fără lane, fără merge, fără variante (alte toleranțe, alt k pentru pivoți, alte ținte) în acest lot.
Date publice Binance.
