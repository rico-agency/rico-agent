---
name: spec
description: Spec Driven Development — creates or updates the spec of a feature (numbered requirements R-n with checkable acceptance criteria) before any plan or code; po writes it, analyst checks it against the other specs and the D-n decisions, the user validates. Use when the user runs /spec, or asks to write, update or check a spec, in a project in Spec Driven Development mode.
argument-hint: "<TICKET-KEY | need in a sentence> [feature]"
---

# Spec

Every question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent.

Read `.rico/PROJECT.md`, `.rico/INTEGRATIONS.md`, `.rico/ARCHITECTURE.md` and `.rico/specs/INDEX.md` (create it if missing: table `feature | spec | status | tickets`).

## 1. Which feature?

From the ticket (read with the tool of `INTEGRATIONS.md`) or the need, find in `INDEX.md` the feature(s) it touches. Question "Feature": the existing spec to update, or a new feature name (kebab-case), or several if the need spans them.

## 2. Draft — `po`

Run `po` in "spec" mode with the need, the ticket, the mockup link, and the current `SPEC.md` if it exists. It writes `.rico/specs/<feature>/SPEC.md`:

- Context: the need in three sentences, the users concerned.
- Requirements: `R-n — <behavior>`, each with acceptance criteria (Given / When / Then or a checkable list) and its source (ticket, PO decision, mockup).
- Out of scope, explicit.
- Open questions, with a recommended option.
- Changes: for an existing spec, the `R-n` added, changed or removed (removed ones stay, marked `removed (<date>, <reason>)`; ids are never reused).

## 3. Check — `analyst`

Run `analyst` in "spec check" mode: ambiguous or uncheckable criteria, contradictions with other specs and with `D-n` decisions, edge cases and error states missing, impact on existing code (what already does it, what will change). It writes its findings at the end of `SPEC.md` under "Check" and returns them.

## 4. Validate

Show the requirements, the out of scope, the questions and the check findings. Question "Is the spec OK?": "Validate", "Correct" (the user says what; rerun the same `po`, then the same `analyst` on the changes), "Stop", plus "Answer the questions" (ask them, then rerun `po` with the answers).

After "Validate": status `validated (<date>)` at the top of `SPEC.md`, `INDEX.md` updated (feature, spec, status, ticket).

## 5. Next

Propose `/plan <KEY>`: the plan starts from the spec, each step cites the `R-n` it implements.
