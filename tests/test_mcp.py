"""MCP servers: finding the existing ones and adding one."""
import importlib
import json
import os
import sys
import tomllib
import unittest

from support import ROOT, Sandbox, TOOLS


class Mcp(Sandbox):
    def load(self):
        os.environ.update(HOME=str(self.home), USERPROFILE=str(self.home), RICO_HOME=str(self.data))
        for name in [n for n in sys.modules if n == "rico_cli" or n.startswith("rico_cli.")]:
            del sys.modules[name]  # paths are read at import: load the package again under this HOME
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        return importlib.import_module("rico_cli.integrations")

    def setUp(self):
        super().setUp()
        self._env = {k: os.environ.get(k) for k in ("HOME", "USERPROFILE", "RICO_HOME")}
        for rel, text in {
            ".config/goose/config.yaml": 'GOOSE_MODEL: x\nextensions:\n  jira:\n    type: streamable_http\n    uri: "https://a/mcp"\nother: 1\n',
            ".config/kilo/kilo.jsonc": '// mine\n{"mcp": {"gitlab": {"type": "remote", "url": "https://gl/mcp"}}}\n',
            ".config/zed/settings.json": '{"theme": "x", "context_servers": {"figma": {"url": "https://f/mcp"}}}\n',
            ".vibe/config.toml": 'x = 1\n[[mcp_servers]]\nname = "linear"\ntransport = "streamable-http"\nurl = "https://l/mcp"\n',
            ".config/crush/crush.json": '{"mcp": {"notion": {"type": "http", "url": "https://n/mcp"}}}\n',
        }.items():
            p = self.home / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        self.m = self.load()

    def tearDown(self):
        for k, v in self._env.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        super().tearDown()

    def found(self):
        return {(h, n) for h, n, _, _ in self.m.existing_mcps(self.repo)}

    def test_existing_servers_are_found(self):
        self.assertEqual(self.found(), {("goose", "jira"), ("kilo", "gitlab"), ("zed", "figma"), ("vibe", "linear"), ("crush", "notion")})

    def test_add_writes_a_valid_file_with_a_backup(self):
        for h, rel in (("goose", ".config/goose/config.yaml"), ("vibe", ".vibe/config.toml"), ("zed", ".config/zed/settings.json")):
            self.assertEqual(self.m.add_mcp(h, "demo", {"url": "https://d/mcp"}), "ok", h)
            self.assertIn((h, "demo"), self.found())
            self.assertTrue(list((self.home / rel).parent.glob("*.rico-backup-*")), h)
        tomllib.loads((self.home / ".vibe/config.toml").read_text())
        self.assertEqual(json.loads((self.home / ".config/zed/settings.json").read_text())["theme"], "x")
        self.assertIn("other: 1", (self.home / ".config/goose/config.yaml").read_text())

    def test_commented_or_unknown_formats_are_left_alone(self):
        before = (self.home / ".config/kilo/kilo.jsonc").read_text()
        self.assertNotEqual(self.m.add_mcp("kilo", "demo", {"url": "https://d/mcp"}), "ok")
        self.assertEqual((self.home / ".config/kilo/kilo.jsonc").read_text(), before)
        self.assertNotEqual(self.m.add_mcp("crush", "demo", {"url": "https://d/mcp"}), "ok")

    def test_every_remote_template_carries_the_url(self):
        for h, t in TOOLS.items():
            remote = (t.get("mcp") or {}).get("remote")
            if remote:
                self.assertIn("$URL", remote.values(), h)


if __name__ == "__main__":
    unittest.main(verbosity=1)
