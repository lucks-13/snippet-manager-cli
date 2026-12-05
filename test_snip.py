import io
import json
import os
import sys
import tempfile
import unittest
import snip
from unittest.mock import patch

class TestSnippet(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.sample_file = os.path.join(self.temp_dir.name, "snippets.json")
        self.data_patcher = patch.object(snip, "data_file", self.sample_file)
        self.clip_patcher = patch.object(snip, "copy_to_clipboard", return_value = True)
        self.data_patcher.start()
        self.clip_patcher.start()
    
    def tearDown(self):
        self.clip_patcher.stop()
        self.data_patcher.stop()
        self.temp_dir.cleanup()

    def run_cli(self, argv, inputs = None):
        input_iter = iter(inputs or [])
        stdout = io.StringIO()
        with patch.object(sys, "argv", ["snip.py"] + argv), \
             patch("builtins.input", side_effect = lambda _ = "" : next(input_iter, "")), \
             patch("sys.stdout", stdout):
            snip.main()
        return stdout.getvalue()

    def test_corrupt_file(self):
        self.assertEqual(snip.load_data(), {})
        with open(self.sample_file, "w", encoding = "utf-8") as file:
            file.write("{bad json")
        out = self.run_cli(["list"])
        self.assertIn("could not be read", out.lower())
        self.assertIn("No snippets saved yet.", out)

    def test_legacy_string_migration(self):
        with open(self.sample_file, "w", encoding = "utf-8") as file:
            json.dump({"old_note" : "Plain text"}, file)
        loaded = snip.load_data()
        self.assertEqual(loaded["old_note"]["text"], "Plain text")
        self.assertEqual(loaded["old_note"]["tag"], "general")

    def test_overwrite(self):
        self.run_cli(["save", "greet", "First text"])
        out = self.run_cli(["save", "greet", "Second text"], inputs = ["n"])
        self.assertIn("Cancelled.", out)
        self.assertEqual(snip.load_data()["greet"]["text"], "First text")

    def test_e2e(self):
        backup_path = os.path.join(self.temp_dir.name, "backup.json")
        self.run_cli(["save", "git_undo", "git reset --soft HEAD~1", "--tag", "git"])
        get_out = self.run_cli(["get", "git_undo"])
        self.assertIn("git reset --soft HEAD~1", get_out)
        self.run_cli(["save", "git_undo", "git reset --hard HEAD~1", "--tag", "git"], inputs = ["y"])
        self.assertEqual(snip.load_data()["git_undo"]["text"], "git reset --hard HEAD~1")
        tag_list_out = self.run_cli(["list", "--tag", "git"])
        self.assertIn("git_undo", tag_list_out)
        search_out = self.run_cli(["search", "hard"])
        self.assertIn("git_undo", search_out)
        rename_out = self.run_cli(["rename", "git_undo", "git_undo_soft"])
        self.assertIn("Renamed snippet", rename_out)
        self.assertNotIn("git_undo", snip.load_data())
        self.assertIn("git_undo_soft", snip.load_data())
        self.run_cli(["rename", "git_undo_soft", "git_undo"])
        self.run_cli(["export", backup_path])
        self.assertTrue(os.path.exists(backup_path))
        self.run_cli(["delete", "git_undo"])
        self.assertNotIn("git_undo", snip.load_data())
        self.assertIn("No snippet found", self.run_cli(["get", "git_undo"]))
        import_out = self.run_cli(["import", backup_path])
        self.assertIn("Imported 1 snippet(s)", import_out)
        self.assertIn("git_undo", snip.load_data())

if __name__ == "__main__":
    unittest.main()
