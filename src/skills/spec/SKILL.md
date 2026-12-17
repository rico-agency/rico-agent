---
name: spec
description: Spec Driven Development — creates or updates the spec of a feature (numbered requirements R-n with checkable acceptance criteria) before any plan or code; po writes it, analyst checks it against the other specs and the D-n decisions, the user validates; `import` builds the specs of what already exists from the documents and the code. Use when the user runs /spec, or asks to write, update or check a spec, in a project in Spec Driven Development mode.
argument-hint: "<TICKET-KEY | need in a sentence> [feature]  |  import [folder or file]"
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

**Commit** — only when the specs folder is inside the repository (its path does not start with `.rico/`); otherwise skip this. Check the branch first: on the default or a protected branch, say so and propose a branch in the sheet's format before committing. Show the full commit message in the sheet's format (for instance `docs(spec): <feature> — R-3 added, R-1 changed`) and the files: only those of `.rico/specs/<feature>/` and `.rico/specs/INDEX.md`, nothing else that may be modified in the tree. Question "Commit the spec?": "Validate" (commit), "Correct" (the message or the files), "Stop" (left uncommitted, say so in the wrap-up), plus "Commit and push" (then `git push` of the current branch, never `--force`, never on a protected branch). A spec is never committed before its validation, and never pushed without one of these two answers.

## Import — specs of what already exists

Argument `import`, with or without a folder or a file. It gives a spec to features that were built or documented before Rico, so that the next ticket on them starts from a spec. Nothing is coded, and the source documents are never modified, moved or deleted.

### I1. Inventory

Read-only, in the main session. Look for what already describes the product: the folder or file given as argument, otherwise the usual places (`_bmad-output/`, `docs/`, `specs/`, `.specify/`, `openspec/`, files named PRD, epic, story, spec, requirements), then the flows and zones of `.rico/ARCHITECTURE.md` and `.rico/PROJECT.md`.

Group them into features (kebab-case) and show a table: `feature | documents found | zones of the code | size (S, M, L) | already in INDEX.md`. A document that describes work not yet built (a story with no code) is listed apart, under "Not built yet": it is a future ticket, not a spec to import.

Question "Which features to import?" (multiple choice, the smallest well-documented one recommended first; one feature per run is the safe pace), "Stop". No document at all: say so and propose to import from the code alone, feature by feature.

### I2. Survey — `analyst`

For each chosen feature, run `analyst` in "spec import" mode with the feature name, its documents and its zones. It writes `.rico/specs/<feature>/SOURCES.md` and decides nothing.

### I3. Draft — `po`

Run `po` in "spec" mode with `SOURCES.md` as the need. It writes `SPEC.md` as in step 2, with these rules: a behavior `documented and coded` becomes a requirement with both sources; `coded only` becomes a requirement marked `as built`, to be confirmed by the user; `documented only` and `contradiction` become open questions, never requirements.

### I4. Check and validate

Steps 3 and 4 as usual. At the validation, show first the contradictions and the `as built` requirements: these are the ones the user must settle. Status after "Validate": `validated (<date>, imported)`; `INDEX.md` updated with the documents used as sources.

End with what was left aside: features not imported, documents under "Not built yet", contradictions kept as open questions.

## Amendment

A single requirement to add or change while a ticket is being coded does not go through steps 1 to 4: the `do` skill handles it ("Change along the way"), with the same `po` and the same `analyst` on that requirement alone. Use this skill again when the change touches several requirements or another feature.

## 5. Next

Propose `/plan <KEY>`: the plan starts from the spec, each step cites the `R-n` it implements.
