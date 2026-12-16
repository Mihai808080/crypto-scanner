"""PB6X — lane extins top-50 (decizia lui Mihai, 2026-12-14).

Lane separat de PB6 core: rânduri playbook=PB6X, posterior propriu,
stare proprie, alerte etichetate PB6X, absolvire per monedă la
n≥30 + P(edge>0)≥0,90 (raport unic, sizing rămâne 0).
"""
import os
import unittest
from unittest import mock

import journal2
import measure
import playbooks
import v2_scan

H4 = 14_400_000


def mk(rows, t0=1_700_000_000_000):
    return [{"t": t0 + k * H4, "o": o, "h": h, "l": l, "c": c, "v": 1.0}
            for k, (o, h, l, c) in enumerate(rows)]


def flat(n=230):
    return [(100, 100.5, 99.5, 100)] * n


class TestPb6xLane(unittest.TestCase):
    def setUp(self):
        self.env = mock.patch.dict(os.environ, {"V2_PB6X_SYMBOLS": "ZECUSDT"})
        self.env.start()
        for k in ("SIGNALS_URL", "ALERTS_KEY", "TG_TOKEN", "TG_CHAT_ID"):
            os.environ.pop(k, None)
        self.addCleanup(self.env.stop)
        self.bars = mk(flat() + [(100, 102, 100, 101)])
        self.now = self.bars[-1]["t"] + H4 + 60_000

    def run_scan(self, state, bars, now):
        with mock.patch.object(v2_scan.data2, "get_bars", return_value=(bars, "binance")), \
                mock.patch.object(v2_scan.risk, "news_blackout_active", return_value=False), \
                mock.patch.object(v2_scan.scanner, "send_telegram") as tg, \
                mock.patch.object(v2_scan.scanner, "send_telegram_photo",
                                  return_value=True) as tg_photo:
            n = v2_scan._scan_pb6x(state, now, {})
        tg.photo = tg_photo
        return n, tg

    def test_univers_38_fara_core(self):
        self.assertEqual(len(playbooks.PB6X_SYMBOLS), 38)
        self.assertFalse(set(playbooks.PB6X_SYMBOLS) & set(playbooks.PB6_SYMBOLS))

    def test_refresh_2026_12_16_fara_simboluri_moarte(self):
        # Refresh la decizia lui Mihai (2026-12-16): cele 10 simboluri
        # delistate/redenumite nu mai au voie în univers; înlocuirile da.
        moarte = {"FTMUSDT", "EOSUSDT", "OMNIUSDT", "DARUSDT", "LOKAUSDT",
                  "RENUSDT", "BLZUSDT", "BAKEUSDT", "ELFUSDT", "OMUSDT"}
        self.assertFalse(set(playbooks.PB6X_SYMBOLS) & moarte)
        inlocuiri = {"BNBUSDT", "TRXUSDT", "FETUSDT", "MMTUSDT", "QNTUSDT",
                     "INITUSDT", "NIGHTUSDT", "APTUSDT", "PENGUUSDT", "JSTUSDT"}
        self.assertTrue(inlocuiri <= set(playbooks.PB6X_SYMBOLS))
        self.assertEqual(len(set(playbooks.PB6X_SYMBOLS)), 38)

    def test_semnal_pb6x_jurnalizat_separat(self):
        state = journal2.default_state()
        state["pb6x_seen"]["ZECUSDT"] = self.bars[-2]["t"]
        n, tg = self.run_scan(state, self.bars, self.now)
        self.assertEqual(n, 1)
        row = state["pending_rows"][0]
        self.assertEqual(row["playbook"], "PB6X")
        self.assertTrue(row["id"].startswith("PB6X-ZECUSDT-"))
        self.assertEqual(row["sizingPct"], 0.0)
        caption = (tg.photo.call_args[0][1] if tg.photo.call_count
                   else tg.call_args[0][0])
        self.assertIn("PB6X EXPLORATORIU", caption)
        self.assertIn("Forward PB6X", caption)
        self.assertIn(f"{row['id']}:entry", state["pb6x_alerted"])
        self.assertEqual(state.get("pb6_alerted", {}), {})

    def test_posterior_separat(self):
        rows = []
        for pb in ("PB6", "PB6X"):
            for k in range(5):
                rows.append({"v": 2, "playbook": pb, "sym": "BTCUSDT",
                             "barTs": 1_700_000_000_000 + k * H4,
                             "filled": True, "rMultiple": 0.5,
                             "exitReason": "CHANNEL", "exitTs": 1, "exitPx": 1})
        posts = journal2.posteriors_from_rows(rows)
        self.assertEqual(posts["PB6"].n, 5)
        self.assertEqual(posts["PB6X"].n, 5)

    def test_position_open_per_lane(self):
        row = {"v": 2, "playbook": "PB6X", "sym": "ZECUSDT",
               "barTs": 1_700_000_000_000, "gates": {"allowed": True},
               "exitReason": None, "exitTs": None}
        later = row["barTs"] + H4
        self.assertTrue(journal2.pb6_position_open([row], "ZECUSDT", later, "PB6X"))
        self.assertFalse(journal2.pb6_position_open([row], "ZECUSDT", later, "PB6"))

    def test_absolvire_per_moneda_o_singura_data(self):
        state = journal2.default_state()
        rows = []
        for k in range(35):
            rows.append({"v": 2, "playbook": "PB6X", "sym": "ZECUSDT",
                         "barTs": 1_700_000_000_000 + k * H4,
                         "filled": True, "rMultiple": 0.8,
                         "exitReason": "CHANNEL", "exitTs": 1, "exitPx": 1,
                         "gates": {"allowed": True}})
        state["local_resolved"] = rows
        sent = []
        with mock.patch.object(v2_scan.scanner, "send_telegram",
                               lambda t: sent.append(t) or True), \
             mock.patch.object(v2_scan.journal2, "journal_configured", return_value=True), \
             mock.patch.dict(os.environ, {"V2_PB6_ALERTS": "1", "V2_ALERTS": "1"}):
            n1 = v2_scan._pb6x_graduation_check(state)
            n2 = v2_scan._pb6x_graduation_check(state)
        self.assertEqual((n1, n2), (1, 0))
        self.assertIn("absolventă: ZECUSDT", sent[0])


if __name__ == "__main__":
    unittest.main()
