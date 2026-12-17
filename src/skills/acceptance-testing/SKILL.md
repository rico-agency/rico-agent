---
name: acceptance-testing
description: Acceptance testing of a ticket — the qa agent proposes the journeys, the user chooses who runs them (qa, themselves with the test cases, or both), the targets, the video and the journeys; qa runs its part with evidence and writes the manual test cases, then records the results run by the user. Use when the user runs /acceptance-testing, accepts the acceptance testing proposed by /build, or asks for acceptance testing, a QA, to test the journeys of a ticket or to prepare the manual test.
argument-hint: "[<KEY>, otherwise taken from the branch name]"
---

# Acceptance testing

First read `.rico/PROJECT.md`. Everything happens in the main session: `qa` does not ask questions, it writes them at the top of its output.

**Stops**: a validation offers "Validate", "Correct", "Stop", at most one specific option, and always a free "Other" field.

## 1. Proposals

Run `qa` in "proposals" mode with the ticket (argument, or key taken from the branch name). Keep its session ID: all follow-ups rerun **the same** `qa`.

Show its proposals: journeys (recommended and `manual only` marked), targets, videos, prerequisites.

## 2. Who runs, and what

Ask all at once, using its proposals:

1. **Who runs** (single choice, always asked, never assume):
   - "qa runs them": it launches, runs and reports with screenshots and videos;
   - "I run them with the test cases": qa launches nothing, it writes the cases, you run them and give your results;
   - "Both": qa runs part, you run the rest (by default, the `manual only` ones for you).
2. **Journeys** (multiple choice): recommended first; beyond eight, list the others in the text, addable through "Other". For "Both": specify which ones qa runs, the others go into the test cases.
3. **Targets** (multiple choice): those the ticket affects, recommended first, at most four options (group if needed).
4. If qa runs: **Recording** ("Video of the recommended journeys", "Screenshots only") and **Permissions** flagged by qa (create test data, environment, already-running servers to keep).

Launch nothing before the answer.

## 3. Execution

- **qa runs**: rerun `qa` in "execution" mode with the exact selection, the permissions and what is already running. It also writes `TEST-CASES.md` for what it did not run.
- **You run**: rerun `qa` in "manual cases" mode with the journeys and the targets. Show `TEST-CASES.md` (path and summary), then wait for your results. When you give them (OK / KO / remarks / screenshots, even partial, even later), rerun `qa` to record them in `REPORT.md`.
- **Both**: first run qa's part in "execution", then write your cases in "manual cases" in the same session; record your results when you give them.

## 4. Report back

Before announcing: open the report and some cited evidence; check that `git status --short` is identical to before the acceptance testing and that temporarily modified files are restored.

Return: who ran what, classified anomalies, gaps from the mockup, criteria covered or not, what was not run, paths of `REPORT.md`, of the screenshots and videos, and of `TEST-CASES.md` (ready to send to the PO).

Question: "Validate", "Correct" (an anomaly to fix: send it to `/build` or to the zone's code agent, `reviewer` re-review, then rerun the journey concerned), "Stop", plus "Rerun other journeys".
