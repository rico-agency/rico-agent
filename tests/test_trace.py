"""`rico trace`: the follow-up files of a ticket hold together, and the code stayed in the plan; the CLI says so."""
import subprocess
import sys
import unittest

from support import RICO, Sandbox, home_env

PLAN = """baseline_revision: {sha}

# PROJ-42: plan

| No. | Title | Zone | Criteria | Status |
|---|---|---|---|---|
| 1 | Discount from 100 | `BACK` | C-1 | to do |
| 2 | Save the order | `BACK` | C-2, C-3 | to do |

## Step 1: Discount from 100

- Files: `price.py`, `tests/` (new tests), `docs/price.md:12`
"""
TRACE = """# PROJ-42

| Item | Plan step | Code | Test | Review | Acceptance |
|---|---|---|---|---|---|
| C-1: discount of 10 % from 100 | 1 | | | | |
| C-2: the order is saved at the discounted price | 2 | | | | |
| C-3: another customer's order is refused | 2 | | | | |
| D-4: money in cents | 1, 2 | | | | |
"""
SCENARIOS = """# PROJ-42: scenarios proposed on 2026-12-24

## C-1: discount of 10 % from 100

1. **Just at the threshold**
   - Given a cart of **100.00**
   - When I check out
   - Then I pay **90.00**
   - `tests/test_price.py:8`

## C-2: the order is saved at the discounted price

2. **Saved**
   - Given a cart of **100.00**
   - When I pay
   - Then the order is saved at **90.00**

## Not covered

- C-3: needs two signed-in customers, played in acceptance testing
"""


class Trace(Sandbox):
    def setUp(self):
        super().setUp()
        self.init(tools="2")
        (self.repo / "price.py").write_text("def final(amount):\n    return amount\n")
        self.git("add", "price.py")
        self.git("commit", "-q", "-m", "price")
        self.sha = self.git("rev-parse", "HEAD").strip()
        self.ticket = self.data / "repo/tickets/PROJ-42"
        self.ticket.mkdir(parents=True)
        self.write("PLAN.md", PLAN.format(sha=self.sha))
        self.write("TRACE.md", TRACE)

    def write(self, name, text):
        (self.ticket / name).write_text(text, encoding="utf-8")

    def change(self, name, old, new):
        text = (self.ticket / name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(name, text.replace(old, new))

    def trace(self, *args):
        """`rico trace …` in the repository: (exit code, what it printed)."""
        r = subprocess.run([sys.executable, "-B", str(RICO), "trace", *args], capture_output=True, text=True,
                           env=home_env(self.home, RICO_HOME=str(self.data)), cwd=str(self.repo))
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out, out[-2000:])
        return r.returncode, out


