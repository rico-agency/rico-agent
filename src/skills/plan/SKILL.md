---
name: plan
description: Plans a ticket — the analyst frames it (business rules, mockup, code, questions, blind spots) and writes ANALYSIS.md and PLAN.md, then the user validates the plan and, if they want, the scenarios of the expected tests, which are then written before the code and locked; stops there, nothing is coded. Use when the user runs /plan, or asks to analyze, frame or plan a ticket before coding. Also the first stage of /build.
argument-hint: "<TICKET-KEY> [mockup link]"
---

# Plan

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Architecture**: if `.rico/ARCHITECTURE.md` is still the template (no `D-n` decision), say so at launch and propose `/architecture` before planning, without blocking.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

Follow these steps in the main session: an agent can neither ask the user a question nor run another agent. Nothing is coded here: at most the expected tests are written, in step 3, and only once the user validated their scenarios.

Working folder: `.rico/tickets/<KEY>/` (`REFINEMENT.md`, `ANALYSIS.md`, `PLAN.md`).

## 1. Starting point

- If `REFINEMENT.md` exists: list the questions still `open` or `deferred`, with the chosen assumption and the affected step. If the ticket was sliced into several stories, ask which one to build and respect its order (`after: …`): a sequential story whose previous one is not done is flagged before continuing.
- If `PLAN.md` does not exist: estimate the ticket before running any agent (below), then ask.

**Estimate** (no `PLAN.md` yet). It is cheap on purpose: do it yourself, here, without an agent. Read the ticket (and `REFINEMENT.md` if it exists), then look only at which zones and roughly how many files it touches: a search, not a reading of the code. Give a size and its reason in two lines:

| Size | The ticket | Recommended path | Effort of the agents |
|---|---|---|---|
| `S` | one obvious place, one zone, a clear criterion; no shared contract, no `D-n` decision, no mockup to interpret | the short path: the `quick` skill | low |
| `M` | one zone, a few files, the rules are stated | the full plan (step 2 below) | medium |
| `L` | several zones, or a shared contract, a decision, a migration | the full plan (step 2 below) | high |
| `XL` | vague, or more than one deliverable | the refinement first: the `refinement` skill, steps 1 to 4, then back here with the chosen story | high |

A ticket already refined is not sent back to the refinement: its story is `S`, `M` or `L`.

**Stop**: show the size, the reason, the recommended path and the effort. Single question "This ticket looks <size>: <path>, with a <effort> effort?": "Validate", "Correct" (another path among the three, or another effort), "Stop". Never choose for the user, and never run an agent before the answer. The estimate is a guess made without reading the code: say so, and the `analyst` can still contradict it.

The effort chosen holds for the agents of this ticket. If the tool lets you set the effort of an agent when you run it, pass it at each run. Otherwise run the agents as they are set up and say it in one line, with the command that changes it: `rico set <project> <agent> <tool> - <effort>`.
- If `PLAN.md` exists: show it and propose to resume at the first step not done, without rerunning the framing.

## 2. Framing and plan

If the ticket falls into a "stronger model" case of the sheet, propose it in one sentence before running the analysis.

Run `analyst` in "build" mode with the ticket, the chosen story if there is a slicing, and the mockup link if given. Without refinement, it does the full analysis: ticket, mockup, code, business rules, questions and "Blind spots" section (not covered, edge cases, side effects, memory pitfalls, not checked), then the plan. With refinement, it starts from `REFINEMENT.md` and `REFINEMENT-ANALYSIS.md` and only redoes what is missing for the plan; `ANALYSIS.md` then has a "From the refinement" section, which says where each criterion and each answer of the story went.

- If it returns a question or "Link … missing from the ticket": ask the user , then rerun the same agent with its `sessionID`.
- Run `rico trace check <KEY>` in the checkout: each item of `TRACE.md` has a step that exists, and the plan and the table name the same items. Exit 1: rerun the same `analyst` (same session) with the lines it printed, until it exits 0; after two tries, show them to the user as they are.
- Have the plan checked by someone who did not write it: run `reviewer` in "plan check" mode on the ticket folder. Do not do this check yourself. It returns one verdict per point: coverage of the rules, order of the zones, `D-n` decisions, tests, blind spots, steps, and the refinement when there is one.
- A point `not ok`: rerun the same `analyst` (same session) with these points only, then the same `reviewer` on them. Once; what is still `not ok` after that is shown to the user as it is, not hidden.

**Stop**: show the scope, the open questions, the plan table and its blind spots, then, if the ticket was refined, the "From the refinement" section as it is (what is `not taken` first), then the verdict of the check, point by point, with what it could not check. Question "Is the plan OK?": "Validate", "Correct" (the agent corrects `PLAN.md`), "Stop".

