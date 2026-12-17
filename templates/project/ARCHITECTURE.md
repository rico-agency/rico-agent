# Architecture — {{projet}}

The project's backbone, one to two pages: the decisions that hold the code together and their reason, not a description of the code (the code and the repository guides are authoritative). Written by the `architect` agent during `/rico-init`, validated by the user, kept up to date by `/retro` and `/architecture`. Agents cite decisions by number (`D-1`).

## Overview

- What the system does, in two sentences.
- The parts (applications, services, packages) and their role.

## Layers and dependencies

- The layers and the allowed direction of dependencies (e.g. `presentation → application → domain ← infrastructure`).

## End-to-end flow

- The path of a piece of data from the source to the screen, and therefore the order in which a change crosses the zones.

## Contracts

| Contract | Producer | Consumers | Canonical path | Regeneration |
|---|---|---|---|---|
| … | … | … | … | … |

## Decisions

One entry per decision. Status: `observed` (imposed by the code or the guides), `to confirm` (inferred), `validated` (confirmed by the user), `replaced by D-x`. A decision is never deleted.

### D-1 — …
- **Applies to**: zones, layers or folders.
- **Prevents**: the concrete mistake the decision avoids.
- **Rule**: what to do and not do, precise and checkable.
- **Checked by**: compiler, lint, test, code search…
- **Why**: the reason. — status, date.

## Deferred decisions

| Decision | Who | When to revisit |
|---|---|---|

## References

- Repository guides to read per zone (`CONTRIBUTING.md`, `README.md`…).
