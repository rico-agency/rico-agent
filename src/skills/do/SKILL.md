---
name: do
description: Codes a validated PLAN.md — by the agent step by step (each step and each commit validated), by the agent autonomous (until the first blocker), or by the user guided step by step; resumes at the first step not done. Use when the user runs /do, or asks to code, implement or continue a planned ticket. Also the coding stage of /build.
argument-hint: "<TICKET-KEY> [step|auto|me] [step number]"
---

# Do

**Who codes**: `step`, `auto` or `me` as argument. If not specified, ask at launch, in one question:

- "The agent codes, step by step": you validate each step and each commit.
- "The agent codes, autonomous": you validate the plan, then the code runs on its own.
- "I code myself": you are guided step by step and your work is checked.

The choice can change along the way, for one step ("I'll code that one") or for the rest ("switch to auto", "take back control", "I'll code the rest").

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

Follow these steps in the main session: an agent can neither ask the user a question nor run another agent. In step by step, never chain two steps without an answer from the user.

Validating the preview of a step authorizes coding that step, and commits are made here after their preview is validated.

## 0. Start

- Read `.rico/tickets/<KEY>/PLAN.md`. No plan, or plan not validated (no `baseline_revision`): say so and propose `/plan <KEY>`.
- Start at the step given as argument, otherwise at the first step not `done`.
- Code where the project sheet says; each agent's prompt gives the absolute path of the checkout.
- Check the branch and `git status --short`. Wrong branch or dirty tree: say so and wait for the user's decision.

**Code agents**: for each zone of the plan, take the dev agent given in the zones table of the sheet, if installed (project agent, created by `/rico-init`). Otherwise, use the generic `dev` agent, giving it the zone. Show this mapping with the plan ("FRONT → dev-front, BACK → dev (no dedicated agent)") and propose `/rico-init` to create the missing agents, without blocking.

## 1. Code

### Step by step mode

Step preview: files and what changes in each, reused elements (`path:line`), planned tests, done criterion. Question "Shall I run this step?": "Validate", "Correct", "Stop", plus "I'll code it myself" (run `dev-assistant`). Code nothing without "Validate".

After "Validate": status `in progress` in `PLAN.md`, then run the zone's code agent (see "Code agents"; failing that `dev`) with the zone, the step number, the paths of `ANALYSIS.md` and `PLAN.md` and the instruction to do only this step.

Check here, without taking the agent at its word (including the step's `D-n` decisions, through their "Checkable by" when quick):

- `git diff` limited to the planned files; any extra file is flagged.
- Analysis and tests of the zone rerun (commands of the sheet).
- UI step: screenshot of the render if a server is already running.

**Stop**: diff summary (`path:line`), checks done and not done. "Do you want to see the code before / after?": on "See the diff", each file in a `diff` block with its context and one sentence per hunk.

Then "What now?": "Validate" (go to the commit), "Correct" (rerun the same agent with its `sessionID` and the feedback), "Stop" (step left `in progress`, go to the wrap-up), plus "I'll code it myself" (`dev-assistant`, then check the user's work).

Commit: full message in the sheet's format (plan title adjusted to the diff) and included files, options "Validate" (commit), "Correct" (the message or the files), "Stop" (do not commit). Then `done (<short sha>)` in `PLAN.md`.

An agent failing twice on the same step: propose the sheet's stronger model.

### "I code myself" mode

For each step:

1. Run `dev-assistant` on the step (paths of `ANALYSIS.md` and `PLAN.md`, step number, zone) and show its guide: where, what, how (model to imitate `path:line`), pitfall, check. Status `in progress` in `PLAN.md`.
2. Wait for the user to say they are done. Answer their questions in the meantime, without writing code in the repository unless they explicitly ask for it on a specific point.
3. Check their work like an agent's: `git diff` limited to the planned files, analysis and tests of the zone rerun, step's done criterion met; note what is missing or deviates from the zone's rules, with `path:line`, without correcting.
4. "What now?": "Validate" (commit, same rules as above), "Correct" (the user takes over, back to point 3), "Stop", plus "The agent corrects" (zone's code agent on the findings). "The agent codes the rest" is said as a free answer.

### Autonomous mode

After the plan validation (always asked): chain the remaining steps without preview or question, with the zone's code agent for each (failing that `dev`).

- Same checks at each step, one local commit per step, `done (<short sha>)` in `PLAN.md`.
- Stop and come back to the user at the first red test after a fix, at the first file outside the plan, at an open question that affects the step, or at any question from an agent.
- Never push. Return the list of commits, what was not checked and the doubtful points.

## 2. Return

State of `PLAN.md` (steps done with their commit, remaining), what was not checked. All steps done: propose `/review` (or, inside `/build`, go on). Never push.
