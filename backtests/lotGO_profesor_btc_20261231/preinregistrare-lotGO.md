# Preînregistrare — lot GO, corectat (31 dec. 2026): trend-following BTC din lucrarea Zarattini–Pagani–Barbon (2025)

**Corecție.** Prima versiune a acestui fișier spunea că lucrarea nu se găsește și că nu există „+9,8R”. Despre „+9,8R” era corect, dar lotul viza greșit ORB-ul pe acțiuni.

Mihai a precizat că videoclipul Algovibes testează trei strategii:
- **(1) Urquhart intraday 30 min:** moartă din 2021, sărită la cererea lui Mihai, nenumărată.
- **(2) Momentum săptămânal Liu–Tsyvinski:** slab după 2018, sărită, nenumărată. Ruda e deja în lotul FG, respinsă.
- **(3) Trend-following „Catching Crypto Trends”:** testată aici.

Fișierul e scris și urcat **înainte** de rularea cu semn. Cod: `fetch_btc.py`, `lotgo.py`, `run_go.py`.

## Sursa
- Zarattini, Pagani, Barbon, *Catching Crypto Trends; A Tactical Approach for Bitcoin and Altcoins*, Swiss Finance Institute RP 25-80 (SSRN 5209907), versiunea din 9 apr. 2025. Am citit local PDF-ul public de pe concretumgroup.com.
- **Rezultatele din lucrare pentru BTC** (Combo, Tabelul 1, 1 ian. 2015 – 19 mar. 2025, date CoinMarketCap): CAGR 30%, volatilitate 17%, Sharpe 1,58, DD maxim 19%, alfa 14% față de BTC, beta 0,17. Replicarea Algovibes: 31%/an, Sharpe 1,6, DD 19%.
- „~21% timp în piață” **nu apare în lucrare**. Cu regulile de mai jos, cel puțin un model e deschis în **80%** din zile, iar expunerea medie e mai mică.

## Verificare în registru
- **Rude:** T1/T2 (Donchian 20/10 și 55/20 pe BTC 1d, cu EMA, stop ATR, ținută 36 de luni, respinse), M01/M02 (turtle), T5 (momentum 30 de zile).
- Aici e altceva: un ansamblu de 9 ferestre, stop care doar urcă pe mijlocul canalului, mărime invers proporțională cu volatilitatea și tot istoricul BTC din 2012.
- Mihai a cerut explicit testul. **Nu e duplicat exact; îl număr.**

## Reguli (exact cum sunt în lucrare)
- **Canale:** Donchian pe close, n = 5, 10, 20, 30, 60, 90, 150, 250, 360 de zile, cu ziua curentă inclusă.
- **Intrare:** long când close = maximul canalului.
- **Stop:** inițial la mijlocul canalului la intrare; TS(t+1) = max(TS(t), Mid(t)). Ieșire la primul close ≤ TS.
- **Mărime:** w = min(25% / σ90, 200%) pe fiecare model deschis; Combo = media celor 9 greutăți.
- **Randament:** r(t) = W(t−1) × ret(t), adică execuție la închiderea zilnică, ca în lucrare (BTC se tranzacționează non-stop).
- **Costuri:** 10 bp pe notionalul tranzacționat, ca în cazul de bază din lucrare și cam cât e comisionul taker spot pe Binance. Ajustările din volatilitate se fac doar peste un prag de 20%; intrările și ieșirile se execută imediat.
- **Descriptiv (nu decide):** 25 și 50 bp, execuție cu o zi întârziere, perioada lucrării separat, BTC ținut pasiv.

## Date
- **BTC/USD Bitstamp zilnic** (API public), 18 aug. 2011 – 30 dec. 2026, fără goluri.
- Evaluarea începe pe 12 aug. 2012, când sunt disponibile toate cele 9 modele.
- **Nevăzute de lucrare:** 12 aug. 2012 – 31 dec. 2014 și 20 mar. 2025 – 30 dec. 2026, adică 1.523 de zile.
- **Limită:** comisioanele reale înainte de 2015 erau mai mari (Bitstamp ~0,5%). Sensibilitatea la 50 bp acoperă cazul.

## Ipoteza și criteriile
- **H1:** randamentul zilnic net mediu al Combo > 0, pe 12 aug. 2012 – 30 dec. 2026. Eroarea e Newey-West, lag 5; m = 1 în lot.
- **Criterii de câștigător (toate):**
  - p ≤ 0,05 și medie > 0;
  - peste percentila 95 a null-ului: 1.000 de deplasări circulare ale greutăților față de randamente (aceeași expunere, timp aleator);
  - ≥ 2/3 dintre anii cu ≥ 200 de zile pozitivi;
  - fără top 1% din zile încă pozitivă;
  - **medie pozitivă pe zilele nevăzute de lucrare**.
- Holm cumulat cu M_CUM = 500.
- **Poarta de putere,** declarată înainte de calcul: MDE ≤ 0,05%/zi, adică circa 2/3 din media zilnică implicită în CAGR-ul de 30% al lucrării.

## MDE (`mde_GO.json`, fără semn)
- 5.254 de zile, rms zilnic 0,93%.
- **MDE = 0,036%/zi** → **rulează, contor +1** (404 → 405).
- Doar pe zilele nevăzute, MDE-ul ar fi 0,076%/zi, adică fără putere. De aceea zilele nevăzute sunt criteriu obligatoriu, nu test separat.
