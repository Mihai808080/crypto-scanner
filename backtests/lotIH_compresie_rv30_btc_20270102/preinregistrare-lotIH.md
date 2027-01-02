# Preînregistrare lot IH — compresia volatilității realizate BTC pe 30 de zile → mișcarea următoare (2 ian. 2027)

Scrisă înainte de calculul MDE și înainte de orice rulare. Designul nu se schimbă după MDE.

**Ideea (Mihai #3).** După o perioadă de volatilitate extrem de mică urmează o mișcare mare; testăm dacă direcția ei e sistematic în sus sau în jos.

**Registru — de ce nu e duplicat.** CY = squeeze Bollinger/Keltner pe 4h, pe 562 de monede, cu intrare la spargerea canalului (respins); CO-H2 / EN = prima de varianță (volatilitate implicită − realizată); FA = șocul de volatilitate intraday (volatilitate mare). Volatilitatea realizată zilnică BTC pe 30 de zile la minim, cu direcție fixă, nu a fost testată. Familia e apropiată de CY (declarat).

**Date.** Perpetua Binance BTCUSDT (evkit), open-uri la 00:00 UTC.

**Semnal.** rv(D) = abaterea standard a celor 30 de randamente log zilnice care se termină la D+1 00:00 UTC; p(D) = percentila lui rv față de cele 365 de zile anterioare (minimum 250). Eveniment p < 0,10. Intrare D+1 00:00 UTC.

| Ipoteză | Direcție | Orizont | Pauză |
|---|---|---|---|
| H1 | LONG (spargere în sus) | 72h | 3 zile |
| H2 | SHORT (spargere în jos) | 72h | 3 zile |
| H3 | LONG | 7 zile | 7 zile |
| H4 | SHORT | 7 zile | 7 zile |

m_lot = 4, M_CUM = 500. H1/H2 și H3/H4 sunt oglinzi (același set de evenimente).

**Poarta de putere.** MDE (deff 3, Holm m = 4) ≤ 2% pe orizontul ipotezei; altfel sărit, nenumărat.

**Rezultate în bani** pe riscul total alocat; criteriile standard (toate 6): Holm în lot și medie > 0; percentila ≥ 95 față de null B; −null B > 0 cu p < 0,05; −null C > 0 cu p < 0,05 (null C = zile cu 0,3 ≤ p ≤ 0,7, potrivite pe randamentul BTC); ≥ 2/3 ani pozitivi; media fără top 5% > 0.
