---
name: build
description: Builds a ticket end to end by chaining the stages, each also runnable alone — /plan (analysis and validated plan), /do (code step by step<!-- agentic -->,<!-- /agentic --><!-- sdd --> or<!-- /sdd --> autonomous<!-- agentic --> or by the user<!-- /agentic -->), automatic review and re-review, guided walkthrough, /acceptance-testing, /pr, then wrap-up; resumes where the ticket stands. Use when the user runs /build or asks to build a ticket from start to finish with the agents.
argument-hint: "<TICKET-KEY> [step|auto<!-- agentic -->|me<!-- /agentic -->] [mockup link]"
---

# Build

Orchestrator: it runs the other skills in order and does not repeat them. Each stage can be run alone (`/plan`, `/do`, `/review`, `/acceptance-testing`, `/pr`).

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

## 0. Where does the ticket stand?

Read `.rico/tickets/<KEY>/` and git, then show the state and the stage to resume:

| State | Next stage |
|---|---|
<!-- sdd -->
| The ticket changes what the feature must do, no validated spec for it | spec (`spec` skill) |
<!-- /sdd -->
| plan validated, readiness gate not passed | readiness gate (start of the `do` skill) |
| no `PLAN.md` | plan |
| `PLAN.md` without `baseline_revision` | plan (validation) |
| steps not `done` | do |
| all steps `done`, no review since the last commit | review |
| review done | walkthrough, acceptance testing, PR |

Question "Resume at <stage>?": "Validate", "Correct" (another stage), "Stop".

## 1. Plan

No plan yet: the `plan` skill starts with an estimate of the ticket, and asks the user which path to take (the short path of `/quick`, the full plan, or the refinement first) and with which effort; do not ask it twice. A `PLAN.md` that carries `quick: true` and was sent back here is resumed as it is: the same `analyst` completes `ANALYSIS.md` and writes `TRACE.md` before the readiness gate.

Run the `plan` skill. After plan validation, continue (no need to rerun `/do`).

## 2. Do

Run the `do` skill with the mode (`step`, `auto`, `me`, or asked).

## 3. Automatic review, walkthrough, acceptance testing, PR then finishing touches

All steps done: automatically run the `reviewer` agent on `git diff <baseline_revision>..HEAD`, with `ANALYSIS.md`, `PLAN.md` and `TRACE.md` (copy its verdict per item in the Review column, as the `review` skill says), asking it to also check that each blind spot of the plan is handled or accepted. Note the `HEAD` of this review. Each finding the user wants to fix goes back through the `do` skill.

**Re-review**: as soon as findings have been fixed, rerun the **same** `reviewer` (same session) on `git diff <HEAD of the previous review>..HEAD`, with the list of handled findings, to check that each is properly fixed and that the fixes broke nothing nor added any new problem. Show for each finding: fixed, partially, not fixed; then the new findings. Repeat as long as there are findings the user wants to fix; after two re-reviews, ask before running a third. A review with no finding to fix, or findings the user accepts, closes the loop.

**Walkthrough**: if an agent coded all or part of the ticket (step by step or autonomous mode), always then propose a guided walkthrough before the finishing touches, question "Do you walk through the code before going on?": "Validate" (walk through now, recommended and mandatorily proposed in autonomous), "Stop" (no walkthrough), plus "Later".<!-- agentic --> In "I code myself" mode with no step coded by an agent, do not propose it.<!-- /agentic -->

On "Validate", present `git diff <baseline_revision>..HEAD` one file at a time, in flow order (zones of the sheet), starting with a table of the files (plan step, agent or user, lines added and removed):

- For each file: what was done and why (plan step and business rule), the diff with its context, one sentence per hunk, and what deserves the user's eye (non-obvious choice, deviation from the zone's rules, review finding on this file). Generated files: just mention them.
- Stop after each file: "Validate" (next file), "Correct" (the user says what; the zone's agent corrects, commit validated as in the `do` skill, then resume), "Stop" (end of the walkthrough), plus "I'll correct it myself".
- End with the list of fixes made during the walkthrough and what remains to be seen. "Later": remind it in the wrap-up.

**Acceptance testing**: then, always propose the acceptance testing, question "Shall we do acceptance testing?": "Validate", "Stop" (no acceptance testing), plus "Later" (reminded in the wrap-up). On "Validate", run the `acceptance-testing` skill: `qa` proposes what to test (journeys, targets), then the user chooses who runs it — `qa` itself, the user with the test cases written by `qa`, or both. An anomaly the user wants to fix goes back through the `do` skill, then through a `reviewer` re-review, then the journey concerned is rerun.

**PR**: after the acceptance testing, question "Shall we draft the PR?": "Validate" (run the `pr` skill: the `publisher` agent drafts title and description from the ticket, the plan, the diff, the `reviewer` output and the acceptance testing report; shown, corrected, then push of the branch and creation of the PR, each only on approval), "Stop" (no PR now), plus "Later" (reminded in the wrap-up).

Then, if there are any, a multiple-choice question with the other finishing touches of the project sheet (CI…), without running anything automatically; run them in order and check each result before announcing it.

## 4. Wrap-up

State of `PLAN.md` (steps done with their commit, remaining), walkthrough, acceptance testing and PR done, postponed or declined (with the paths of the acceptance testing report and of the description, or the PR link), questions still open, what was not checked. Never push without explicit approval from the user. Once the MR is merged, propose `/retro <KEY>`.
