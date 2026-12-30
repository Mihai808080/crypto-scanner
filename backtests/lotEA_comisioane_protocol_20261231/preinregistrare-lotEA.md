# Lot EA — preînregistrare: creșterea comisioanelor protocolului („momentum fundamental”), transversal (31 dec. 2026, idee proprie)

Regulile și potrivirea pe tokenuri au fost fixate în cod (`lotea.py`, `fetch_fees.py`, `fetch_parents.py`) înainte de orice
rulare cu semn. S-a rulat doar etapa de putere, fără semn (`mde_EA.json`).

**Unitatea:** bani, % din notional, net de comision, slippage și funding real (cache-ul CS), o singură intrare. Null-urile
sunt în aceeași unitate.

## Verificarea registrului
- **BG** a folosit TVL-ul DeFiLlama (capital depus), la șocuri zilnice. A fost sărit fără putere.
- **BT** a folosit comisioanele on-chain ale rețelelor BTC și ETH (congestia), nu veniturile protocoalelor.
- Comisioanele plătite de utilizatorii unui protocol, ca venit fundamental comparat între tokenuri, n-au fost testate.
  EA e nou și se socotește (1 ipoteză).

## Mecanismul invocat
Comisioanele arată folosirea reală a protocolului. Dacă piața reacționează încet la creșterea folosirii (ca la
„earnings momentum” la acțiuni), tokenurile cu comisioane în creștere ar trebui să **urce** în zilele următoare.

## Date (gratuite, DeFiLlama, fără cheie)
- `api.llama.fi/summary/fees/<slug>?dataType=dailyFees`: comisioanele zilnice în USD.
- **Potrivirea pe tokenuri e mecanică:**
  - protocoalele-părinte din `lite/protocols2`, cu simbolul și `gecko_id`, dacă simbolul (sau 1000×simbol) e o
    perpetuă din cache-ul CS și prețul DeFiLlama de pe 30 nov. 2026, 23:00 UTC, e în ±10% din închiderea Binance (aceeași
    validare ca în BG): 106 candidați, 80 validați, 66 cu comisioane;
  - protocoalele-copil validate în BG, doar acolo unde nu există părinte (ca să nu se numere de două ori).
- Rezultă 115 tokenuri. Secțiunea transversală trece de 20 de monede abia din 2023: 21 de tokenuri la 1 ian. 2023, 38 în
  2024, 65 în 2025, 106 în 2026.
- **Limitare:** DeFiLlama recalculează istoricul cu adaptorii de azi, deci există un bias de revizuire.

## Regula (fără privire în viitor)
- La fiecare formare F a cache-ului CS (la 3 zile): g = log((Σ comisioane F−31 … F−2 + 1) / (Σ F−61 … F−32 + 1)), cu
  ≥ 25 de zile în fiecare fereastră. Se sare ultima zi (F−1), pentru că datele DeFiLlama ale zilei apar cu întârziere.
- Quintile după g, cu ≥ 20 de monede la formare.
- **H1:** quintila de sus (comisioane în creștere) → **LONG**. Intrarea e la F 01:00, **ieșirea după 72h (primar)**; 24h
  și 168h sunt descriptive.

## Null-uri, criterii, contor
- **Null B (regim):** 100 de formări aleatoare ale aceleiași monede, același an, la > 14 zile, aceeași parte a EMA200.
- **Null C:** quintila din mijloc, la aceeași formare, același sens.
- Câștigător = toate cele 6 criterii (Holm m = 1). Holm cumulat pe 320 (contorul e 301 înainte de EA).

## Poarta de putere
MDE 72h ≤ 2% (deff 3 și pe clustere-formări), nesemnat.

## Etapa MDE (nesemnat), înainte de rularea cu semn
- 115 tokenuri, 287 de formări, **1.528 de evenimente**. Pe ani: 2023: 64, 2024: 400, 2025: 804, 2026: 260.
- σ 72h 12,2%, **MDE 1,51%** (deff 3) și **1,37%** (pe clustere). Trece, deci **rulează**. Contorul urcă de la 301 la
  302.
