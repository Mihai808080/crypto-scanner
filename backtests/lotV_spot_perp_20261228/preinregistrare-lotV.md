# Pre-înregistrare — Lot V: mișcări împinse de levier vs. de spot (2026-12-28)

**Contor cumulat: 111 → 113** (două variante: V1 = împinsă de levier, V2 = purtată de spot).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** nouă, cu raționament economic (mandatul lui Mihai: „inventează altele
cu raționament economic”).

## Ipoteza economică
Aceeași mișcare de preț poate avea două surse:
- **Levier:** se face mai ales pe perpetue, fără cerere reală de monedă. E mai
  probabil presiune temporară (poziții cu levier deschise sau închise forțat),
  care se descarcă. → **contra mișcării.**
- **Spot:** e purtată de cumpărători sau vânzători reali de monedă. E mai
  probabil informație, care continuă. → **în direcția mișcării.**

## Regula — bare de 1h, jumătatea A (monedele care au și spot pe Binance)
- **Date:** prețuri 1h ale perpetuului (deja folosite) + klines spot 1h din
  arhiva publică Binance.
  - Perpetuele cu prefix 1000 se leagă de spotul fără prefix.
  - 230 din 320 de monede au spot; spotul arhivat merge până la 31 oct. 2026.
- **Mișcare mare:** bara 1h a perpetuului cu |close / open − 1| ≥ **3 ×**
  mediana |randamentului 1h| din ultimele 168 de bare.
- **Compoziția volumului:** q = volum perpetuu în $ / volum spot în $ în aceeași
  oră; rel = q / mediana lui q pe ultimele 168 de ore (cel puțin 120 de ore
  disponibile).
  - **V1:** rel ≥ **1,5** (mișcare împinsă de levier) → **contra mișcării**.
  - **V2:** rel ≤ **0,67** (mișcare purtată de spot) → **în direcția mișcării**.
- **Intrare:** la open-ul barei următoare. **Ieșire:** după **24h**.
- O singură poziție pe monedă și pe variantă (24h).
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

**Notă despre praguri:** pragurile inițiale (mișcare ≥ 4×, rel ≥ 2 / ≤ 0,5) dădeau,
pe primele 31 de monede descărcate, 170 / 330 de evenimente (extrapolat
~1.700 / ~3.300, MDE ~1,2%). Le-am relaxat la 3× și 1,5 / 0,67 **doar după
numărul de evenimente**, fără vreun randament cu semn calculat.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**.
   - Holm m=2 în lot (V1, V2); se raportează și Holm m=113 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| | n | zile G | evenimente / zi | parte long | cost mediu | σ fără semn 24h | MDE (efect de design 3 / ICC 0,2) | MDE cumulat m=113 (efect de design 3) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| V1 | 13.242 | 2.187 | 6,1 | 54% | 0,28% | 7,8% | 0,36% / 0,29% | 0,51% |
| V2 | 22.890 | 2.310 | 9,9 | 56% | 0,27% | 7,8% | 0,27% / 0,26% | 0,39% |

## Confirmare
Dacă V1 sau V2 câștigă, se descarcă spotul pentru seiful B și se rulează o dată
(`run_lot.py B 113`) înainte să fie păstrat pentru discuția din 4 ianuarie.
