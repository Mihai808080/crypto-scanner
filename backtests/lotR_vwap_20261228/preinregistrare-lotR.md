# Pre-înregistrare — Lot R: revenire la VWAP-ul zilnic pe BTC și ETH (2026-12-28)

**Contor cumulat: 109 → 110** (o variantă).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („mean reversion pe VWAP zilnic BTC/ETH”).

## Ipoteza economică
VWAP-ul zilei e reperul după care se măsoară execuția algoritmilor
instituționali: aceștia cumpără sub VWAP și vând peste el. O abatere mare a
prețului de la VWAP în timpul zilei ar fi deci presiune temporară de flux,
care tinde să revină spre VWAP până la sfârșitul zilei.

**Despre date:** BTC și ETH nu fac parte din universul nevăzut (sunt piețele
de referință). Prețurile lor au mai fost folosite în alte studii, dar ipoteza
VWAP nu a mai fost testată pe ele. Confirmarea se face pe monede nevăzute
(vezi jos).

## Regula — perpetuele BTCUSDT și ETHUSDT, bare de 1h, din toamna lui 2019 (de la listare) până în nov. 2026
- **VWAP:** cumulat de la 00:00 UTC = Σ volum în $ / Σ (volum în $ / preț
  tipic), cu prețul tipic = (high + low + close) / 3.
- **Semnal:** la close-ul barelor de la 04:00 până la 20:00 UTC, prima bară a
  zilei cu |close / VWAP − 1| ≥ **0,5 ×** abaterea standard a randamentelor
  zilnice din ultimele 30 de zile.
- **Direcție:** **contra abaterii** (short peste VWAP, long sub VWAP).
- **Intrare:** la open-ul barei următoare.
- **Ieșire:**
  - la open-ul barei de după primul close care atinge sau trece VWAP-ul
    (actualizat cu fiecare bară);
  - altfel, la 00:00 UTC (sfârșitul zilei).
- Un singur eveniment pe monedă pe zi.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului (0,02% la
  BTC/ETH); funding real.

Pragul de 0,5 e valoarea inițială din `lotr.py`; nu a fost schimbat.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului** (BTC și ETH în aceeași zi = un grup).
   - Holm m=1 în lot; se raportează și Holm m=110 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, motivul ieșirii (VWAP / sfârșitul zilei), BTC și
ETH separat, stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | BTC / ETH | cost mediu | ore medii ținute | ieșiri la VWAP | σ fără semn | MDE (efect de design 3 / ICC 0,2) |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 2.465 | 1.522 | 1.234 / 1.231 | 0,14% | 8,0 | 38% | 2,8% | 0,27% / 0,17% |

Cu praguri mai mari (0,75 / 1,0) evenimentele scad la 1.230 / 576 și MDE crește
la 0,44% / 0,67%, deci s-a păstrat 0,5.

## Confirmare
Dacă R câștigă, se rulează o dată pe cele mai lichide **10 perpetue din seiful
B** (după volumul total în $), cu aceeași regulă (`run_lot.py 110 B`), înainte
să fie păstrat pentru discuția din 4 ianuarie.
