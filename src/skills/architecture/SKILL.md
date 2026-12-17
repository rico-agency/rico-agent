---
name: architecture
description: Establishes or revises the project architecture (.rico/ARCHITECTURE.md, D-n decisions) with the architect agent, validated decision by decision by the user. Use when the user runs /architecture, asks to establish or revise the architecture, to add, modify or replace a decision, or from /rico-init.
argument-hint: "[establish | decision to add or revise]"
---

# Architecture

Everything happens in the main session. Each question offers "Validate", "Correct", "Stop", at most one specific option, and a free "Other" field.

## 1. Establish (file still the template, "establish" argument, or from `/rico-init`)

1. Ask whether an architecture document exists outside the repository (path to give), otherwise continue.
2. Run `architect` in "establish" mode. Keep its session ID.
3. Show the summary: layers, flows, contracts, then the table of decisions (number, title, status, proof), the gaps and the questions.
4. Validate decision by decision, the `to confirm` ones first (the `observed` ones can be validated as a block): "Validate" (status `validated`), "Correct" (the user says what, the same `architect` revises the entry), "Stop", plus "Remove" (the decision does not go in).
5. After validation, rerun the same `architect` to write `.rico/ARCHITECTURE.md` from the validated draft, then delete the draft.

## 2. Revise (a decision to add, modify or replace)

Run `architect` in "revise" mode with the request. Show the proposed diff. "Validate": rerun it to write; "Correct": it revises.

## 3. Effects

After each write, flag the tickets in progress (`.rico/tickets/*/PLAN.md` with `to do` steps) that cite a modified or replaced decision, without changing them.
