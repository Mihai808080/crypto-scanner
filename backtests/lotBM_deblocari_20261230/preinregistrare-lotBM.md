# Lot BM — preînregistrare: deblocările de tokeni către echipă și investitori (30 dec. 2026)

**Unitatea:** bani, % din notional, net de comision, slippage și funding real Binance, o singură intrare. Null-urile
sunt în aceeași unitate.

## Ideea (date fundamentale noi)
Când tokenii echipei și ai investitorilor timpurii se deblochează („cliff”), o parte se vinde. Piața știe
calendarul dinainte, deci presiunea poate apărea **înainte** de deblocare (anticipare, hedging) sau **după** ea
(vânzarea efectivă). Programul nu a folosit niciodată calendarul de deblocări.

## Date (`fetch_unlocks.py`)
- Setul public DeFiLlama `defillama-datasets.llama.fi/emissions` (fără cheie): 372 de protocoale, din care 354 cu
  gecko_id.
- Potrivirea pe simbol e validată prin preț (±10% față de închiderea Binance din 30 nov. 2026). Rămân
  **140 de tokeni** cu perpetuă Binance.
- Calendarul de deblocări e public dinainte, deci folosirea lui nu e privire în viitor. Limitare: DeFiLlama
  documentează azi istoricul, deci pot exista corecturi ulterioare.

## Evenimentul
- Pentru fiecare token și zi UTC D: N(D) = suma tokenilor deblocați „cliff” în categoriile **insiders** (echipă,
  consilieri) și **privateSale** (investitori).
- Mărimea = N(D) / oferta deblocată totală la sfârșitul zilei D−1 (curba zilnică DeFiLlama). **Eveniment:
  mărime ≥ 1%.**
- Pauza: cel puțin 21 de zile între două evenimente ale aceluiași token; se păstrează primul.
- Universul A ∪ seif, lichiditate ≥ 10 mil. USDT/zi la intrare (evkit), fereastra 1 mar. 2020 – 23 nov. 2026,
  costurile din evkit.

## Ipoteze (2) și contor
- **H1 (înainte):** SHORT la 01:00 UTC în ziua D−7, **ieșire după 168h**, adică în ziua deblocării.
- **H2 (după):** SHORT la 01:00 UTC în ziua D+1, **ieșire după 72h**.
- Holm pe 2 în lot. Contorul cumulat: **177** (după BL = 175, conservator).

## Null-uri
- **Null B (regim):** 100 de zile aleatorii din același token și același an, de aceeași parte a EMA200 1h, același
  sens și același orizont.
- **Null C (aceeași tendință, fără deblocare):** până la 20 de zile din același token, fără eveniment în ±21 de
  zile, cu randamentul pe 30 de zile dinaintea intrării apropiat (± max(3%, 25%)). Separă deblocarea de simpla
  tendință.

## Criteriul de câștigător (toate, pentru H1 sau H2)
1. Holm pe 2 respins și media > 0.
2. Bate percentila 95 a null B.
3. Diferența față de null B > 0, cu p < 0,05.
4. Diferența față de null C > 0, cu p < 0,05.
5. ≥ 2/3 dintre anii cu ≥ 20 de evenimente sunt pozitivi.
6. Media fără primele 5% cele mai bune evenimente e > 0.

Holm cumulat (177) se raportează separat.

## Puterea testului
MDE la orizontul primar al fiecărei ipoteze (deff 3, lot), doar din numărători și dispersie nesemnată, înainte de
rularea cu semn. **O ipoteză se rulează doar dacă MDE ≤ 2%.**

## Limitări
- Doar tokenii documentați de DeFiLlama, cu perpetuă vie azi.
- Deblocările „liniare” nu intră; ele sunt continue și nu au o zi anume.

## Rezultatul etapei MDE (doar numărători și dispersie nesemnată): FĂRĂ PUTERE
- 85 de tokeni cu deblocări care se califică, cu 1.120 de evenimente. Doar **306** cad într-o zi cu perpetuă
  lichidă (≥ 10 mil. USDT/zi).
- **H1:** σ 168h 17,6%, **MDE 5,36%**. **H2:** σ 72h 11,9%, **MDE 3,64%**. Ambele sunt peste pragul de 2%.
- **BM sărit**: etapa cu semn nu s-a rulat, iar contorul nu crește.
