# Lot CT — preînregistrare: deriva de după listarea unui perpetuu nou pe Binance (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare pe listare.
Null-urile sunt în aceeași unitate.

## Verificarea registrului
- S-au testat listările pe Upbit (AY, sărit; AZ, prima Upbit) și pe Coinbase (BA), precum și deblocările de tokeni (BM).
- **Nu s-a testat ce face prețul unui perpetuu chiar după ce apare pe Binance.** Lotul e nou și se socotește în
  contor.

## Ideea
Monedele noi apar adesea cu entuziasm și cu ofertă mică în circulație, apoi scad în primele săptămâni (deblocări,
vânzarea celor care le-au primit gratuit, scăderea atenției). Testez short-ul mecanic din a doua zi.

## Regula (fără privire în viitor)
- Listarea e prima bară orară a perpetuului în cache-ul evkit (date Binance), dacă e după 1 ian. 2020 (înainte,
  cache-ul începe în 2019-09 și prima bară nu e neapărat listarea).
- Intrarea e **SHORT** la deschiderea barei de la listare + 24h.
- **H1:** ieșirea după 7 zile. **H2:** ieșirea după 30 de zile. 3 zile se raportează descriptiv.
- Lichiditatea e volumul primelor 24h; se cere ≥ 10 mil. USDT, iar slippage-ul se ia după același prag ca în evkit.
  Funding-ul real se plătește/încasează pe toată durata.
- Universul e A ∪ seif (613 perpetue, inclusiv cele delistate ulterior), fereastra 2020 – 30 nov. 2026.

## Null-uri
- **Null B (aceeași monedă, mai târziu):** 100 de intrări short la zile aleatoare între 60 și 365 de zile după
  listare, cu același orizont și aceleași costuri (lichiditatea din evkit). Răspunde la întrebarea: primele zile sunt
  speciale sau moneda scade oricum?
- **Null C (piața):** media egal ponderată a perpetuelor pe aceeași fereastră, short, minus costul. Scoate mișcarea
  pieței.

## Criterii, contor
- Criteriul de câștigător are cele 6 condiții (Holm pe 2 în lot, null B ≥ 95%, diferența față de null B și față de
  null C pozitivă cu p < 0,05, ani pozitivi ≥ 2/3, pozitiv fără primele 5%). Clusterele sunt lunile calendaristice.
- Holm se raportează și pe contorul cumulat, **260** (conservator).

## Puterea testului
MDE nesemnat pe orizontul primar, cu z(1 − 0,05/4) + z(0,8), în două variante: deff 3 și pe clustere lunare.
**O ipoteză se rulează doar dacă AMBELE variante dau MDE ≤ 2%** (poarta obișnuită pentru orizonturi fixe).

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 574 de listări după 2020 cu volum ≥ 10 mil. USDT în primele 24h (2020: 33, 2021: 45, 2022: 16, 2023: 89, 2024: 123,
  2025: 225, 2026: 43), 70 de luni-cluster.
- **H1 (7 zile):** σ 41%, MDE 9,1% (deff 3) / 7,4% (clustere lunare). **Fără putere.**
- **H2 (30 de zile):** σ 169% (câteva monede noi s-au multiplicat de zeci de ori), MDE 38% / 20%. **Fără putere.**
- **CT sărit**: etapa cu semn nu se rulează, contorul nu crește. Monedele nou listate sunt prea volatile pentru ~570 de
  evenimente; un test cinstit ar cere de câteva ori mai multe listări.
