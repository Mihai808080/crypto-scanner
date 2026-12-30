# Lot EG — preînregistrare: regula BC pe retailul indonezian (Indodax) (31 dec. 2026)

Regula e copiată neschimbat din lotul CE (BC aplicat pe BtcTurk), cu altă sursă de volum. A fost fixată în cod (`loteg.py`,
copia exactă a `lotce.py`, cu alt director de date și alte nume de fișiere) înainte de orice calcul cu semn.

**Unitatea:** bani, % din notional, net de comision, slippage și funding real, o singură intrare.

## De ce
- BC (volumul coreean pe Upbit → short 72h) e candidatul principal pentru 4 ian. E „câștigător pe lot”, dar
  NECONFIRMAT.
- Confirmările anterioare: BD (Bithumb) n-a avut putere; CE (BtcTurk) a dat cât controlul. Concluzia notată atunci:
  „mecanismul nu se generalizează în afara Upbit”.
- Indonezia are al doilea mare retail crypto din Asia, cu piață în rupii (IDR) separată de dolar, deci e un test
  independent al aceluiași mecanism. Se socotește în contor (1 ipoteză), indiferent de rezultat.
- Rezultatul nu schimbă statutul lui BC decât dacă e câștigător după toate cele 6 criterii (atunci ar fi o confirmare
  parțială pe alt retail).

## Date (gratuite)
- `indodax.com/tradingview/history_v2`: lumânări zilnice pentru perechile IDR active azi, plus USDTIDR.
- Valoarea în USD = volumul (unități) × închiderea în IDR / închiderea USDTIDR. E formatul BtcTurk din CE
  (`fetch_indodax.py`).
- **Alinierea zilei** (`verifica_ziua.py`, doar prețuri, nesemnat): închiderea BTCIDR / USDTIDR corespunde prețului
  Binance de la eticheta zilei + 24h (eroare mediană 0,17%). Ziua Indodax e deci ziua UTC, ca la BtcTurk.

## Regula (identică cu CE)
- v(i,D) = log(valoarea Indodax în USD / volumul quote al perpetuei Binance în aceeași zi UTC). Doar zile cu ≥ 100.000 USD
  pe Indodax (pragul din CE).
- y = v − mediana pe monedele zilei (≥ 10). z = (y − media pe 30 de zile anterioare) / abaterea lor standard (≥ 20 de zile).
- Verificarea „aceeași monedă”: media pe 30 de zile a primei de preț în ±20%.
- **Eveniment:** z ≥ 2,5 → **SHORT** pe perpetua Binance. Intrarea e la D+1 01:00 UTC; **H1 = ieșire la 72h**; 24h e
  descriptiv. Pauză de 3 zile pe monedă.
- Universul: perpetuele din A și seiful B (ca la BC și CE) cu pereche IDR activă azi pe Indodax. Fereastra e 1 mar. 2020 –
  26 nov. 2026, cu lichiditate Binance ≥ 10 mil. USDT/zi.

## Null-uri, criterii, contor
- Null B și null C sunt cele din BC/CE.
- Câștigător = toate cele 6 criterii (Holm m = 1). Holm cumulat pe 320 (contorul e 308 înainte de EG).

## Poarta de putere
MDE 72h ≤ 2% (deff 3), nesemnat. Se rulează doar dacă trece.

## Etapa MDE (nesemnat), înainte de rularea cu semn — SĂRIT fără putere
- Descărcarea: 413 perechi IDR, 403 cu date, din dec. 2019. 244 au perpetuă în A + B; 48 au scor z.
- Doar **413 zile** au ≥ 10 monede din univers cu ≥ 100.000 USD pe Indodax. Rezultă **41 de evenimente** (toate în 2021).
- σ 72h 15,9%, **MDE 72h 12,0%** (deff 3), mult peste poarta de 2%.
- Cauza e structurală, nu o eroare de date. Volumul Indodax e concentrat pe BTC, ETH, USDT și câteva monede majore,
  care sunt în afara universului „nevăzut”. Pe an, zilele-monedă cu ≥ 100.000 USD (toate monedele) sunt: 2021: 11.628,
  2024: 5.950, 2025: 8.081.
- **Nu se rulează cu semn și nu se socotește**; contorul rămâne 310. Pragul nu se schimbă după ce s-a văzut puterea.
