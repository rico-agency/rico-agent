"""`rico restore`: the project folders of a `rico backup` file come back, on a new machine or after a loss."""
import io
import json
import shutil
import tarfile
import unittest

from support import Sandbox


class Restore(Sandbox):
    def saved(self):
        self.init(tools="2")
        plan = self.data / "repo/tickets/SHOP-1/PLAN.md"
        plan.parent.mkdir(parents=True)
        plan.write_text("the plan\n")
        self.rico("backup", str(self.home / "b.tgz"))
        return plan

    def test_a_lost_project_folder_comes_back_and_is_linked_again(self):
        plan = self.saved()
        shutil.rmtree(self.data / "repo")
        out = self.rico("restore", str(self.home / "b.tgz"))
        self.assertEqual(plan.read_text(), "the plan\n")
        self.assertIn("`rico update repo`", out)
        self.rico("update", "repo")
        self.assertTrue((self.repo / ".claude/skills/rico-build/SKILL.md").exists())

    def test_a_project_already_here_is_kept_unless_you_say_yes(self):
        plan = self.saved()
        plan.write_text("newer\n")
        self.assertIn("kept as it is here", self.rico("restore", str(self.home / "b.tgz"), "--yes"))
        self.assertEqual(plan.read_text(), "newer\n")
        self.rico("restore", str(self.home / "b.tgz"), stdin="y\n")
        self.assertEqual(plan.read_text(), "the plan\n")
        aside = list(self.home.glob("rico-backup-repo-before-restore-*.tgz"))  # the one that was here, saved first
        self.assertEqual(len(aside), 1)
        with tarfile.open(aside[0]) as tar:
            self.assertEqual(tar.extractfile("repo/tickets/SHOP-1/PLAN.md").read().split(), [b"newer"])  # whatever the line ending

    def test_on_another_machine_install_takes_the_restored_folder_for_the_repository_here(self):
        self.saved()
        moved = self.home / "elsewhere/repo"
        moved.parent.mkdir()
        shutil.move(str(self.repo), str(moved))
        out = self.rico("install", str(moved), "--yes", cwd=self.home)
        self.assertIn("it is here now", out)
        cfg = self.cfg()
        self.assertEqual(cfg["repo"], str(moved.resolve()))
        self.assertTrue((moved / ".claude/skills/rico-build/SKILL.md").exists())
        self.assertTrue(cfg["installed"] and all(str(moved.resolve()) in p for p in cfg["installed"]))
        self.assertNotIn("skipped", out)

    def test_update_says_where_to_go_when_the_repository_is_not_there(self):
        self.saved()
        shutil.move(str(self.repo), str(self.home / "gone"))
        r = self.rico("update", "repo", cwd=self.home)
        self.assertIn("run `rico install`", r)

    def test_only_files_of_the_backup_folder_are_written(self):
        f = self.home / "bad.tgz"
        with tarfile.open(f, "w:gz") as tar:
            for name in ("outside.txt", ".rico/../escape.txt", ".rico/p/ok.txt"):
                info = tarfile.TarInfo(name)
                info.size = 2
                tar.addfile(info, io.BytesIO(b"x\n"))
            link = tarfile.TarInfo(".rico/p/link")
            link.type, link.linkname = tarfile.SYMTYPE, "/etc/passwd"
            tar.addfile(link)
        self.rico("restore", str(f))
        self.assertEqual(sorted(p.name for p in (self.data / "p").iterdir()), ["ok.txt"])
        self.assertFalse((self.home / "escape.txt").exists() or (self.data / "escape.txt").exists())
        (self.home / "not.tgz").write_text("hello")
        self.assertIn("not a backup file of Rico", self.rico("restore", str(self.home / "not.tgz"), cwd=self.home))


if __name__ == "__main__":
    unittest.main()
