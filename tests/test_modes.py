"""The two ways of working: Agentic workflow and Spec Driven Development."""
import unittest

from support import SDD, Sandbox


class Modes(Sandbox):
    def test_agentic_has_no_spec_command(self):
        self.init(tools="2")
        self.assertFalse(self.built("claude/skills/rico-spec"))
        self.assertNotIn("Workflow mode", self.built("claude/agents/rico-dev.md")[0].read_text())

    def test_sdd_puts_specs_in_the_repository(self):
        self.init(SDD, tools="2")
        self.assertEqual(self.cfg()["specs"], "docs/specs")
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        self.assertIn("docs/specs/<feature>/SPEC.md", text)
        self.assertNotIn(".rico/specs", text)
        self.assertTrue(self.built("claude/skills/rico-spec/SKILL.md"))
        self.assertEqual(self.git("status", "--short"), "")

    def test_sdd_spec_folder_can_be_chosen_or_kept_outside_git(self):
        self.init(SDD, tools="2", specs="product/specs")
        self.assertIn("product/specs/INDEX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())
        self.rico("mode", "sdd", stdin="-\n")
        text = self.built("claude/skills/rico-spec/SKILL.md")[0].read_text()
        self.assertIn(".rico/specs/INDEX.md", text)
        self.assertNotIn("product/specs", text)
        self.rico("mode", "sdd", stdin="../outside\n")
        self.assertEqual(self.cfg()["specs"], "docs/specs")

    def test_switching_modes_adds_and_removes_links(self):
        self.init(tools="2")
        n = len(self.links())
        self.rico("mode", "sdd", stdin="\n")
        self.assertGreater(len(self.links()), n)
        self.assertTrue((self.repo / ".claude/skills/rico-spec").exists())
        self.rico("mode", "agentic")
        self.assertEqual(len(self.links()), n)
        self.assertFalse((self.repo / ".claude/skills/rico-spec").is_symlink())

    def test_status_is_installed_in_both_modes_and_runs_no_agent(self):
        self.init(tools="2")
        skill = self.repo / ".claude/skills/rico-status/SKILL.md"
        self.assertTrue(skill.exists())
        self.assertIn("no agent", skill.read_text())
        self.rico("mode", "sdd", stdin="\n")
        self.assertIn("docs/specs/INDEX.md", skill.read_text())

    def test_sdd_agents_write_all_the_code(self):
        self.init(tools="2")
        assistant = self.repo / ".claude/agents/rico-dev-assistant.md"
        self.assertTrue(assistant.exists())
        self.rico("mode", "sdd", stdin="\n")
        self.assertFalse(assistant.is_symlink())  # no guided coding in Spec Driven Development
        self.assertIn("agents write all the code", (self.repo / ".claude/skills/rico-do/SKILL.md").read_text())
        self.assertTrue((self.repo / ".claude/agents/rico-dev.md").exists())
        self.rico("mode", "agentic")
        self.assertTrue(assistant.exists())

    def test_sdd_small_changes_skip_the_spec(self):
        self.init(tools="2")
        quick = self.repo / ".claude/skills/rico-quick/SKILL.md"
        self.assertNotIn("Small changes skip the spec", quick.read_text())      # agentic: the rule is not there
        self.rico("mode", "sdd", stdin="\n")
        for skill in ("rico-quick", "rico-plan", "rico-do", "rico-build"):
            text = (self.repo / f".claude/skills/{skill}/SKILL.md").read_text()
            self.assertIn("Small changes skip the spec", text, skill)
            self.assertIn("/rico-quick", text, skill)                           # the command keeps its installed name
        reviewer = (self.repo / ".claude/agents/rico-reviewer.md").read_text()
        self.assertIn("behavior change without a spec change", reviewer)

    def test_french_adds_the_language_note(self):
        self.rico("install", str(self.repo), stdin="fr\n1\n\n2\n")
        self.assertIn("in French", self.built("claude/agents/rico-dev.md")[0].read_text())


if __name__ == "__main__":
    unittest.main(verbosity=1)
