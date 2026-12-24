"""`rico trace`: check that the follow-up files of a ticket hold together, then that the code stayed in the plan.

The agents write `.rico/tickets/<KEY>/TRACE.md` (one line per item `C-n`), `PLAN.md` (the steps) and `SCENARIOS.md`
(the scenarios of the expected tests). `check` reads the three and compares them: each item has a step that exists, the
plan and the table name the same items, each item has a scenario or a reason. `files` compares the files changed since
the plan was validated with the files the plan names. Nothing is written and no agent is asked: like `rico expect
check`, the CLI decides. A line it cannot read is a problem, never a success.
"""
import re

from . import expect
from .ui import say

ITEM = re.compile(r"C-\d+")
LINE = re.compile(r"[CD]-\d+")  # a decision `D-n` the ticket must respect may have its line: a step, no scenario
STEPS = re.compile(r"\d+(\s*,\s*\d+)*\Z")
RULE = re.compile(r":?-{2,}:?\Z")
NAMED = re.compile(r"`([^`\n]+)`")
HEADING = re.compile(r"\s{0,3}#{2,6}\s+\W*(C-\d+)\b")
BULLET = re.compile(r"\s*[-*]\s+\W*(C-\d+)\b")
BASELINE = re.compile(r"baseline_revision:\s*`?([0-9a-fA-F]{7,64})`?\s*\Z")


def folder(project, key):
    """The folder of the ticket, with its key checked the way `rico expect` checks it."""
    return expect.lock_file(project, key).parent


def read(path):
    """The lines of a follow-up file; code 2 when it is missing, since nothing can be checked without it."""
    if not path.is_file():
        expect.fail(f"No {path.name} for this ticket: {path}. The plan writes it.")
    return path.read_text(encoding="utf-8", errors="replace").splitlines()


def tables(lines):
    """Each table of a markdown file: its rows (line number, cells), header and rule line left out."""
    found, rows = [], []
    for n, line in enumerate(list(lines) + [""], 1):
        text = line.strip()
        if text.startswith("|"):
            rows.append((n, [c.strip() for c in text.strip("|").split("|")]))
            continue
        if rows:
            rule = next((i for i, (_, cells) in enumerate(rows) if all(RULE.match(c) for c in cells)), None)
            found.append(rows[rule + 1:] if rule is not None else rows)
        rows = []
    return found


def items(lines):
    """TRACE.md: {item: steps, or None when it has none}, and what could not be read. An item is `C-n`, or `D-n`."""
    found, problems = {}, []
    for n, cells in (row for table in tables(lines) for row in table):
        m = LINE.match(cells[0].strip("*` "))
        if not m or len(cells) < 2:
            problems.append(f"TRACE.md, line {n}: not a line I can read (expected `| C-n … | step |`)")
            continue
        item, step = m.group(), cells[1].strip("*` ")
        if item in found:
            problems.append(f"{item}: twice in TRACE.md (line {n}). One line per item.")
        elif step.lower() in ("", "none", "-", "—"):
            found[item] = None
        elif STEPS.match(step):
            found[item] = [int(s) for s in re.split(r"\s*,\s*", step)]
        else:
            found[item] = []
            problems.append(f"{item}: its plan step is \"{step}\" (TRACE.md, line {n}). Write step numbers separated by commas, or `none`.")
    return found, problems


def steps(lines):
    """PLAN.md: {step number: the items its row cites}, from the first table whose rows start with a number."""
    for table in tables(lines):
        rows = {int(cells[0].strip("*` ")): set(ITEM.findall(" ".join(cells))) for _, cells in table if cells[0].strip("*` ").isdigit()}
        if rows:
            return rows
    return {}


