# Pre-înregistrare — Lot T: momentum intraday față de VWAP pe altcoin-uri (2026-12-28)

**Contor cumulat: 110 → 111** (o variantă).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Niciun parametru nu se schimbă după rezultate.

**De unde vine ipoteza:** din lotul R (PR #85). Pe BTC și ETH, fade-ul
abaterilor de la VWAP a pierdut semnificativ (brut −0,18%): abaterile au
continuat. Semnul opus **nu** se adoptă pe datele pe care a fost observat. Se
testează aici, cu regula fixată dinainte, pe **alte date**: altcoin-urile
nevăzute din jumătatea A.

## Ipoteza economică
Momentum intraday: o mișcare care duce prețul departe de VWAP în timpul zilei e
alimentată de fluxuri care continuă câteva ore. Exemple: ordine mari sparte în
bucăți, stop-uri și lichidări declanșate de mișcare, traderi care urmăresc
breakout-ul zilei.

## Regula — bare de 1h, jumătatea A (320 de contracte perpetue nevăzute)
Oglinda exactă a lotului R:
- **VWAP:** cumulat de la 00:00 UTC = Σ volum în $ / Σ (volum în $ / preț
  tipic), cu prețul tipic = (high + low + close) / 3.
- **Semnal:** la close-ul barelor de la 04:00 până la 20:00 UTC, prima bară a
  zilei cu |close / VWAP − 1| ≥ **0,5 ×** abaterea standard a randamentelor
  zilnice din ultimele 30 de zile.
- **Direcție:** **în sensul abaterii** (long peste VWAP, short sub VWAP).
- **Intrare:** la open-ul barei următoare.
- **Ieșire:**
  - la open-ul barei de după primul close care revine la VWAP sau îl trece;
  - altfel, la 00:00 UTC (sfârșitul zilei).
- Un singur eveniment pe monedă pe zi.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua semnalului**: toate monedele din aceeași zi
     formează un grup.
   - Holm m=1 în lot; se raportează și Holm m=111 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, motivul ieșirii, partea long / short, stresul cu
costuri dublate.

## MDE (`mde.json`)
| n | monede | zile G | tranzacții / zi | cost mediu | ore medii ținute | σ fără semn | MDE (efect de design 3 / ICC 0,2) | MDE cumulat m=111 (ICC 0,2) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 70.800 | 311 | 2.402 | 29,5 | 0,27% | 8,2 | 5,4% | 0,10% / 0,15% | 0,23% |

**Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
eveniment, MDE ar fi cel mult ~0,31%.

## Confirmare
Dacă T câștigă, se rulează o dată pe seiful B (`run_lot.py B 111`) înainte să
fie păstrat pentru discuția din 4 ianuarie.
