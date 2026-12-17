## Workflow mode: Spec Driven Development

This project works spec first. The spec is the source of truth and lives as long as the feature; tickets, plans and code follow it.

- Specs: `.rico/specs/<feature>/SPEC.md` (numbered requirements `R-n`, each with checkable acceptance criteria; out of scope; open questions; the analyst's check). The plan of a change stays with its ticket, in `.rico/tickets/<KEY>/PLAN.md`: its steps are the tasks, there is no separate task list. Index: `.rico/specs/INDEX.md` (feature → spec, status, tickets).
- A feature built or documented before Rico gets its spec with `/spec import` (documents and code surveyed, contradictions asked, nothing coded).
- `.rico/specs/PRODUCT.md` (`/spec product`, optional) is above the features: vision, users, non-functional requirements `N-n` and glossary. Specs use its words and cite the `N-n` that apply instead of restating them.
- `/spec audit` compares the code to a validated spec outside any ticket: each drift is settled by the user (fix the code, amend the spec, or later), never by an agent.
- A ticket that changes what the feature must do starts with `/spec`: the spec of the feature is created or updated first, validated by the user, then planned. Never code a behavior that no `R-n` describes.
- **Small changes skip the spec.** A change that leaves the expected behavior exactly as the spec states it does not go through `/spec`: a bug where the code disagrees with a `R-n`, a refactor, a wording that no `R-n` fixes, a dependency, tooling, tests. It goes straight to `/quick` (or `/plan` when it is not small), and its plan names the `R-n` it restores or touches, or says `no requirement concerned`. No `TRACE.md` for it, and the readiness gate does not ask for a validated spec. The test, asked before anything else: "after this change, does the spec still say the truth without being edited?" Yes: small change. No, or nobody can tell: it is a behavior change, go through `/spec`. A feature that has no spec yet is not blocked for a small change: say once that it has none and that `/spec import` would give it one.
- A behavior change goes through the spec first (new or changed `R-n`, with its reason), never only through the code.
- `.rico/tickets/<KEY>/TRACE.md` follows each `R-n` of the change from its plan step to its code, test, review and acceptance result.
- Before coding, the readiness gate of `/do` blocks on a spec not validated, a `R-n` still pending or without a checkable criterion, a check left `to correct`, or a spec changed after the plan.
- **The agents write all the code.** The user specifies, validates and reviews; they do not code and are not guided to code. In `/do` and `/build`, do not ask who codes: the code agents run in autonomous mode once the plan is validated and the readiness gate passed (`step` as argument keeps a validation per step, still coded by the agent). The "I code myself" mode, the "I'll code it myself" option and the `dev-assistant` agent do not exist in this way of working: never offer them. Autonomous still stops at every blocker and never pushes.
- `R-n` ids are never reused; a removed requirement stays, marked `removed (<date>, <reason>)`.
- Each spec ends with its "History": one dated line per requirement added, changed or removed, with the ticket and the reason. Read it before changing a requirement: it says why it is the way it is.

By role:

- **po**: writes the spec from the need (one `R-n` per behavior, criteria the user can check, out of scope explicit).
- **analyst**: in "quick" mode, answers `not quick` when the change needs the spec edited, and names the `R-n`. Checks the spec (ambiguities, contradictions with other specs and with `D-n` decisions, missing edge cases), then plans from it: each plan step cites the `R-n` it implements; an `R-n` without a step is flagged.
- **dev**: implements the plan steps; a step needing a behavior not in the spec stops and asks for a spec change (`/do`, "Change along the way": one `R-n` amended, checked and validated, then the plan and the traceability table).
- **reviewer**: adds a "spec conformance" lens: each `R-n` touched is implemented and tested, nothing is implemented beyond the spec, code and spec do not disagree. On a small change (no spec edit): the diff changes no behavior that a `R-n` states and adds none; if it does, it is a blocking finding, "behavior change without a spec change".
- **qa**: journeys and test cases come from the acceptance criteria of the `R-n`; the report cites them.
- **publisher**: the PR description lists the `R-n` covered (and the spec link).
- **retro**: reports code ↔ spec gaps and proposes spec updates.
