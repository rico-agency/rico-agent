---
name: do
description: Codes a validated PLAN.md — by the agent step by step (each step and each commit validated), by the agent autonomous (until the first blocker), or by the user guided step by step; resumes at the first step not done. Use when the user runs /do, or asks to code, implement or continue a planned ticket. Also the coding stage of /build.
argument-hint: "<TICKET-KEY> [step|auto|me] [step number]"
---

# Do

**Who codes**: `step`, `auto` or `me` as argument. If not specified, ask at launch, in one question:

- "The agent codes, step by step": you validate each step and each commit.
- "The agent codes, autonomous": you validate the plan, then the code runs on its own; inside `/build`, up to the pull request ready to send.
- "I code myself": you are guided step by step and your work is checked.

The choice can change along the way, for one step ("I'll code that one") or for the rest ("switch to auto", "take back control", "I'll code the rest").

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

Follow these steps in the main session: an agent can neither ask the user a question nor run another agent. In step by step, never chain two steps without an answer from the user.

Validating the preview of a step authorizes coding that step, and commits are made here after their preview is validated.

## 0. Start

- Read `.rico/tickets/<KEY>/PLAN.md`. No plan, or plan not validated (no `baseline_revision`): say which, then single question "No validated plan for this ticket. Do it now?": "Validate" (run the `plan` skill here, from its step 1, with all its stops — a plan that exists but is not validated resumes at its validation; once the plan is validated, come back here and go on), "Stop". Never code without a validated plan, and never write the plan yourself: the `analyst` does.
- Start at the step given as argument, otherwise at the first step not `done`.
- Code where the project sheet says; each agent's prompt gives the absolute path of the checkout.
- **Branch**: check the branch and `git status --short`.
  - On the main branch of the repository (`main`, `master`, or the target branch `.rico/PROJECT.md` names), or on the branch of another ticket: propose the branch of this ticket, named as `.rico/PROJECT.md` says, otherwise `<KEY>` in lower case followed by two or three words of the subject (`proj-123-login-typo`). A branch of that name already exists: propose to switch to it. Question "You are on `<branch>`. Create the branch `<name>`?": "Validate" (`git switch -c <name>`, or `git switch <name>` if it exists; nothing is pushed), "Correct" (the user gives the name), "Stop", plus "Stay on `<branch>`" (the user takes it on: say once that the commits will land there).
  - Dirty tree: list the changed files, one line each. With a branch to create, say in the same question that they would follow onto the new branch. On the right branch already, question "Uncommitted changes are here. Go on with them?": "Validate", "Stop" (the user commits or stashes first). Never stash, reset or discard anything yourself.
  - Already on a branch that fits the ticket, with a clean tree: say it in one line and go on, no question.
- Pass the readiness gate below before coding anything.

### Readiness gate

Run it here, by reading the files (no agent), before the first step coded in this session; skip it only if `PLAN.md` carries `readiness:` and the plan did not change since that date. It covers the steps not `done`.

| Check | Blocking when |
|---|---|
| Questions | a question of `PLAN.md`, `ANALYSIS.md` or `REFINEMENT.md` is still `open` and a step to code depends on it, even planned under an assumption |
| Coverage | a line of `TRACE.md` has `none` as plan step, or a business rule or criterion of `ANALYSIS.md` has no line (no `TRACE.md`: check the rules against the plan steps directly) |
| Steps | a step to code lacks its files, its tests or a verifiable completion criterion |
| Blind spots | a blind spot of the plan is neither sent to a step nor accepted |
| Order | a step, or the story, comes `after:` one that is not `done` |

With a `TRACE.md`, first run `rico trace check <KEY>` in the checkout: the CLI compares `TRACE.md`, `PLAN.md` and `SCENARIOS.md`, not you. Exit 1: each line it prints is blocking, under Coverage. Exit 0 does not replace the table above: it says the links exist, not that the questions are answered.

All clear: write `readiness: ok (<date>)` at the top of `PLAN.md`, say it in one line and go on.

Otherwise, **stop**: code nothing, but propose. Show the table with, per blocking check, the item concerned (`C-n`, step or question number) and one concrete proposal that would settle it: the recommended answer to an open question (with its source, never an invented business rule), the step to add or complete (files, tests, completion criterion), the wording of a missing criterion, where a blind spot goes. Nothing is written yet.

