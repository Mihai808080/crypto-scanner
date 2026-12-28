import importlib, os, sys, unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class TestTgGroupChat(unittest.TestCase):
    def _reload(self, mod_name, env):
        with mock.patch.dict(os.environ, env, clear=False):
            for k in ("TG_GROUP_CHAT_ID", "TG_CHAT_ID"):
                if k not in env:
                    os.environ.pop(k, None)
            mod = importlib.import_module(mod_name)
            return importlib.reload(mod).TG_CHAT_ID

    def test_grup_are_prioritate(self):
        for m in ("scanner", "smart_money"):
            self.assertEqual(self._reload(m, {"TG_GROUP_CHAT_ID": "-100999", "TG_CHAT_ID": "111"}), "-100999")

    def test_fallback_la_chat_id(self):
        for m in ("scanner", "smart_money"):
            self.assertEqual(self._reload(m, {"TG_CHAT_ID": "111"}), "111")

    def test_nimic_setat(self):
        for m in ("scanner", "smart_money"):
            self.assertEqual(self._reload(m, {}), "")

if __name__ == "__main__":
    unittest.main()
