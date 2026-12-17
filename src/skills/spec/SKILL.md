---
name: spec
only: sdd
description: Spec Driven Development — creates or updates the spec of a feature (numbered requirements R-n with checkable acceptance criteria) before any plan or code; po writes it, analyst checks it against the other specs and the D-n decisions, the user validates; `import` builds the specs of what already exists from the documents and the code; `audit` compares the code to a validated spec and lists the drift; `product` writes what all specs share (vision, users, non-functional requirements, glossary). Use when the user runs /spec, or asks to write, update or check a spec, in a project in Spec Driven Development mode.
argument-hint: "<TICKET-KEY | need in a sentence> [feature]  |  import [folder or file]  |  audit [feature]  |  product"
---

# Spec

Every question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field. Agents cannot ask questions: they write them at the top of their output, the main session asks, then reruns the **same** agent.

Read `.rico/PROJECT.md`, `.rico/INTEGRATIONS.md`, `.rico/ARCHITECTURE.md`, `.rico/specs/INDEX.md` (create it if missing: table `feature | spec | status | tickets`) and `.rico/specs/PRODUCT.md` if it exists. Without `PRODUCT.md`, everything below works; propose `/spec product` once, in one line, without blocking.

## 1. Which feature?

From the ticket (read with the tool of `INTEGRATIONS.md`) or the need, find in `INDEX.md` the feature(s) it touches. Question "Feature": the existing spec to update, or a new feature name (kebab-case), or several if the need spans them.

## 2. Draft — `po`

Run `po` in "spec" mode with the need, the ticket, the mockup link, and the current `SPEC.md` if it exists. It writes `.rico/specs/<feature>/SPEC.md`:

- Context: the need in three sentences, the users concerned.
- Requirements: `R-n — <behavior>`, each with acceptance criteria (Given / When / Then or a checkable list) and its source (ticket, PO decision, mockup).
- Out of scope, explicit.
- Open questions, with a recommended option.
- History, the last section of the file: one dated line per requirement added, changed or removed, with the ticket and the reason (removed ones stay in the requirements, marked `removed (<date>, <reason>)`; ids are never reused).

## 3. Check — `analyst`

Run `analyst` in "spec check" mode: ambiguous or uncheckable criteria, contradictions with other specs and with `D-n` decisions, edge cases and error states missing, impact on existing code (what already does it, what will change). It writes its findings at the end of `SPEC.md` under "Check" and returns them.

## 4. Validate

Show the requirements, the out of scope, the questions, the check findings and the new lines of "History". Question "Is the spec OK?": "Validate", "Correct" (the user says what; rerun the same `po`, then the same `analyst` on the changes), "Stop", plus "Answer the questions" (ask them, then rerun `po` with the answers).

After "Validate": status `validated (<date>)` at the top of `SPEC.md`, the new lines of "History" carry this date and the ticket key, `INDEX.md` updated (feature, spec, status, ticket). After "Correct" or "Stop", the lines of a change that was not validated are removed with it: "History" only tells what was validated.

**UX of the feature** — only for a change the user sees, when a `UX.md` exists for the ticket or its topic (`.rico/tickets/<KEY>/UX.md`, `.rico/discovery/<topic>/UX.md`) or when `.rico/specs/<feature>/UX.md` already exists. Run `designer` in "feature" mode with the feature, the validated `SPEC.md` and these files: it writes or updates `.rico/specs/<feature>/UX.md`, what the user sees and does in the feature, kept with its spec. Its questions for the `po` are asked; one that changes a requirement goes back to step 2. Question "Is the UX of the feature OK?": "Validate", "Correct" (rerun the same `designer`), "Stop", plus "Skip" (the spec goes on without it: say so in the wrap-up). A change the user sees with no `UX.md` anywhere: say in one line that `/design <KEY>` would write the journeys, and go on.

