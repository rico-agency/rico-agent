"""The command line: version, bad input, messages."""
import os
import subprocess
import sys
import unittest

from support import AGENTIC, RICO, ROOT, Sandbox


class Cli(Sandbox):
    def run_raw(self, *args):
        env = dict(os.environ, HOME=str(self.home), RICO_HOME=str(self.data))
        return subprocess.run([sys.executable, "-B", str(RICO), *args], input="", capture_output=True, text=True, env=env, cwd=str(self.tmp))

    def test_version_and_help(self):
        self.assertRegex(self.run_raw("--version").stdout, r"^rico \d+\.\d+\.\d+\n$")
        self.assertIn(self.run_raw("--version").stdout.split()[1], (ROOT / "CHANGELOG.md").read_text())
        self.assertIn("rico install", self.run_raw("--help").stdout)

    def test_bad_input_gives_a_message_never_a_traceback(self):
        for args in (["nope"], ["uninstall"], ["uninstall", "ghost"], ["link"], ["link", "x"], ["set"], ["set", "a", "b", "c", "d"],
                     ["extend"], ["update"], ["update", "ghost"], ["mode", "sdd"], ["connect", "ghost"], ["install", str(self.tmp)]):
            r = self.run_raw(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertNotIn("Traceback", r.stderr + r.stdout, args)
            self.assertTrue((r.stderr + r.stdout).strip(), args)

    def test_docs_only_tools_are_announced(self):
        out = self.rico("install", str(self.repo), stdin=AGENTIC.format(tools="2,5"))
        self.assertRegex(out, r"Cursor.*not yet run")
        self.assertNotRegex(out, r"Claude Code[^\n]*not yet run")


class Next(Sandbox):
    def test_init_ends_by_pointing_to_the_architecture_scan(self):
        out = self.init(tools="2")
        self.assertIn("── 7. Done", out)
        self.assertRegex(out, r"Next, the architecture scan: open Claude Code in /\S+ and run /rico-init\.")
        self.assertIn("dev agents specific to your code", out)
        self.assertNotIn("Scan and project agents", out)
        fr = self.rico("install", str(self.repo), stdin="2\nfr\n" + AGENTIC.format(tools="2", specs="").split("\n", 1)[1])  # 2: change the choices
        self.assertRegex(fr, r"Ensuite, le scan d'architecture : ouvre Claude Code dans /\S+ et lance /rico-init\.")
        old = subprocess.run([sys.executable, "-B", str(RICO), "init"], capture_output=True, text=True)
        self.assertIn("`rico init` is now `rico install`", old.stdout + old.stderr)   # the old name says where to go
        self.assertNotEqual(old.returncode, 0)
        scan = subprocess.run([sys.executable, "-B", str(RICO), "scan"], capture_output=True, text=True)
        self.assertIn("Unknown command: scan", scan.stdout + scan.stderr)   # the scan belongs to the AI tool


if __name__ == "__main__":
    unittest.main(verbosity=1)
