"""`rico expect`: the expected tests of a ticket are locked, then the CLI checks that nobody changed them."""
import subprocess
import sys

from support import RICO, Sandbox, home_env


class Locked(Sandbox):
    """A repository with a committed test file, and `rico expect` run in it."""

    def setUp(self):
        super().setUp()
        self.init(tools="2")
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


class Expect(Locked):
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
        self.expected.write_text("expect(finalPrice(200), 160);\nexpect(finalPrice(50), 50);\n")  # the test bent to fit the code
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ test/discount_test.dart changed since the lock", out)
        self.assertIn("-expect(finalPrice(200), 180);", out)
        self.assertIn("+expect(finalPrice(200), 160);", out)

    def test_a_deleted_file_fails(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        self.expected.unlink()
        code, out = self.expect("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ test/discount_test.dart is missing", out)

    def test_a_new_lock_keeps_a_dated_history(self):
        self.expect("lock", "PROJ-42", "test/discount_test.dart")
        before = self.lock.read_text().splitlines()[0].split()[0]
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
