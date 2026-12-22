---
name: quick
description: Short path for a small ticket — a bug fix, a wording, a small adjustment with a clear criterion: a short plan, the code in one go, the review, then the PR, with two stops instead of ten; with `auto`, one stop on the plan, then no question until the pull request is ready to send. The analyst first says whether the ticket really is small; otherwise it goes to the full build. Use when the user runs /quick, asks for a quick fix, or when a ticket is obviously small.
argument-hint: "<TICKET-KEY | fix in a sentence> [auto]"
---

# Quick

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop, and always a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent (same session).

Short does not mean unchecked: the plan and the commit are still validated by the user, the review still runs, and nothing is pushed or published without "Validate". What is dropped is everything a small change does not need: refinement, traceability table, readiness gate, step-by-step previews, guided walkthrough. In autonomous mode (below), validating the plan also validates the commit.

First read `.rico/PROJECT.md` (checkout, zones and their dev agent, commit format, check commands). Without a ticket key, use a short kebab-case name as `<KEY>` for the files.

**Branch**: check the branch and `git status --short`.

- On the main branch of the repository (`main`, `master`, or the target branch `.rico/PROJECT.md` names), or on the branch of another ticket: propose the branch of this ticket, named as `.rico/PROJECT.md` says, otherwise `<KEY>` in lower case followed by two or three words of the subject (`proj-123-login-typo`). A branch of that name already exists: propose to switch to it. Question "You are on `<branch>`. Create the branch `<name>`?": "Validate" (`git switch -c <name>`, or `git switch <name>` if it exists; nothing is pushed), "Correct" (the user gives the name), "Stop", plus "Stay on `<branch>`" (the user takes it on: say once that the commits will land there).
- Dirty tree: list the changed files, one line each. With a branch to create, say in the same question that they would follow onto the new branch. On the right branch already, question "Uncommitted changes are here. Go on with them?": "Validate", "Stop" (the user commits or stashes first). Never stash, reset or discard anything yourself.
- Already on a branch that fits the ticket, with a clean tree: say it in one line and go on, no question.


If `.rico/tickets/<KEY>/PLAN.md` already exists without `quick: true`, the ticket is on the full path: say so and propose `/build <KEY>`.

## 1. Is it small? — `analyst`

Run `analyst` in "quick" mode with the ticket or the fix asked, and the mockup link if given.

- It answers `not quick`: show its reasons in two lines, then question "This ticket is not a small one. Full build?": "Validate" (run the `build` skill here, on this ticket), "Stop", plus "Quick anyway" (the user takes the risk: rerun the same `analyst` asking for the short plan, and repeat its reasons at the top of `PLAN.md`).
- It answers `quick`: go on.

**Stop 1**: show the fix in three lines (what is wrong or asked, the cause, the change), the steps with their files and tests, and what was not checked. Question "Is this plan OK?": "Validate", "Correct" (rerun the same `analyst`), "Stop", plus "Full build" (run the `build` skill here instead).

After "Validate", write `baseline_revision: <sha>` (`git rev-parse HEAD`) at the top of `PLAN.md`.

## 2. Code, in one go

Run the zone's code agent (the one the sheet gives for the zone, if installed; otherwise `dev`) with the paths of `ANALYSIS.md` and `PLAN.md` and the instruction to do every step, without committing.

Check here, without taking the agent at its word: `git diff` limited to the planned files; the zone's analysis and tests rerun; a test that fails without the fix exists (or the reason why not).

**Back to the full path**, at once and without coding further, if any of these shows up: a file outside the plan, a behavior nobody described ("Behavior not covered"), a second zone, a shared contract or a `D-n` decision touched, a red test after one fix, or more than about a hundred changed lines. Say which one, then question "This is no longer a small ticket. Full build?": "Validate" (run the `build` skill here: it resumes from this plan, and the same `analyst` completes the analysis and the traceability table), "Stop", plus "Go on anyway".

## 3. Review, then commit

Run `reviewer` on `git diff <baseline_revision>` (uncommitted work included), with `ANALYSIS.md` and `PLAN.md`. A finding to fix: rerun the same code agent with it, then the same `reviewer` on the fix; twice at most, then go back to the full path.

**Stop 2**: show the diff summary (`path:line`), the checks done and not done, the review (findings fixed, findings left, blind spots), its "To read yourself" list, or that no file is sensitive, and the full commit message in the sheet's format with the files. Question "Commit?": "Validate" (commit; `done (<short sha>)` on the steps of `PLAN.md`), "Correct" (the code: rerun the same agent; or the message), "Stop" (nothing committed), plus "See the diff" (each file in a `diff` block, one sentence per hunk, then the same question).

One commit for the ticket, unless the plan says otherwise.

## Autonomous mode

`auto` as the last argument, or asked by the user at Stop 1 ("validate, and go on alone"). The branch question, "not quick" and Stop 1 are asked as usual. Then no question until the end, except for a blocker, and nothing is pushed:

- Step 2 as it is. "Back to the full path" is a blocker: its question is asked.
- Step 3: the review and its fixes as they are. Then, instead of Stop 2: when the checks are green and no `confirmed` finding is left, commit with the message in the sheet's format; otherwise Stop 2 as it is.
- If the `.rico/templates/PR.md` template is validated, run `publisher` in "drafting" phase as step D2 of the `pr` skill says, without its question; the text stays in `.rico/pr/<KEY>.md`. Otherwise do not draft: the conventions are the user's to validate.

**Final stop**, instead of step 4: show the commit (sha, message, files), the diff summary (`path:line`), the review (findings fixed, findings left and why, blind spots), its "To read yourself" list, or that no file is sensitive, what was not checked, and the title and description drafted, if any. Question "The fix is committed. Send the pull request?": "Validate" (the description is validated: run the `pr` skill from its push, step D3, or from its start when nothing was drafted; the push and the creation each still ask), "Correct" (the code: rerun the same agent, then the same `reviewer`, in a new commit; or the description, by the same `publisher`; then the same question), "Stop" (nothing is sent; the commit stays), plus "See the diff" (each file in a `diff` block, one sentence per hunk, then the same question).

## 4. Next

Question "Shall we draft the PR?": "Validate" (run the `pr` skill), "Stop", plus "Acceptance testing first" (run the `acceptance-testing` skill; recommend it when the change is visible to the user).

End in three lines: what was changed, what was not checked, what is left to the user (push, PR, manual test).
