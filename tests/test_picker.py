"""The list with checkboxes of `rico install`, driven through a real terminal (a pty)."""
import json
import os
import select
import subprocess
import sys
import time
import unittest

from support import ROOT

try:
    import pty
except ImportError:  # no pty outside macOS and Linux
    pty = None

SCRIPT = """
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, {root!r})
from rico_cli import core
from rico_cli.ui import choose
core.LANG = {lang!r}
options = [("opencode", "OpenCode"), ("claude", "Claude Code"), ("codex", "Codex"), ("cursor", "Cursor")][:{count}]
print("RESULT=" + ",".join(choose("Which AI tool do you use (OpenCode, Claude Code…)?", options, {defaults!r}, multi={multi!r})))
"""
MODELS_SCRIPT = """
import json, sys
sys.dont_write_bytecode = True
sys.path.insert(0, {root!r})
from rico_cli import core
from rico_cli.commands import ask_models
from rico_cli.sources import sources
core.LANG = {lang!r}
agents = {{k: v for k, v in sources(core.RICO / "src")[0].items() if k in ("analyst", "architect", "dev")}}
cfg = {{"harnesses": ["claude"]}}
ask_models(cfg, agents, "generic agents")
print("RESULT=" + json.dumps(cfg["agents"], separators=(",", ":")))
"""
UP, DOWN, ENTER = "\x1b[A", "\x1b[B", "\r"


