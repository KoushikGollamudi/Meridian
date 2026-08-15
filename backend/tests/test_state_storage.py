import unittest
import tempfile
import importlib
import os
from pathlib import Path
from datetime import datetime, timezone


class StateStorageTests(unittest.TestCase):
    def test_state_persistence_and_reload(self):
        from collectors import state_storage

        with tempfile.TemporaryDirectory() as td:
            state_storage.STATE_DIR = td
            # write a small payload
            state_storage.write_json("foo.json", {"a": 1})
            data = state_storage.read_json("foo.json")
            self.assertEqual(data, {"a": 1})

            # reload module to simulate restart
            import collectors.freshness as freshness_mod
            importlib.reload(freshness_mod)

            # cleanup
            state_storage.delete("foo.json")

    def test_freshness_and_cursor_survive_reload(self):
        from collectors import state_storage

        with tempfile.TemporaryDirectory() as td:
            state_storage.STATE_DIR = td
            # Reload freshness and cursor modules to use temp dir
            import collectors.freshness as freshness_mod
            import collectors.cursor as cursor_mod
            importlib.reload(freshness_mod)
            importlib.reload(cursor_mod)

            now = datetime.now(timezone.utc)
            freshness_mod.record_success("s1", now)
            cursor_mod.set("devpost", "u1", now)

            # Simulate restart by reloading modules
            freshness2 = importlib.reload(freshness_mod)
            cursor2 = importlib.reload(cursor_mod)

            s = freshness2.get_state("s1")
            self.assertIsNotNone(s)
            self.assertEqual(s.status, "success")
            c = cursor2.get("devpost")
            self.assertIsNotNone(c)
            self.assertEqual(c.cursor_value, "u1")

    def test_corrupted_json_handled(self):
        from collectors import state_storage

        with tempfile.TemporaryDirectory() as td:
            state_storage.STATE_DIR = td
            path = Path(td) / "bad.json"
            # write invalid json
            with path.open("w") as f:
                f.write("{ this is not json")

            # read_json should return None and rename file to .corrupt
            res = state_storage.read_json("bad.json")
            self.assertIsNone(res)
            corrupt = Path(td) / "bad.json.corrupt"
            self.assertTrue(corrupt.exists())


if __name__ == "__main__":
    unittest.main()