**Code agents**: for each zone of the plan, take the dev agent given in the zones table of the sheet, if installed (project agent, created by `/rico-init`). Otherwise, use the generic `dev` agent, giving it the zone. Show this mapping with the plan ("FRONT → dev-front, BACK → dev (no dedicated agent)") and propose `/rico-init` to create the missing agents, without blocking.

After "Validate", write at the top of `PLAN.md` `baseline_revision: <sha>` (`git rev-parse HEAD`) if not already there: it is the starting point of the review.

## 3. Expected tests

Once the plan is validated, and only if `PLAN.md` carries no `expected:` line yet. The tests are written before the code, by someone who will not code it. The user first validates the scenarios, in sentences; only then are the tests written, from these scenarios and nothing else; then they are locked, and the code must make them pass without changing them.

Question "Write the expected tests before the code?": "Validate", "Stop" (write `expected: none (<date>)` at the top of `PLAN.md`; the code is planned as before).

### The scenarios, before any test

1. Run `qa` in "expected tests" mode, phase "scenarios", on the ticket folder, with the absolute path of the checkout. It writes `.rico/tickets/<KEY>/SCENARIOS.md` and no test file. It returns a question: ask the user, then rerun the same `qa` with its `sessionID`.
2. Check here: `git status --short` shows no new file; `rico trace check <KEY>` exits 0: each item has its scenario in `SCENARIOS.md`, or its reason (exit 1: rerun the same `qa` with the lines it printed).
3. Have them checked by someone who did not write them: run `reviewer` in "expected check" mode, on the scenarios. It returns one verdict per point: coverage, limits, values. A point `not ok`: rerun the same `qa` (same session) with these points only, then the same `reviewer` on them. Once; what is still `not ok` is shown as it is.

**Stop**: show the scenarios as the `qa` wrote them in `SCENARIOS.md`, one heading per item, each scenario in given, when and then, with its number, and give the path of the file; then the items not covered and why, then the verdict of the check, point by point. Say that no test is written yet. Question "Are these the scenarios the code must pass?": "Validate", "Correct" (the user says which scenario or value, or which one is missing; rerun the same `qa`, then show them again), "Stop" (no test is written; `SCENARIOS.md` stays as proposed).

After "Validate", change the first line of `SCENARIOS.md` to `# <KEY>: scenarios validated on <date>`: from here the file is what the user validated, and the tests follow it.

### The tests, from the validated scenarios

1. **Branch**: the tests get committed, so first check the branch as step 0 of the `do` skill says ("Branch"), with the same question; never commit them on the main branch.
2. Rerun the same `qa` (same session), phase "tests". It writes one test entry per validated scenario, none more, none less, and adds to each scenario of `SCENARIOS.md` the `file:line` of its test.
3. Have them checked: rerun the same `reviewer` (same session), on the tests, with the output of the `qa`. It returns one verdict per point: faithful, behavior, scope, red. A point `not ok`: rerun the same `qa` (same session) with these points only, then the same `reviewer` on them. Once; what is still `not ok` is shown as it is.
4. Check here, without taking the agents at their word: `git status --short` shows only new test files, fixtures, mocks or reference images; run the zone's test command of the sheet on them: they fail; `rico trace check <KEY>` exits 0.

**A scenario would change.** The validated scenarios are the user's: no agent adds, removes or rewrites one. If the `qa` cannot write a scenario as a test, or thinks one is missing or wrong, go back to the stop above with that point and the proposed scenario, and write or lock nothing in between.

**Stop**: show the files to lock, the run (already passing tests named), then the verdict of the check, point by point, and the commit message in the sheet's format ("tests: expected tests of <KEY>" adjusted to it). Question "Commit and lock these tests?": "Validate", "Correct", "Stop" (nothing is locked; the files stay uncommitted for the user to keep or delete), plus "See the files" (each test file in a code block, then the same question).

After "Validate":

1. Commit the files the `qa` named, and only them.
2. Lock them, once `rico trace check <KEY>` exits 0: `rico expect lock <KEY> <file>...`, every file of the commit, from the checkout. It prints the commit it locked them at. From then on the files are read-only, and the AI tools the command names refuse to edit them. "Already locked", or a test file the `qa` could not write: another ticket holds it (`grep -l <path> .rico/tickets/*/EXPECT.lock`); say which one and ask before `rico expect unlock <that key>`.
3. Write `expected: locked (<date>, <short sha>)` at the top of `PLAN.md`.

Return: paths of `ANALYSIS.md` and `PLAN.md`, the locked files and the path of `SCENARIOS.md` if any, open questions, and the next command (`/do <KEY>`).
