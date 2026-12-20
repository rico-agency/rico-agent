# Contracts: the files Rico's agents share

<!-- Generated from contracts/files.json by `python3 scripts/validate.py --write`. Do not edit by hand. -->

Agents do not talk to each other: one writes a file, the next one reads it. This page lists every such file, who writes it and what it must hold. Paths are inside the project folder, `.rico/`, which is outside git unless said otherwise.

"session" is the main session of the AI tool, which writes only on the user's validation; "rico" is the `rico` command; "user" is you. "Read by" lists the agents whose prompt names the file.

## The project

| File | Written by | Then filled by | Read by | Kept for |
|---|---|---|---|---|
| `PROJECT.md` | session | — | analyst, architect, designer, dev-assistant, dev, pm, po, publisher, qa, retro, reviewer | the project |
| `ARCHITECTURE.md` | architect | — | analyst, dev-assistant, dev, pm, publisher, qa, retro, reviewer | the project |
| `ARCHITECTURE-DRAFT.md` | architect | — | — | until validated |
| `AGENTS.md` | user | — | analyst, architect, dev-assistant, dev, publisher, qa | the project |
| `INTEGRATIONS.md` | rico | — | designer | the project |
| `rules/<zone>.md` | session | — | architect, dev, qa, retro | the project |
| `memory/MEMORY.md` | session | — | retro | the project |
| `templates/PR.md` | publisher | — | — | the project |
| `extensions/<agents or skills>/<name>.md` | user | — | — | the project |

**`PROJECT.md`** — The project sheet: zones, commands, conventions, the tools to use. Every agent reads it first.

**`ARCHITECTURE.md`** — The decisions that hold the code together, and why. In Spec Driven Development it lives in the team folder of the repository, committed, next to the specs.

- Overview, layers and dependencies, end-to-end flow, contracts
- Decisions `D-n`: Applies to, Prevents, Rule, Checked by. A replaced decision is marked, never deleted

**`ARCHITECTURE-DRAFT.md`** — A proposed architecture, waiting for the user's validation.

**`AGENTS.md`** — The team rules every agent follows.

**`INTEGRATIONS.md`** — Code host, ticket tool and design tool of the project, and how to reach each one. Written by `rico connect`.

**`rules/<zone>.md`** — Five to ten rules of one zone of the code, taken from its references and the real code. In Spec Driven Development they live in the team folder of the repository, committed.

**`memory/MEMORY.md`** — What was learned on past tickets, kept after the user's choice.

**`templates/PR.md`** — The structure of a pull request description for this project.

**`extensions/<agents|skills>/<name>.md`** — Extra rules added to one agent or one command (`rico extend`).

## A ticket

| File | Written by | Then filled by | Read by | Kept for |
|---|---|---|---|---|
| `tickets/<KEY>/FRAMING.md` | po | — | analyst, pm, retro | the ticket |
| `tickets/<KEY>/REFINEMENT-ANALYSIS.md` | analyst | — | po, retro | the ticket |
| `tickets/<KEY>/REFINEMENT.md` | po | — | analyst, publisher, qa, retro, reviewer | the ticket |
| `tickets/<KEY>/ANALYSIS.md` | analyst | — | dev, pm, po, publisher, qa, retro, reviewer | the ticket |
| `tickets/<KEY>/PLAN.md` | analyst | session | dev, publisher, qa, retro, reviewer | the ticket |
| `tickets/<KEY>/TRACE.md` | analyst | dev, session, qa | publisher, retro, reviewer | the ticket |
| `tickets/<KEY>/RETRO.md` | session | — | — | the ticket |
| `tickets/<KEY>/EXPECT.lock` | rico | — | dev, publisher, qa | the ticket |
| `tickets/<KEY>/fakes/<name>.fake` | qa | — | — | the ticket |
| `tickets/<KEY>/UX.md` | designer | — | analyst, pm, po | the ticket |
| `qa/<KEY>/TEST-CASES.md` | qa | — | — | the ticket |
| `qa/<KEY>/REPORT.md` | qa | — | publisher | the ticket |
| `pr/<KEY>.md` | publisher | — | analyst | the ticket |
| `pr/<KEY>-feedback.md` | publisher | analyst | — | the ticket |

**`tickets/<KEY>/FRAMING.md`** — The need, its criteria, and what the analyst must look at.

**`tickets/<KEY>/REFINEMENT-ANALYSIS.md`** — What the code says about the ticket: affected code, risks, blind spots, complexity.

**`tickets/<KEY>/REFINEMENT.md`** — The ticket sliced: functional and technical parts, order, open questions.

**`tickets/<KEY>/ANALYSIS.md`** — Business rules and acceptance criteria, numbered `C-n`, with the affected code and the questions.

**`tickets/<KEY>/PLAN.md`** — Commit-sized steps. The code follows it step by step.

- At the top: `baseline_revision` once validated, `expected:` once the expected tests are locked or declined, `readiness:` after the gate, `quick: true` on the short path
- Per step: number, title, zone, status; touched files; tests; verifiable completion criterion; decisions `D-n`; commit title
- Blind spots, each one pointing to its step or listed as a risk or a question

**`tickets/<KEY>/TRACE.md`** — Traceability: one line per thing that must be true at the end, followed to its proof.

