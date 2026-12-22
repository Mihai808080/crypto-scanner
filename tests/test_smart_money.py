"""Teste pentru colectorul Smart / Dumb Money (smart_money.py). Doar stdlib, fără rețea."""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import smart_money as sm  # noqa: E402


def row(addr, acct, at_pnl, at_roi, m_pnl, m_vlm, at_vlm=None, name=None):
    at_vlm = m_vlm * 10 if at_vlm is None else at_vlm
    return {"ethAddress": addr, "accountValue": str(acct), "displayName": name,
            "windowPerformances": [
                ["day", {"pnl": "0", "roi": "0", "vlm": "0"}],
                ["week", {"pnl": "0", "roi": "0", "vlm": "0"}],
                ["month", {"pnl": str(m_pnl), "roi": "0", "vlm": str(m_vlm)}],
                ["allTime", {"pnl": str(at_pnl), "roi": str(at_roi), "vlm": str(at_vlm)}]]}


def pos(szi, px=100.0, entry=90.0, liq=None, lev=5):
    return {"szi": szi, "entry": entry, "lev": lev, "upnl": 0.0, "liq": liq,
            "ntl": abs(szi) * px, "mpx": px}


class Clasificare(unittest.TestCase):
    def test_smart_basic(self):
        c, why = sm.classify_row(row("0xa", 2e6, 1e6, 0.5, 50_000, 5e6), set(), {})
        self.assertEqual((c, why), ("s", "smart"))

    def test_smart_praguri(self):
        # profit sub prag, ROI sub prag, luna care șterge >10% din profit
        self.assertIsNone(sm.classify_row(row("0xa", 2e6, 499_999, 0.5, 0, 5e6), set(), {})[0])
        self.assertIsNone(sm.classify_row(row("0xa", 2e6, 1e6, 0.19, 0, 5e6), set(), {})[0])
        self.assertIsNone(sm.classify_row(row("0xa", 2e6, 1e6, 0.5, -100_001, 5e6), set(), {})[0])
        self.assertEqual(sm.classify_row(row("0xa", 2e6, 1e6, 0.5, -100_000, 5e6), set(), {})[0], "s")

    def test_dumb(self):
        self.assertEqual(sm.classify_row(row("0xb", 5e4, -150_000, -0.6, -1, 2e6), set(), {})[0], "d")
        # luna pe plus → nu mai e „dumb" (nu pierde constant)
        self.assertIsNone(sm.classify_row(row("0xb", 5e4, -150_000, -0.6, 10, 2e6), set(), {})[0])
        self.assertIsNone(sm.classify_row(row("0xb", 5e4, -99_000, -0.6, -1, 2e6), set(), {})[0])

    def test_excluderi(self):
        self.assertEqual(sm.classify_row(row("0xv", 2e6, 1e6, 0.5, 0, 5e6), {"0xv"}, {}), (None, "vault"))
        # rulaj lunar ≥ 300× capitalul = market maker
        self.assertEqual(sm.classify_row(row("0xm", 1e6, 1e7, 0.5, 0, 3e8), set(), {})[1], "market_maker")
        self.assertEqual(sm.classify_row(row("0xm", 1e6, 1e7, 0.5, 0, 1e6, at_vlm=6e10), set(), {})[1],
                         "market_maker")
        self.assertEqual(sm.classify_row(row("0xi", 2e6, 1e6, 0.5, 0, 999_999), set(), {})[1], "inactiv")

    def test_adresa_case_insensitive(self):
        self.assertEqual(sm.classify_row(row("0xABC", 2e6, 1e6, 0.5, 0, 5e6), {"0xabc"}, {})[1], "vault")

    def test_constanta_din_istoric(self):
        r = row("0xa", 2e6, 1e6, 0.5, 0, 5e6)
        # 15 zile mai mult pe minus → smart retrogradat
        down = [[f"d{i:02d}", 1_000_000 - i * 1000 if i % 3 else 1_000_000 - i * 1000 + 500] for i in range(16)]
        self.assertEqual(sm.classify_row(r, set(), {"0xa": down})[1], "smart_neconstant")
        up = [[f"d{i:02d}", 900_000 + i * 1000] for i in range(16)]
        self.assertEqual(sm.classify_row(r, set(), {"0xa": up})[0], "s")
        # prea puține zile → provizoriu, pragurile de leaderboard decid singure
        self.assertEqual(sm.classify_row(r, set(), {"0xa": down[:10]})[0], "s")

    def test_consistency(self):
        self.assertIsNone(sm.consistency([["a", 1]] * 5))
        c = sm.consistency([[str(i), i] for i in range(20)])
        self.assertEqual(c["up"], 1.0)
        self.assertEqual(c["change"], 19)

    def test_nume_curat(self):
        self.assertIsNone(sm.clean_name("cineva@proton.me"))
        self.assertIsNone(sm.clean_name("https://x.y"))
        self.assertEqual(sm.clean_name("Oven Knight"), "Oven Knight")
        self.assertEqual(len(sm.clean_name("x" * 60)), 24)

    def test_istoric_o_data_pe_zi(self):
        h = {}
        rows = [row("0xa", 1, 60_000, 0, 0, 0), row("0xb", 1, 10_000, 0, 0, 0)]
        sm.update_hist(h, rows, "2026-12-22")
        sm.update_hist(h, [row("0xa", 1, 70_000, 0, 0, 0)], "2026-12-22")
        self.assertEqual(h, {"0xa": [["2026-12-22", 70_000]]})
        sm.update_hist(h, [row("0xa", 1, 80_000, 0, 0, 0)], "2026-12-23")
        self.assertEqual(len(h["0xa"]), 2)


