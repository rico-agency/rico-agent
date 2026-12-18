"""A file built by Rico and changed by hand is never lost at a rebuild."""
import unittest

from support import Sandbox


class Edits(Sandbox):
    def test_a_file_edited_by_hand_is_kept_aside_and_said(self):
        self.init(tools="2")
        skill = self.repo / ".claude/skills/rico-quick/SKILL.md"       # a link: editing it edits what Rico built
        skill.write_text(skill.read_text() + "\nMy own rule.\n")
        (self.repo / ".claude/skills/rico-quick/notes.md").write_text("mine\n")
        out = self.rico("update")
        self.assertIn("2 files of Rico were changed by hand", out)
        self.assertIn("claude/skills/rico-quick/notes.md (added)", out)
        self.assertIn("rico extend", out)
        kept = list((self.data / "repo/edited").glob("*/claude/skills/rico-quick/SKILL.md"))
        self.assertEqual(len(kept), 1)
        self.assertIn("My own rule.", kept[0].read_text())
        self.assertNotIn("My own rule.", skill.read_text())             # rebuilt from the sources

    def test_nothing_is_said_when_nothing_was_edited(self):
        self.init(tools="2")
        out = self.rico("update")
        self.assertNotIn("changed by hand", out)
        self.assertFalse((self.data / "repo/edited").exists())


if __name__ == "__main__":
    unittest.main()
