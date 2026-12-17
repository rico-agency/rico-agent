"""No entry file at the root of the project: Rico writes neither CLAUDE.local.md nor AGENTS.md, and removes those of earlier versions."""
import json
import unittest

from support import Sandbox

MARK = "<!-- Rico entry file: written by `rico`, hidden from git, removed by `rico uninstall`. Do not edit: your rules go in .rico/AGENTS.md. -->"


class Entry(Sandbox):
    def test_no_entry_file_is_written(self):
        self.init(tools="1,2")
        for name in ("CLAUDE.local.md", "AGENTS.md"):
            self.assertFalse((self.repo / name).exists(), name)
            self.assertNotIn(name, (self.repo / ".git/info/exclude").read_text())
        self.assertEqual(self.git("status", "--short"), "")
        self.rico("mode", "sdd", stdin="\n")
        self.assertFalse((self.repo / "CLAUDE.local.md").exists())
        self.assertEqual(self.git("status", "--short"), "?? _rico/\n")  # only the team folder

    def test_a_file_of_the_user_is_left_alone(self):
        for name in ("AGENTS.md", "CLAUDE.local.md"):
            (self.repo / name).write_text("# My rules\n")
        out = self.init(tools="1,2")
        self.assertNotIn("already exists", out)
        self.rico("update")
        self.rico("uninstall", "repo")
        for name in ("AGENTS.md", "CLAUDE.local.md"):
            self.assertEqual((self.repo / name).read_text(), "# My rules\n")

    def test_entry_files_of_an_earlier_version_are_removed(self):
        self.init(tools="2")
        old = self.repo / "CLAUDE.local.md"
        old.write_text(MARK + "\n\n# This project uses Rico\n")
        cfg = self.cfg()
        cfg["entries"] = [str(old)]
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        exclude = self.repo / ".git/info/exclude"
        exclude.write_text(exclude.read_text().replace("# Rico\n", "# Rico\n/CLAUDE.local.md\n"))
        self.rico("update")
        self.assertFalse(old.exists())
        self.assertEqual(self.cfg()["entries"], [])
        self.assertNotIn("CLAUDE.local.md", exclude.read_text())  # a file of that name written later is no longer hidden


if __name__ == "__main__":
    unittest.main(verbosity=1)
