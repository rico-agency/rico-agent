---
name: discover
description: Discovery before any ticket or spec — frames the problem behind an idea, explores options with the user (brainstorming), compares them and writes a brief with the decision; the pm agent writes, the analyst sizes, the user decides. Works the same in Agentic workflow and in Spec Driven Development; only the next step differs. Use when the user runs /discover, wants to explore or brainstorm an idea, hesitates on what to build, or asks for a brief.
argument-hint: "<idea, problem or feedback in a sentence | TICKET-KEY …> [topic]"
---

# Discover

**Stops**: each stop asks a single question with always the same base options — "Validate", "Correct" (the user says what), "Stop" — at most one option specific to the stop, and always a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent (same session).

Optional, never a gate: a bug fix or a clear small ticket does not go through here. Nothing is coded, no ticket is created, nothing is posted anywhere.

Read `.rico/PROJECT.md`, `.rico/INTEGRATIONS.md` and, if it exists, the product sheet (`.rico/specs/PRODUCT.md`). Choose the `<topic>` (kebab-case) from the idea; if `.rico/discovery/<topic>/BRIEF.md` exists, show its status and propose to resume at the first phase not done.

## 1. Problem — `pm`

Run `pm` in "problem" phase with the idea, the tickets or the feedback given. Ask its questions that change the direction, then rerun the same `pm` with the answers.

**Stop**: show the problem, the outcome wanted, the facts and the assumptions. Question "Is this the right problem?": "Validate", "Correct", "Stop", plus "It is already clear" (skip the exploration: go to step 3 with the user's solution as the only option besides "do nothing" and the smallest version).

## 2. Explore — here, with the user

The exploration is a conversation: it happens in the main session, not in an agent. Its goal is to widen before choosing; nothing is judged during it.

Choose one or two techniques that fit the problem, say which and why in one line, and lead them one question at a time:

- **Five whys**: when the request is a solution, or the cause is unclear. Ask "why" on each answer until the cause no longer moves.
- **How might we…**: when the problem is clear and the ideas are few. Turn the problem into three or four differently angled questions, and collect ideas on each.
- **Inversion**: when ideas all look alike. "How would we make this worse?", then turn each answer around.
- **Pre-mortem**: when one idea already dominates. "It is six months from now and it failed: why?"

Rules: propose ideas yourself, clearly marked as yours, and at least one the user will probably refuse; never more than one question per message; stop when two rounds bring nothing new, or when the user says so. Keep notes: ideas kept, ideas rejected with the reason, the user's words.

No stop here: end with the list of ideas kept and ask only "Anything to add before comparing?" (free answer).

## 3. Options — `pm`, sized by `analyst`

Rerun the same `pm` in "options" phase with the notes. If it lists requests to the analyst, run `analyst` on them for a rough size and feasibility (S, M, L, XL, with the reason and the zones; no plan), then rerun the same `pm` with the answers.

**Stop**: show the comparison table and the recommendation. Question "Which option?": "Validate" (the recommended one), "Correct" (another option, or a mix the user describes), "Stop", plus "Explore more" (back to step 2 on the point the user names).

## 4. Decision — `pm`

Rerun the same `pm` in "decision" phase with the choice and the remarks.

**Stop**: show the decision, the scope in and out, the success signals and the open risks. Question "Is the brief OK?": "Validate", "Correct", "Stop".

After "Validate", the brief is `decided`. It stays in `.rico/discovery/`, outside git: it is a working document.

## 5. Next

Say what the brief hands over, then recommend one next step among those below and ask a single question "What next?": "Validate" (run the recommended skill here, with the brief as its starting point and all its own stops), "Correct" (another of these steps), "Stop" (the brief is kept; any of these commands can be run later on the same `<topic>`). Never run a next step without this answer.

- **Spec Driven Development** (see the "Workflow mode" section below, if present): `/spec` with the brief as the need — the feature(s) it touches, one requirement per outcome of the scope. The glossary terms and the non-functional requirements the brief proposes go through `/spec product`.
- **A scope too big for a few tickets**, in either way of working: `/epics <topic>` first — the `pm` cuts the brief into epics, sized and ordered with the `analyst`, then the `po` gives their first slicing into stories; each epic is then refined or specified on its own.
- **Otherwise**: one ticket draft per outcome of the scope (title, need in three sentences, criteria, out of scope), written in `.rico/discovery/<topic>/TICKETS.md`. The user creates the tickets themselves; then `/refinement <KEY>` if a ticket is big or vague, or `/build <KEY>`.

If the scope touches what the user sees, propose `/design <topic>` before that step: journeys, screens and states, written next to the brief.

End with what is still open: assumptions to check and who checks them, postponed items and their condition.
