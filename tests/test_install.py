"""Installing in a repository: links, git exclusion, update, uninstall."""
import tomllib
import unittest

from support import AGENTIC, Sandbox, TOOLS, frontmatter


class Install(Sandbox):
    def test_yes_mode_installs_and_leaves_git_clean(self):
        out = self.rico("install", str(self.repo), "--yes")
        self.assertNotIn("skipped", out)
        self.assertTrue((self.repo / ".rico").is_symlink())
        self.assertEqual(self.git("status", "--short"), "")

    def test_all_tools_every_link_resolves_inside_rico(self):
        self.init()
        links = self.links()
        self.assertGreater(len(links), 300)
        for p in links:
            self.assertTrue(p.is_symlink(), p)
            self.assertTrue(p.exists(), f"dead link {p}")
            self.assertTrue(str(p.resolve()).startswith(str(self.data.resolve())), p)
        self.assertEqual(self.git("status", "--short"), "")

    def test_every_tool_gets_something(self):
        self.init()
        installed = "\n".join(self.cfg()["installed"])
        for h, t in TOOLS.items():
            where = [d for d in ((t.get("agents") or {}).get("project"), (t.get("skills") or {}).get("project")) if d]
            self.assertTrue(any(f"/{d}/" in installed for d in where), f"nothing installed for {h}")

    def test_built_files_are_well_formed(self):
        self.init()
        mds = [p for p in self.built("**/*.md") if "/agents/" in str(p) or p.name == "SKILL.md"]
        self.assertGreater(len(mds), 100)
        for p in mds:
            fm = frontmatter(p)
            self.assertIsNotNone(fm, f"no frontmatter: {p}")
            self.assertRegex(fm, r"(?m)^description: \"", f"description not quoted: {p}")
            for line in fm.splitlines():
                self.assertRegex(line, r"^(\s+\S.*|[A-Za-z_][\w-]*:( .*)?|- .*)$", f"{p}: {line!r}")
        for p in self.built("**/*.toml"):
            tomllib.loads(p.read_text())

    def test_exclude_block_is_single_and_link_by_link(self):
        self.init(tools="2")
        text = (self.repo / ".git/info/exclude").read_text()
        self.assertEqual(text.count("# Rico"), 1)
        block = text.split("# Rico", 1)[1].split()
        self.assertIn("/.rico", block)
        self.assertNotIn("/.claude/", block)
        self.assertIn("/CLAUDE.local.md", block)  # the entry file, hidden like the links
        self.assertTrue(all("rico" in line for line in block if line != "/CLAUDE.local.md"), block)

    def test_update_is_idempotent(self):
        self.init(tools="2")
        before = self.links()
        self.assertIn("0 new links, 0 dead links", self.rico("update"))
        self.assertEqual(before, self.links())

    def test_second_init_keeps_choices_and_warns_nothing(self):
        self.init(tools="2")
        out = self.rico("install", str(self.repo), "--yes")
        self.assertNotIn("skipped", out)
        self.assertNotIn("hook not installed", out)
        self.assertEqual(self.cfg()["harnesses"], ["claude"])

    def test_versioned_tool_folder_is_respected(self):
        mine = self.repo / ".claude/agents/mine.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "user files")
        self.init(tools="2")
        self.assertEqual(self.git("status", "--short"), "")
        (self.repo / ".claude/agents/new.md").write_text("new\n")
        self.assertIn(".claude/agents/new.md", self.git("status", "--short"))  # the user's own files stay visible
        (self.repo / ".claude/agents/new.md").unlink()
        self.rico("uninstall", "repo")
        self.assertEqual(mine.read_text(), "mine\n")
        self.assertFalse((self.repo / ".rico").exists())
        self.assertFalse([p for p in (self.repo / ".claude").rglob("*") if p.is_symlink()])
        self.assertNotIn("# Rico", (self.repo / ".git/info/exclude").read_text())
        self.assertEqual(self.git("status", "--short"), "")

    def test_existing_user_file_is_never_overwritten(self):
        theirs = self.repo / ".claude/agents/rico-dev.md"
        theirs.parent.mkdir(parents=True)
        theirs.write_text("theirs\n")
        out = self.rico("install", str(self.repo), stdin=AGENTIC.format(tools="2"))
        self.assertIn("skipped", out)
        self.assertEqual(theirs.read_text(), "theirs\n")


if __name__ == "__main__":
    unittest.main(verbosity=1)