**Commit** — the specs are versioned with the code. Check the branch first: on the default or a protected branch, say so and propose a branch in the sheet's format before committing. Show the full commit message in the sheet's format (for instance `docs(spec): <feature> — R-3 added, R-1 changed`) and the files: only those of `.rico/specs/<feature>/` and `.rico/specs/INDEX.md`, nothing else that may be modified in the tree. Question "Commit the spec?": "Validate" (commit), "Correct" (the message or the files), "Stop" (left uncommitted, say so in the wrap-up), plus "Commit and push" (then `git push` of the current branch, never `--force`, never on a protected branch). A spec is never committed before its validation, and never pushed without one of these two answers.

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

## Product — what all specs share

Argument `product`. One file, `.rico/specs/PRODUCT.md`, above the features: it is read by every spec and never repeats them.

1. **Draft — `po`** in "product" mode, with the product documents found (PRD, vision, brief, README; the folder given as argument, otherwise the usual places of the import), `.rico/PROJECT.md`, `INDEX.md` and the current `PRODUCT.md` if it exists.
2. **Check — `analyst`** in "spec check" mode on `PRODUCT.md`: each `N-n` checkable (a measure, a way to verify it), no contradiction with a `D-n` decision or with a validated spec, each glossary term used consistently in the specs (cite the spec that uses another word).
3. **Validate**: show the vision, the users, the `N-n`, the glossary and the findings. Question "Is the product sheet OK?": "Validate", "Correct", "Stop", plus "Answer the questions". After "Validate": status `validated (<date>)`, then the commit question of step 4.

A change to `PRODUCT.md` later goes the same way; a changed or new `N-n` lists the validated specs it affects, without rewriting them.

## Audit — does the code still do what the spec says?

Argument `audit`, with or without a feature. It runs outside any ticket, on the current branch. Nothing is coded and no spec is changed before the user has settled each drift.

### A1. Which features

The feature given as argument, otherwise question "Which features to audit?" (multiple choice among the `validated` specs of `INDEX.md`; those touched by the most tickets since their last audit recommended first), "Stop". A spec still `draft` is not audited: say so.

### A2. Audit — `analyst`

For each feature, run `analyst` in "spec audit" mode. It writes `.rico/audits/<feature>-<date>.md` and decides nothing.

### A3. Settle each drift

Show the summary (requirements per verdict), then the drifts from most to least severe. For each one, propose which side is right and why (a test, a `D-n` decision, a ticket or a dated source settles it; otherwise say that nothing does). Question "Drift on R-n: <one line>": "Validate" (the proposed side), "Correct" (the other side, or another wording), "Stop", plus "Later" (kept as an open question in the spec, dated). Similar drifts may be asked together, never more than five at once.

- **The spec is right**: the code is to fix. Nothing is fixed here: the drift goes to the list "Code to fix", with a proposed ticket title and the `R-n`; the user creates the tickets, then `/plan`.
- **The code is right**: the spec is to amend. Collected for A4.
- **Behavior the spec does not describe**: "Validate" adds a requirement (A4), "Correct" marks it to remove from the code (list "Code to fix"), "Later" keeps it as a question.

### A4. Apply to the spec

If at least one amendment was decided: rerun the same `po` in "spec" mode as amendments (one per decision, source "audit <date>, user decision"), then the same `analyst` in "spec check" on those requirements. Show them, question "Are the amendments OK?", then the commit question of step 4. Add to the spec's "History": `audit (<date>): <n> respected, <n> amended, <n> to fix in the code, <n> later`.

End with the lists: code to fix (proposed tickets), amended requirements, questions kept for later, what could not be checked.

## Amendment

A single requirement to add or change while a ticket is being coded does not go through steps 1 to 4: the `do` skill handles it ("Change along the way"), with the same `po` and the same `analyst` on that requirement alone. Use this skill again when the change touches several requirements or another feature.

## 5. Next

Propose `/plan <KEY>`: the plan starts from the spec, each step cites the `R-n` it implements.
