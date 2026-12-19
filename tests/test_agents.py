"""What is built for each agent: rights, badges, models, extensions."""
import json
import re
import unittest

from support import ROOT, Sandbox, frontmatter


class Agents(Sandbox):
    def test_claude_read_only_agents_keep_their_mcp_tools(self):
        self.init(tools="2")
        for name, locked in (("reviewer", True), ("retro", True), ("analyst", False), ("designer", False), ("dev", False)):
            fm = frontmatter(self.built(f"claude/agents/rico-{name}.md")[0])
            self.assertNotRegex(fm, r"(?m)^tools:", name)  # an allow-list would cut the MCP tools
            self.assertEqual("disallowedTools: Write, Edit, NotebookEdit" in fm, locked, name)

    def test_every_agent_has_a_badge_and_a_color(self):
        colors = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
        for p in (ROOT / "src/agents").glob("*.md"):
            fm = frontmatter(p)
            self.assertRegex(fm, r"(?m)^icon: \S+$", p)
            self.assertIn(re.search(r"(?m)^color: (\S+)$", fm).group(1), colors, p)
        self.init(tools="1,2")
        claude = self.built("claude/agents/rico-analyst.md")[0].read_text()
        self.assertIn("\ncolor: yellow\n", claude)
        self.assertIn("🐧🔍 rico-analyst", claude)
        self.assertRegex(frontmatter(self.built("opencode/agents/rico-analyst.md")[0]), r'color: "#[0-9a-f]{6}"')
        skill = self.built("claude/skills/rico-build/SKILL.md")[0].read_text()
        for name in ("rico-dev", "rico-reviewer", "rico-pm"):
            self.assertRegex(skill, rf"`🐧\S+ {name}`")

    def test_opencode_write_permissions_follow_the_sources(self):
        self.init(tools="1")
        fm = frontmatter(self.built("opencode/agents/rico-po.md")[0])
        self.assertIn('resource: "*"', fm)
        self.assertIn('resource: ".rico/discovery/**"', fm)
        self.assertNotIn("permissions:", frontmatter(self.built("opencode/agents/rico-dev.md")[0]))

    def test_project_agent_is_built_for_every_chosen_tool(self):
        self.init(tools="1,2,3")
        (self.data / "repo/agents").mkdir(exist_ok=True)
        (self.data / "repo/agents/dev-front.md").write_text(
            '---\nname: dev-front\ndescription: "Front-end code agent."\ntier: standard\nreadonly: false\n---\n\nYou code the front.\n')
        self.rico("update")
        for path in (".claude/agents/rico-dev-front.md", ".opencode/agents/rico-dev-front.md", ".codex/agents/rico-dev-front.toml"):
            self.assertTrue((self.repo / path).exists(), path)

    def test_every_agent_is_installed_whatever_an_old_choice_said(self):
        out = self.init(tools="2")
        self.assertNotIn("Which ones to install", out)  # no choice of agents: all of them
        everything = {p.stem for p in (ROOT / "src/agents").glob("*.md")}
        installed = lambda: {p.name[len("rico-"):-len(".md")] for p in (self.repo / ".claude/agents").glob("rico-*.md")}
        self.assertEqual(installed(), everything)
        path = self.data / "repo" / "rico.json"
        cfg = self.cfg()
        cfg["generic_agents"] = ["dev", "reviewer"]  # a selection saved by an earlier version
        path.write_text(json.dumps(cfg))
        self.rico("update")
        self.assertEqual(installed(), everything)
        self.assertNotIn("generic_agents", self.cfg())
        self.rico("mode", "sdd", stdin="\n")
        self.assertEqual(installed(), everything - {"dev-assistant"})  # the one agent Spec Driven Development leaves out

    def test_extension_files_are_created_and_read(self):
        self.init(tools="2")
        self.rico("extend", "reviewer")
        self.assertTrue((self.data / "repo/extensions/agents/reviewer.md").exists())
        self.assertIn(".rico/extensions/agents/reviewer.md", self.built("claude/agents/rico-reviewer.md")[0].read_text())


if __name__ == "__main__":
    unittest.main(verbosity=1)