- `| Item | Plan step | Code | Test | Review | Acceptance |`
- Items are `C-n`, or `R-n` and `N-n` in Spec Driven Development. Ids are never renumbered

**`tickets/<KEY>/RETRO.md`** — Trace that the retro of the ticket was done: its date and the lessons kept. `rico clean` asks for it before it deletes the ticket's folder.

**`tickets/<KEY>/EXPECT.lock`** — The expected tests of the ticket, locked: one fingerprint per file, the commit they were locked at, and a dated line per later change. Written by `rico expect lock`, checked by `rico expect check`, never edited by hand.

**`tickets/<KEY>/fakes/<name>.fake`** — One plausible mistake to put in the code: `file: <path>`, the exact lines to replace (`- `), the lines that replace them (`+ `). `rico expect selftest` puts each one in the code, runs the tests and brings the code back: the tests must fail.

**`tickets/<KEY>/UX.md`** — User journeys, screens, states and content; or what a mockup says, with the values for the code.

**`qa/<KEY>/TEST-CASES.md`** — Test cases a person can play by hand.

**`qa/<KEY>/REPORT.md`** — What was tested, by whom, the result of each case and the evidence.

**`pr/<KEY>.md`** — The pull request: metadata at the top, then the description.

**`pr/<KEY>-feedback.md`** — The open threads of a pull request and what is proposed for each.

- `n° | author | file:line | one-line feedback | proposal | decision`, then one section per thread

## Before the tickets

| File | Written by | Then filled by | Read by | Kept for |
|---|---|---|---|---|
| `discovery/<topic>/BRIEF.md` | pm | — | designer, po | the topic |
| `discovery/<topic>/UX.md` | designer | — | analyst, pm, po | the topic |
| `discovery/<topic>/EPICS-FRAMING.md` | pm | — | analyst | the topic |
| `discovery/<topic>/EPICS-ANALYSIS.md` | analyst | — | pm, po | the topic |
| `discovery/<topic>/EPICS.md` | pm | — | po | the topic |
| `discovery/<topic>/STORIES.md` | po | — | — | the topic |
| `discovery/<topic>/TICKETS.md` | session | — | — | the topic |

**`discovery/<topic>/BRIEF.md`** — The problem, the options compared, the decision: scope, out of scope, success signals.

**`discovery/<topic>/UX.md`** — User journeys for a topic that has no ticket yet.

**`discovery/<topic>/EPICS-FRAMING.md`** — The epics proposed for a big subject, before the analyst sizes them.

**`discovery/<topic>/EPICS-ANALYSIS.md`** — Order, size and risks of the proposed epics.

**`discovery/<topic>/EPICS.md`** — The epics, decided.

**`discovery/<topic>/STORIES.md`** — A first slicing of each epic into stories.

**`discovery/<topic>/TICKETS.md`** — Ticket drafts from a brief. The user creates the tickets.

## Spec Driven Development

| File | Written by | Then filled by | Read by | Kept for |
|---|---|---|---|---|
| `specs/<feature>/SPEC.md` | po | analyst | designer | the project (in the repository, committed) |
| `specs/<feature>/SOURCES.md` | analyst | — | po | the project (in the repository, committed) |
| `specs/<feature>/UX.md` | designer | — | analyst, pm, po | the project (in the repository, committed) |
| `specs/INDEX.md` | session | — | analyst, po | the project (in the repository, committed) |
| `specs/PRODUCT.md` | po | — | analyst, designer, pm | the project (in the repository, committed) |
| `DESIGN.md` | designer | — | — | the project (in the repository, committed) |
| `audits/<feature>-<date>.md` | analyst | — | — | the project |

**`specs/<feature>/SPEC.md`** — The source of truth of a feature: what it must do.

- Status, context, requirements `R-n` with acceptance criteria and source, out of scope, open questions, history
- An id is never reused or renumbered; a removed requirement stays, marked removed
- The analyst adds the "Check" section, above "History", which is last: one dated line per requirement added, changed or removed, with the ticket and the reason

**`specs/<feature>/SOURCES.md`** — What exists before a spec is imported: documented, coded, or both, and the contradictions.

**`specs/<feature>/UX.md`** — What the user sees and does in a feature, next to its spec and kept true as long as it lives.

- Journeys `J-n` with the `R-n` they serve, screens, states with the requirement that asks for each, content, formats, values for the code, mockup links, open points, history
- Only what lasts: the questions, gaps and review findings of a ticket stay in the ticket's `UX.md`

**`specs/INDEX.md`** — The list of specs: `feature | spec | status | tickets`.

**`specs/PRODUCT.md`** — What every feature shares: vision, users, non-functional requirements `N-n`, glossary.

**`DESIGN.md`** — The design system of the product: what every screen shares. In the team folder of the repository, next to the architecture.

- Sources, foundations (tokens), shared components, patterns, formats, accessibility, content
- Rules `U-n`: Applies to, Rule, Checked by, Why. An id is never reused; a replaced rule is marked, never deleted
- It points to the design documents of the repository instead of copying them

**`audits/<feature>-<date>.md`** — Whether the code still does what a validated spec says, requirement by requirement.
