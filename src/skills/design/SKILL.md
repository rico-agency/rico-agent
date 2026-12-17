---
name: design
description: UX/UI with the designer agent — writes the user journeys, screens and states before a spec or a ticket, reads the mockup with the project's design tool (Figma or any other configured) and lists what is missing, or reviews what was built against the mockup and the design system. Use when the user runs /design, asks for journeys or screens, a mockup check, or a UX/UI review.
argument-hint: "<topic | TICKET-KEY> [journeys|mockup|review] [mockup link or file]<!-- sdd --> | system<!-- /sdd -->"
---

# Design

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop, and always a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent (same session).

Optional, never a gate: a change the user does not see needs none of this. Nothing is coded, and nothing is written in the design tool.

Read `.rico/PROJECT.md` and `.rico/INTEGRATIONS.md` ("Design" section: the tool and how to reach it). No design tool set: say so in one line (`rico connect` sets one); the journeys work without it, the mockup needs a link, a file or screenshots from the user.

**Where**: a ticket key writes in `.rico/tickets/<KEY>/UX.md`; a topic writes in `.rico/discovery/<topic>/UX.md`, next to its `BRIEF.md` if there is one.

**Which mode**, if not given as argument: "review" when the ticket has code (a `PLAN.md` with steps `done`); otherwise "mockup" when a link or a file is given or the ticket carries one; otherwise "journeys". Say which one and why in one line.

## Journeys

Run `designer` in "journeys" mode with the brief, the ticket or the need. Ask its questions, then rerun the same `designer` with the answers.

**Stop**: show the journeys, the screens with their states, and what is reused from the existing product. Question "Are the journeys OK?": "Validate", "Correct", "Stop", plus "Read the mockup" (if one exists: go on with the next section).

## Mockup

Run `designer` in "mockup" mode with the link or the file. If it returns "Mockup not read", give the reason and ask the user for another way in (a link to the exact frame, an export, screenshots); never go on as if it had been read.

**Stop**: show the frames read and the gaps, the blocking ones first. Question "What about these gaps?": "Validate" (they become questions for the next step, each with its contact), "Correct" (the user answers some now: rerun the same `designer`), "Stop".

## Review

Run `designer` in "review" mode with the ticket, the renders available (the acceptance-testing screenshots first) and the mockup link.

**Stop**: show the findings from most to least visible. Question "Which findings to fix?" (multiple choice, the most visible recommended), "Stop". Nothing is fixed here: each chosen finding goes back through `/do` as a step, or is noted for the PR description if the user accepts it as it is.

<!-- sdd -->
## System

Argument `system`. One file, `.rico/DESIGN.md`, above the features: the design system of the product, read by every spec and every UX review, never repeating them.

Read-only, in the main session, look for what already describes the design: the folder or file given as argument, otherwise the usual places (`_bmad-output/`, `docs/`, files named DESIGN, EXPERIENCE, BRAND, design system, style guide), the design tool of `INTEGRATIONS.md`, and the theme and shared components of each zone of the sheet. Show what was found and ask which sources count.

Run `designer` in "system" mode with these sources and the current `DESIGN.md` if it exists. Ask its questions, then rerun the same `designer` with the answers.

**Stop**: show the sources, the components and the rules `U-n` with their status, the `to confirm` ones first. Question "Is the design system OK?": "Validate" (the validated rules pass to `validated`), "Correct", "Stop". The file is versioned with the specs: commit it only on the user's approval, as the "Workflow mode" section says.

<!-- /sdd -->
## Next

- After journeys or mockup: <!-- sdd -->`/spec`, or `/plan <KEY>` for a change that edits no spec<!-- /sdd --><!-- agentic -->`/refinement <KEY>` or `/plan <KEY>`<!-- /agentic -->. `UX.md` is read by the `po` and the `analyst`: states become criteria, and the "Values for the code" section is what the code agents get.
- After a review: `/do <KEY>` for the findings to fix.

End with what is still open: questions with their contact, states or formats the mockup does not show, what was not looked at.
