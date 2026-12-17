## Workflow mode: Spec Driven Development

This project works spec first. The spec is the source of truth and lives as long as the feature; tickets, plans and code follow it.

- Specs: `.rico/specs/<feature>/SPEC.md` (numbered requirements `R-n`, each with checkable acceptance criteria; out of scope; open questions), plus `PLAN.md` and `TASKS.md` of the current change. Index: `.rico/specs/INDEX.md` (feature → spec, status, tickets).
- A ticket starts with `/spec`: the spec of the feature is created or updated first, validated by the user, then planned. Never code a behavior that no `R-n` describes.
- A behavior change goes through the spec first (new or changed `R-n`, with its reason), never only through the code.
- `R-n` ids are never reused; a removed requirement stays, marked `removed (<date>, <reason>)`.

By role:

- **po**: writes the spec from the need (one `R-n` per behavior, criteria the user can check, out of scope explicit).
- **analyst**: checks the spec (ambiguities, contradictions with other specs and with `D-n` decisions, missing edge cases), then plans from it: each plan step and each task cites the `R-n` it implements; an `R-n` without a step is flagged.
- **dev**: implements tasks; a task needing a behavior not in the spec stops and asks for a spec change.
- **reviewer**: adds a "spec conformance" lens: each `R-n` touched is implemented and tested, nothing is implemented beyond the spec, code and spec do not disagree.
- **qa**: journeys and test cases come from the acceptance criteria of the `R-n`; the report cites them.
- **publisher**: the PR description lists the `R-n` covered (and the spec link).
- **retro**: reports code ↔ spec gaps and proposes spec updates.