class Pozitii(unittest.TestCase):
    def test_parse(self):
        st = {"assetPositions": [
            {"position": {"coin": "BTC", "szi": "-2", "entryPx": "100", "positionValue": "210",
                          "unrealizedPnl": "-10", "liquidationPx": "150", "leverage": {"value": 10}}},
            {"position": {"coin": "ETH", "szi": "0", "positionValue": "0"}}]}
        p = sm.parse_positions(st)
        self.assertEqual(list(p), ["BTC"])
        self.assertAlmostEqual(p["BTC"]["mpx"], 105)
        self.assertEqual(p["BTC"]["liq"], 150.0)
        self.assertEqual(sm.parse_positions(None), {})

    def test_merge_subconturi(self):
        m = sm.merge_positions([{"BTC": pos(1, entry=100, liq=50)}, {"BTC": pos(3, entry=200, liq=70, lev=20)},
                                {"ETH": pos(-1)}])
        self.assertEqual(m["BTC"]["szi"], 4)
        self.assertAlmostEqual(m["BTC"]["entry"], 175)
        self.assertEqual((m["BTC"]["liq"], m["BTC"]["lev"]), (70, 20))
        self.assertAlmostEqual(m["BTC"]["ntl"], 400)
        # long și short egale pe subconturi diferite se anulează
        self.assertNotIn("SOL", sm.merge_positions([{"SOL": pos(2)}, {"SOL": pos(-2)}]))

    def test_aggregate(self):
        tr = {"0xs": {"c": "s"}, "0xd": {"c": "d"}}
        agg = sm.aggregate(tr, {"0xs": {"BTC": pos(2)}, "0xd": {"BTC": pos(-1)}, "0xn": {"BTC": pos(9)}})
        self.assertEqual(agg["BTC"]["s"], [200, 0, 1, 0])
        self.assertEqual(agg["BTC"]["d"], [0, 100, 0, 1])


