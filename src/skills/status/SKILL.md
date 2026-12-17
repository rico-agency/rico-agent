---
name: status
description: Where things stand — for one ticket, one subject or the whole project, says which stage is done, what blocks and the next command to run, by reading Rico's files only. Changes nothing and runs no agent. Use when the user runs /status, asks where a ticket or a subject stands, what is left to do, or what to run next.
argument-hint: "[TICKET-KEY | topic]   (nothing: everything in progress)"
---

# Status

Read-only, in the main session: no agent, no file written, nothing run in the repository except `git status --short`, `git branch --show-current` and `git log --oneline -5`. No stop and no question: this skill only reports. Answer in less than a screen.

Read `.rico/PROJECT.md` (ticket key format).<!-- sdd --> The way of working is Spec Driven Development.<!-- /sdd --><!-- agentic --> The way of working is Agentic workflow.<!-- /agentic -->

## What to read

- A ticket: `.rico/tickets/<KEY>/`, `.rico/qa/<KEY>/`, `.rico/pr/<KEY>.md`, `.rico/pr/<KEY>-feedback.md`.
- A subject: `.rico/discovery/<topic>/`.
- Nothing given: every folder of `.rico/tickets/` and `.rico/discovery/`, most recently changed first, ten at most (say how many are left out)<!-- sdd -->; also `.rico/specs/INDEX.md`<!-- /sdd -->.

A file that does not exist means the stage was not done here; never guess what was done outside Rico's files, say "not seen here".

## Stages

Go down this list and stop at the first stage not done: it is where the ticket stands.

| Stage | Done when |
|---|---|
| Discovery | `BRIEF.md` is `decided` (`exploring`: in progress, say at which phase) |
| Design | `UX.md` exists (say which sections: journeys, mockup, review) |
| Epics | `EPICS.md` exists; first slicing: `STORIES.md` |
<!-- sdd -->
| Spec | the spec of the feature is `validated`; count the requirements `pending` and the open questions |
<!-- /sdd -->
| Refinement | `REFINEMENT.md` exists; count the questions still `open` |
| Plan | `PLAN.md` has `baseline_revision` (written but not validated: say so) |
| Readiness gate | `PLAN.md` has `readiness: ok`, or `accepted with gaps` (list them) |
| Code | every step of `PLAN.md` is `done`; otherwise "step n of m", and the step `in progress` |
| Review | a Review column filled in `TRACE.md` after the last `done` step, or a review noted since the last commit |
| Acceptance testing | `REPORT.md` exists; count OK, KO and not played |
| PR | `.rico/pr/<KEY>.md` exists; created or not, if the file says so |
| Feedback | open threads in `<KEY>-feedback.md` |

A `PLAN.md` with `quick: true` is on the short path: its stages are plan, code, review, commit, PR; do not report the refinement, the readiness gate or the traceability table as missing.

The first three and the refinement are optional: a ticket that starts at the plan did not skip anything, write "not used" rather than "missing".

## What to say

For one ticket or subject:

1. **Where it stands**, in one sentence: the stage, and since when (date of the last file changed).
2. **Done / in progress / not started**, one line per stage used.
3. **What blocks**, if anything: open questions a step depends on, gaps accepted at the gate, lines of `TRACE.md` with no plan step, no test, a review other than `covered` or an acceptance `KO`; a branch or a dirty tree that does not match the ticket.
4. **Next**: the one command to run, with its arguments, and what it will ask. When two are possible, the recommended one first and why.

For everything in progress: a table `Ticket or subject | Stage | Blocks | Next command`, then one line on what has not moved for more than two weeks.

No advice beyond the next command, no summary of the files' content, and no offer to run it: the user runs it.
