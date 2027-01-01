# Pre-înregistrare — Lot H: breakout de volum pe daily, cu retest (2026-12-28)

**Contor cumulat: 98 → 99** (o variantă, H1).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar trade-urile.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** punctul (4) din lista lui Muse/Mihai.

## Ipoteza economică
O spargere a maximului (sau minimului) pe 20 de zile **cu volum mare** arată
participare reală, nu un vârf subțire.
- Nivelul spart devine suport (sau rezistență): cei care au ratat spargerea
  cumpără la retest.
- Intrarea la retest, cu ordin limită, are un stop natural chiar sub nivel
  și un raport câștig/risc mai bun decât intrarea pe spargere.
- E deosebit de familia Donchian/PB6 respinsă: acolo nu exista filtru de
  volum și intrarea era pe spargere, nu la retest.

## Regula (H1) — daily UTC din bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
- **Semnal în ziua b:**
  - **Long:** close > maximul high-urilor din cele 20 de zile anterioare
    **și** volum ≥ **2 ×** mediana volumului pe 20 de zile.
  - **Short:** close < minimul low-urilor, cu aceeași condiție de volum.
  - Zilele folosite trebuie să fie consecutive.
- **Nivelul L:** maximul (respectiv minimul) spart.
- **Retest:** în **5 zile**, ordin limită la L.
  - Long: umplut dacă low ≤ L, la min(open, L).
  - Short: simetric.
  - Fără retest în 5 zile, semnalul se anulează.
- **Stop:** L ∓ **1,5 × ATR14** din ziua b; asta e 1R.
  - Stopul se verifică la open și în bară. În ziua intrării se verifică doar
    dacă intrarea a fost la open, pentru că altfel ordinea din bară nu e
    cunoscută.
- **Ieșire:** la close-ul zilei **10** după intrare, sau la stop. Nu există
  țintă. O singură poziție pe monedă.
- **Lichiditate:** volumul mediu zilnic pe 30 de zile ≥ **$10 mil**, prag
  fixat din costuri.
- **Costuri:**
  - comision la intrare și la ieșire;
  - slippage doar la ieșire, pe benzile planului (intrarea e limită);
  - funding real pe durata deținerii.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** R net mediu > 0.
   - CI 95% grupat pe **luna intrării** (conservator: trade-urile sunt
     corelate în piață).
   - Holm m=1 în lot; se raportează și Holm m=99 cumulat.
   - Gruparea pe săptămână se raportează fără vot.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași semnale și
   retesturi. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de trade-uri.
4. **Coada:** > 0 și fără cele mai bune 5% din trade-uri.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** long/short, PF, win rate, componentele costului,
motivele ieșirilor și stresul cu costuri dublate.

## MDE (`mde.json`)
σ R = 1,3, presupus dinainte.

| n | luni G | săptămâni G | long | MDE (efect de design 3 / 8 / 16) | MDE cumulat m=99 (efect de design 8) |
|---:|---:|---:|---:|---:|---:|
| 2.740 | 80 | 314 | 80% | 0,12R / 0,20R / 0,28R | 0,30R |

## Confirmare
Dacă H1 câștigă, rulează o dată pe seiful B (`run_lot.py B`) înainte să fie
păstrat pentru discuția din 4 ianuarie.