class Miscari(unittest.TestCase):
    TR = {"0xa": {"c": "s", "n": None, "pnl": 1e6}}

    def kinds(self, prev, cur, ok=("0xa",)):
        return [(m["coin"], m["k"], m["side"]) for m in sm.diff_moves(prev, cur, self.TR, 0, list(ok))]

    def test_tipuri(self):
        self.assertEqual(self.kinds({"0xa": {}}, {"0xa": {"BTC": pos(5000)}}), [("BTC", "open", "L")])
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(-5000)}}, {"0xa": {}}), [("BTC", "close", "S")])
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(5000)}}, {"0xa": {"BTC": pos(-5000)}}),
                         [("BTC", "flip", "S")])
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(5000)}}, {"0xa": {"BTC": pos(9000)}}),
                         [("BTC", "inc", "L")])
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(9000)}}, {"0xa": {"BTC": pos(5000)}}),
                         [("BTC", "dec", "L")])

    def test_praguri_feed(self):
        # sub 250 mii $ → nimic
        self.assertEqual(self.kinds({"0xa": {}}, {"0xa": {"BTC": pos(2000)}}), [])
        # mărire mare în $ dar <10% din poziție → nimic
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(100_000)}}, {"0xa": {"BTC": pos(105_000)}}), [])

    def test_fara_miscari_false(self):
        # portofel necitit în iterația curentă → nu raportăm „închidere"
        self.assertEqual(self.kinds({"0xa": {"BTC": pos(5000)}}, {}, ok=()), [])
        # fără iterație anterioară → nu raportăm „deschidere"
        self.assertEqual(self.kinds({}, {"0xa": {"BTC": pos(5000)}}), [])

    def test_alerte(self):
        mk = lambda k, ntl, rel=1.0, a="0xa": {"a": a, "coin": "BTC", "k": k, "ntl": ntl, "rel": rel,  # noqa: E731
                                               "c": "s", "n": None, "side": "L", "pnl": 1}
        self.assertTrue(sm.alert_worthy(mk("open", 3_000_000)))
        self.assertFalse(sm.alert_worthy(mk("open", 2_999_999)))
        self.assertFalse(sm.alert_worthy(mk("inc", 9_000_000, rel=0.2)))
        self.assertFalse(sm.alert_worthy(mk("inc", 4_999_999, rel=0.5)))
        self.assertTrue(sm.alert_worthy(mk("inc", 5_000_000, rel=0.25)))
        picked, extra = sm.pick_alerts([mk("open", 3e6)], {"0xa|BTC|open": 1000}, 1000 + 3600)
        self.assertEqual(picked, [])  # dedupe 3h
        many = [mk("open", 3e6 + i, a=f"0x{i}") for i in range(11)]
        picked, extra = sm.pick_alerts(many, {}, 0)
        self.assertEqual((len(picked), extra), (8, 3))
        self.assertEqual(picked[0][1]["a"], "0x10")  # cele mai mari întâi
        msg = sm.build_message(picked, extra, 3)
        self.assertIn("provizorie", msg)
        self.assertIn("încă 3", msg)
        self.assertIn("Context, nu semnal", msg)
        self.assertIn("$3,0 mil.", msg)
        self.assertIn("1 zi de", sm.build_message(picked, 0, 1))

    def test_subcont_nou_nu_e_deschidere(self):
        # iterația trecută: doar contul principal; acum am găsit și subcontul cu un short mare
        prev = {"0xa": {"BTC": {"szi": 1.0, "mpx": 40000.0}}}
        cur = {"0xa": {"BTC": {"szi": 1.0, "mpx": 40000.0}, "ETH": {"szi": -3000.0, "mpx": 1500.0}}}
        traders = {"0xa": {"c": "s", "n": None, "pnl": 1e6}}
        self.assertEqual(sm.diff_moves(prev, cur, traders, 0, sm.comparable(["0xa"], {"0xa"})), [])
        # fără subcont nou, același lucru e o deschidere reală
        self.assertEqual(len(sm.diff_moves(prev, cur, traders, 0, sm.comparable(["0xa"], set()))), 1)

    def test_coada_alerte_30min(self):
        mk = lambda t, a: {"a": a, "coin": "BTC", "k": "open", "ntl": 4e6, "rel": 1.0, "t": t * 1000,  # noqa: E731
                           "c": "s", "n": None, "side": "L", "pnl": 1}
        now = 100_000
        # trimis acum 10 min → se adună, nu pleacă
        pend, picked, _ = sm.alert_step([], [mk(now, "0xa")], {}, now - 600, now)
        self.assertEqual((len(pend), picked), (1, []))
        # după 30 min pleacă tot ce s-a adunat
        pend, picked, _ = sm.alert_step(pend, [mk(now + 1200, "0xb")], {}, now - 600, now + 1200)
        self.assertEqual(len(picked), 2)
        # mișcările mai vechi de 90 min se aruncă
        pend, picked, _ = sm.alert_step([mk(now, "0xa")], [], {}, 0, now + 91 * 60)
        self.assertEqual((pend, picked), ([], []))


class Subconturi(unittest.TestCase):
    def setUp(self):
        self._info = sm.info

    def tearDown(self):
        sm.info = self._info

    def test_null_inseamna_fara_subconturi(self):
        sm.info = lambda body, tries=5: None  # Hyperliquid răspunde `null`
        self.assertEqual(sm.discover_subs("0xa"), [])

    def test_esec_nu_e_lista_goala(self):
        sm.info = lambda body, tries=5: sm.FAIL
        self.assertIsNone(sm.discover_subs("0xa"))
        self.assertEqual(sm.account_positions("0xa", []), (None, 0.0))

    def test_doar_subconturi_cu_bani(self):
        sm.info = lambda body, tries=5: [
            {"subAccountUser": "0xS1", "clearinghouseState": {"marginSummary": {"accountValue": "5000"}, "assetPositions": []}},
            {"subAccountUser": "0xS2", "clearinghouseState": {"marginSummary": {"accountValue": "0.3"}, "assetPositions": []}}]
        self.assertEqual(sm.discover_subs("0xa"), ["0xs1"])


class Limitator(unittest.TestCase):
    def test_asteapta_cand_depaseste(self):
        t = [0.0]
        slept = []
        lim = sm.Limiter(per_min=10, clock=lambda: t[0], sleep=lambda s: (slept.append(s), t.__setitem__(0, t[0] + s)))
        for _ in range(5):
            lim.take(2)
        self.assertEqual(slept, [])
        lim.take(2)
        self.assertTrue(slept and slept[0] >= 59)


if __name__ == "__main__":
    unittest.main()
