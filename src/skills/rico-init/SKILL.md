---
name: rico-init
description: Scan of a project linked to Rico — fills in the .rico/PROJECT.md project sheet, the per-zone rules and the memory, checks the useful MCPs, proposes code agents suited to the project with their model and effort, then installs them. Use when the user runs /rico-init or asks to configure Rico on the project.
---

# Rico — project scan and agents

Prerequisite: `.rico/` exists at the repository root (link set by `rico install`) with `rico.json`. Otherwise, tell the user to run `rico install` in the repository and stop.

Never write in the repository: everything goes into `.rico/` (outside git). Ask the questions in the main session, one step at a time, and nothing is written before the user's approval.

## 1. Scan

Read-only, possibly with exploration subagents that return a short summary:

- Stack and zones: top-level folders, manifests (`package.json`, `pubspec.yaml`, `build.gradle*`, `Cargo.toml`, `pyproject.toml`, `go.mod`…), monorepo or not.
- Existing references: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `README.md`, lint and format configs, per zone.
- Format, analysis and test commands per zone (scripts, Makefile, CI).
- CI: `.gitlab-ci.yml`, `.github/workflows/`, other.
- PR: the repository's team template (`.github/pull_request_template.md`, `.gitlab/merge_request_templates/`), title, label and reviewer conventions seen in the latest merged PRs; note them for the "Conventions" section of `.rico/templates/PR.md` (validated at the first `/pr`).
- Git: MR tool (`glab` if GitLab remote, `gh` if GitHub), commit format taken from `git log --oneline -50`, recurring ticket key (`ABC-123`).
- Acceptance testing: environments, URLs, simulators or browsers, launch commands per target (for the "Acceptance testing" section of the sheet).
- Tickets and mockups: likely tool (Jira key, GitHub issues, Linear) and Figma links seen in the repository or the commits.

## 2. Check the MCPs

Read `.rico/INTEGRATIONS.md` (written by `rico connect`). If it is missing or differs from what the scan detected (remote, ticket keys, mockup links), tell the user to run `rico connect` in a terminal. Then check that each tool answers with one GET-only read (e.g. `gh repo view`, one ticket, one Figma node) and report what does not.

## 2 bis. Architecture

Run the `architecture` skill in "establish" mode (`architect` agent, then validation decision by decision). If the user postpones it, keep the template and say so: the agents will work without `D-n` decisions until `/architecture`. The rules and the code agents come after, so they can cite the decisions.

## 3. Propose the sheet, the rules and the memory

Show the user, then write after approval:

- `.rico/PROJECT.md`: each section of the template filled in with what was found; what is guessed is marked `(to confirm)`.
- The architecture is already established in step 2 bis: rely on its `D-n` decisions; each zone rule that derives from a decision cites it ("see D-3").
- `.rico/rules/<zone>.md` per zone: the reference to read in full at the top, then 5 to 10 rules taken from the references and the real code (no generic rule).
- `.rico/memory/MEMORY.md`: only the pitfalls already visible (generated files, particular build steps).
- Delete `.rico/rules/back.md` from the template if it matches no zone. In the zones table of `PROJECT.md`, put `dev` (generic agent) as long as no dedicated agent exists for the zone.

## 4. Propose the code agents

Propose one dev agent per detected zone, named `dev-<zone>`, with one sentence on what it does and the stack it knows. Give concrete examples for this project (for example, for a Flutter + Kotlin + Payload monorepo: `dev-front` Flutter, `dev-bff` Kotlin and SDK generation, `dev-cms` Payload; for Rust + KMP: `dev-rust`, `dev-kmp`). Also propose, only if the project justifies it: a `ci` agent (particular CI), `qa` (journeys to run), `ux-ui` (mockups).

The user keeps, renames or removes each proposal. A zone without a dedicated agent is coded by the generic `dev` agent (already installed, with the model chosen at `rico install`): say so. After creation, put the agent name in the zones table of `PROJECT.md`.

For each kept agent, write `.rico/agents/<name>.md` in the neutral format. A dev agent declares `role: dev`: Rico then adds the rules every dev follows in the workflow (read the sheet and the plan, touch only the planned files, stop on a behavior nobody described, run the checks, never commit) at each build, so they stay up to date. Do not copy those rules in the agent: write only what is specific to its zone.

```markdown
---
name: dev-front
description: "Implements a step of PLAN.md in the FRONT zone (…stack…), only on explicit request to code."
role: dev
tier: standard
---
You are the dev of the FRONT zone: `<folder>`, <stack and versions>.

- What this zone has of its own: its structure, the conventions seen in its code (naming, state, errors, tests), the generated files never to edit by hand, the `D-n` decisions of `.rico/ARCHITECTURE.md` that concern it.
- The pitfalls found during the scan.
```

For another role (`role: qa`, `role: reviewer`…), the same holds: the agent says what is specific to the project, Rico adds the rules of the role, and a read-only role stays read-only. An agent that plays no role of Rico (a `ci` agent) has no `role` line and carries its whole prompt.

## 5. Model and effort of each created agent

Run `rico models` in the terminal (if the command is not found: `~/Projects/rico/install.sh`) to know, per chosen harness, the models, the efforts and the recommended level.

For each created agent and each harness, propose the recommendation (code agent: `standard`, without effort; analysis or architecture: `strong` + `high`) and ask the user. Without an answer, keep the recommendation and tell them. Save each choice with:

```sh
rico set <projet> <agent> <harness> <model|-> [effort|-]
```

Antigravity has no per-agent model: flag it once.

## 6. Install and conclude

Run `rico update <projet>`, then return: files written in `.rico/`, agents installed per harness with model and effort, missing MCPs, `(to confirm)` points of the sheet. Remind `/build <KEY>` to start a ticket.
