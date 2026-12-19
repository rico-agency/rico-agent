"""A project installed for an AI tool Rico no longer supports is told so, and what Rico put there is taken back."""
import json
import unittest

from support import Sandbox


class Retired(Sandbox):
    def test_a_tool_that_is_no_longer_supported_is_said_and_cleaned(self):
        self.init(tools="2")
        link = self.repo / ".cursor/agents/rico-dev.md"                    # what an earlier version installed for Cursor
        link.parent.mkdir(parents=True)
        link.symlink_to(self.data / "repo/dist/cursor/agents/rico-dev.md")
        rules = self.repo / ".cursor/cli.json"
        rules.write_text(json.dumps({"permissions": {"ask": ["Bash(git push)"]}}))
        path = self.data / "repo/rico.json"
        cfg = self.cfg()
        cfg["harnesses"].append("cursor")
        cfg["installed"].append(str(link))
        cfg.setdefault("guards", []).append({"tool": "cursor", "file": str(rules), "fmt": "claude", "own": False, "created": True,
                                             "rules": [{"path": ["permissions", "ask"], "items": ["Bash(git push)"]}]})
        cfg.setdefault("agents", {}).setdefault("dev", {})["cursor"] = {"model": "some-model"}
        path.write_text(json.dumps(cfg))
        for command in (["status"], ["models", "choose"], ["guard"]):       # nothing breaks before the update
            self.assertNotIn("Traceback", self.rico(*command, stdin="\n\n\n"))
        out = self.rico("update")
        self.assertNotIn("Traceback", out)
        self.assertFalse((self.repo / ".cursor").exists())                  # the link, the rules and the empty folders
        self.assertTrue((self.repo / ".claude/agents/rico-dev.md").exists())
        cfg = self.cfg()
        self.assertEqual(cfg["harnesses"], ["claude"])
        self.assertEqual(cfg["retired"], ["cursor"])
        self.assertEqual([g["tool"] for g in cfg.get("guards", [])], [g["tool"] for g in cfg.get("guards", []) if g["tool"] == "claude"])
        self.assertNotIn("no longer supported", self.rico("update"))        # said once the project is saved without it

    def test_it_is_said_with_the_tools_that_are_kept(self):
        self.init(tools="2")
        cfg = self.cfg()
        cfg["harnesses"] = ["cursor"]
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        out = self.rico("status")
        self.assertIn("cursor: no longer supported", out)
        self.assertIn("Claude Code", out)
        self.assertIn("rico tool", out)
        out = self.rico("update")
        self.assertIn("No AI tool left for this project", out)
        self.rico("tool", "claude", "--yes")
        self.assertEqual(self.cfg()["harnesses"], ["claude"])


if __name__ == "__main__":
    unittest.main()
