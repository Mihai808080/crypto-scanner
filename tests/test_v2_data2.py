"""Teste data2.py cu mock pe requests.get / scanner."""

import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import data2


class _Resp:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def json(self):
        return self._payload

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")


def _bars(n=3):
    return [{"t": i * 300000, "o": 100.0, "h": 101.0, "l": 99.0, "c": 100.0,
             "v": 10.0, "tb": 7.0} for i in range(n)]


class TestMexcUniverse(unittest.TestCase):
    def test_sorted_by_amount_with_volume_fallback(self):
        payload = {"data": [
            {"symbol": "BTC_USDT", "amount24": 300},
            {"symbol": "ETH_USDT", "amount24": 500},
            {"symbol": "DOGE_USDT", "volume24": 400},
            {"symbol": "SOL_USDT", "amount24": "200"},
            {"symbol": "XXX_BTC", "amount24": 9999},
        ]}
        with mock.patch.object(data2.requests, "get", return_value=_Resp(payload)):
            self.assertEqual(data2.mexc_perp_universe(),
                             ["ETHUSDT", "DOGEUSDT", "BTCUSDT", "SOLUSDT"])
            self.assertEqual(data2.mexc_perp_universe(2), ["ETHUSDT", "DOGEUSDT"])

    def test_403_returns_none_one_attempt(self):
        with mock.patch.object(data2.requests, "get", return_value=_Resp({}, 403)) as get:
            self.assertIsNone(data2.mexc_perp_universe())
        self.assertEqual(get.call_count, 1)

    def test_network_error_returns_none(self):
        with mock.patch.object(data2.requests, "get", side_effect=ConnectionError("down")):
            self.assertIsNone(data2.mexc_perp_universe())


class TestGetBars(unittest.TestCase):
    def test_mexc_src_sets_tb_none(self):
        with mock.patch.object(data2.scanner, "_resolve_src", return_value="mexc_spot"), \
             mock.patch.object(data2.scanner, "get_closed_klines", return_value=_bars()):
            bars, src = data2.get_bars("DOGEUSDT", "5m", 3)
        self.assertEqual(src, "mexc_spot")
        self.assertTrue(all(b["tb"] is None for b in bars))

    def test_binance_src_keeps_tb(self):
        with mock.patch.object(data2.scanner, "_resolve_src", return_value="binance"), \
             mock.patch.object(data2.scanner, "get_closed_klines", return_value=_bars()):
            bars, src = data2.get_bars("BTCUSDT", "4h", 3)
        self.assertEqual(src, "binance")
        self.assertTrue(all(b["tb"] == 7.0 for b in bars))

    def test_with_forming_appends_current_bar(self):
        closed = _bars(2)
        raw = [dict(closed[-1], t=600000, c=100.5)]
        with mock.patch.object(data2.scanner, "_resolve_src", return_value="binance"), \
             mock.patch.object(data2.scanner, "get_closed_klines", return_value=closed), \
             mock.patch.object(data2.scanner, "get_klines", return_value=raw):
            bars, _ = data2.get_bars_with_forming("BTCUSDT", "5m", 2)
        self.assertEqual(len(bars), 3)
        self.assertEqual(bars[-1]["t"], 600000)

    def test_funding_history_delegates(self):
        with mock.patch.object(data2.sfp, "get_funding", return_value=[{"t": 1, "r": 0.1}]) as gf:
            self.assertEqual(data2.funding_history("SOLUSDT"), [{"t": 1, "r": 0.1}])
        gf.assert_called_once_with("SOLUSDT")


if __name__ == "__main__":
    unittest.main()
