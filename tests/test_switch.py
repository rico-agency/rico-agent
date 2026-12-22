"""Switching: to another AI tool (backup, old links removed, new tool installed), to another provider, to another model."""
import tarfile
import unittest

from support import ANSWERS, Sandbox


class Switch(Sandbox):
    def model(self, agent, tool):
        lines = [l for l in self.built(f"{tool}/agents/rico-{agent}.md")[0].read_text().splitlines() if l.startswith("model:")]
        return lines[0] if lines else None

    def test_tool_switch_backs_up_removes_the_old_links_and_installs_the_new_tool(self):
        self.init(tools="2")                                             # Claude Code
        self.rico("model", "strong", "fable")
        self.assertTrue((self.repo / ".claude/agents/rico-dev.md").is_symlink())
        out = self.rico("tool", "opencode", "--yes")
        self.assertIn("Claude Code → OpenCode", out)
        backups = list(self.home.glob("rico-backup-repo-claude-*.tgz"))
        self.assertEqual(len(backups), 1)
        with tarfile.open(backups[0]) as tar:
            names = tar.getnames()
        self.assertIn("repo/rico.json", names)                            # the choices as they were
        self.assertFalse(any("/dist" in n for n in names))
        self.assertFalse((self.repo / ".claude").exists())                # nothing of the old tool is left
        self.assertTrue((self.repo / ".opencode/agents/rico-dev.md").exists())
        self.assertEqual(self.cfg()["harnesses"], ["opencode"])
        self.assertTrue(all(p.exists() and ".claude" not in p.parts for p in self.links()))
        self.assertEqual(self.git("status", "--short"), "")               # still hidden from git
        self.assertNotIn(".claude", (self.repo / ".git/info/exclude").read_text())
        self.assertIn("already on OpenCode", self.rico("tool", "opencode"))
        self.rico("tool", "claude", "--yes")                              # and back: the choices made for it are found again
        self.assertFalse((self.repo / ".opencode").exists())
        self.assertEqual(self.model("analyst", "claude"), "model: fable")
        self.assertEqual(self.git("status", "--short"), "")

    def test_a_file_of_the_user_in_the_old_tool_folder_is_kept(self):
        self.init(tools="2")
        mine = self.repo / ".claude/agents/mine.md"
        mine.write_text("mine\n")
        self.rico("tool", "opencode", "--yes")
        self.assertEqual(mine.read_text(), "mine\n")
        self.assertFalse((self.repo / ".claude/agents/rico-dev.md").exists())

    def test_provider_switch_reaches_every_agent(self):
        self.init(answers=ANSWERS + "claude\n", tools="1")               # OpenCode on Anthropic models
        self.rico("model", "dev", "acme/coder")
        self.assertEqual(self.model("dev", "opencode"), "model: acme/coder#medium")
        out = self.rico("provider", "gemini")
        self.assertIn("1 agents had a model of their own", out)
        self.assertEqual(self.model("analyst", "opencode"), "model: google/gemini-4-neon#medium")
        self.assertEqual(self.model("dev", "opencode"), "model: google/gemini-4-hydrogen#medium")
        self.assertEqual(self.cfg()["family"], {"opencode": ["gemini"]})
        self.assertIn("no provider named nope", self.rico("provider", "nope", "repo") + self.rico("provider", "nope"))

    def test_a_tool_with_its_own_models_has_no_provider_to_switch(self):
        self.init(tools="2")
        before = self.cfg()
        self.assertIn("its models are its own", self.rico("provider", "gpt"))
        self.assertEqual(self.cfg(), before)

    def test_model_switch_for_a_level_or_one_agent(self):
        self.init(tools="2")
        self.rico("model", "strong", "fable")
        self.assertEqual(self.model("analyst", "claude"), "model: fable")
        self.assertEqual(self.model("dev", "claude"), "model: sonnet")    # another level: untouched
        self.rico("model", "rico-dev", "opus")
        self.assertEqual(self.model("dev", "claude"), "model: opus")
        self.rico("model", "strong", "-")
        self.rico("model", "dev", "-")
        self.assertEqual(self.model("analyst", "claude"), "model: opus")
        self.assertEqual(self.model("dev", "claude"), "model: sonnet")
        self.assertNotIn("claude", self.cfg().get("tiers", {}))
        self.assertIn("neither a level", self.rico("model", "nobody", "opus"))


if __name__ == "__main__":
    unittest.main(verbosity=1)
