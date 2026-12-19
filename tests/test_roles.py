"""An agent of the project that declares a role gets the rules of that role at each build, and a wrong one is said."""
import unittest

from support import Sandbox

HEAD = '---\nname: {name}\ndescription: "Codes the front end."\n{more}---\nYou are the dev of the front end: apps/web.\n'


class Roles(Sandbox):
    def agent(self, name, more="", text=None):
        d = self.data / "repo/agents"
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{name}.md").write_text(text if text is not None else HEAD.format(name=name, more=more))

    def built(self, name):
        return (self.repo / f".claude/agents/rico-{name}.md").read_text()

    def test_an_agent_with_a_role_gets_the_rules_of_the_role(self):
        self.init(tools="2")
        self.agent("dev-front", "role: dev\n")
        out = self.rico("update")
        text = self.built("dev-front")
        self.assertIn("You are the dev of the front end", text)                 # its own text first
        self.assertIn("Your role in the workflow: `rico-dev`", text)
        self.assertIn("Touch only the files planned by the step", text)         # then the rules of Rico's dev
        self.assertIn("Do not commit, do not push", text)
        self.assertLess(text.index("You are the dev of the front end"), text.index("Touch only the files planned"))
        self.assertIn("dev-front: is not named in PROJECT.md", out)             # the sheet does not cite it yet

    def test_an_agent_with_a_role_reads_the_rules_written_for_the_role_then_its_own(self):
        self.init(tools="2")
        self.agent("dev-front", "role: dev\n")
        self.rico("update")
        text = self.built("dev-front")
        role, own = text.index("extensions/agents/dev.md"), text.index("extensions/agents/dev-front.md")
        self.assertLess(role, own)                                               # its own rules come last: they win
        self.assertNotIn("extensions/agents/dev-front.md", self.built("dev"))    # Rico's dev is unchanged
        self.assertEqual(self.built("dev").count("the rules of your role"), 0)

    def test_a_read_only_role_makes_the_agent_read_only(self):
        self.init(tools="2")
        self.agent("review-front", "role: reviewer\nreadonly: false\n")
        self.rico("update")
        text = self.built("review-front")
        self.assertIn("disallowedTools: Write, Edit, NotebookEdit", text)
        self.assertIn("Read-only: do not modify any file", text)

    def test_what_is_wrong_is_said_and_never_stops_the_build(self):
        self.init(tools="2")
        self.agent("dev-back")                                                   # a dev of a zone, without a role
        self.agent("dev-cms", "role: developer\n")                              # a role that does not exist
        self.agent("broken", text="No header here.\n")
        self.agent("reviewer")                                                   # takes the name of one of Rico's
        out = self.rico("update")
        self.assertNotIn("Traceback", out)
        self.assertIn("Agents of the project to check", out)
        self.assertIn("dev-back: has no role: add `role: dev`", out)
        self.assertIn("dev-cms: `role: developer` is not an agent of Rico", out)
        self.assertIn("broken: has no header with a `description`: left out", out)
        self.assertIn("reviewer: replaces Rico's `reviewer`", out)
        self.assertFalse((self.repo / ".claude/agents/rico-broken.md").exists())
        self.assertNotIn("Your role in the workflow", self.built("dev-back"))

    def test_nothing_is_said_without_agents_of_the_project(self):
        self.init(tools="2")
        self.assertNotIn("Agents of the project to check", self.rico("update"))


if __name__ == "__main__":
    unittest.main()
