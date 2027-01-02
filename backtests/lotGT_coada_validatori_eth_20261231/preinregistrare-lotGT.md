# Preînregistrare — lot GT (31 dec. 2026): coada validatorilor Ethereum (ideea #1 a lui Mihai)

Scrisă **înainte** de MDE. Cod: `mde_gt.py`.

## Registru
- În registru nu există nimic despre validatori, staking, coada de intrare sau de ieșire, beaconcha.in sau ultrasound.money. **Nou.**

## Date (gratuite, fără cont)
- beaconcha.in cere cheie API (cont), deci nu se folosește.
- Sursa e validatorqueue.com, care are istoricul încorporat în pagină (`historical_data`):
  - din dec. 2020 până în 30 dec. 2026;
  - **săptămânal până pe 6 mai 2025, zilnic după aceea**;
  - câmpurile `exit_queue` și `entry_queue` sunt în ETH.
- Se folosesc toate observațiile de după Merge (15 sep. 2022): 741.
- Prețul ETH/USD vine de la Bitstamp, zilnic.

## Design
- **Eveniment:** o observație cu coada ≥ percentila 90 a ultimelor 90 de observații anterioare (minimum 30) și coada > 0.
- **Poziție:** de la open-ul zilei următoare (UTC), timp de 72h.
  - **H1:** coadă de ieșire mare → **SHORT ETH**.
  - **H2:** coadă de intrare mare → **LONG ETH**.
- **Cost:** 0,14% pe eveniment.
- **Poarta:** MDE ≤ 2% (deff 3, Holm m = 2, putere 80%).
- **Dacă trece:**
  - criteriile obișnuite ale studiilor de eveniment: p ≤ 0,05 Holm, null de 1.000 de zile la întâmplare din aceeași perioadă (percentila 95), ≥ 2/3 dintre ani, fără cele mai bune 2 evenimente, ambele jumătăți;
  - Holm cumulat cu M_CUM = 500.
- **Dacă nu trece:** sărit, nenumărat.
