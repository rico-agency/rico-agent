"""The entry file at the root of the project (CLAUDE.local.md, AGENTS.md)."""
import unittest

from support import Sandbox


class Entry(Sandbox):
    def test_entry_file_is_written_hidden_and_removed(self):
        self.init(tools="1,2")
        for name in ("CLAUDE.local.md", "AGENTS.md"):
            f = self.repo / name
            self.assertTrue(f.is_file() and not f.is_symlink(), name)
            self.assertIn(".rico/PROJECT.md", f.read_text())
            self.assertIn("/rico-build", f.read_text())
        self.assertEqual(self.git("status", "--short"), "")
        self.assertIn("0 new links", self.rico("update"))
        self.rico("uninstall", "repo")
        self.assertFalse((self.repo / "CLAUDE.local.md").exists())
        self.assertFalse((self.repo / "AGENTS.md").exists())
        self.assertNotIn("# Rico", (self.repo / ".git/info/exclude").read_text())
        self.assertNotIn("AGENTS.md", (self.repo / ".git/info/exclude").read_text())

    def test_existing_entry_file_is_left_alone(self):
        mine = self.repo / "AGENTS.md"
        mine.write_text("# My rules\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "rules")
        out = self.init(tools="1")
        self.assertIn("AGENTS.md already exists", out)
        self.assertEqual(mine.read_text(), "# My rules\n")
        self.assertNotIn("/AGENTS.md", (self.repo / ".git/info/exclude").read_text())
        self.assertNotIn("already exists", self.rico("update"))  # said once
        self.rico("uninstall", "repo")
        self.assertEqual(mine.read_text(), "# My rules\n")

    def test_entry_file_follows_the_tools_and_the_way_of_working(self):
        self.init(tools="2")
        self.assertFalse((self.repo / "AGENTS.md").exists())  # Claude Code only: no AGENTS.md
        self.assertIn("/rico-quick", (self.repo / "CLAUDE.local.md").read_text())
        self.rico("mode", "sdd", stdin="\n")
        self.assertIn("/rico-spec", (self.repo / "CLAUDE.local.md").read_text())
        self.assertEqual(self.git("status", "--short"), "?? _rico/\n")  # only the team folder: the entry file stays outside git


if __name__ == "__main__":
    unittest.main(verbosity=1)
