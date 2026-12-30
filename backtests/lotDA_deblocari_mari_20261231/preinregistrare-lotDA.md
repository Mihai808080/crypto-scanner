# Lot DA — preînregistrare: deblocările mari de tokeni (≥ 2% din oferta în circulație), short în jurul deblocării (31 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real Binance, o singură intrare.

## Verificarea registrului (idee de la Mihai)
- Lotul BM (30 dec.) a testat deblocările „cliff” către echipă și investitori (insiders + privateSale) ≥ 1%, cu short la
  D−7 (168h) și la D+1 (72h). A fost **sărit fără putere** (306 evenimente lichide, MDE 5,36% / 3,64%), deci nu s-a
  numărat și nu are un rezultat cu semn.
- DA e varianta lui Mihai: **toate categoriile** de deblocări cliff (în afară de „noncirculating”, care nu intră în
  circulație), prag **≥ 2%** din oferta deblocată la D−1 și fereastra **în jurul** deblocării. Se socotește doar dacă
  are putere.

## Regula (fără privire în viitor)
- Datele: setul public DeFiLlama `emissions`, același cache ca BM (140 de tokeni potriviți cu perpetua Binance prin
  simbol și preț). Calendarul de deblocări e public dinainte.
- Evenimentul: în ziua D, suma tokenilor deblocați cliff (toate categoriile în afară de noncirculating) / oferta
  deblocată totală la sfârșitul zilei D−1 ≥ 2%. Pauză de 21 de zile pe token.
- **H1:** SHORT la D−1 01:00 UTC, **ieșire după 72h** (D+2 01:00 UTC).
- Lichiditate ≥ 10 mil. USDT/zi la intrare, costurile din evkit, fereastra 1 mar. 2020 – 23 nov. 2026.

## Null-uri
- **Null B (regim):** 100 de zile aleatoare ale aceluiași token, același an, la > 21 de zile de deblocare, aceeași
  parte a EMA200 orare.
- **Null C (fereastră similară fără deblocare):** până la 20 de zile ale aceluiași token, fără deblocare în ±21 de zile,
  cu randamentul pe 30 de zile dinaintea intrării apropiat (± max(3%, 25%)).

## Criterii, contor, putere
- Criteriul de câștigător are cele 6 condiții obișnuite (Holm m = 1 în lot). Holm cumulat pe **280**.
- **Poarta:** MDE 72h nesemnat (deff 3) ≤ 2%.

## Etapa MDE (nesemnat): FĂRĂ PUTERE
- 108 tokeni cu deblocări care se califică, 1.123 de evenimente; doar **309** cad într-o zi cu perpetuă lichidă
  (2020: 2, 2021: 12, 2022: 30, 2023: 40, 2024: 72, 2025: 111, 2026: 42).
- σ 72h 15,6%, **MDE 4,32%** (deff 3; 2,52% chiar și cu ICC 0,2). Peste poarta de 2%.
- **DA sărit**: etapa cu semn nu se rulează, contorul nu crește. Majoritatea deblocărilor mari cad pe tokeni care nu au
  încă (sau nu mai au) un perpetuu lichid pe Binance.
