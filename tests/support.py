"""What every test file shares: paths, the answers given to `rico install`, and a throwaway HOME with a git repository."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # the tests import rico_cli: leave no cache files in the sources


ROOT = Path(__file__).resolve().parent.parent
RICO = ROOT / "rico"
TOOLS = json.loads((ROOT / "config/tools.json").read_text())
# answers to `rico install`, in order: language, way of working, project name, [team folder in sdd], AI tools; then defaults
AGENTIC = "en\n1\n\n{tools}\n"
SDD = "en\n2\n\n{specs}\n{tools}\n"


def frontmatter(path):
    text = path.read_text()
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


def home_env(home, **more):
    """The environment with `home` as the home folder: HOME on macOS and Linux, USERPROFILE on Windows."""
    return dict(os.environ, HOME=str(home), USERPROFILE=str(home), **more)


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rico-test-")).resolve()
        self.home = self.tmp / "h"
        self.repo = self.home / "repo"
        self.repo.mkdir(parents=True)
        self.git("init", "-q")
        self.data = self.home / ".rico"
        self.dist = self.data / "repo" / "dist"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, *args):
        env = home_env(self.home, GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        return subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              capture_output=True, text=True, env=env).stdout

    def rico(self, *args, stdin="", cwd=None):
        env = home_env(self.home, RICO_HOME=str(self.data))
        r = subprocess.run([sys.executable, "-B", str(RICO), *args], input=stdin, capture_output=True, text=True,
                           env=env, cwd=str(cwd or self.repo))
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out, out[-2000:])
        return out

    def init(self, answers=AGENTIC, tools="all", specs=""):
        out = self.rico("install", str(self.repo), stdin=answers.format(tools=tools, specs=specs))
        self.assertNotIn("skipped", out)
        return out

    def cfg(self):
        return json.loads((self.data / "repo" / "rico.json").read_text())

    def links(self):
        return [Path(p) for p in self.cfg()["installed"]]

    def built(self, pattern):
        return sorted(self.dist.glob(pattern))
