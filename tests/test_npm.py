"""The npm package and its Node launcher."""
import json
import os
import shutil
import subprocess
import unittest

from support import ROOT, Sandbox, home_env


class Npm(Sandbox):
    def test_package_version_matches_the_cli(self):
        pkg = json.loads((ROOT / "package.json").read_text())
        out = self.rico("--version")
        self.assertEqual(out.strip(), f"rico {pkg['version']}")
        for rel in pkg["files"] + list(pkg["bin"].values()):
            self.assertTrue(list(ROOT.glob(rel)), rel)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_node_launcher_runs_rico(self):
        env = home_env(self.home, RICO_HOME=str(self.data))
        r = subprocess.run(["node", str(ROOT / "bin/rico.js"), "--version"], capture_output=True, text=True, env=env)
        self.assertRegex(r.stdout, r"^rico \d+\.\d+\.\d+")
        r = subprocess.run(["node", str(ROOT / "bin/rico.js"), "nope"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)  # the exit code of Rico comes through

    @unittest.skipUnless(shutil.which("npm"), "npm is not installed")
    def test_packed_files_are_the_tool_and_nothing_private(self):
        env = dict(os.environ, npm_config_cache=str(self.tmp / "npm-cache"), npm_config_update_notifier="false")
        r = subprocess.run([shutil.which("npm"), "pack", "--dry-run", "--json"], capture_output=True, text=True, cwd=str(ROOT), env=env)
        packed = json.loads(r.stdout)
        entry = packed[0] if isinstance(packed, list) else next(iter(packed.values()))  # a list up to npm 11, an object by package name after
        files = {f["path"] for f in entry["files"]}
        for must in ("rico", "rico_cli/cli.py", "rico_cli/core.py", "docs/commands.md", "bin/rico.js", "config/tools.json", "src/agents/dev.md", "src/skills/build/SKILL.md",
                     "templates/project/PROJECT.md", "README.md", "LICENSE", "package.json"):
            self.assertIn(must, files)
        for rel in files:
            self.assertFalse(rel.startswith(("tests/", ".github/", ".idea/", "dist/")) or rel.endswith((".DS_Store", ".pyc")), rel)

    def test_worktree_hook_survives_a_moved_install(self):
        self.init(tools="2")
        hook = (self.repo / ".git/hooks/post-checkout").read_text()
        self.assertIn("command -v rico", hook)
        self.assertIn("# Rico: link every new worktree", hook)


if __name__ == "__main__":
    unittest.main(verbosity=1)
