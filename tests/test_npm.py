"""The npm package and its Node launcher."""
import json
import os
import shutil
import select
import subprocess
import sys
import time
import unittest

from support import AGENTIC, RICO, ROOT, Sandbox, home_env

try:
    import pty
except ImportError:  # no pty outside macOS and Linux
    pty = None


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

    @unittest.skipIf(os.name == "nt", "a shell hook")
    def test_worktree_hook_falls_back_on_the_copy_npx_keeps(self):
        self.init(tools="2")
        hook = self.repo / ".git/hooks/post-checkout"
        hook.write_text(hook.read_text().replace(str(ROOT), str(self.home / "gone")))  # the npx cache that wrote it was emptied
        bin_ = self.home / "bin"
        bin_.mkdir()
        (bin_ / "npx").write_text(f'#!/bin/sh\necho "$@" > "{self.home}/npx-args"\n')
        (bin_ / "npx").chmod(0o755)
        tree = self.home / "tree"
        tree.mkdir()
        subprocess.run(["/bin/sh", str(hook)], cwd=str(tree), env={"PATH": f"{bin_}:/usr/bin:/bin"}, check=True)
        self.assertEqual((self.home / "npx-args").read_text().split(), ["--no", "rico-agent", "link", "repo", str(tree)])

    def test_an_older_hook_of_rico_is_brought_up_to_date(self):
        self.init(tools="2")
        hook = self.repo / ".git/hooks/post-checkout"
        hook.write_text("#!/bin/sh\n# Rico: link every new worktree\nexit 0\n")
        self.rico("update")
        self.assertIn("npx --no rico-agent", hook.read_text())
        mine = "#!/bin/sh\necho mine\n"
        hook.write_text(mine)  # a hook of the user's is never touched
        self.rico("update")
        self.assertEqual(hook.read_text(), mine)


    def rico_in_terminal(self, *args, answer="\n"):
        """Rico with a real terminal as its input, the way someone runs `rico update`: the answer is typed once the question shows."""
        master, slave = pty.openpty()
        env = home_env(self.home, RICO_HOME=str(self.data))
        proc = subprocess.Popen([sys.executable, "-B", str(RICO), *args], stdin=slave, stdout=slave, stderr=slave, env=env, cwd=str(self.repo))
        os.close(slave)
        out, deadline = "", time.time() + 60
        try:
            while time.time() < deadline:
                if select.select([master], [], [], 0.2)[0]:
                    try:
                        chunk = os.read(master, 4096)
                    except OSError:
                        break
                    if not chunk:
                        break
                    out += chunk.decode("utf-8", "replace")
                    if answer and "(y/n)" in out:
                        os.write(master, answer.encode())
                        answer = ""
                elif proc.poll() is not None:
                    break
        finally:
            proc.kill() if proc.poll() is None else None
            proc.wait()
            os.close(master)
        self.assertNotIn("Traceback", out, out[-2000:])
        return out

    @unittest.skipUnless(pty, "no pty on this system")
    def test_update_offers_the_hook_once_to_a_project_without_one(self):
        self.init(answers=AGENTIC + "\n\n\nn\n", tools="2")  # models, scope and install by default, then no to the hook
        hook = self.repo / ".git/hooks/post-checkout"
        self.assertFalse(hook.exists())
        self.assertIs(self.cfg()["hook"], False)
        self.assertNotIn("post-checkout", self.rico_in_terminal("update"))  # a no at install is kept
        cfg = self.cfg()
        cfg["hook"] = None  # a project installed before the question
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        self.rico("update")  # no terminal (a script, an agent): nothing asked, nothing written
        self.assertFalse(hook.exists())
        self.assertIsNone(self.cfg()["hook"])
        out = self.rico_in_terminal("update", answer="n\n")
        self.assertIn("post-checkout", out)
        self.assertIn("rico link repo", out)
        self.assertIs(self.cfg()["hook"], False)
        self.assertNotIn("post-checkout", self.rico_in_terminal("update"))  # asked once
        cfg = self.cfg()
        cfg["hook"] = None
        (self.data / "repo/rico.json").write_text(json.dumps(cfg))
        self.rico_in_terminal("update")  # Enter: yes
        self.assertIn("# Rico: link every new worktree", hook.read_text())
        self.assertEqual(self.cfg()["hook"], str(hook))


if __name__ == "__main__":
    unittest.main(verbosity=1)
