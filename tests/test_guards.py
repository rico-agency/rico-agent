"""`rico guard`: the AI tool itself asks before a push or a pull request."""
import json
import unittest

from support import AGENTIC, Sandbox


class Guards(Sandbox):
    def settings(self):
        return json.loads((self.repo / ".claude/settings.local.json").read_text())

    def test_install_adds_the_rules_next_to_the_users_and_hides_the_file(self):
        out = self.init(tools="2")
        self.assertIn("Ask before a push", out)
        ask = self.settings()["permissions"]["ask"]
        self.assertIn("Bash(git push *)", ask)
        self.assertIn("Bash(gh pr create *)", ask)
        self.assertEqual(self.git("status", "--short"), "")              # the file Rico created is hidden from git
        self.assertIn("already asks", self.rico("guard"))                # run again: nothing to add
        self.assertEqual(self.settings()["permissions"]["ask"], ask)

    def test_the_users_rules_are_kept_and_given_back_at_uninstall(self):
        f = self.repo / ".claude/settings.local.json"
        f.parent.mkdir()
        mine = {"permissions": {"allow": ["Bash(git status)"], "ask": ["Bash(rm *)"]}, "model": "x"}
        f.write_text(json.dumps(mine))
        self.init(tools="2")
        d = self.settings()
        self.assertEqual(d["permissions"]["allow"][0], "Bash(git status)")
        self.assertEqual(d["permissions"]["ask"][0], "Bash(rm *)")
        self.assertIn("Bash(git push)", d["permissions"]["ask"])
        self.assertTrue(list((self.data / "repo/backups").glob("settings.local.json.rico-backup-*")))  # out of the repository
        self.assertEqual(list(f.parent.glob("*rico-backup*")), [])
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertEqual(self.settings(), mine)

    def test_claude_code_may_write_in_the_project_folder(self):
        out = self.init(tools="2")
        self.assertIn("Let your AI tools write in the project folder", out)
        p = self.settings()["permissions"]
        home = (self.data / "repo").resolve()
        self.assertEqual(p["additionalDirectories"], [str(home)])
        for t in ("Edit", "Write"):  # both paths a change goes through: the link in the repository, the folder it points to
            self.assertIn(f"{t}(/.rico/**)", p["allow"])
            self.assertIn(f"{t}(~/{home.relative_to(self.home.resolve()).as_posix()}/**)", p["allow"])
        self.assertEqual(self.git("status", "--short"), "")
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertFalse((self.repo / ".claude/settings.local.json").exists())

    def test_opencode_may_write_in_the_project_folder(self):
        self.init(tools="1")
        f = self.home / ".config/opencode/opencode.json"
        far = "~/" + (self.data / "repo").resolve().relative_to(self.home.resolve()).as_posix()
        rule = {"action": "external_directory", "resource": f"{far}/*", "effect": "allow"}
        self.assertIn(rule, json.loads(f.read_text())["permissions"])
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertFalse(f.exists() and rule in json.loads(f.read_text()).get("permissions", []))

    def test_opencode_before_version_2_gets_the_rule_in_its_own_format(self):
        f = self.home / ".config/opencode/opencode.json"
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({"permission": {"bash": {"rm *": "ask"}}}))
        self.init(tools="1")
        far = "~/" + (self.data / "repo").resolve().relative_to(self.home.resolve()).as_posix()
        self.assertEqual(json.loads(f.read_text())["permission"]["external_directory"], {f"{far}/**": "allow"})

    def test_opencode_already_open_to_every_folder_is_left_as_it_is(self):
        f = self.home / ".config/opencode/opencode.json"
        f.parent.mkdir(parents=True)
        f.write_text(json.dumps({"permission": {"external_directory": "allow"}}))
        out = self.init(tools="1")
        self.assertIn("OpenCode already writes in the project folder", out)
        self.assertEqual(json.loads(f.read_text())["permission"]["external_directory"], "allow")

    def test_antigravity_may_write_in_the_project_folder(self):
        self.init(tools="4")
        allow = json.loads((self.home / ".gemini/antigravity-cli/settings.json").read_text())["permissions"]["allow"]
        home = (self.data / "repo").resolve()
        self.assertEqual(allow, [f"read_file({home})", f"write_file({home})"])

    def test_codex_is_told_how_to_open_the_project_folder(self):
        out = self.init(tools="3")
        self.assertIn(f"codex --add-dir {self.data / 'repo'}", out)

    def test_the_mcp_of_the_code_host_is_guarded(self):
        (self.home / ".claude.json").write_text(json.dumps({"mcpServers": {"github": {"command": "npx", "args": ["x"]}}}))
        self.init(tools="2")
        self.assertIn("mcp__github__create_pull_request", self.settings()["permissions"]["ask"])

    def test_a_versioned_settings_file_is_left_alone(self):
        f = self.repo / ".claude/settings.local.json"
        f.parent.mkdir()
        f.write_text("{}\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "settings")
        out = self.init(tools="2")
        self.assertIn("is versioned", out)
        self.assertEqual(f.read_text(), "{}\n")

    def test_a_tool_folder_shared_with_other_projects_is_left_alone(self):
        shared = self.home / "dotfiles/claude"
        shared.mkdir(parents=True)
        (self.repo / ".claude").symlink_to(shared)
        out = self.init(tools="2")
        self.assertIn("shared with other projects", out)
        self.assertFalse((shared / "settings.local.json").exists())

    def test_switching_tool_takes_the_rules_of_the_old_one_back(self):
        self.init(tools="2")
        self.rico("tool", "opencode", "--yes")
        self.assertFalse((self.repo / ".claude").exists())
        self.assertEqual(self.cfg()["guards"], [])

    def test_a_rule_for_all_projects_needs_a_yes(self):
        cfg = self.home / ".config/opencode/opencode.json"
        cfg.parent.mkdir(parents=True)
        cfg.write_text(json.dumps({"permission": {"bash": "allow"}, "theme": "dark"}))
        self.init(tools="1,3")                                           # Enter everywhere: nothing global is written
        self.assertEqual(json.loads(cfg.read_text())["permission"]["bash"], "allow")
        self.assertFalse((self.home / ".codex/rules/rico.rules").exists())
        self.rico("guard", stdin="y\ny\n")
        bash = json.loads(cfg.read_text())["permission"]["bash"]
        self.assertEqual(list(bash)[0], "*")                             # the user's decision first, Rico's patterns after: the last match wins
        self.assertEqual(bash["git push *"], "ask")
        self.assertIn('prefix_rule(pattern=["git", "push"], decision="prompt")', (self.home / ".codex/rules/rico.rules").read_text())
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertEqual(json.loads(cfg.read_text()), {"permission": {"bash": {"*": "allow"}}, "theme": "dark"})
        self.assertFalse((self.home / ".codex/rules/rico.rules").exists())

    def test_opencode_2_gets_its_array_of_rules(self):
        self.init(tools="1")
        self.rico("guard", stdin="y\n")
        rules = json.loads((self.home / ".config/opencode/opencode.json").read_text())["permissions"]
        self.assertIn({"action": "shell", "resource": "git push *", "effect": "ask"}, rules)

    def test_a_settings_file_that_is_not_strict_json_never_stops_the_install(self):
        loose = '{\n  "mcpServers": {\n    "github": {"url": "https://example.com/mcp",},\n  },\n}\n'   # commas after the last items
        (self.home / ".claude.json").write_text(loose)
        (self.repo / ".mcp.json").write_text("not json at all, https://example.com")
        (self.home / ".cursor").mkdir()
        (self.home / ".cursor/mcp.json").write_bytes(b"\xff\xfe not text")      # not UTF-8
        (self.home / ".gemini").mkdir()
        (self.home / ".gemini/settings.json").write_text('["a list, not an object"]')
        out = self.init(tools="2")
        self.assertIn("7. Done", out)
        self.assertIn("mcp__github__create_pull_request", self.settings()["permissions"]["ask"])   # the loose file was read
        self.assertEqual((self.home / ".claude.json").read_text(), loose)                          # and left as it was

    def test_rico_does_not_write_into_a_settings_file_it_cannot_read_strictly(self):
        f = self.repo / ".claude/settings.local.json"
        f.parent.mkdir()
        f.write_text('{"permissions": {"ask": ["Bash(rm *)",],},}\n')
        out = self.init(tools="2")
        self.assertIn("Rico leaves it alone", out)
        self.assertEqual(f.read_text(), '{"permissions": {"ask": ["Bash(rm *)",],},}\n')


if __name__ == "__main__":
    unittest.main()
