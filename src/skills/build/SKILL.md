---
name: build
description: Builds a ticket end to end by chaining the stages, each also runnable alone — /plan (analysis and validated plan), /do (code step by step, autonomous or by the user), automatic review and re-review, guided walkthrough, /acceptance-testing, /pr, then wrap-up; with `auto`, no question between the validated plan and tests and the pull request ready to send; resumes where the ticket stands. Use when the user runs /build or asks to build a ticket from start to finish with the agents.
argument-hint: "<TICKET-KEY> [step|auto|me] [mockup link]"
---

# Build

Orchestrator: it runs the other skills in order and does not repeat them. Each stage can be run alone (`/plan`, `/do`, `/review`, `/acceptance-testing`, `/pr`).

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

## 0. Where does the ticket stand?

Read `.rico/tickets/<KEY>/` and git, then show the state and the stage to resume:

| State | Next stage |
|---|---|
| plan validated, no `expected:` line in `PLAN.md` | expected tests (step 3 of the `plan` skill) |
| plan validated, readiness gate not passed | readiness gate (start of the `do` skill) |
| no `PLAN.md` | plan |
| `PLAN.md` without `baseline_revision` | plan (validation) |
| steps not `done` | do |
| all steps `done`, no review since the last commit | review |
| review done | walkthrough, acceptance testing, PR |

Question "Resume at <stage>?": "Validate", "Correct" (another stage), "Stop".

## 1. Plan

No plan yet: the `plan` skill starts with an estimate of the ticket, and asks the user which path to take (the short path of `/quick`, the full plan, or the refinement first) and with which effort; do not ask it twice. A `PLAN.md` that carries `quick: true` and was sent back here is resumed as it is: the same `analyst` completes `ANALYSIS.md` and writes `TRACE.md` before the readiness gate. The short path chosen while `auto` was given: run the `quick` skill in its autonomous mode.

Run the `plan` skill. After plan validation, continue (no need to rerun `/do`).

## 2. Do

Run the `do` skill with the mode (`step`, `auto`, `me`, or asked). In autonomous mode, section 3 then runs as section 3 bis says.

## 3. Automatic review, walkthrough, acceptance testing, PR then finishing touches

All steps done: automatically run the `reviewer` agent on `git diff <baseline_revision>..HEAD`, with `ANALYSIS.md`, `PLAN.md` and `TRACE.md` (copy its verdict per item in the Review column, as the `review` skill says), asking it to also check that each blind spot of the plan is handled or accepted. Note the `HEAD` of this review. Each finding the user wants to fix goes back through the `do` skill.

**Re-review**: as soon as findings have been fixed, rerun the **same** `reviewer` (same session) on `git diff <HEAD of the previous review>..HEAD`, with the list of handled findings, to check that each is properly fixed and that the fixes broke nothing nor added any new problem. Show for each finding: fixed, partially, not fixed; then the new findings. Repeat as long as there are findings the user wants to fix; after two re-reviews, ask before running a third. A review with no finding to fix, or findings the user accepts, closes the loop.

**Selftest**: if `.rico/tickets/<KEY>/EXPECT.lock` exists, once the review loop is closed. The locked tests pass; now prove that they catch mistakes.

1. `rico expect check <KEY>` exits 0 and the zone's tests of the sheet pass on the locked files; otherwise say so and stop here.
2. Run `qa` in "fakes" mode on the ticket folder, then `rico expect selftest <KEY> --run "<the zone's test command, on the locked files>"`. A fake "not applicable": rerun the same `qa` (same session) on it, once.
3. Show the CLI's output and the table of the `qa`. Every fake caught: say it in one line and go on. Otherwise, question "These mistakes go through the tests. Add the scenarios that catch them?": "Validate", "Stop", plus "Accept" (the uncaught fakes are written in the PR description as tests missing).
4. On "Validate": `rico expect unlock <KEY> --reason "selftest: <the fakes>"` (the AI tool asks the user), then rerun the same `qa`, in "expected tests" mode, with the uncaught fakes; show the new entries, which it also added to `SCENARIOS.md`, question "Are these scenarios right?". On "Validate": commit them (message and files shown), then `rico expect lock <KEY> <every locked file> --reason "selftest: <the fakes>"`, then run the selftest again. Once; what is still not caught is shown as it is.

**Walkthrough**: if an agent coded all or part of the ticket (step by step or autonomous mode), always then propose a guided walkthrough before the finishing touches. First show the "To read yourself" list of the last review, as the `reviewer` wrote it: the few files to read even if the user reads no other. Then the question "Do you walk through the code before going on?": "Validate" (walk through now, recommended and mandatorily proposed in autonomous), "Stop" (no walkthrough), plus "Later". In "I code myself" mode with no step coded by an agent, do not propose it.

