"""What the build adds to every agent and skill, and the way out of Spec Driven Development."""
import json
import unittest

from support import Sandbox


class Notes(Sandbox):
    def test_nothing_built_names_spec_driven_development(self):
        self.init()                                                                  # every AI tool
        built = {p: p.read_text() for p in self.dist.rglob("*") if p.is_file()}
        for word in ("Spec Driven Development", "Agentic workflow", "/rico-spec", "specs/", "`R-n`", "SPEC.md", "PRODUCT.md", "DESIGN.md", "<!-- sdd", "<!-- agentic", "<!-- /"):
            self.assertEqual([str(p.relative_to(self.dist)) for p, text in built.items() if word in text], [], word)

    def leave(self, **saved):
        """A project saved by 0.2.6 in Spec Driven Development: its architecture and rules are in the repository."""
        self.init(tools="2")
        home, team = self.data / "repo", self.repo / "_rico"
        (team / "specs/cart").mkdir(parents=True)
        (team / "specs/cart/SPEC.md").write_text("R-1\n")
        (home / "ARCHITECTURE.md").rename(team / "ARCHITECTURE.md")
        (home / "rules").rename(team / "rules")
        (team / "ARCHITECTURE.md").write_text("mine\n")
        (team / "rules/back.md").write_text("mine\n")
        cfg = dict(self.cfg(), mode="sdd", team="_rico", **saved)
        (home / "rico.json").write_text(json.dumps(cfg))
        return home, team

    def test_a_project_in_spec_driven_development_goes_on_without_it(self):
        home, team = self.leave()
        before = {p: p.read_bytes() for p in team.rglob("*") if p.is_file()}
        out = self.rico("update")
        self.assertIn("Spec Driven Development is no longer part of Rico", out)
        self.assertEqual((home / "ARCHITECTURE.md").read_text(), "mine\n")
        self.assertEqual((home / "rules/back.md").read_text(), "mine\n")
        self.assertEqual({p: p.read_bytes() for p in team.rglob("*") if p.is_file()}, before)  # the user's, specs included
        self.assertFalse({"mode", "team", "specs"} & set(self.cfg()))
        self.assertNotIn("Spec Driven", self.rico("update"))                                    # said once

    def test_two_copies_that_differ_are_said_and_none_is_overwritten(self):
        home, team = self.leave()
        (home / "ARCHITECTURE.md").write_text("other\n")
        self.assertIn("ARCHITECTURE.md exists twice and the two differ", self.rico("update"))
        self.assertEqual((home / "ARCHITECTURE.md").read_text(), "other\n")
        self.assertEqual((team / "ARCHITECTURE.md").read_text(), "mine\n")

    def test_the_review_sorts_the_files_by_risk_and_the_stops_show_it(self):
        self.init(tools="2")
        for skill in ("review", "build", "quick"):  # one name everywhere: the skills quote the section of the review
            self.assertIn('"To read yourself"', (self.repo / f".claude/skills/rico-{skill}/SKILL.md").read_text(), skill)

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
        self.rico("install", str(self.repo), stdin="fr\n\n2\n")
        self.assertIn("in French", self.built("claude/agents/rico-dev.md")[0].read_text())


if __name__ == "__main__":
    unittest.main(verbosity=1)
