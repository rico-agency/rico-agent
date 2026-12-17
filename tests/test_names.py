"""The prefix of names, and names an AI tool already uses."""
import json
import re
import unittest

from support import ROOT, Sandbox, frontmatter


class Names(Sandbox):
    def test_everything_is_named_rico(self):
        self.init(tools="2")
        for p in self.links():
            if p.name != ".rico":
                self.assertTrue(p.name.startswith("rico-"), p)
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        for name in ("plan", "do", "build", "review", "spec", "refinement", "epics", "discover", "design", "status", "quick"):
            self.assertNotRegex(text, rf"(?<![\w-])/{name}\b(?!/)", f"unprefixed /{name}")
        for agent in ("analyst", "reviewer", "po", "pm", "designer"):
            self.assertNotIn(f"`{agent}`", text)

    def test_the_prefix_is_not_a_choice(self):
        out = self.init(tools="2")
        self.assertNotIn("prefix", out.lower())  # no question, no line in the summary
        self.assertNotIn("prefix", self.cfg())
        cfg_path = self.data / "repo" / "rico.json"
        cfg = self.cfg()
        cfg["prefix"] = ""  # bare names chosen with an earlier version
        cfg_path.write_text(json.dumps(cfg))
        self.rico("update")
        self.assertNotIn("prefix", self.cfg())
        self.assertFalse(any(p.name == "reviewer.md" for p in self.links()))
        self.assertTrue(any(p.name == "rico-reviewer.md" for p in self.links()))

    def test_commands_point_to_something_that_exists(self):
        agents = {p.stem for p in (ROOT / "src/agents").glob("*.md")}
        skills = {p.name for p in (ROOT / "src/skills").iterdir() if (p / "SKILL.md").exists()}
        for p in (ROOT / "src/commands").glob("*.md"):
            fm = frontmatter(p)
            target = re.search(r"(?m)^(skill|agent): (\S+)", fm)
            self.assertIsNotNone(target, p)
            self.assertIn(target.group(2), skills if target.group(1) == "skill" else agents, p)

    def test_sources_have_the_neutral_frontmatter(self):
        for p in (ROOT / "src/agents").glob("*.md"):
            fm = frontmatter(p)
            for key in ("name", "description", "tier", "readonly"):
                self.assertRegex(fm, rf"(?m)^{key}: ", f"{p}: {key}")
            self.assertRegex(fm, rf"(?m)^name: {p.stem}$")
        for p in (ROOT / "src/skills").glob("*/SKILL.md"):
            self.assertRegex(frontmatter(p), rf"(?m)^name: {p.parent.name}$")


if __name__ == "__main__":
    unittest.main(verbosity=1)
