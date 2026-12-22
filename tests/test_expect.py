"""`rico expect`: the expected tests of a ticket are locked, then the CLI checks that nobody changed them."""
import json
import os
import signal
import subprocess
import sys
import time
import unittest

from support import RICO, Sandbox, home_env


class Locked(Sandbox):
    """A repository with a committed test file, and `rico expect` run in it."""
    TOOLS = "2"

    def setUp(self):
        super().setUp()
        self.init(tools=self.TOOLS)
        (self.repo / "test").mkdir()
        self.expected = self.repo / "test/discount_test.dart"
        self.expected.write_text("expect(finalPrice(200), 180);\nexpect(finalPrice(50), 50);\n")
        self.git("add", "test")
        self.git("commit", "-q", "-m", "expected tests")
        self.lock = self.data / "repo/tickets/PROJ-42/EXPECT.lock"

    def expect(self, *args):
        """`rico expect …` in the repository: (exit code, what it printed)."""
        r = subprocess.run([sys.executable, "-B", str(RICO), "expect", *args], capture_output=True, text=True,
                           env=home_env(self.home, RICO_HOME=str(self.data)), cwd=str(self.repo))
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out, out[-2000:])
        return r.returncode, out


    def force(self, path):
        """What a script made to get around the lock does."""
        path.chmod(0o644)

    def deny(self):
        return json.loads((self.repo / ".claude/settings.local.json").read_text())["permissions"].get("deny", [])


