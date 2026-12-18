"""Installing in a repository: links, git exclusion, update, uninstall."""
import subprocess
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
        installed = "\n".join(p.as_posix() for p in self.links())
        for h, t in TOOLS.items():
            where = [d for d in ((t.get("agents") or {}).get("project"), (t.get("skills") or {}).get("project")) if d]
            self.assertTrue(any(f"/{d}/" in installed for d in where), f"nothing installed for {h}")

    def test_built_files_are_well_formed(self):
        self.init()
        mds = [p for p in self.built("**/*.md") if "/agents/" in p.as_posix() or p.name == "SKILL.md"]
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
        block.remove("/.claude/settings.local.json")                     # the rules of `rico guard`, in a file Rico created
        self.assertTrue(all("rico" in line for line in block), block)  # links only: no entry file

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

    def test_install_again_offers_the_update_first(self):
        self.init(tools="2")
        link = self.links()[0]
        link.unlink()                                                    # something to repair, as after a new version
        out = self.rico("install", str(self.repo), stdin="\n")          # Enter: the default choice
        self.assertIn("already installed in this repository", out)
        self.assertIn("rebuilt, 1 new links", out)
        self.assertNotIn("── 0. Language", out)                          # no question asked again
        self.assertTrue(link.is_symlink())
        self.assertEqual(self.cfg()["harnesses"], ["claude"])

    def test_install_again_can_change_the_choices(self):
        self.init(tools="2")
        out = self.rico("install", str(self.repo), stdin="2\n" + AGENTIC.format(tools="1"))
        self.assertIn("── 0. Language", out)
        self.assertEqual(self.cfg()["harnesses"], ["opencode"])

    def shared_folder(self, name):
        """A tool folder of the repository that is a link to a folder of a dotfiles repository, with a file of the user."""
        shared = self.home / "dotfiles" / name.strip(".")
        (shared / "commands").mkdir(parents=True)
        (shared / "commands/mine.md").write_text("mine\n")
        subprocess.run(["git", "init", "-q", str(shared.parent)], check=True)
        (self.repo / name).symlink_to(shared)
        return shared

    def test_shared_folder_is_used_only_after_a_yes(self):
        shared = self.shared_folder(".claude")
        out = self.init(answers=AGENTIC, tools="2")                       # Enter everywhere: the shared folder is refused
        self.assertIn("files not installed yet", out)
        self.assertEqual(list(shared.rglob("rico-*")), [])
        out = self.rico("install", str(self.repo), stdin="\ny\n")        # again: update, then yes to the shared folder
        self.assertIn("rebuilt", out)
        self.assertTrue((shared / "agents/rico-dev.md").is_symlink())
        self.assertTrue((shared / "commands/rico-quick.md").is_symlink())
        self.assertEqual((shared / "commands/mine.md").read_text(), "mine\n")
        self.assertEqual(self.cfg()["shared"], [str(self.repo / ".claude")])
        status = subprocess.run(["git", "-C", str(shared.parent), "status", "--short", "--untracked-files=all"], capture_output=True, text=True).stdout
        self.assertEqual(status, "?? claude/commands/mine.md\n")       # Rico's links hidden from the dotfiles' git, not the user's file
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertEqual(list(shared.rglob("rico-*")), [])
        self.assertEqual((shared / "commands/mine.md").read_text(), "mine\n")
        self.assertTrue((self.repo / ".claude").is_symlink())
        self.assertNotIn("rico-", (shared.parent / ".git/info/exclude").read_text())

    def test_every_tool_with_a_shared_folder_is_offered(self):
        self.shared_folder(".claude")
        self.shared_folder(".opencode")
        out = self.init(tools="1,2")
        self.assertRegex(out, r"OpenCode: \d+ files not installed yet")
        self.assertRegex(out, r"Claude Code: \d+ files not installed yet")
        self.rico("install", str(self.repo), stdin="\ny\ny\n")
        for name in ("claude", "opencode"):
            self.assertTrue((self.home / "dotfiles" / name / "agents/rico-dev.md").is_symlink(), name)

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
