---
name: plan
description: Plans a ticket — the analyst frames it (business rules, mockup, code, questions, blind spots) and writes ANALYSIS.md and PLAN.md, then the user validates the plan; stops there, nothing is coded. Use when the user runs /plan, or asks to analyze, frame or plan a ticket before coding. Also the first stage of /build.
argument-hint: "<TICKET-KEY> [mockup link]"
---

# Plan

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

**Architecture**: if `.rico/ARCHITECTURE.md` is still the template (no `D-n` decision), say so at launch and propose `/architecture` before planning, without blocking.

**Project sheet**: first read `.rico/PROJECT.md` at the repository root (`.rico/` is the "project folder", a link to files outside git). It gives the checkout where to code, the ticket key and tool, the mockup, the zones with their dev agent and their order, the commit format, the check commands, the available finishing touches and the "stronger model" cases. Without a sheet, tell the user and ask them for this information before starting.

Follow these steps in the main session: an agent can neither ask the user a question nor run another agent. Nothing is coded here.

Working folder: `.rico/tickets/<KEY>/` (`REFINEMENT.md`, `ANALYSIS.md`, `PLAN.md`).

## 1. Starting point

- Spec Driven Development mode (see the "Workflow mode" section below, if present): the starting point is the validated `.rico/specs/<feature>/SPEC.md`, not the refinement. No validated spec for the ticket: say so and propose `/spec <KEY>` first. Each plan step cites the `R-n` it implements, and every `R-n` of the change has a step.
- If `REFINEMENT.md` exists: list the questions still `open` or `deferred`, with the chosen assumption and the affected step. If the ticket was sliced into several stories, ask which one to build and respect its order (`after: …`): a sequential story whose previous one is not done is flagged before continuing.
- If `REFINEMENT.md` does not exist (and no `PLAN.md`): say so, then single question "No refinement for this ticket": "Do the refinement first" (run the `refinement` skill, steps 1 to 4, then come back here with the chosen story), "Analyze directly" (step 2 below), "Stop". Recommend the refinement if the ticket looks big, vague or multi-zone.
- If `PLAN.md` exists: show it and propose to resume at the first step not done, without rerunning the framing.

## 2. Framing and plan

If the ticket falls into a "stronger model" case of the sheet, propose it in one sentence before running the analysis.

Run `analyst` in "build" mode with the ticket, the chosen story if there is a slicing, and the mockup link if given. Without refinement, it does the full analysis: ticket, mockup, code, business rules, questions and "Blind spots" section (not covered, edge cases, side effects, memory pitfalls, not checked), then the plan. With refinement, it starts from `REFINEMENT.md` and `REFINEMENT-ANALYSIS.md` and only redoes what is missing for the plan.

- If it returns a question or "Link … missing from the ticket": ask the user , then rerun the same agent with its `sessionID`.
- Check `ANALYSIS.md` and `PLAN.md`: each business rule covered by a step, order of the zones of the sheet and of the architecture respected, `D-n` decisions cited by each step concerned, no decision contradicted without a question, tests planned, blind spots sent to a step or accepted; in `TRACE.md`, one line per business rule and criterion (per `R-n` in Spec Driven Development) and none with `none` as plan step unless it is shown as a question.

**Stop**: show the scope, the open questions, the plan table and its blind spots. Question "Is the plan OK?": "Validate", "Correct" (the agent corrects `PLAN.md`), "Stop".

**Code agents**: for each zone of the plan, take the dev agent given in the zones table of the sheet, if installed (project agent, created by `/rico-init`). Otherwise, use the generic `dev` agent, giving it the zone. Show this mapping with the plan ("FRONT → dev-front, BACK → dev (no dedicated agent)") and propose `/rico-init` to create the missing agents, without blocking.

After "Validate", write at the top of `PLAN.md` `baseline_revision: <sha>` (`git rev-parse HEAD`) if not already there: it is the starting point of the review.

Return: paths of `ANALYSIS.md` and `PLAN.md`, open questions, and the next command (`/do <KEY>`).
