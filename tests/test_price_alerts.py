"""Teste verificator alarme de preț (price_alerts.py) — fără rețea reală."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
os.environ["ALERTS_KEY"] = "test-key"

import price_alerts as pa  # noqa: E402


class FakeResp:
    def __init__(self, data, status=200):
        self._data, self.status_code = data, status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._data


class FakeHTTP:
    """Endpoint alarme + MEXC + Binance, toate simulate."""

    def __init__(self, alerts, mexc=None, binance=None, fail_mark=False,
                 fail_endpoint=False, already=False, mark_404=False):
        self.alerts, self.mexc = alerts, mexc or {}
        self.binance, self.fail_mark = binance or {}, fail_mark
        self.fail_endpoint = fail_endpoint
        self.already, self.mark_404 = already, mark_404
        self.marked = []

    def get(self, url, headers=None, params=None, timeout=None):
        if "alarms-check" in url:
            if self.fail_endpoint:
                raise RuntimeError("rețea căzută")
            assert headers["x-ci-key"] == "test-key"
            return FakeResp({"alerts": self.alerts})
        if "contract.mexc.com" in url:
            return FakeResp({"data": [
                {"symbol": s[:-4] + "_USDT", "lastPrice": p}
                for s, p in self.mexc.items()]})
        if "binance" in url:
            sym = params["symbol"]
            if sym not in self.binance:
                return FakeResp({}, status=400)
            return FakeResp({"symbol": sym, "price": str(self.binance[sym])})
        raise AssertionError(url)

    def post(self, url, json=None, headers=None, timeout=None):
        assert "alarms-check" in url
        if self.fail_mark:
            raise RuntimeError("endpoint căzut")
        self.marked.append(json)
        if self.mark_404:
            return FakeResp({"ok": False}, status=404)
        # contractul Crypto Intel: prima declanșare already:false,
        # următoarele already:true; alarma nu mai e activă la citirea următoare
        already = self.already
        for a in self.alerts:
            if a["id"] == json["id"]:
                if a["status"] == "triggered":
                    already = True
                a["status"] = "triggered"
        return FakeResp({"ok": True, "already": already, "alarm": {}})


def alert(**kw):
    base = {"id": "a1", "symbol": "BTCUSDT", "price": 97500,
            "direction": "above", "note": "zonă 0,786",
            "created_at": "2026-12-25T09:20:00+02:00", "status": "active"}
    base.update(kw)
    return base


class TestTrigger(unittest.TestCase):
    def test_above_below(self):
        self.assertTrue(pa.is_triggered(alert(), 97500))
        self.assertTrue(pa.is_triggered(alert(), 98000))
        self.assertFalse(pa.is_triggered(alert(), 97499))
        self.assertTrue(pa.is_triggered(alert(direction="below"), 97500))
        self.assertFalse(pa.is_triggered(alert(direction="below"), 97501))
        self.assertFalse(pa.is_triggered(alert(direction="x"), 999999))
        self.assertFalse(pa.is_triggered(alert(price="n/a"), 999999))


class TestFormat(unittest.TestCase):
    def test_message(self):
        msg = pa.format_message(alert(), 97512.4)
        self.assertEqual(
            msg,
            "🔔 BTCUSDT a atins 97.512,4 (alarmă la 97.500, "
            "pusă 25 dec 09:20, notă: zonă 0,786)")

    def test_message_fara_nota(self):
        msg = pa.format_message(alert(note=""), 97500)
        self.assertNotIn("notă", msg)

    def test_fmt_price(self):
        self.assertEqual(pa.fmt_price(97500), "97.500")
        self.assertEqual(pa.fmt_price(0.786), "0,786")
        self.assertEqual(pa.fmt_price(3.2145), "3,215")  # 3 zecimale peste 1, rotunjit
        self.assertEqual(pa.fmt_price(120.36), "120,4")


class TestCheckOnce(unittest.TestCase):
    def test_declanseaza_si_marcheaza(self):
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 97600})
        sent = []
        n = pa.check_once(lambda t: sent.append(t) or True, session=http)
        self.assertEqual(n, 1)
        self.assertEqual(len(sent), 1)
        self.assertIn("🔔 BTCUSDT", sent[0])
        self.assertEqual(http.marked[0]["id"], "a1")
        self.assertEqual(http.marked[0]["triggered_price"], 97600)

    def test_dedupe_la_repornire(self):
        # statusul triggered e sursa de adevăr: a doua verificare nu renotifică
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 97600})
        sent = []
        pa.check_once(lambda t: sent.append(t) or True, session=http)
        n2 = pa.check_once(lambda t: sent.append(t) or True, session=http)
        self.assertEqual(n2, 0)
        self.assertEqual(len(sent), 1)

    def test_fara_marcare_nu_notifica(self):
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 97600}, fail_mark=True)
        sent = []
        n = pa.check_once(lambda t: sent.append(t) or True, session=http)
        self.assertEqual(n, 0)
        self.assertEqual(sent, [])

    def test_already_true_nu_notifica(self):
        # declanșată deja (alt fir/repornire): already:true → fără Telegram
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 97600}, already=True)
        sent = []
        n = pa.check_once(lambda t: sent.append(t) or True, session=http)
        self.assertEqual(n, 0)
        self.assertEqual(sent, [])
        self.assertEqual(len(http.marked), 1)

    def test_404_nu_notifica(self):
        # ștearsă între citire și marcare: 404 → fără Telegram, fără crash
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 97600}, mark_404=True)
        sent = []
        n = pa.check_once(lambda t: sent.append(t) or True, session=http)
        self.assertEqual(n, 0)
        self.assertEqual(sent, [])

    def test_url_implicit_alarms_check(self):
        self.assertEqual(
            pa.DEFAULT_URL,
            "https://cryptointel-mm.netlify.app/api/alarms-check")

    def test_neatins_nu_declanseaza(self):
        http = FakeHTTP([alert()], mexc={"BTCUSDT": 96000})
        sent = []
        self.assertEqual(
            pa.check_once(lambda t: sent.append(t) or True, session=http), 0)
        self.assertEqual(http.marked, [])

    def test_fallback_binance(self):
        http = FakeHTTP([alert()], mexc={}, binance={"BTCUSDT": 97500})
        sent = []
        self.assertEqual(
            pa.check_once(lambda t: sent.append(t) or True, session=http), 1)

    def test_endpoint_cazut_fara_crash(self):
        http = FakeHTTP([alert()], fail_endpoint=True)
        self.assertEqual(pa.check_once(lambda t: True, session=http), 0)

    def test_below(self):
        http = FakeHTTP([alert(direction="below", price=94000)],
                        mexc={"BTCUSDT": 93950})
        sent = []
        self.assertEqual(
            pa.check_once(lambda t: sent.append(t) or True, session=http), 1)


if __name__ == "__main__":
    unittest.main()
