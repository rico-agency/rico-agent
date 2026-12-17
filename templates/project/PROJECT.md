# Project sheet — {{projet}}

Read by every Rico agent and skill. Everything specific to the project is here; the rest is in `AGENTS.md` and `memory/` of this folder (`.rico/` in the repository), in the architecture (`ARCHITECTURE.md`) and in the rules per zone (`rules/`). The architecture and the rules are in this folder too; in Spec Driven Development they are in the team folder of the repository, committed with the specs.

## Repository and working folder

- Main checkout: `{{depot}}`. Code there, on the ticket branch.
- Working files: `.rico/tickets/<KEY>/` (`SLICING.md`, `REFINEMENT.md`, `ANALYSIS.md`, `PLAN.md`).
- Read-only worktree for another branch: `git worktree add …` then `rico link {{projet}} <worktree>`.

## Tickets and mockups

- Tools (code host, tickets, design) and how to reach them: `INTEGRATIONS.md`, set with `rico connect`.
- Key: `XXX-1234`.
- Mockup: Figma through the Figma MCP / other. Values to copy into `ANALYSIS.md` for the dev agents.

## Zones

| Zone | Folder | Dev agent | Rule | References to read in full |
|---|---|---|---|---|
| `BACK` | `…` | `dev` | `rules/back.md` | `CONTRIBUTING.md` |
| `FRONT` | `…` | `dev` | `rules/front.md` | `…` |

- Step order: `BACK`, then `FRONT`.

## Git, MR and CI

- Commit: `[KEY][ZONE] …`.
- MR / PR: `glab` or `gh` (GET-only reads for agents), target branch.
- PR title: format (by default, the commit format).
- PR description: template in `templates/PR.md` (expected and forbidden sections), ticket link.
- CI: …

## Default checks

- Commands: format, analysis, tests per zone.
- `memory/` notes to read for every review.
- Project-specific edge cases: …

## Acceptance testing

- Environments and URLs (local, staging…), test accounts or roles (no passwords).
- Targets: API, web (widths), iOS / Android app (simulator, device).
- Commands to launch each target.
- Test data: allowed or not, where, how to name and delete it.

## Available finishing steps

- Review (automatic), walkthrough, acceptance testing (`/acceptance-testing`), PR (`/pr`), CI.

## Stronger model

Suggest, never launch without approval: architecture, multi-layer bug with no known cause, large MR, critical flow, agent that failed twice.
