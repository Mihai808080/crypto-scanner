"""Fiecare mesaj confirmat de Telegram lasă o linie în log, fără token, chat id sau text (30 dec. 2026)."""
import os, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import scanner  # noqa: E402
import smart_money  # noqa: E402

FAKE_TOKEN, FAKE_CHAT, TEXT = "fake-token-123", "-100fake", "continut secret al alertei"


def _resp(ok, mid=42, code=200):
    r = mock.Mock(); r.status_code = code; r.text = "{}"
    r.json.return_value = {"ok": ok, "result": {"message_id": mid}} if ok else {"ok": False}
    return r


class TestLogLivrat(unittest.TestCase):
    def _check(self, out):
        line = "\n".join(out)
        self.assertIn("livrat (message_id=42)", line)
        for secret in (FAKE_TOKEN, FAKE_CHAT, TEXT):
            self.assertNotIn(secret, line)

    def test_text(self):
        with mock.patch.object(scanner, "TG_TOKEN", FAKE_TOKEN), mock.patch.object(scanner, "TG_CHAT_ID", FAKE_CHAT), \
                mock.patch.object(scanner.requests, "post", return_value=_resp(True)), \
                self.assertLogs(scanner.log, "INFO") as cm:
            self.assertTrue(scanner.send_telegram(TEXT))
        self._check(cm.output)

    def test_foto(self):
        with mock.patch.object(scanner, "TG_TOKEN", FAKE_TOKEN), mock.patch.object(scanner, "TG_CHAT_ID", FAKE_CHAT), \
                mock.patch.object(scanner.requests, "post", return_value=_resp(True)), \
                self.assertLogs(scanner.log, "INFO") as cm:
            self.assertTrue(scanner.send_telegram_photo(b"png", TEXT))
        self._check(cm.output)

    def test_smart_money(self):
        with mock.patch.object(smart_money, "TG_TOKEN", FAKE_TOKEN), mock.patch.object(smart_money, "TG_CHAT_ID", FAKE_CHAT), \
                mock.patch.object(smart_money.requests, "post", return_value=_resp(True)), \
                self.assertLogs(smart_money.log, "INFO") as cm:
            self.assertTrue(smart_money.send_telegram(TEXT))
        self._check(cm.output)

    def test_esec_fara_linie_livrat(self):
        with mock.patch.object(scanner, "TG_TOKEN", FAKE_TOKEN), mock.patch.object(scanner, "TG_CHAT_ID", FAKE_CHAT), \
                mock.patch.object(scanner.requests, "post", return_value=_resp(False, code=400)), \
                mock.patch.object(scanner.time, "sleep"), self.assertLogs(scanner.log, "INFO") as cm:
            self.assertFalse(scanner.send_telegram(TEXT))
        self.assertNotIn("livrat", "\n".join(cm.output))


if __name__ == "__main__":
    unittest.main()
