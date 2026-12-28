# Pre-înregistrare — Lot S: revenire după lichidare forțată pe 5 minute (2026-12-28)

**Contor cumulat: 115 → 117** (două variante: S1 = ieșire după 1h, S2 = după 4h).

**Momentul scrierii:** fișierul e publicat (commit + push) **înainte** de
`run_lot.py`.
- `mde.py` a numărat doar evenimentele și a măsurat dispersia randamentului
  **fără semn**.
- Pragurile K = 8 și Y = 1,5% au fost alese doar după **numărul** de
  evenimente pe 22 de monede descărcate primele (1.226 de evenimente), fără
  să mă uit la randamente.
- Niciun parametru nu se schimbă după rezultate.

**Ideea:** de la Mihai („reversie după lichidare forțată pe 5m cu date
aggTrades”).

## Ipoteza economică
O lichidare în cascadă e o vânzare (sau cumpărare) forțată, nu informată.
Prețul trece temporar de valoarea „corectă” și revine când presiunea forțată
se termină.

Lotul J a testat ideea pe 1h și a fost respins: revenirea brută a fost doar
+0,10…0,22%, sub costul de ~0,27%. Pe 5 minute intrăm mult mai aproape de
capătul cascadei, unde revenirea ar trebui să fie mai mare.

## Abatere de la cererea inițială (declarată)
Arhiva aggTrades (fiecare tranzacție în parte) are zeci de GB pe monedă, deci
nu e practică pentru 320 de monede.
- Folosesc în schimb bare de **5 minute** și **open interest la 5 minute**,
  ambele din arhiva publică Binance (data.binance.vision).
- O lichidare în cascadă se vede la fel de clar așa: prețul face o mișcare
  extremă și, în aceeași bară, open interest-ul scade brusc (pozițiile sunt
  închise forțat).
- Datele de 5 minute există doar din **dec. 2021** și s-au descărcat doar
  pentru zilele în care moneda avea lichiditatea minimă.

## Regula — bare de 5 minute, jumătatea A (320 de contracte perpetue nevăzute)
- **Eveniment** pe bara 5m care începe la ts, ambele condiții:
  - |close / open − 1| ≥ **8 ×** mediana |randamentului 5m| din ultimele
    **288 de bare** (24h, fără goluri);
  - open interest-ul scade cu **≥ 1,5%** între instantaneul de la ts și cel
    de la ts + 5m.
- **Direcție:** **contrară** mișcării (după o cădere → long; după o urcare →
  short).
- **Intrare:** la open-ul barei 5m de la **ts + 10m**. Bara de la ts + 5m e
  lăsată ca siguranță, pentru că open interest-ul se publică cu întârziere.
- **Ieșire:** S1 la open-ul barei 5m de după **1h**, S2 după **4h**.
- O singură poziție pe monedă: moneda e ocupată 4h de la intrare.
- Lichiditate: mediana volumului zilnic pe 30 de zile ≥ **$10 mil**.
- Dacă bara de ieșire lipsește, evenimentul nu intră.
- **Costuri:** comision 2 × 0,05%; slippage pe benzile planului; funding real.

## Statistica și criteriile (toate patru obligatorii pentru CÂȘTIGĂTOR)
1. **Primar:** randamentul net mediu pe tranzacție > 0.
   - CI 95% grupat pe **ziua evenimentului**: cascadele din aceeași zi sunt
     corelate între monede.
   - Holm m=2 în lot; se raportează și Holm m=117 cumulat.
2. **Null:** 200 de rulări cu direcție aleatorie, pe aceleași intrări și
   ieșiri. Trebuie depășite ≥ 95% din ele.
3. **Ani:** > 0 în ≥ 2/3 din anii cu ≥ 30 de tranzacții.
4. **Coada:** > 0 și fără cele mai bune 5% din tranzacții.

**Dacă media e > 0, dar p ≥ 0,05, verdictul e „NECONCLUDENT”.**

**Raportat fără vot:** brutul, componentele costului, partea long / short,
stresul cu costuri dublate.

## MDE (`mde.json`)
| n | zile G | tranzacții / zi | cost mediu | parte long | σ fără semn 1h / 4h | MDE 1h: efect de design 3 / ICC 0,2 | MDE 4h: efect de design 3 / ICC 0,2 |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 15.749 | 1.760 | 8,9 | 0,26% | 82% | 6,5% / 7,8% | 0,28% / 0,26% | 0,33% / 0,31% |

- **Limita prudentă:** dacă toate tranzacțiile dintr-o zi ar fi un singur
  eveniment (corelație 1), MDE ar fi cel mult 0,48% pe 1h și 0,57% pe 4h.
- Dispersia e mare (6,5% pe 1h), pentru că cascadele au loc tocmai în
  momentele cele mai agitate. Criteriul de coadă (4) prinde un rezultat dus
  de câteva tranzacții extreme.
- O cascadă de 8 × mișcarea obișnuită înseamnă de regulă 1,5–3% într-o bară
  de 5 minute. O revenire care merită tranzacționată ar trebui să fie de
  cel puțin 0,5–1% brut, adică 0,25–0,75% net. Testul are putere pentru
  această mărime.

## Confirmare
Dacă S1 sau S2 câștigă, descarc datele de 5 minute pentru seiful B și rulez
o singură dată `run_lot.py B` înainte să fie păstrat pentru discuția din
4 ianuarie.