Question "The ticket is not ready to code. Apply these proposals?": "Validate" (apply them at the source: rerun the same `analyst` on the plan with the proposals, record the answers to the questions; then run the gate again), "Correct" (the user changes a proposal or answers a question themselves, then the same), "Stop", plus "Code anyway" (write `readiness: accepted with gaps (<date>)` and the list of gaps at the top of `PLAN.md`; they are repeated in the wrap-up and in the PR description). In autonomous mode the gate is never skipped, and neither "Validate" nor "Code anyway" is chosen on the user's behalf.

**Code agents**: for each zone of the plan, take the dev agent given in the zones table of the sheet, if installed (project agent, created by `/rico-init`). Otherwise, use the generic `dev` agent, giving it the zone. Show this mapping with the plan ("FRONT → dev-front, BACK → dev (no dedicated agent)") and propose `/rico-init` to create the missing agents, without blocking.

## 1. Code

### Step by step mode

Step preview: files and what changes in each, reused elements (`path:line`), planned tests, done criterion. Question "Shall I run this step?": "Validate", "Correct", "Stop", plus "I'll code it myself" (run `dev-assistant`). Code nothing without "Validate".

After "Validate": status `in progress` in `PLAN.md`, then run the zone's code agent (see "Code agents"; failing that `dev`) with the zone, the step number, the paths of `ANALYSIS.md` and `PLAN.md` and the instruction to do only this step.

