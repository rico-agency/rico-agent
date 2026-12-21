"""The two ways of working: Agentic workflow and Spec Driven Development."""
import json
import unittest

from support import SDD, Sandbox


class Modes(Sandbox):
    def test_agentic_has_no_spec_command(self):
        self.init(tools="2")
        self.assertFalse(self.built("claude/skills/rico-spec"))
        self.assertNotIn("Workflow mode", self.built("claude/agents/rico-dev.md")[0].read_text())

    def test_sdd_puts_specs_in_the_repository(self):
        self.init(SDD, tools="2")
        self.assertEqual(self.cfg()["team"], "_rico")
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        self.assertIn("_rico/specs/<feature>/SPEC.md", text)
        self.assertNotIn(".rico/specs", text)
        self.assertTrue(self.built("claude/skills/rico-spec/SKILL.md"))
        index = self.repo / "_rico/specs/INDEX.md"
        self.assertIn("| Feature | Spec | Status | Tickets |", index.read_text())   # the folder is there from the start
        self.assertEqual(self.git("status", "--short"), "?? _rico/\n")                 # the one thing git sees, never committed by Rico
        index.write_text("mine\n")
        self.rico("mode", "sdd", stdin="\n")
        self.rico("install", str(self.repo), "--yes")
        self.assertEqual(index.read_text(), "mine\n")                                # an existing index is never touched

    def test_sdd_puts_the_architecture_in_the_repository(self):
        self.init(tools="2")
        kept, shared = self.data / "repo/ARCHITECTURE.md", self.repo / "_rico/ARCHITECTURE.md"
        self.assertTrue(kept.exists())                                               # Agentic workflow: outside git
        kept.write_text("mine\n")
        self.rico("mode", "sdd", stdin="\n")
        self.assertEqual(shared.read_text(), "mine\n")                               # moved, not rewritten
        self.assertFalse(kept.exists())                                              # one architecture, not two
        architect = self.built("claude/agents/rico-architect.md")[0].read_text()
        self.assertIn("_rico/ARCHITECTURE.md", architect)
        self.assertNotIn(".rico/ARCHITECTURE.md", architect)
        self.assertIn(".rico/ARCHITECTURE-DRAFT.md", architect)                      # the draft stays a working file
        self.assertEqual(self.git("status", "--short"), "?? _rico/\n")
        shared.write_text("theirs\n")
        self.rico("mode", "sdd", stdin="\n")
        self.assertEqual(shared.read_text(), "theirs\n")                             # an existing file is never touched
        self.rico("mode", "agentic")
        self.assertEqual(kept.read_text(), "theirs\n")                               # back outside git, the repository file left as it is
        self.assertTrue(shared.exists())
        self.assertIn(".rico/ARCHITECTURE.md", self.built("claude/agents/rico-architect.md")[0].read_text())

    def test_two_copies_that_differ_after_a_round_trip_are_said_and_none_is_overwritten(self):
        self.init()
        kept, shared = self.data / "repo/ARCHITECTURE.md", self.repo / "_rico/ARCHITECTURE.md"
        self.rico("mode", "sdd", stdin="\n")
        self.assertNotIn("exists twice", self.rico("mode", "agentic"))                # copied back: the two are the same
        kept.write_text("changed while working in Agentic workflow\n")
        out = self.rico("mode", "sdd", stdin="\n")
        self.assertIn("ARCHITECTURE.md exists twice and the two differ", out)
        self.assertIn(f"The agents read {shared}", out)
        self.assertIn("The most recent is the other one", out)
        self.assertEqual(kept.read_text(), "changed while working in Agentic workflow\n")
        self.assertNotEqual(shared.read_text(), kept.read_text())                     # neither was overwritten
        shared.write_text(kept.read_text())
        self.assertNotIn("exists twice", self.rico("mode", "sdd", stdin="\n"))       # merged: nothing left to say

    def test_sdd_shares_the_rules_but_not_the_agents(self):
        self.init(tools="2")
        kept, shared = self.data / "repo/rules", self.repo / "_rico/rules"
        (kept / "back.md").write_text("mine\n")
        self.rico("mode", "sdd", stdin="\n")
        self.assertEqual((shared / "back.md").read_text(), "mine\n")                 # the whole folder, moved
        self.assertFalse(kept.exists())
        dev = self.built("claude/agents/rico-dev.md")[0].read_text()
        self.assertIn("_rico/rules/<zone>.md", dev)
        self.assertNotIn(".rico/rules", dev)
        for private in ("AGENTS.md", "agents", "memory", "PROJECT.md"):              # the team rules file, the agents and the rest stay outside git
            self.assertTrue((self.data / "repo" / private).exists(), private)
            self.assertFalse((self.repo / "_rico" / private).exists(), private)
        designer = self.built("claude/agents/rico-designer.md")[0].read_text()       # the design system: written straight into the team folder
        self.assertIn("`_rico/DESIGN.md`", designer)
        self.assertNotIn(".rico/DESIGN.md", designer)
        self.assertIn("_rico/DESIGN.md", self.built("claude/skills/rico-design/SKILL.md")[0].read_text())
        self.assertFalse((self.repo / "_rico/DESIGN.md").exists())                   # optional: Rico creates no empty one
        self.assertIn("`_rico/specs/<feature>/UX.md`", designer)                     # the UX of a feature lives with its spec
        self.assertIn(".rico/tickets/<KEY>/UX.md", designer)                         # the UX of a ticket stays a working file
        self.assertIn("_rico/specs/<feature>/UX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())
        self.rico("mode", "agentic")
        self.assertEqual((kept / "back.md").read_text(), "mine\n")
        self.assertIn(".rico/rules/<zone>.md", self.built("claude/agents/rico-dev.md")[0].read_text())

    def test_sdd_team_folder_can_be_chosen_but_is_always_in_the_repository(self):
        self.init(SDD, tools="2", specs="product")
        self.assertIn("product/specs/INDEX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())
        self.assertTrue((self.repo / "product/specs/INDEX.md").exists())
        for refused in ("-", "../outside", ".rico/specs"):                          # never outside git
            self.rico("mode", "sdd", stdin=refused + "\n")
            self.assertEqual(self.cfg()["team"], "_rico", refused)
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        self.assertNotIn(".rico/specs", text)
        cfg = self.cfg()
        cfg["team"] = ""                                                            # a project saved when "outside git" existed
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        self.rico("update")
        self.assertIn("_rico/specs/INDEX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())
        cfg["specs"] = "docs/specs"                                                 # a project saved when only the specs folder was chosen
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        self.rico("update")
        self.assertIn("docs/specs/INDEX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())

    def test_what_belongs_to_one_mode_is_not_built_for_the_other(self):
        marks = ("<!-- sdd", "<!-- /sdd", "<!-- agentic", "<!-- /agentic")
        self.init()                                                                  # every AI tool
        built = {p: p.read_text() for p in self.dist.rglob("*") if p.is_file()}
        for word in ("Spec Driven Development", "/rico-spec", "specs/", "`R-n`", "PRODUCT.md", "DESIGN.md", "Workflow mode", *marks):
            self.assertEqual([str(p.relative_to(self.dist)) for p, text in built.items() if word in text], [], word)
        self.rico("mode", "sdd", stdin="\n")
        built = {p: p.read_text() for p in self.dist.rglob("*") if p.is_file()}
        for word in ("dev-assistant", "I code myself", "Agentic workflow", *marks):
            self.assertEqual([str(p.relative_to(self.dist)) for p, text in built.items() if word in text], [], word)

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
        self.assertIn("_rico/specs/INDEX.md", skill.read_text())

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

    def test_every_agent_and_skill_says_what_an_id_means(self):
        self.init(tools="2")
        for f in (".claude/agents/rico-reviewer.md", ".claude/skills/rico-plan/SKILL.md"):
            self.assertIn("is never written alone in what the user reads", (self.repo / f).read_text(), f)

    def test_claude_code_writes_the_file_an_agent_could_not(self):
        self.init(tools="2")
        self.assertIn("Subagents should return findings as text", (self.repo / ".claude/agents/rico-analyst.md").read_text())
        self.assertIn("A file an agent could not write", (self.repo / ".claude/skills/rico-plan/SKILL.md").read_text())
        self.assertIn("request_directory", (self.repo / ".claude/skills/rico-build/SKILL.md").read_text())

    def test_french_adds_the_language_note(self):
        self.rico("install", str(self.repo), stdin="fr\n1\n\n2\n")
        self.assertIn("in French", self.built("claude/agents/rico-dev.md")[0].read_text())


if __name__ == "__main__":
    unittest.main(verbosity=1)
