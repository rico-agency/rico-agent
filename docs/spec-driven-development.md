# Two ways of working

Chosen right after the language at `rico init`, changed any time with `rico mode [agentic|sdd]`.

In Spec Driven Development the agents write all the code: you specify, validate and review. `/do` runs autonomous without asking (or step by step with `step`), and the "I code myself" mode and the `dev-assistant` agent are not installed.

In Spec Driven Development the specs are the one thing Rico writes **inside the repository**: a folder you choose (`docs/specs` by default), committed and pushed with the code after your validation, so they follow the branches and reach the team. Answer `-` to keep them outside git, in the project folder. Tickets, plans, traceability tables and reports stay outside git either way.

- **Agentic workflow**: the ticket is the source; `/refinement` → `/plan` → `/do` → review → `/pr`. Working files are disposable after delivery.
- **Spec Driven Development**: the spec is the source of truth and lives on in `docs/specs/<feature>/SPEC.md`, in the repository (requirements `R-n` with acceptance criteria). `/spec` (po writes, analyst checks, you validate) → `/plan` (each step cites its `R-n`) → `/do` → review against the spec → acceptance testing from the criteria → `/pr` (lists the `R-n`). Same agents; the rules of `src/modes/sdd.md` are added to each of them.

## Spec commands

`/spec import [folder]` (Spec Driven Development) gives a spec to what already exists: it lists the documents found (BMAD output, `docs/`, PRD, stories…) and the zones of the code, the analyst surveys each chosen feature in `SOURCES.md` (documented and coded, coded only, documented only, contradiction), the po drafts the spec from it, and you settle the contradictions. Source documents are never modified.

`/spec audit [feature]` (Spec Driven Development) checks that the code still does what a validated spec says: per requirement, respected, untested, diverges, not implemented or not checkable, plus the behaviors the spec does not describe. You settle each drift: the spec is right (a ticket to fix the code), the code is right (the spec is amended and committed), or later. The audit report stays outside git.

`/spec product` (Spec Driven Development, optional) writes `PRODUCT.md` in the specs folder: vision, users, non-functional requirements `N-n` (each with a measure) and glossary. Every spec uses its words and cites the `N-n` that apply; they get their own lines in `TRACE.md` and are checked by the audit.

---

Back to the [README](../README.md).
