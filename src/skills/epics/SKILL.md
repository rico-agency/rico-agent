---
name: epics
description: Slicing of a subject bigger than a ticket (a brief, an initiative, a big need) into epics, before any refinement — the pm frames the outcomes, the analyst gives the order, the sizes and the risks from the code, the pm cuts into epics that can each be delivered and judged alone, then the po gives a first slicing of each epic into stories. Works the same in Agentic workflow and in Spec Driven Development. Use when the user runs /epics, asks to cut a subject into epics, or gives a subject that clearly holds several deliverable blocks.
argument-hint: "<topic | KEY | need in a sentence>"
---

# Epics

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop, and always a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent (same session).

This step comes before the refinement: the refinement slices one epic or one ticket into stories, this one slices a subject into epics. Optional: a subject that fits in one ticket goes straight to `/refinement` or `/plan`. Nothing is coded, and nothing is created in the ticket tool.

First read `.rico/PROJECT.md`. Everything happens in the main session: an agent does not run another agent, you pass the outputs along.

**An epic** is a block of value that can be delivered and judged on its own, made of several stories. Signs that a subject needs epics: several outcomes a user could receive separately; too big to estimate; more than six or seven stories in sight; an order imposed between zones (a contract, a migration); a risky assumption worth proving with a first block. If none applies, say so and propose `/refinement` instead.

**Starting point**: a decided brief (`.rico/discovery/<topic>/BRIEF.md`, after `/discover`) is the usual one — its scope gives the outcomes, and the ideas the user set aside stay set aside. A brief still `exploring`: say so and propose to finish `/discover` first, or to go on with what is decided so far. No brief: the need or the ticket given.

**Where**: `.rico/discovery/<topic>/` (the brief's folder when there is a `BRIEF.md`, otherwise a kebab-case name from the need); for a ticket, `.rico/tickets/<KEY>/`.

## 1. Framing — `pm`

Run `pm` in "epic framing" phase with the brief or the need, and `UX.md` if there is one. Keep its session: step 3 resumes it. Check `EPICS-FRAMING.md`: outcomes numbered `O-n`, concrete requests to the analyst. Ask its business questions that change the cut, then rerun the same `pm`.

## 2. Code check — `analyst`

Run `analyst` in "refinement" mode on `EPICS-FRAMING.md`. Check `EPICS-ANALYSIS.md`: each request has an answer, a size per candidate block, and what imposes an order between blocks.

## 3. Epics — `pm`

Rerun the same `pm` in "epic slicing" phase. Check `EPICS.md`: every `O-n` is in an epic or under "left out"; no epic is a layer, a team or a release; an XL epic is cut again or flagged; the first epic to deliver is named with its reason.

## 4. Present

Show the epics in their order (diagram: what can start in parallel, what waits), with for each its outcome, its size, what it depends on, its main risk, and what is left out or postponed.

Question "Are the epics OK?": "Validate", "Correct" (rerun the same `pm` with the remark), "Stop", plus "Recheck a point" (rerun `analyst` on it, then the `pm`).

## 5. First slicing — `po`

The validated epics pass to the `po`. Run `po` in "first slicing" phase with `EPICS.md` and `EPICS-ANALYSIS.md`. If it flags an epic it cannot slice, show it and rerun the same `pm` on that epic, then the `po` again.

**Stop**: show, per epic, its stories in their order and its first story to build. Question "Is this first slicing OK?": "Validate", "Correct" (rerun the same `po`), "Stop", plus "Epics only" (keep the epics, drop this slicing: each epic will be sliced at its refinement).

This slicing is a first cut: no criteria, no code check per story. The refinement of each epic starts from it and may change it.

## 6. Next

The user creates the epics themselves (and the stories if they want them now) from the drafts of `EPICS.md` and `STORIES.md`. Then, one epic at a time and in their order:

- **Spec Driven Development** (see the "Workflow mode" section below, if present): `/spec` on the feature(s) the epic touches; `/refinement` after it only if the epic still needs to be cut into stories.
- **Otherwise**: `/refinement <epic key>` (or its section of `EPICS.md` while it has no key): the `po` starts from its first slicing, the `analyst` checks the code, the stories get their criteria; then `/build` story by story.

End with what is still open: questions with their contact, outcomes left out or postponed and their condition.