On "Validate", present `git diff <baseline_revision>..HEAD` one file at a time, the files of "To read yourself" first, then the others in flow order (zones of the sheet), starting with a table of the files (plan step, agent or user, lines added and removed):

- For each file: what was done and why (plan step and business rule), the diff with its context, one sentence per hunk, and what deserves the user's eye (non-obvious choice, deviation from the zone's rules, review finding on this file). For a file of "To read yourself": its question first, and where the diff answers it. After the last of them, say that the sensitive files are done and that "Stop" is reasonable from here. Generated files: just mention them.
- Stop after each file: "Validate" (next file), "Correct" (the user says what; the zone's agent corrects, commit validated as in the `do` skill, then resume), "Stop" (end of the walkthrough), plus "I'll correct it myself".
- End with the list of fixes made during the walkthrough and what remains to be seen. "Later": remind it in the wrap-up.

**Acceptance testing**: then, always propose the acceptance testing, question "Shall we do acceptance testing?": "Validate", "Stop" (no acceptance testing), plus "Later" (reminded in the wrap-up). On "Validate", run the `acceptance-testing` skill: `qa` proposes what to test (journeys, targets), then the user chooses who runs it — `qa` itself, the user with the test cases written by `qa`, or both. An anomaly the user wants to fix goes back through the `do` skill, then through a `reviewer` re-review, then the journey concerned is rerun.

**PR**: after the acceptance testing, question "Shall we draft the PR?": "Validate" (run the `pr` skill: the `publisher` agent drafts title and description from the ticket, the plan, the diff, the `reviewer` output, the selftest result and the acceptance testing report; shown, corrected, then push of the branch and creation of the PR, each only on approval), "Stop" (no PR now), plus "Later" (reminded in the wrap-up).

Then, if there are any, a multiple-choice question with the other finishing touches of the project sheet (CI…), without running anything automatically; run them in order and check each result before announcing it.

## 3 bis. Autonomous mode: no question until the pull request is ready

When the code ran in autonomous mode (`auto` as argument, or chosen at the question of the `do` skill) and the user did not take back control, section 3 runs without a question. The user decided at the start: the path, the plan, the expected tests. They decide again at the end: what is sent. In between, a question is asked only for a blocker, and nothing is pushed.

- **Review**: run it as section 3 says. Each `confirmed` finding on the change that has one clear fix goes back through the `do` skill, in autonomous mode, without asking; then the re-review. Two rounds at most. What is left is not fixed and not hidden: a finding `to check`, a finding whose fix is a choice (a rule, a behavior, several possible fixes), a finding still open after two rounds, and "Already there".
- **Selftest**: run it as section 3 says. A fake the tests miss is taken as "Accept": written in the PR description as a test missing. Never run `rico expect unlock` in this mode.
- **Walkthrough and acceptance testing**: not run. They are offered at the final stop.
- **PR**: if the `.rico/templates/PR.md` template is validated, run `publisher` in "drafting" phase as step D2 of the `pr` skill says, without its question; the text stays in `.rico/pr/<KEY>.md`. Otherwise do not draft: the conventions are the user's to validate.
- **Blockers**, the only stops before the end: those of the autonomous mode of the `do` skill (a red test after a fix, a locked test changed, a file outside the plan, a behavior nobody described, a question from an agent), during the fixes as during the code. Stop there with the usual question of that case; once it is answered, go on in autonomous mode.

**Final stop**: show the wrap-up of section 4, starting with what the user must know before sending: the findings left and why, the fakes not caught, what was not checked; then the "To read yourself" list of the last review, and the title and description drafted, if any. Say that the code was not walked through and that no acceptance testing was done. Question "The ticket is built. Send the pull request?": "Validate" (the description is validated: run the `pr` skill from its push, step D3, or from its start when nothing was drafted; the push and the creation each still ask), "Correct" (the user says what: the code goes back through the `do` skill, then a re-review; the description is revised by the same `publisher`; then the same question), "Stop" (nothing is sent; the commits and the description stay), plus "Walk through the code first" (the walkthrough of section 3, then the same question). Acceptance testing, asked as a free answer, runs the `acceptance-testing` skill, then the same question.

## 4. Wrap-up

State of `PLAN.md` (steps done with their commit, remaining), walkthrough (with the files of "To read yourself" the user did not open), acceptance testing and PR done, postponed or declined (with the paths of the acceptance testing report and of the description, or the PR link), questions still open, what was not checked. Never push without explicit approval from the user. Once the MR is merged, propose `/retro <KEY>`.
