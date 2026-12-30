# Lot CW — preînregistrare: serii de 7 zile consecutive în același sens, contra (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare (risc total alocat =
notionalul). Null-urile sunt în aceeași unitate.

## Verificarea registrului
- S-au testat momentumul pe serii de timp (T5, T6), momentumul săptămânal transversal (BR), ziua extremă, Connors RSI2
  (M13), RSI la extreme (M1–M3), recordul pe 365 de zile (BO).
- **Forma mișcării, adică o serie lungă de zile în același sens indiferent de mărime, nu s-a testat.** CW e nou și se
  socotește. Null C separă exact forma de mărime.

## Ideea
O serie de 7 zile verzi la rând atrage cumpărători întârziați și e urmată de luare de profit (short); 7 zile roșii la
rând epuizează vânzătorii (long). Alternativa: seria arată un flux persistent, care continuă (atunci rezultatul iese
negativ și se raportează ca atare).

## Regula (fără privire în viitor)
- r(D) = open(D+1, 00:00 UTC) / open(D, 00:00 UTC) − 1 pe perpetuu. Seria = numărul de zile consecutive cu același semn
  care se termină în D (o zi cu r = 0 sau o zi lipsă o întrerupe).
- **H1:** seria verde ajunge exact la 7 → **SHORT**. **H2:** seria roșie ajunge exact la 7 → **LONG**. O singură intrare
  pe serie (o serie de 9 zile nu mai declanșează nimic).
- Intrarea e la D+1 01:00 UTC, **ieșirea după 72h (primar)**; 24h și 168h descriptive.
- Lichiditatea ≥ 10 mil. USDT/zi, costurile din evkit. Universul A ∪ seif, fereastra 1 mar. 2020 – 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare ale aceleiași monede, din același an, la > 14 zile, de aceeași parte a
  EMA200 orare, același sens.
- **Null C (aceeași mărime, fără serie):** zile ale aceleiași monede în care randamentul pe 7 zile are același semn și
  diferă cu cel mult max(2 pp, 20%) de cel al seriei, dar cea mai lungă serie din acele 7 zile e de cel mult 3; la
  > 14 zile, până la 20, același sens.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferențele față de null B și față de
  null C pozitive cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt zilele.
- Holm se raportează și pe contorul cumulat, **280** (conservator; contorul e 256 înainte de CW).

## Puterea testului
MDE 72h nesemnat (deff 3, Holm pe lot). **O ipoteză se rulează doar dacă MDE 72h ≤ 2%.**

## Etapa MDE (nesemnat), înainte de rularea cu semn
- **H1 (7 zile verzi → short):** 582 de serii (239 de monede, 233 de zile-cluster), σ 72h 15,9%, MDE 3,52%. **Fără putere.**
- **H2 (7 zile roșii → long):** 747 de serii (344 de monede, 300 de zile-cluster), σ 72h 13,1%, MDE 2,56%. **Fără putere.**
- **CW sărit**: nu se rulează cu semn, contorul nu crește. Seriile de 7 zile sunt rare și grupate pe aceleași zile
  (piața întreagă urcă sau coboară împreună). Nu scurtez seria la 5 zile după ce am văzut numărătorile, ca să nu aleg
  regula după date.