@unittest.skipUnless(pty, "no pty on this system")
class Picker(unittest.TestCase):
    def run_keys(self, keys, defaults=("claude",), multi=True, lang="en", count=4, lines=24, script=SCRIPT):
        master, slave = pty.openpty()
        code = script.format(root=str(ROOT), lang=lang, defaults=list(defaults), multi=multi, count=count)
        env = dict(os.environ, TERM="xterm", LINES=str(lines), COLUMNS="100")
        proc = subprocess.Popen([sys.executable, "-B", "-c", code], stdin=slave, stdout=slave, stderr=slave, env=env, close_fds=True)
        os.close(slave)
        out, pending, deadline = "", list(keys), time.time() + 20
        try:
            while time.time() < deadline:
                ready, _, _ = select.select([master], [], [], 0.2)
                if ready:
                    try:
                        chunk = os.read(master, 4096)
                    except OSError:  # the program closed the terminal
                        break
                    if not chunk:
                        break
                    out += chunk.decode("utf-8", "replace")
                elif proc.poll() is not None:
                    break
                elif pending and ("Enter" in out or "Entrée" in out):
                    os.write(master, pending.pop(0).encode())  # one key at a time, once the list is drawn
        finally:
            proc.kill() if proc.poll() is None else None
            proc.wait()
            os.close(master)
        self.assertNotIn("Traceback", out, out[-1500:])
        self.assertIn("RESULT=", out, out[-1500:])
        result = out.rsplit("RESULT=", 1)[1].split()[0]
        return out, json.loads(result) if result.startswith("{") else result.split(",")

    def test_models_are_a_table_and_only_checked_agents_change(self):
        out, agents = self.run_keys([ENTER], script=MODELS_SCRIPT)          # nothing checked: all kept
        self.assertRegex(out, r"Agent +Model +Effort")
        self.assertRegex(out, r"\[ \] analyst +opus +medium")
        self.assertIn("✓ all kept", out)
        self.assertEqual(agents["architect"]["claude"], {"model": "opus", "effort": "medium"})
        # check architect, then sonnet in the list of models, then high in the list of efforts
        out, agents = self.run_keys([DOWN, " ", ENTER, DOWN, ENTER, DOWN, ENTER], script=MODELS_SCRIPT)
        self.assertIn("opus  (recommended)", out)
        self.assertEqual(agents["architect"]["claude"], {"model": "sonnet", "effort": "high"})
        self.assertEqual(agents["analyst"]["claude"], {"model": "opus", "effort": "medium"})
        self.assertRegex(out, r"→ architect +sonnet +high")

    def test_opencode_asks_the_family_then_each_level(self):
        script = MODELS_SCRIPT.replace('["claude"]', '["opencode"]')
        # the cursor starts on "the model of your session", the last of ten lines: five up is DeepSeek
        keys = [UP] * 5 + [ENTER, ENTER, UP, ENTER, ENTER]   # provider; strong kept; standard: the model above; table kept
        out, agents = self.run_keys(keys, script=script)
        self.assertIn("Which models behind OpenCode?", out)
        for family in ("Claude (Anthropic)", "DeepSeek", "Mistral", "GitHub Copilot", "OpenRouter"):
            self.assertIn(family, out)
        self.assertIn("✓ DeepSeek", out)
        self.assertRegex(out, r"analyst +deepseek/deepseek-v4-pro +medium")
        self.assertRegex(out, r"dev +deepseek/deepseek-v4-pro")  # the level was changed in its list
        self.assertNotIn("model", agents["dev"]["opencode"])  # follows its level
        self.assertIn("( ) Claude (Anthropic)", out)             # one maker: round marks, no checkbox
        self.assertNotIn("[ ] Claude (Anthropic)", out)
        out, _ = self.run_keys([ENTER, ENTER], script=script)    # Enter: the model of the session
        self.assertIn("✓ the model of your session", out)
        self.assertIn("rico models choose", out)
        self.assertRegex(out, r"analyst +\(session\)")

    def test_copilot_is_a_single_choice_too(self):
        script = MODELS_SCRIPT.replace('["claude"]', '["copilot"]')
        # the cursor starts on "the model of your session", the last of five lines: three up is GPT
        out, agents = self.run_keys([UP, UP, UP, ENTER, ENTER, ENTER, ENTER], script=script)
        self.assertIn("( ) Claude", out)
        self.assertNotIn("[ ] Claude", out)
        self.assertNotIn("Check one or several", out)
        self.assertIn("✓ GPT", out)
        self.assertRegex(out, r"analyst +gpt-6.3-astra")

    def test_another_model_can_be_typed(self):
        # check analyst, go to "another model…" (after opus, sonnet, haiku), type a name, keep the effort
        out, agents = self.run_keys([" ", ENTER, DOWN, DOWN, DOWN, ENTER, "opus-next\n", ENTER], script=MODELS_SCRIPT)
        self.assertEqual(agents["analyst"]["claude"], {"model": "opus-next", "effort": "medium"})
        self.assertIn("is not in the known list", out)

    def test_defaults_are_checked_and_enter_keeps_them(self):
        out, kept = self.run_keys([ENTER], defaults=("claude", "codex"))
        self.assertEqual(kept, ["claude", "codex"])
        self.assertIn("[x] Claude Code", out)
        self.assertIn("[ ] OpenCode", out)
        self.assertIn("✓ Claude Code, Codex", out)  # the list is replaced by what was kept

    def test_space_checks_and_unchecks(self):
        _, kept = self.run_keys([UP, " ", ENTER])               # go up to OpenCode, check it
        self.assertEqual(kept, ["opencode", "claude"])
        _, kept = self.run_keys([" ", DOWN, " ", ENTER])        # uncheck Claude Code, check Codex
        self.assertEqual(kept, ["codex"])

    def test_a_checks_everything_and_an_empty_choice_is_refused(self):
        _, kept = self.run_keys(["a", ENTER])
        self.assertEqual(kept, ["opencode", "claude", "codex", "cursor"])
        out, kept = self.run_keys([" ", ENTER, " ", ENTER])     # nothing checked: Enter is refused, then check again
        self.assertIn("check at least one", out)
        self.assertEqual(kept, ["claude"])

    def test_single_choice_takes_the_line_under_the_cursor(self):
        out, kept = self.run_keys([DOWN, ENTER], multi=False)
        self.assertEqual(kept, ["codex"])
        self.assertIn("(•)", out)

    def test_short_and_long_lists(self):
        _, kept = self.run_keys([DOWN, ENTER], defaults=("opencode",), multi=False, count=2)   # two lines only
        self.assertEqual(kept, ["claude"])
        _, kept = self.run_keys([DOWN, DOWN, " ", ENTER], lines=6)                            # more lines than the screen shows
        self.assertEqual(kept, ["claude", "cursor"])

    def test_the_hint_is_translated(self):
        out, _ = self.run_keys([ENTER], lang="fr")
        self.assertIn("Espace cocher ou décocher", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