class Check(Trace):
    def test_a_follow_up_that_holds_is_green(self):
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 0, out)
        self.assertIn("The follow-up holds: 4 item(s), each with its plan step.", out)
        self.assertIn("No SCENARIOS.md", out)

    def test_an_item_without_a_step_fails(self):
        self.change("TRACE.md", "refused | 2 |", "refused | none |")
        self.change("PLAN.md", "C-2, C-3", "C-2")
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ C-3: no plan step in TRACE.md.", out)
        self.assertIn("1 problem(s)", out)

    def test_a_step_the_plan_does_not_have_fails(self):
        self.change("TRACE.md", "refused | 2 |", "refused | 5 |")
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ C-3: TRACE.md puts it at step 5, and PLAN.md has no step 5.", out)

    def test_the_plan_and_the_table_must_name_the_same_items(self):
        self.change("PLAN.md", "C-2, C-3", "C-2, C-9")
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ C-3: TRACE.md puts it at step 2, and step 2 of PLAN.md does not cite it.", out)
        self.assertIn("✗ C-9: step 2 of PLAN.md cites it, and TRACE.md has no such item.", out)
        self.change("PLAN.md", "C-2, C-9", "C-1, C-2, C-3")
        self.assertIn("✗ C-1: step 2 of PLAN.md cites it, and TRACE.md does not put it at step 2.", self.trace("check", "PROJ-42")[1])

    def test_a_line_it_cannot_read_is_a_problem_never_a_success(self):
        self.change("TRACE.md", "| C-2: the order", "| Criterion 2: the order")
        self.change("TRACE.md", "refused | 2 |", "refused | steps 2 and 3 |")
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ TRACE.md, line 6: not a line I can read", out)
        self.assertIn('✗ C-3: its plan step is "steps 2 and 3"', out)

    def test_the_same_item_twice_fails(self):
        self.change("TRACE.md", "| D-4: money in cents | 1, 2 |", "| C-1: again | 1 |")
        self.assertIn("✗ C-1: twice in TRACE.md (line 8).", self.trace("check", "PROJ-42")[1])

    def test_each_item_has_a_scenario_or_a_reason(self):
        self.write("SCENARIOS.md", SCENARIOS)
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 0, out)
        self.assertIn("each with its plan step and its scenario or its reason.", out)  # D-4, a decision, needs none
        self.change("SCENARIOS.md", "- C-3: needs two signed-in customers, played in acceptance testing\n", "")
        self.change("SCENARIOS.md", "## C-2: the order", "## C-7: the order")
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ C-2: no scenario in SCENARIOS.md, and no line `- C-2: <reason>`", out)
        self.assertIn("✗ C-3: no scenario in SCENARIOS.md", out)
        self.assertIn("✗ C-7: SCENARIOS.md has scenarios for it, and TRACE.md has no such item.", out)

    def test_without_its_files_it_cannot_run(self):
        (self.ticket / "TRACE.md").unlink()
        code, out = self.trace("check", "PROJ-42")
        self.assertEqual(code, 2)
        self.assertIn("No TRACE.md for this ticket", out)
        self.assertEqual(self.trace("check")[0], 2)
        self.assertEqual(self.trace("check", "../x")[0], 2)

    def test_nothing_is_written(self):
        before = self.git("status", "--porcelain"), sorted(p.name for p in self.ticket.iterdir())
        self.trace("check", "PROJ-42")
        self.trace("files", "PROJ-42")
        self.assertEqual((self.git("status", "--porcelain"), sorted(p.name for p in self.ticket.iterdir())), before)


class Files(Trace):
    def test_files_the_plan_names_are_in_the_plan(self):
        (self.repo / "price.py").write_text("def final(amount):\n    return amount * 0.9\n")
        (self.repo / "tests").mkdir()
        (self.repo / "tests/test_price.py").write_text("assert True\n")  # new, under a folder the plan names
        (self.repo / "docs").mkdir()
        (self.repo / "docs/price.md").write_text("Prices.\n")  # named with a line number
        code, out = self.trace("files", "PROJ-42")
        self.assertEqual(code, 0, out)
        self.assertIn("In the plan: 3 changed file(s), each named by the plan.", out)

    def test_a_file_outside_the_plan_fails_committed_or_not(self):
        (self.repo / "config.py").write_text("FEES = 2\n")
        code, out = self.trace("files", "PROJ-42")
        self.assertEqual(code, 1)
        self.assertIn("✗ config.py: changed since the plan was validated, and no step of the plan names it.", out)
        self.git("add", "config.py")
        self.git("commit", "-q", "-m", "fees")
        self.assertEqual(self.trace("files", "PROJ-42")[0], 1)
        self.change("PLAN.md", "- Files:", "- Accepted outside the plan: `config.py` (fees asked by the user, 2026-12-24)\n- Files:")
        self.assertEqual(self.trace("files", "PROJ-42")[0], 0)

    def test_a_locked_expected_test_is_in_the_plan(self):
        (self.repo / "spec_price.py").write_text("assert True\n")
        self.git("add", "spec_price.py")
        self.git("commit", "-q", "-m", "expected tests")
        self.assertEqual(self.trace("files", "PROJ-42")[0], 1)
        self.rico("expect", "lock", "PROJ-42", "spec_price.py")
        code, out = self.trace("files", "PROJ-42")
        self.assertEqual(code, 0, out)
        self.assertIn("or locked as an expected test.", out)

    def test_without_the_revision_of_the_plan_it_cannot_run(self):
        self.change("PLAN.md", f"baseline_revision: {self.sha}\n", "")
        code, out = self.trace("files", "PROJ-42")
        self.assertEqual(code, 2)
        self.assertIn("No `baseline_revision: <sha>` in PLAN.md", out)
        self.change("PLAN.md", "# PROJ-42: plan", "baseline_revision: 0123456789abcdef\n\n# PROJ-42: plan")
        code, out = self.trace("files", "PROJ-42")
        self.assertEqual(code, 2)
        self.assertIn("git does not know the revision of PLAN.md", out)


if __name__ == "__main__":
    unittest.main(verbosity=1)