Check here, without taking the agent at its word (including the step's `D-n` decisions, through their "Checkable by" when quick):

- Files: run `rico trace files <KEY>` in the checkout: it compares what git says changed since the plan was validated with the files the plan names. Exit 0: say "files in the plan" in the stop below. Exit 1: see "A file outside the plan". Exit 2 (no `baseline_revision` in `PLAN.md`): compare `git diff` with the planned files yourself, and say so.
- Expected tests: if `.rico/tickets/<KEY>/EXPECT.lock` exists, run `rico expect check <KEY>` in the checkout. Exit 0: say "expected tests unchanged" in the stop below. Exit 1: see "A locked test changed".
- Analysis and tests of the zone rerun (commands of the sheet).
- `TRACE.md`: the lines of this step have their Code and Test columns filled (fill them yourself if the user coded the step); an item left with `none` as test is said in the stop below.
- UI step: screenshot of the render if a server is already running.

**Stop**: diff summary (`path:line`), checks done and not done. Question "Do you want to review this step's files one by one?", always asked, and the review never starts without the answer: "Validate" (file by file, below), "See the whole diff" (each file in a `diff` block with its context and one sentence per hunk, then "What now?"), "No" (straight to "What now?").

**File by file**: show `git diff` of this step one file at a time, in the order of the plan, starting with a table of the files (lines added and removed). For each file: what was done and why (the step of the plan and the rule or criterion behind it), the diff with its context, one sentence per hunk, and what deserves the user's eye (a choice that is not obvious, a deviation from the rules of the zone, a finding of the checks above). Stop after each file: "Validate" (next file), "Correct" (the user says what; rerun the same agent with its `sessionID` and the feedback, run the checks above again, then show again the files that changed), "Stop" (end of the review, go to "What now?"), plus "I'll correct it myself". After the last file, "What now?".

Then "What now?": "Validate" (go to the commit), "Correct" (rerun the same agent with its `sessionID` and the feedback), "Stop" (step left `in progress`, go to the wrap-up), plus "I'll code it myself" (`dev-assistant`, then check the user's work).

No commit is proposed while `rico expect check` or `rico trace files` exits 1.

Commit: full message in the sheet's format (plan title adjusted to the diff) and included files, options "Validate" (commit), "Correct" (the message or the files), "Stop" (do not commit). Then `done (<short sha>)` in `PLAN.md`.

An agent failing twice on the same step: propose the sheet's stronger model.

### "I code myself" mode

For each step:

1. Run `dev-assistant` on the step (paths of `ANALYSIS.md` and `PLAN.md`, step number, zone) and show its guide: where, what, how (model to imitate `path:line`), pitfall, check. Status `in progress` in `PLAN.md`.
2. Wait for the user to say they are done. Answer their questions in the meantime, without writing code in the repository unless they explicitly ask for it on a specific point.
3. Check their work like an agent's: `rico trace files <KEY>` for the files, `rico expect check <KEY>` if the ticket has expected tests, analysis and tests of the zone rerun, step's done criterion met; note what is missing or deviates from the zone's rules, with `path:line`, without correcting.
4. "What now?": "Validate" (commit, same rules as above), "Correct" (the user takes over, back to point 3), "Stop", plus "The agent corrects" (zone's code agent on the findings). "The agent codes the rest" is said as a free answer.

### Autonomous mode

After the plan validation (always asked): chain the remaining steps without preview or question, with the zone's code agent for each (failing that `dev`).

- Same checks at each step, one local commit per step, `done (<short sha>)` in `PLAN.md`.
- Stop and come back to the user at the first red test after a fix, at a locked test changed (`rico expect check` exits 1), at the first file outside the plan (`rico trace files` exits 1), at an open question that affects the step, or at any question from an agent.
- Never push. Return the list of commits, what was not checked and the doubtful points.
- Inside `/build`, the mode holds after the code: the review, its fixes, the selftest and the draft of the PR follow without a question, as its section 3 bis says.

### A locked test changed

`rico expect check` exits 1: a file the user validated and locked changed, or is missing. The CLI says so, not an agent. In any mode, stop here: no commit, no next step.

Show what the CLI printed: each file and its diff against the locked version. Question "A locked test was changed. What now?": "Correct" (the locked version comes back: `git restore --source=<revision> -- <file>`, with the revision the CLI names, for these files only; then rerun the same code agent with its `sessionID`: its code must pass the test as it was), "Stop", plus "Accept and lock again" (the user gives the reason: the rule changed, the test was wrong; run `rico expect unlock <KEY> --reason "<their words>"`, which the AI tool asks the user about, then `rico expect lock <KEY> <every locked file> --reason "<their words>"`, which keeps a dated line of history; the new test goes in this step's commit; add at the end of `SCENARIOS.md`, if it exists, a line `Changed on <date>: <file>, <their words>`, since the file no longer says what that test says). Never choose for the user, not even in autonomous mode, and never get around the lock: no `chmod`, no script that writes, moves or deletes a locked file, no `rico expect unlock` without the user's answer here. Without a revision (the lock was not committed), "Correct" is done by hand: say so.

### A file outside the plan

`rico trace files` exits 1: a file changed that no step of the plan names. The CLI says so, not an agent. In any mode, stop here: no commit, no next step.

Show what the CLI printed, and for each file what changed in it, in one sentence. Question "A file outside the plan changed. What now?": "Correct" (rerun the same code agent with its `sessionID`: the step is done within its files, and this file comes back as it was), "Stop", plus "Accept" (the user says why; add a line `Accepted outside the plan: \`<path>\` (<their words>, <date>)` in the section of this step in `PLAN.md`, then run the command again). Never add that line without the user's answer here, not even in autonomous mode. A file that carries a behavior nobody described is a change along the way, below: say so instead.

### Change along the way

A step reveals a behavior that no item of `TRACE.md` describes (the code agent stops on it, the check finds it in the diff, or the user asks for it while coding): it is a change, not a detail of the step. Code nothing for it, in any mode; in autonomous mode it is a blocker and the run stops here.

Propose, without writing anything: the item, new or changed (`C-n`), its wording as a behavior, its checkable criteria, its source ("user decision, <date>" when it comes from this session), and its effect: plan step to add or change, steps already `done` that it touches, tests.

Question "This behavior is not covered. Add it?": "Validate", "Correct" (the wording, the criteria or the effect), "Stop", plus "Out of scope" (write it in the out of scope of `ANALYSIS.md`, with the date; the step goes on without it).

After "Validate", only this item is touched, by the agents that own the files:

1. The rule: the same `analyst` adds or changes the `C-n` in `ANALYSIS.md`, with its source.
2. The plan: the same `analyst` updates `PLAN.md` (step added or changed; a `done` step is never rewritten, a fix on it is a new step) and the line of `TRACE.md`. Show the changed steps, question "Is the plan change OK?".
3. Run the readiness gate again on the changed items only, then resume where the build stopped.

A change that touches more than one requirement or rule, another feature, or a `D-n` decision is not a change along the way: say so and propose `/plan` or `/architecture` instead.

## 2. Return

**Selftest**: all steps done, `.rico/tickets/<KEY>/EXPECT.lock` exists, and this is not inside `/build` (there it runs after the review). The locked tests pass; now prove that they catch mistakes: follow the "Selftest" paragraph of the `build` skill, its four points, with its questions. Two differences here: "Accept" has no PR description to write in, so the uncaught fakes are named in the return below, as tests missing, for the user to give to `/pr`; and in autonomous mode an uncaught fake is taken as "Accept", without `rico expect unlock`.

State of `PLAN.md` (steps done with their commit, remaining), the result of the selftest if it ran (fakes caught, fakes not caught), what was not checked. All steps done: propose `/review` (or, inside `/build`, go on). Never push.
