---
name: build
description: Builds a ticket end to end — framing, validated plan, then code by the agent step by step (each step and each commit validated), by the agent autonomous (until the first blocker), or by the user themselves guided step by step, automatic review and finishing touches. Use when the user runs /build or asks to code, develop or build a ticket with the agents.
argument-hint: "<TICKET-KEY> [step|auto|me] [mockup link]"
---

# Build

**Who codes**: `step`, `auto` or `me` as argument. If not specified, ask at launch, in one question:

- "The agent codes, step by step": you validate each step and each commit.
- "The agent codes, autonomous": you validate the plan, then the code runs on its own.
- "I code myself": you are guided step by step and your work is checked.

The choice can change along the way, for one step ("I'll code that one") or for the rest ("switch to auto", "take back control", "I'll code the rest").

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Architecture**: if `.rico/ARCHITECTURE.md` is still the template (no `D-n` decision), say so at launch and propose `/architecture` before planning, without blocking.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

Follow these steps in the main session: an agent can neither ask the user a question nor run another agent. In step by step, never chain two steps without an answer from the user.

Validating the preview of a step authorizes coding that step, and commits are made here after their preview is validated.

Working folder: `.rico/tickets/<KEY>/` (`REFINEMENT.md`, `ANALYSIS.md`, `PLAN.md`).

## 0. Resume and branch

- Code where the project sheet says; each agent's prompt gives the absolute path of the checkout.
- If `REFINEMENT.md` exists: list the questions still `open` or `deferred`, with the chosen assumption and the affected step. If the ticket was sliced into several stories, ask which one to build and respect its order (`after: …`): a sequential story whose previous one is not done is flagged before continuing.
- If `REFINEMENT.md` does not exist (and no `PLAN.md`): say so, then single question "No refinement for this ticket": "Do the refinement first" (run the `refinement` skill, steps 1 to 4, then come back here with the chosen story), "Analyze directly" (step 1 below), "Stop". Recommend the refinement if the ticket looks big, vague or multi-zone.
- If `PLAN.md` exists: show it and propose to resume at the first step not done, without rerunning the framing.
- Check the branch and `git status --short`. Wrong branch or dirty tree: say so and wait for the user's decision.

## 1. Framing and plan

If the ticket falls into a "stronger model" case of the sheet, propose it in one sentence before running the analysis.

Run `analyst` in "build" mode with the ticket, the chosen story if there is a slicing, and the mockup link if given. Without refinement, it does the full analysis: ticket, mockup, code, business rules, questions and "Blind spots" section (not covered, edge cases, side effects, memory pitfalls, not checked), then the plan. With refinement, it starts from `REFINEMENT.md` and `REFINEMENT-ANALYSIS.md` and only redoes what is missing for the plan.

- If it returns a question or "Link … missing from the ticket": ask the user , then rerun the same agent with its `sessionID`.
- Check `ANALYSIS.md` and `PLAN.md`: each business rule covered by a step, order of the zones of the sheet and of the architecture respected, `D-n` decisions cited by each step concerned, no decision contradicted without a question, tests planned, blind spots sent to a step or accepted.

**Stop**: show the scope, the open questions, the plan table and its blind spots. Question "Is the plan OK?": "Validate", "Correct" (the agent corrects `PLAN.md`), "Stop".

**Code agents**: for each zone of the plan, take the dev agent given in the zones table of the sheet, if installed (project agent, created by `/rico-init`). Otherwise, use the generic `dev` agent, giving it the zone. Show this mapping with the plan ("FRONT → dev-front, BACK → dev (no dedicated agent)") and propose `/rico-init` to create the missing agents, without blocking.

After "Validate", write at the top of `PLAN.md` `baseline_revision: <sha>` (`git rev-parse HEAD`) if not already there: it is the starting point of the review.

## 2. Code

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

## 3. Automatic review, walkthrough, acceptance testing, PR then finishing touches

All steps done: automatically run the `reviewer` agent on `git diff <baseline_revision>..HEAD`, with `ANALYSIS.md` and `PLAN.md`, asking it to also check that each blind spot of the plan is handled or accepted. Note the `HEAD` of this review. Each finding the user wants to fix goes back through step 2.

**Re-review**: as soon as findings have been fixed, rerun the **same** `reviewer` (same session) on `git diff <HEAD of the previous review>..HEAD`, with the list of handled findings, to check that each is properly fixed and that the fixes broke nothing nor added any new problem. Show for each finding: fixed, partially, not fixed; then the new findings. Repeat as long as there are findings the user wants to fix; after two re-reviews, ask before running a third. A review with no finding to fix, or findings the user accepts, closes the loop.

**Walkthrough**: if an agent coded all or part of the ticket (step by step or autonomous mode), always then propose a guided walkthrough before the finishing touches, question "Do you walk through the code before going on?": "Validate" (walk through now, recommended and mandatorily proposed in autonomous), "Stop" (no walkthrough), plus "Later". In "I code myself" mode with no step coded by an agent, do not propose it.

On "Validate", present `git diff <baseline_revision>..HEAD` one file at a time, in flow order (zones of the sheet), starting with a table of the files (plan step, agent or user, lines added and removed):

- For each file: what was done and why (plan step and business rule), the diff with its context, one sentence per hunk, and what deserves the user's eye (non-obvious choice, deviation from the zone's rules, review finding on this file). Generated files: just mention them.
- Stop after each file: "Validate" (next file), "Correct" (the user says what; the zone's agent corrects, commit validated as in step 2, then resume), "Stop" (end of the walkthrough), plus "I'll correct it myself".
- End with the list of fixes made during the walkthrough and what remains to be seen. "Later": remind it in the wrap-up.

**Acceptance testing**: then, always propose the acceptance testing, question "Shall we do acceptance testing?": "Validate", "Stop" (no acceptance testing), plus "Later" (reminded in the wrap-up). On "Validate", run the `acceptance-testing` skill: `qa` proposes what to test (journeys, targets), then the user chooses who runs it — `qa` itself, the user with the test cases written by `qa`, or both. An anomaly the user wants to fix goes back through step 2, then through a `reviewer` re-review, then the journey concerned is rerun.

**PR**: after the acceptance testing, question "Shall we draft the PR?": "Validate" (run the `pr` skill: the `publisher` agent drafts title and description from the ticket, the plan, the diff, the `reviewer` output and the acceptance testing report; shown, corrected, then push of the branch and creation of the PR, each only on approval), "Stop" (no PR now), plus "Later" (reminded in the wrap-up).

Then, if there are any, a multiple-choice question with the other finishing touches of the project sheet (CI…), without running anything automatically; run them in order and check each result before announcing it.

## 4. Wrap-up

State of `PLAN.md` (steps done with their commit, remaining), walkthrough, acceptance testing and PR done, postponed or declined (with the paths of the acceptance testing report and of the description, or the PR link), questions still open, what was not checked. Never push without explicit approval from the user. Once the MR is merged, propose `/retro <KEY>`.