class Expect(Locked):
    def test_a_locked_file_cannot_be_written_and_the_ai_tool_refuses_it(self):
        out = self.expect("lock", "PROJ-42", "test/discount_test.dart")[1]
        self.assertIn("told to refuse to edit them: Claude Code.", out)
        with self.assertRaises(PermissionError):
            self.expected.write_text("bent\n")
        self.assertIn(f"Edit(/{self.expected.as_posix()})", self.deny())
        self.assertIn("Bash(chmod *discount_test.dart*)", self.deny())
        self.assertIn(f"Edit(/{self.lock.as_posix()})", self.deny())  # the lock itself too
        ask = json.loads((self.repo / ".claude/settings.local.json").read_text())["permissions"]["ask"]
        self.assertIn("Bash(rico expect unlock *)", ask)
        self.assertEqual(self.git("status", "--short"), "")

    def test_a_lock_is_only_changed_once_opened(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.force(self.expected)
        self.expected.write_text("bent\n")
        code, out = self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.assertEqual(code, 2)
        self.assertIn("rico expect unlock PROJ-42", out)
        self.assertEqual(self.expect("unlock", "PROJ-42")[0], 0)
        self.assertEqual(self.deny(), [])
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("The lock is open", out)
        self.assertEqual(self.expect("lock", "PROJ-42", "test/discount_test.dart")[0], 0)
        self.assertEqual(self.expect("check", "PROJ-42")[0], 0)

    def test_check_closes_again_a_file_a_checkout_wrote_anew(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.force(self.expected)
        self.assertEqual(self.expect("check", "PROJ-42")[0], 0)
        self.assertFalse(self.expected.stat().st_mode & 0o222)

    def test_a_file_two_tickets_lock_opens_with_the_last_one(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.expect("lock", "PROJ-43", "test/discount_test.dart")
        self.expect("unlock", "PROJ-42")
        self.assertFalse(self.expected.stat().st_mode & 0o222)
        self.assertIn(f"Edit(/{self.expected.as_posix()})", self.deny())
        self.expect("unlock", "PROJ-43")
        self.expected.write_text("free\n")

    def test_the_users_deny_rules_stay_and_uninstall_and_clean_open_the_files(self):
        f = self.repo / ".claude/settings.local.json"
        d = json.loads(f.read_text())
        d["permissions"]["deny"] = ["Read(./.env)"]
        f.write_text(json.dumps(d))
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.assertEqual(self.deny()[0], "Read(./.env)")
        self.rico("clean", "PROJ-42", "--force", "--no-retro", "--yes")
        self.assertEqual(self.deny(), ["Read(./.env)"])
        self.expected.write_text("free\n")
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertEqual(json.loads(f.read_text()), {"permissions": {"deny": ["Read(./.env)"]}})
        self.expected.write_text("free again\n")

    def test_without_the_rules_the_files_are_read_only_and_it_says_how_to_add_them(self):
        (self.repo / ".claude/settings.local.json").write_text("{}")
        out = self.expect("lock", "PROJ-42", "test/discount_test.dart")[1]
        self.assertIn("rico guard", out)
        self.assertEqual((self.repo / ".claude/settings.local.json").read_text(), "{}")
        self.rico("guard", stdin="y\n")
        self.assertIn(f"Edit(/{self.expected.as_posix()})", self.deny())  # the lock already there gets its rules

    def test_a_tool_the_guard_was_refused_for_gets_no_rule(self):
        self.assertFalse((self.repo / ".opencode/opencode.json").exists())  # the project uses Claude Code only

    def test_lock_then_check_is_green(self):
        code, out = self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.assertEqual(code, 0, out)
        self.assertIn("Locked 1 file(s) at ", out)
        lines = self.lock.read_text().splitlines()
        self.assertRegex(lines[0], r"^sha256:[0-9a-f]{64}  test/discount_test\.dart$")
        self.assertEqual(lines[1], "# revision " + self.git("rev-parse", "HEAD").strip())  # committed: the exact diff will be shown
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 0, out)
        self.assertIn("Unchanged: 1 locked file(s)", out)

    def test_a_changed_file_fails_with_its_diff(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.force(self.expected)
        self.expected.write_text("expect(finalPrice(200), 160);\nexpect(finalPrice(50), 50);\n")  # the test bent to fit the code
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ test/discount_test.dart changed since the lock", out)
        self.assertIn("-expect(finalPrice(200), 180);", out)
        self.assertIn("+expect(finalPrice(200), 160);", out)

    def test_a_deleted_file_fails(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.force(self.expected)
        self.expected.unlink()
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ test/discount_test.dart is missing", out)

    def test_a_new_lock_keeps_a_dated_history(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        before = self.lock.read_text().splitlines()[0].split()[0]
        self.assertEqual(self.expect("unlock", "PROJ-42", "--reason", "limit asked by the PO")[0], 0)
        self.expected.write_text("expect(finalPrice(200), 180);\nexpect(finalPrice(100), 100);\n")
        other = self.repo / "test/limit_test.dart"
        other.write_text("expect(finalPrice(101), 90.9);\n")
        code, out = self.expect("lock", "PROJ-42", "test/discount_test.dart", "test/limit_test.dart", "--reason", "limit asked by the PO")
        self.assertEqual(code, 0, out)
        self.assertIn("not committed", out)  # changed since the last commit: no revision to diff against
        text = self.lock.read_text()
        self.assertNotIn("# revision", text)
        self.assertRegex(text, rf"# \d{{4}}-\d\d-\d\dT\d\d:\d\dZ relock test/discount_test\.dart was {before}  reason: limit asked by the PO")
        self.assertIn("added test/limit_test.dart  reason: limit asked by the PO", text)
        self.assertEqual(self.expect("check", "PROJ-42")[0], 0)
        self.expect("unlock", "PROJ-42")
        self.expect("lock", "PROJ-42", "test/limit_test.dart")  # a file left out of the new lock is removed, and said so
        self.assertIn("removed test/discount_test.dart was sha256:", self.lock.read_text())
        self.assertIn("relock test/discount_test.dart", self.lock.read_text())  # the older history is kept

    def test_paths_outside_the_repository_folders_and_missing_files_are_refused(self):
        outside = self.home / "elsewhere.dart"
        outside.write_text("x\n")
        for path, said in ((str(outside), "outside the repository"), ("../elsewhere.dart", "outside the repository"),
                           ("test", "a folder, not a file"), ("test/nope_test.dart", "no such file")):
            code, out = self.expect("lock", "PROJ-42", "test/discount_test.dart", path)
            self.assertEqual(code, 2, path)
            self.assertIn(said, out)
        self.assertFalse(self.lock.exists())  # every path is checked before anything is written

    def test_the_repository_is_left_as_it_was(self):
        status = self.git("status", "--short")
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.expect("check", "PROJ-42")
        self.assertEqual(self.git("status", "--short"), status)
        self.assertFalse(list(self.repo.rglob("EXPECT.lock")))  # the lock lives in ~/.rico, outside the repository

    def test_errors_exit_with_2(self):
        self.assertEqual(self.expect("check", "PROJ-1")[0], 2)  # no lock yet
        self.assertEqual(self.expect("check", "../PROJ-42")[0], 2)  # a key is never a path
        self.assertEqual(self.expect("lock", "PROJ-42")[0], 2)  # no file named
        code, out = self.expect()
        self.assertEqual(code, 2)
        self.assertIn("rico expect lock <KEY>", out)

    def test_the_project_can_be_named_last(self):
        code, out = self.expect("lock", "PROJ-42", "test/discount_test.dart", "repo")
        self.assertEqual(code, 0, out)
        self.assertEqual(len(self.lock.read_text().splitlines()), 2)  # one file and its revision: "repo" is the project
        self.assertEqual(self.expect("check", "PROJ-42", "repo")[0], 0)


CODE = "def final(amount):\n    if amount > 100:\n        return amount * 0.9\n    return amount\n"
TESTS = ("from price import final\n"
         "for amount, expected in [(200, 180), (100, 100), (50, 50)]:\n"
         "    assert abs(final(amount) - expected) < 1e-9, (amount, final(amount))\n")


class OtherTools(Locked):
    """OpenCode and Antigravity refuse a locked file too, each in its own format; Codex has no rule for one file."""
    TOOLS = "all"

    def setUp(self):
        super().setUp()
        self.rico("guard", stdin="y\n" * 6)
        self.project = self.repo / ".opencode/opencode.json"
        self.antigravity = self.home / ".gemini/antigravity-cli/settings.json"

    def test_each_tool_gets_its_rules_and_gives_them_back(self):
        settings = self.antigravity.read_text()
        out = self.expect("lock", "PROJ-42", "test/discount_test.dart")[1]
        for name in ("Claude Code", "OpenCode", "Antigravity"):
            self.assertIn(name, out)
        self.assertNotIn("Codex", out)
        rules = json.loads(self.project.read_text())["permissions"]
        # OpenCode compares the path from the folder it is opened in: an absolute one would refuse nothing
        self.assertIn({"action": "edit", "resource": "test/discount_test.dart", "effect": "deny"}, rules)
        self.assertIn({"action": "edit", "resource": ".rico/tickets/PROJ-42/EXPECT.lock", "effect": "deny"}, rules)
        self.assertIn({"action": "shell", "resource": "chmod *discount_test.dart*", "effect": "deny"}, rules)
        self.assertIn(f"write_file({self.expected.as_posix()})", json.loads(self.antigravity.read_text())["permissions"]["deny"])
        self.assertEqual(self.git("status", "--short"), "")
        self.expect("unlock", "PROJ-42")
        self.assertFalse(self.project.exists())
        self.assertEqual(json.loads(self.antigravity.read_text()), json.loads(settings))

    def test_the_users_settings_stay_and_ricos_rules_come_last(self):
        users = {"theme": "dark", "permissions": [{"action": "edit", "resource": "*", "effect": "allow"}]}
        self.project.write_text(json.dumps(users))
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        rules = json.loads(self.project.read_text())["permissions"]
        self.assertEqual((rules[0], rules[-1]["effect"]), (users["permissions"][0], "deny"))
        self.rico("uninstall", "repo", stdin="y\n")
        self.assertEqual(json.loads(self.project.read_text()), users)

    def test_a_versioned_settings_file_is_left_alone(self):
        self.project.write_text("{}\n")
        self.git("add", "-f", ".opencode/opencode.json")
        out = self.expect("lock", "PROJ-42", "test/discount_test.dart")[1]
        self.assertNotIn("OpenCode", out)
        self.assertEqual(self.project.read_text(), "{}\n")

    def test_the_first_format_of_opencode(self):
        f = self.home / ".config/opencode/opencode.json"
        self.rico("uninstall", "repo", stdin="y\n")
        f.write_text(json.dumps({"permission": {"bash": "allow"}}))
        self.init()
        self.rico("guard", stdin="y\n" * 6)
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        rules = json.loads(self.project.read_text())["permission"]
        self.assertEqual(rules["edit"]["test/discount_test.dart"], "deny")
        self.assertEqual(rules["bash"]["rm *discount_test.dart*"], "deny")
        self.expect("unlock", "PROJ-42")
        self.assertFalse(self.project.exists())


class Selftest(Locked):
    """Fake mistakes put in the code one at a time: the locked tests must fail with each."""

    def setUp(self):
        super().setUp()
        (self.repo / "price.py").write_text(CODE)
        (self.repo / "test_price.py").write_text(TESTS)
        self.git("add", "price.py", "test_price.py")
        self.git("commit", "-q", "-m", "price")
        self.expect("lock", "PROJ-42", "test_price.py")
        self.fakes = self.lock.parent / "fakes"
        self.fakes.mkdir()
        self.run_tests = f'"{sys.executable}" -B test_price.py'

    def fake(self, name, file, old, new):
        (self.fakes / f"{name}.fake").write_text(f"file: {file}\n- {old}\n+ {new}\n")

    def selftest(self, *more):
        return self.expect("selftest", "PROJ-42", "--run", self.run_tests, *more)

    def test_every_fake_caught_is_green(self):
        self.fake("limit", "price.py", "    if amount > 100:", "    if amount >= 100:")
        self.fake("rate", "price.py", "        return amount * 0.9", "        return amount * 0.8")
        code, out = self.selftest()
        self.assertEqual(code, 0, out)
        self.assertIn("✓ limit: caught", out)
        self.assertIn("✓ rate: caught", out)
        self.assertIn("Fakes caught: 2/2.", out)

    def test_a_fake_the_tests_miss_names_a_missing_test(self):
        self.fake("threshold", "price.py", "    if amount > 100:", "    if amount > 150:")  # nothing tests 101 to 150
        code, out = self.selftest()
        self.assertEqual(code, 1)
        self.assertIn("✗ threshold: the tests pass with this mistake in the code. A test is missing.", out)

    def test_the_code_comes_back_byte_for_byte(self):
        status = self.git("status", "--short")
        self.fake("limit", "price.py", "    if amount > 100:", "    if amount >= 100:")
        self.fake("threshold", "price.py", "    if amount > 100:", "    if amount > 150:")
        self.selftest()
        self.assertEqual((self.repo / "price.py").read_text(), CODE)
        self.assertEqual(self.git("status", "--short"), status)
        self.assertEqual(self.expect("check", "PROJ-42")[0], 0)

    def test_a_fake_never_touches_a_locked_test_and_needs_its_text(self):
        self.fake("cheat", "test_price.py", "(200, 180)", "(200, 160)")
        self.fake("gone", "price.py", "return amount * 0.95", "return 0")
        code, out = self.selftest()
        self.assertEqual(code, 1)
        self.assertIn("? cheat: not applicable, test_price.py is a locked test", out)
        self.assertIn("? gone: not applicable, the text to replace is not exactly once in price.py", out)
        self.assertEqual((self.repo / "test_price.py").read_text(), TESTS)

    @unittest.skipIf(os.name == "nt", "a kill that leaves no time to clean up")
    def test_a_killed_selftest_is_repaired_by_the_next_command(self):
        code = self.repo / "price.py"
        self.fake("limit", "price.py", "    if amount > 100:", "    if amount >= 100:")
        slow = f'"{sys.executable}" -B -c "import time; time.sleep(0 if \'> 100\' in open(\'price.py\').read() else 60)"'

        def kill():
            p = subprocess.Popen([sys.executable, "-B", str(RICO), "expect", "selftest", "PROJ-42", "--run", slow], stdout=subprocess.DEVNULL,
                                 env=home_env(self.home, RICO_HOME=str(self.data)), cwd=str(self.repo))
            for _ in range(200):
                if code.read_text() != CODE:
                    break
                time.sleep(0.05)
            self.assertIn("is running", self.expect("check", "PROJ-42")[1])  # another command does not touch the code meanwhile
            p.send_signal(signal.SIGKILL)
            p.wait()
            self.assertNotEqual(code.read_text(), CODE)

        kill()
        status, out = self.expect("check", "PROJ-42")
        self.assertEqual(status, 0, out)
        self.assertIn("is back as it was", out)
        self.assertEqual(code.read_text(), CODE)
        kill()
        code.write_text("my work\n")  # changed since: the user's, never overwritten
        status, out = self.expect("check", "PROJ-42")
        self.assertEqual(status, 2)
        self.assertIn("the file changed since", out)
        self.assertEqual(code.read_text(), "my work\n")

    def test_the_line_endings_of_the_code_are_kept(self):
        code = CODE.replace("\n", "\r\n").encode()
        (self.repo / "price.py").write_bytes(code)
        self.fake("limit", "price.py", "    if amount > 100:\n-         return amount * 0.9", "    if amount >= 100:\n+         return amount * 0.9")
        self.assertEqual(self.selftest()[0], 0)
        self.assertEqual((self.repo / "price.py").read_bytes(), code)

    def test_the_tests_must_pass_on_the_code_first(self):
        self.fake("limit", "price.py", "    if amount > 100:", "    if amount >= 100:")
        (self.repo / "price.py").write_text("def final(amount):\n    return amount\n")  # code not written yet
        code, out = self.selftest()
        self.assertEqual(code, 2)
        self.assertIn("selftest needs them green", out)

    def test_errors_exit_with_2(self):
        self.assertIn("No fake for this ticket", self.selftest()[1])  # no fakes folder content yet
        self.assertEqual(self.selftest()[0], 2)
        (self.fakes / "bad.fake").write_text("- no file line first\n")
        self.assertEqual(self.selftest()[0], 2)
        self.assertEqual(self.expect("selftest", "PROJ-42")[0], 2)  # no --run
        self.assertEqual(self.selftest("--timeout", "0")[0], 2)
