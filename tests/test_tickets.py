"""`rico tickets` and `rico clean`: which tickets are merged, and what is deleted only after the retro and a yes."""
import unittest

from support import Sandbox

PLAN = """baseline_revision: abc

| N° | Title | Zone | Status | Files |
|---|---|---|---|---|
| 1 | One | Z | {first} | a.py |
| 2 | Two | Z | {second} | b.py |
"""


class Tickets(Sandbox):
    def commit(self, name):
        (self.repo / name).write_text(name)
        self.git("add", name)
        self.git("commit", "-q", "-m", name)
        return self.git("rev-parse", "--short", "HEAD").strip()

    def ticket(self, key, first="to do", second="to do", retro=False):
        folder = self.data / "repo" / "tickets" / key
        folder.mkdir(parents=True)
        (folder / "PLAN.md").write_text(PLAN.format(first=first, second=second))
        (folder / "ANALYSIS.md").write_text("analysis")
        if retro:
            (folder / "RETRO.md").write_text("retro: 2026-12-21\nno lesson kept\n")
        return folder

    def setUp(self):
        super().setUp()
        self.init(tools="2")
        self.git("checkout", "-q", "-b", "main")
        first = self.commit("one.txt")
        self.git("checkout", "-q", "-b", "feature")
        second = self.commit("two.txt")
        self.git("checkout", "-q", "main")
        self.git("merge", "-q", "--no-ff", "-m", "merge", "feature")
        self.git("checkout", "-q", "-b", "other")
        third = self.commit("three.txt")
        self.git("checkout", "-q", "main")
        self.merged = self.ticket("MERGED-1", f"done ({first})", f"done ({second})", retro=True)
        self.nolog = self.ticket("MERGED-2", f"done ({first})", f"done ({second})")
        self.open = self.ticket("OPEN-1", f"done ({third})", f"done ({third})", retro=True)
        self.partial = self.ticket("PARTIAL-1", f"done ({first})")
        self.noplan = self.data / "repo" / "tickets" / "EMPTY-1"
        self.noplan.mkdir()

    def test_the_list_says_where_each_ticket_stands(self):
        out = self.rico("tickets")
        self.assertRegex(out, r"MERGED-1\s+2/2 steps, merged\s+retro done")
        self.assertRegex(out, r"MERGED-2\s+2/2 steps, merged\s+retro not done")
        self.assertRegex(out, r"OPEN-1\s+2/2 steps, not merged\s+retro done")
        self.assertRegex(out, r"PARTIAL-1\s+1/2 steps\s+retro not done")
        self.assertRegex(out, r"EMPTY-1\s+no plan")
        self.assertIn("/rico-retro <ticket>", out)  # a merged ticket has no retro yet: the list says what to do

    def test_the_list_is_in_french_too(self):
        cfg = self.data / "repo" / "rico.json"
        cfg.write_text(cfg.read_text().replace('"lang": "en"', '"lang": "fr"'))
        out = self.rico("tickets")
        self.assertRegex(out, r"MERGED-1\s+2/2 étapes, fusionné\s+rétro faite")
        self.assertRegex(out, r"EMPTY-1\s+pas de plan")

    def test_nothing_is_deleted_without_a_name(self):
        out = self.rico("clean")
        self.assertIn("Nothing is deleted without a name", out)
        self.assertTrue(self.merged.exists() and self.nolog.exists())
        self.assertIn("No ticket GHOST", self.rico("clean", "GHOST", "--yes"))

    def test_clean_merged_deletes_only_what_is_merged_and_has_its_retro(self):
        out = self.rico("clean", "--merged", "--yes")
        self.assertIn("No retro yet: MERGED-2", out)  # one ticket without retro: nothing at all is deleted
        self.assertTrue(self.merged.exists() and self.nolog.exists())
        self.nolog.joinpath("RETRO.md").write_text("retro: 2026-12-21\n")
        out = self.rico("clean", "--merged", "--yes")
        self.assertIn("Deleted: MERGED-1, MERGED-2", out)
        self.assertFalse(self.merged.exists() or self.nolog.exists())
        for kept in (self.open, self.partial, self.noplan):
            self.assertTrue(kept.exists(), kept)

    def test_a_ticket_that_is_not_merged_needs_force_and_one_without_retro_needs_its_flag(self):
        self.assertIn("Not merged: OPEN-1", self.rico("clean", "OPEN-1", "--yes"))
        self.assertTrue(self.open.exists())
        self.assertIn("Deleted: OPEN-1", self.rico("clean", "OPEN-1", "--force", "--yes"))
        self.assertIn("No retro yet: PARTIAL-1", self.rico("clean", "PARTIAL-1", "--force", "--yes"))
        self.assertIn("Deleted: PARTIAL-1", self.rico("clean", "PARTIAL-1", "--force", "--no-retro", "--yes"))
        self.assertFalse(self.partial.exists())

    def test_without_a_yes_the_question_says_no_by_default(self):
        out = self.rico("clean", "MERGED-1", stdin="\n")
        self.assertIn("This cannot be undone", out)
        self.assertIn("Nothing deleted.", out)
        self.assertTrue(self.merged.exists())
        out = self.rico("clean", "MERGED-1", stdin="y\n")
        self.assertIn("Deleted: MERGED-1", out)

    def test_only_the_ticket_folder_goes(self):
        for keep in ("memory", "pr", "qa", "rules"):
            (self.data / "repo" / keep).mkdir(exist_ok=True)
            (self.data / "repo" / keep / "x.md").write_text(keep)
        self.rico("clean", "MERGED-1", "--yes")
        for keep in ("memory", "pr", "qa", "rules"):
            self.assertTrue((self.data / "repo" / keep / "x.md").exists(), keep)
        self.assertTrue((self.data / "repo" / "tickets").is_dir())


if __name__ == "__main__":
    unittest.main(verbosity=1)
