# Lot EI — preînregistrare: regula BC pe retailul japonez (bitbank) (31 dec. 2026) — SĂRIT fără putere

Regula e copiată neschimbat din CE și EG (BC aplicat pe altă bursă de retail cu monedă locală). A fost fixată în cod
(`lotei.py`, care diferă de `lotce.py` doar prin directorul de date și numele fișierelor) înainte de orice calcul. S-a rulat
doar etapa de putere, fără semn.

## De ce
Este a patra piață de retail separată pe care se încearcă confirmarea lui BC, candidatul principal pentru 4 ian.:
- Bithumb (BD): fără putere;
- BtcTurk (CE): cât controlul;
- Indodax (EG): fără putere;
- bitbank (EI): retailul japonez în yeni, piață separată de dolar.

## Date (gratuite)
- `public.bitbank.cc/<pereche>/candlestick/1day/<an>`, pentru toate cele 47 de perechi JPY active azi (`fetch_bitbank.py`).
- **Ziua bitbank e ziua UTC.** Verificat doar pe prețuri: ETH/BTC bitbank la eticheta zilei + 24h corespunde Binance, cu
  eroare mediană 0,04%.
- bitbank nu are USDT/JPY. Cursul zilnic e închiderea btc_jpy / prețul Binance BTCUSDT de la sfârșitul zilei. Cursul
  comun se anulează oricum în y (abaterea de la mediana zilei); contează doar pentru pragul de 100.000 USD.

## Regula, null-urile, poarta
Toate sunt identice cu CE și EG:
- z ≥ 2,5 → SHORT pe perpetua Binance la D+1 01:00 UTC; H1 = ieșire la 72h;
- ≥ 100.000 USD pe zi; ≥ 10 monede pe zi pentru mediană;
- poarta: MDE 72h ≤ 2% (deff 3).

## Etapa MDE (nesemnat) — SĂRIT fără putere
- 22 de perechi au perpetuă în A + B (celelalte sunt monede majore deja „văzute”), iar 19 au scor z.
- Doar 205 zile au ≥ 10 monede peste prag. Rezultă **12 evenimente**, toate în 2024.
- **MDE 72h 12,5%** (deff 3), mult peste 2%.
- **Nu se rulează cu semn și nu se socotește**; contorul rămâne 310.
