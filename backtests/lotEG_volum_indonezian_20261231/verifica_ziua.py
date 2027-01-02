"""Verifica alinierea zilei Indodax (nesemnat, doar preturi): BTCIDR / USDTIDR la inchidere, comparat cu pretul Binance BTCUSDT
la fiecare ora candidata fata de eticheta zilei. Ora cu eroarea mediana minima arata unde se termina ziua Indodax."""
import json, math, os, sys, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "perp_univ"))
import evkit as K  # noqa
get = lambda s: {int(x["Time"]) * 1000: float(x["Close"]) for x in json.load(urllib.request.urlopen(urllib.request.Request(
    f"https://indodax.com/tradingview/history_v2?symbol={s}&tf=1D&from=1640995200&to=1767225600", headers={"User-Agent": "research-client"}), timeout=60))}
b, u = get("BTCIDR"), get("USDTIDR"); c = K.Coin("BTCUSDT"); out = []
for off in range(0, 25):
    e = sorted(abs(math.log(b[t] / u[t] / c.open_at(t + off * K.H))) for t in b if t in u and c.open_at(t + off * K.H))
    out.append((e[len(e) // 2], off))
print("ore dupa eticheta, eroare mediana:", [(o, round(m * 100, 3)) for m, o in sorted(out)[:5]])
