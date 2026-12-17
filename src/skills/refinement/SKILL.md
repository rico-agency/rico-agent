---
name: refinement
description: Preparation of a refinement of one or more tickets — the po frames, the analyst checks the code and its blind spots, the po slices into functional and/or technical, in parallel or in sequence; after the meeting, records the answers. Comes after `/epics` when the subject was bigger than a ticket. Use when the user runs /refinement or asks to prepare a refinement, an estimate, a slicing or the questions of a ticket.
argument-hint: "<KEY> [<KEY> …] [mockup link]"
---

# Refinement

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop when useful (given below), and always a free "Other" field (the question tool often adds it itself; otherwise, write "or answer freely"). A free answer is read and followed: change mode, ask a question, request a check, etc.

First read `.rico/PROJECT.md`. Everything happens in the main session: an agent does not run another agent, you are the one who passes the outputs along. Nothing is posted to the ticket tool without the user's approval.

Several tickets: run steps 1 to 3 for each, the tickets in parallel with each other.

A subject bigger than a ticket (a brief, an initiative, or a ticket that clearly holds several deliverable blocks) is not refined here: say so in one line and propose `/epics` first; each epic then comes back here to be sliced into stories.

## 1. Framing — `po`, phase 1

Run `po` in "framing" phase with the ticket and the mockup link if given, and, for an epic that came out of `/epics`, its section of `EPICS.md` and its first slicing in `STORIES.md` (a starting point the framing may change). Keep its session ID: phase 2 resumes it.

- "Mockup link missing from the ticket" and UI affected: ask the user for the link, then rerun the same `po`.
- Check `FRAMING.md`: numbered criteria, concrete requests to the analyst.

## 2. Code check — `analyst`, refinement mode

Run `analyst` in "refinement" mode with the path of `FRAMING.md`. Check `REFINEMENT-ANALYSIS.md`: each request from the po has an answer, two or three proofs checked here in the code.

## 3. Slicing — `po`, phase 2

Rerun **the same** `po` (same session) in "slicing" phase, with the path of `REFINEMENT-ANALYSIS.md`. Check `REFINEMENT.md`: each framing criterion is in a story, each sequential story says after what and why, no dependency cycle.

## 4. Present

Several tickets: table of ticket, slicing, number of stories (asynchronous / sequential), complexity, blocking questions, dependencies between tickets.

Per ticket: the need, the type of slicing and why, the stories with their order (diagram), the analyst's risks, the questions per contact with the recommended option. Links to `FRAMING.md`, `REFINEMENT-ANALYSIS.md` and `REFINEMENT.md`.

Question: "Validate", "Correct" (rerun the same `po` with the remark), "Stop", plus "Recheck a point" (rerun `analyst` on that point, then the `po`).

## 5. Answers, during or after the meeting

When the user gives answers, even without redoing the preparation:

- In `REFINEMENT.md`, add a dated entry to the log (no., answer, source, date) and update the status and the answer in the table.
- If an answer changes the slicing or the order, rerun the `po` in phase 2 with the answer; if it requires a code check, rerun `analyst` first. Say so in one sentence.
- If the ticket already has a `PLAN.md`, flag the affected steps without changing them.
- On request: the list of `open` or `deferred` questions per contact, and a summary comment proposed without being posted.

`/build` will then start from `REFINEMENT.md` and the analysis.
