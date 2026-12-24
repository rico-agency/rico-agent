---
name: review
description: Code review (local diff, branch, MR or PR). Use as soon as the user asks for a review, a walkthrough or the check of an MR, whatever the wording, except a guided or step by step review.
argument-hint: "[MR number, branch or nothing for the current diff]"
---

# Code review

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git), then `.rico/ARCHITECTURE.md` and `.rico/AGENTS.md`. Without a sheet, start from the repository's `AGENTS.md`, `CONTRIBUTING.md` and `README.md`, and note it in the blind spots.

Follow these steps in order, without returning any finding before the end of step 3.

## 1. Pin down the change

- Without argument: diff of the current branch against its target. Run by `build`: `git diff <baseline_revision>..HEAD` from `PLAN.md`.
- MR or PR number: read it with the sheet's tool (`glab`, `gh`…), diff and discussion threads.
- Branch other than the current one: read it in a worktree as the sheet says, without touching the main checkout; propose to delete it at the end.
- List the affected zones (sheet table).
- Ticket: start from `.rico/tickets/<KEY>/ANALYSIS.md` if it exists; otherwise read the ticket with the sheet's tool. UI affected without analysis: note the mockup link; without a link, ask for it (an agent writes it at the top of its output).

## 2. Read the references, in full

- Per affected zone: its rule and its references (sheet table).
- The review and memory notes the sheet lists for any review, and those for the UI if it is affected.

## 3. Check

Run the diff through four lenses, each separately and in this order:

1. **Edge cases**: empty, null, errors, permissions, concurrency, old data, i18n, plus the project-specific cases listed in the sheet.
2. **Verification gaps**: each business rule of the ticket has a test that would fail without the code (with `.rico/tickets/<KEY>/TRACE.md`, go line by line: the code and the test named there exist and do what the item says); regressions compared to the target branch; each blind spot of `PLAN.md` handled or accepted.
3. **Compliance**: first each `D-n` decision of `.rico/ARCHITECTURE.md` that concerns the affected zones, checked as its "Checkable by" line says (a finding cites the decision: "violates D-1"); the modified contracts of the index and their consumers; then rules and references of each zone, team rules of `.rico/AGENTS.md`.
4. **Security**, on what the diff touches only: a value that comes from outside (a request, a file, the environment, another service) and reaches a query, a shell command, a file path, a template or a deserializer without being checked; an entry point added or changed without the access check its neighbors have; a secret, a token or personal data written in the code, a log, an error message or a test fixture; a dependency added or upgraded (name it, and say its content was not read); a default that opens (debug on, any origin accepted, a certificate check turned off).

UI: compare to the mockup format by format, as the sheet describes. If the MR is not the user's, only report on the code.

**Expected tests.** If `.rico/tickets/<KEY>/EXPECT.lock` exists, run `rico expect check <KEY>`. Exit 1 is a `confirmed` finding at the top, whatever the rest: a test the user locked changed without a new lock. Read the `# … relock`, `added` and `removed` lines of the lock: each one is said in the output with its date and reason, so the user sees what changed in the expected tests since they validated them.

**Follow-up.** If `.rico/tickets/<KEY>/TRACE.md` exists, run `rico trace check <KEY>`, and `rico trace files <KEY>` when `PLAN.md` gives a `baseline_revision`. Each line they print is a `confirmed` finding: an item without its step or its scenario, a file changed that the plan does not name. The CLI finds the missing links; whether the code and the test named in a line do what the item says stays yours to read.

**Run what can be run.** Reading a test is not seeing it pass. For each affected zone, run the format check, the static analysis and the tests the sheet gives, on the code under review (in the worktree for a branch other than the current one). A check that fails is a finding, with the command and the lines that say why.

- Run only what checks. Nothing that rewrites a versioned file (a formatter in write mode, a snapshot update), installs, migrates, deploys, or reaches a service otherwise than to read it.
- Note `git status --short` before and after: if a run changed it, say so at the top of the output, with the files.
- A check you did not run goes to the blind spots, with the reason: "tests of <zone> not run: <no command in the sheet, the tool gives no shell, the environment is missing, it would write>". Never write that tests pass without having run them.

**Challenge each finding** before returning it. Read the code around it again, beyond the diff (the caller, a check made upstream, the type, an existing test), and try to prove it wrong:

- Proved wrong (the scenario cannot happen, the case is handled elsewhere): drop it.
- Already there before the change, and the change does not make it worse: it is not a finding on this change. Keep it for "Already there".
- Otherwise keep it, marked `confirmed` (you followed the path from the entry to the fault, or a command you ran shows it) or `to check` (plausible; say what you could not see that would settle it).

**Sort the files by risk.** A screen can show the right result while something is wrong behind it: a cart shows 90 € and the order is saved at 100 €; `/orders/42` is right and `/orders/43` opens someone else's. Apart from the findings, name the changed files the user should read with their own eyes, because a mistake there costs much and does not show:

- **Money**: a price, a total, a discount, a tax, an invoice, a payment.
- **Data saved**: what is written, changed or deleted in a database or a file, a migration.
- **Access**: sign-in, session, roles, and whose data a request can read or change.
- **What leaves**: an email, a message, a call to another service, a personal data or a secret on its way out.
- **What cannot be undone**: a deletion, a sending, a job that runs on everything.

Judge by what the changed lines do, not by the name of the file: a wording changed in the payment page is not sensitive. Five files at most, the most costly mistake first; when more qualify, say how many are left out and name them. A sensitive file with no finding is still named: the review may have missed something, which is why it is on the list.

## 4. Return the review

- The list of references read.
- The checks run: each command and its result, in one line.
- The findings from most to least severe, each with file, line, problem, concrete scenario that triggers it, and `confirmed` or `to check`. No finding without a scenario. Then one line: how many were kept, and how many dropped after the challenge.
- "To read yourself": the files sorted by risk (step 3), one entry each: `path:line` of the lines that matter, the kind of risk, the question to ask while reading ("is the saved total the one after the discount?"), and the test that checks it (`file:line`) or "no test". Then one line for the others: "<n> other files, nothing sensitive seen". When there is none: "no sensitive file in this change", never "no risk".
- "Already there": at most five problems the change did not create, one line each. "None" if none.
- Architecture: table of the `D-n` decisions concerned, respected / violated / not checkable.
- Traceability, if `TRACE.md` exists: per item, `covered`, `code missing`, `test missing`, `wrong` (cite the finding) or `not checkable`. The reviewer writes nothing: the main session copies these verdicts in the Review column of `TRACE.md`, dated, and updates them after each re-review.
- UI: table format per element (present, compliant, gap).
- "Blind spots": what could not be checked and why (ticket or mockup missing, tool unreachable, format not seen, test or build not run, generated file not read). "None" only if everything was covered.
- Correct nothing and post nothing without the user's approval.

## 5. Re-review

When findings have been fixed, rerun the same `reviewer` on the diff of the fixes (since the commit of the previous review), with the list of handled findings: for each, fixed, partially or not fixed, then the new findings and blind spots, and the "To read yourself" list again if a fix touched one of its files or a new sensitive one. Repeat as long as there are findings to fix; beyond two re-reviews, ask before continuing.