def check(folder):
    """Compare TRACE.md, PLAN.md and SCENARIOS.md; return the number of problems."""
    found, problems = items(read(folder / "TRACE.md"))
    plan = steps(read(folder / "PLAN.md"))
    if not any(item[0] == "C" for item in found):
        problems.append("TRACE.md: no item `C-n` in it.")
    if not plan:
        problems.append("PLAN.md: no table of steps I can read (a table whose lines start with the step number).")
    cited = any(plan.values())  # a plan that names the items of its steps is compared both ways
    for item, where in found.items():
        if where is None:
            problems.append(f"{item}: no plan step in TRACE.md. An item without a step is not built.")
        for step in where or []:
            if plan and step not in plan:
                problems.append(f"{item}: TRACE.md puts it at step {step}, and PLAN.md has no step {step}.")
            elif cited and item[0] == "C" and item not in plan.get(step, ()):
                problems.append(f"{item}: TRACE.md puts it at step {step}, and step {step} of PLAN.md does not cite it.")
    for step, names in sorted(plan.items()):
        for item in sorted(names, key=number):
            if item not in found:
                problems.append(f"{item}: step {step} of PLAN.md cites it, and TRACE.md has no such item.")
            elif found[item] is not None and step not in found[item]:
                problems.append(f"{item}: step {step} of PLAN.md cites it, and TRACE.md does not put it at step {step}.")
    scenarios = folder / "SCENARIOS.md"
    if scenarios.is_file():
        lines = scenarios.read_text(encoding="utf-8", errors="replace").splitlines()
        tested = {m.group(1) for m in map(HEADING.match, lines) if m}
        left = {m.group(1) for m in map(BULLET.match, lines) if m}
        for item in found:
            if item[0] == "C" and item not in tested and item not in left:
                problems.append(f"{item}: no scenario in SCENARIOS.md, and no line `- {item}: <reason>` under what is not covered.")
        for item in sorted(tested - set(found), key=number):
            problems.append(f"{item}: SCENARIOS.md has scenarios for it, and TRACE.md has no such item.")
    for p in problems:
        say(f"✗ {p}")
    if problems:
        say(f"{len(problems)} problem(s) in the follow-up of this ticket.")
    else:
        say(f"The follow-up holds: {len(found)} item(s), each with its plan step" + (" and its scenario or its reason." if scenarios.is_file() else "."))
    if not scenarios.is_file():
        say("  ℹ No SCENARIOS.md: the scenarios are not checked.")
    return len(problems)


def number(item):
    return item[0], int(item[2:])


def files(root, folder):
    """Compare the files changed since the plan was validated with the files the plan names; return the number of problems."""
    lines = read(folder / "PLAN.md")
    baseline = next((m.group(1) for m in map(BASELINE.match, (line.strip() for line in lines)) if m), None)
    if not baseline:
        expect.fail("No `baseline_revision: <sha>` in PLAN.md: the plan writes it once validated, and the files are compared with it.")
    diff = expect.git(root, "diff", "--name-only", baseline, "--")
    if diff.returncode:
        expect.fail(f"git does not know the revision of PLAN.md ({baseline}): {diff.stderr.strip()}")
    new = expect.git(root, "ls-files", "--others", "--exclude-standard")
    changed = sorted({p for p in (diff.stdout + new.stdout).splitlines() if p})
    named = {re.sub(r":\d+(-\d+)?\Z", "", n.strip()).removeprefix("./") for line in lines for n in NAMED.findall(line)}
    lock = folder / "EXPECT.lock"
    locked = set(expect.parse(lock.read_text())[0]) if lock.is_file() else set()
    outside = [p for p in changed if p not in named and p not in locked and not any(n.endswith("/") and p.startswith(n) for n in named)]
    for p in outside:
        say(f"✗ {p}: changed since the plan was validated, and no step of the plan names it.")
    if outside:
        say(f"{len(outside)} file(s) outside the plan.")
    else:
        say(f"In the plan: {len(changed)} changed file(s), each named by the plan" + (" or locked as an expected test." if locked else "."))
    return len(outside)

