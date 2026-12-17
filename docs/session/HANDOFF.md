# Rico — session handoff (2026-12-17)

Read this file first to resume work on Rico in a new Claude (Claude Code, Claude.ai, OpenCode…). It sums up the goal, every decision taken with the user (Thomas), the current state and what is left. The user writes in French; answer in French.

## 1. Goal

Rico (`~/Projects/rico`) is a light, multi-tool take on the BMAD agent workflow:

- one neutral source (`src/`), compiled by the `rico` CLI for **OpenCode, Claude Code, Codex and Antigravity** ("AI tools" — never say "harness" to the user);
- **nothing written in the project repos**: all work data lives in `~/.rico/<project>/`, reached through symlinks (`.rico`, `.opencode`, `.claude`, `.codex`, `.agents`) excluded through `.git/info/exclude`;
- never modify or delete the user's existing setup (`~/.config/opencode/…`, the `media` project config). All changes happen in Rico.

## 2. Hard rules from the user

- Every stop question offers **Validate / Correct / Stop**, at most one extra option, and a free **Other** field.
- Agents cannot ask questions: they write them at the top of their output; the main session asks, then reruns the **same** agent (same session id).
- Nothing public or irreversible (commit, push, PR, comment, approve, resolve) without the user's explicit "Validate".
- **A PR thread belongs to the reviewer**: as author we never resolve it; we never answer "Done": a fixed thread gets no message, a comment only when needed.
- Sources are all **in English**. At `rico init` the user picks English or French: the CLI then talks in that language and agents answer/write in it.
- Direct accesses (CLI like `glab`, `gh`, API tokens) are **information only**: Rico never installs or logs in; the user runs `rico connect` again once done.
- Tokens never go in `.rico`: shell profile or keychain.

## 3. Repository layout

```
rico                      Python CLI (exposed as ~/.local/bin/rico by install.sh)
install.sh
config/models.json        tiers (strong|standard|fast), models and efforts per AI tool
config/integrations.json  code hosts, ticket tools, design tools: keywords, official MCP, direct access ways
src/agents/               analyst, architect, po, dev, dev-assistant, reviewer, qa, publisher, retro
src/skills/               build, plan, do, review, refinement, acceptance-testing, pr, feedback, architecture, rico-init, spec
src/commands/             same names + slice (= refinement) ; spec only installed in SDD mode
src/modes/sdd.md          rules appended to every agent and skill in Spec Driven Development mode
templates/project/        copied to ~/.rico/<project>/ at init: PROJECT.md, ARCHITECTURE.md, AGENTS.md, memory/, rules/, templates/PR.md
to-generalize/            media leftovers not yet generalized: ci, review-assistant, ux-ui, clean-branch, bilan
docs/session/HANDOFF.md   this file
```

Agent frontmatter (neutral): `name, description, tier, effort, readonly, writes`. Readonly is enforced in OpenCode/Claude Code permissions; in Codex/Antigravity it is only a prompt note. Antigravity roles become `role-*` skills.

## 4. CLI

```
rico init [repo] [--yes]      0. language (en/fr) · 0 bis. way of working · detection · AI tools · agents · names/prefix
                              · models & effort per agent (recommendation shown, default kept and reported) · scope
                              · summary · install · git post-checkout hook · rico connect · offer /rico-init scan
rico update [project]         rebuild and reinstall
rico set <project> <agent> <tool> <model|-> [effort|-]
rico models [tool]
rico mode [agentic|sdd]       switch way of working, then update
rico connect [project]        integrations (see §6)
rico extend <agent|skill> [--global]   create/open an extension file
rico link <project> <folder>  link a worktree
rico status · rico backup · rico uninstall <project>
```

Never overwrites existing files, never writes into links it does not own. FR translation of CLI messages: `FR` fragment table + `tr()` in `rico`.

## 5. Workflow (commands → agents)

- `/rico-init`: scan, `architect` establishes `.rico/ARCHITECTURE.md` (numbered `D-n` decisions: Applies to / Prevents / Rule / Checked by / Why / status), sheet, rules, proposes project code agents with model and effort.
- `/architecture`: establish or revise `D-n` (architect).
- `/refinement` (and `/slice`): `po` frames (FRAMING.md) → `analyst` checks code and blind spots (REFINEMENT-ANALYSIS.md) → `po` slices, functional and/or technical, async or sequential (REFINEMENT.md).
- `/plan <KEY>`: `analyst` writes ANALYSIS.md + PLAN.md (blind spots, `D-n`, `baseline_revision`), user validates; codes nothing.
- `/do <KEY> [step|auto|me]`: codes the validated plan; zone agent, else generic `dev`, or the user guided by `dev-assistant`; commits after validation; never pushes.
- `/build <KEY>`: orchestrator; detects where the ticket stands and chains plan → do → `reviewer` (+ re-review in the same session) → guided walkthrough (always offered when an agent coded) → `/acceptance-testing` (`qa`; plays: qa / user with test cases / both) → `/pr` → wrap-up.
- `/review`: `reviewer` (read-only).
- `/pr`: single agent `publisher`, by phases: conventions (first time: searched in repo templates, last merged PRs, commits, commitlint; proposed with source or asked; saved in `.rico/templates/PR.md`, per project) → drafting → save template changes on approval → pre-push check → push (never `--force`, only `--force-with-lease` if validated, never `--no-verify`) → create/update PR.
- `/feedback [PR]`: detects the case. A. my PR: `publisher` surveys threads → `analyst` "feedback" mode proposes fix or (only if needed) a comment, one thread at a time → zone dev applies → commit → push → comments. B. someone else's PR: worktree, `reviewer`, one simple comment per finding validated one by one, verdict (Comment / Request changes / Approve), `publisher` posts one review. C. follow-up of my review: re-review, Resolve / Nudge / Wait.
- `/spec` (SDD only): `po` writes `.rico/specs/<feature>/SPEC.md` (`R-n` + acceptance criteria, out of scope, questions; ids never reused) → `analyst` checks → user validates → INDEX.md.
- `/retro <KEY>`: `retro` compares plan vs done, proposes memory notes, `D-n` changes (through `/architecture`) and extension lines.

## 6. Integrations (`rico connect`)

Per category (code host, tickets, design, or "Other (you name it)"), in this order:
1. MCP already configured in any AI tool (detected by keywords, e.g. `mcp-atlassian`) → "use it?" → offer to add it to the other AI tools;
2. official MCP of the tool → added only on yes, after a backup of the config file (Claude Code via `claude mcp add`);
3. direct access ways (CLI and/or API + token) → listed, ✓ if ready, ○ otherwise; information only.

Result: `.rico/INTEGRATIONS.md`, read by every agent; a tool not set up is marked "NOT SET UP YET: ask the user, do not try to install it".

## 7. Extensions

`~/.rico/extensions/{agents,skills}/<name>.md` (all projects) then `.rico/extensions/…` (project, wins). Every compiled agent/skill ends with a section telling it to read them at each run; they add rules and never lift a safety rule. `retro` and `/feedback` may propose lines, written only after validation.

## 8. Way of working

`agentic` (default): ticket is the source. `sdd`: spec is the source of truth; `src/modes/sdd.md` is appended to every agent and skill; `/plan` and `/build` require a validated spec first.

## 9. State

- Git history in `~/Projects/rico` (latest first): way of working · generic integrations · connect info-only · connect MCP order · "AI tools" wording · CLI language · rico connect · extensions · split build/plan/do · English sources · wip before english.
- Tested only in a sandbox (`HOME=$T/h RICO_HOME=$T/h/.rico rico init $T/h/repo --yes`, T in the OpenCode tmp dir). **No agent has run in a real AI tool yet.** `~/.rico` does not exist on the real machine.
- Earlier, outside Rico (already done, keep as is): `~/.config/opencode` reorganized; media keeps `media/agents/dev-{front,bff,cms}.md`, `PROJET.md`, rules, memory; `~/Projects/media/.opencode -> ~/.config/opencode/media`. Backups `backup-*.tgz` in the OpenCode tmp dir.

## 10. To do / open points

1. First real run: `rico init` then `/rico-init` on a real project (e.g. `~/Projects/city`), French and SDD paths included (`--yes` skips the language question).
2. MCP URLs and API URLs in `config/integrations.json` come from memory and are unchecked (Atlassian most doubtful; Linear CLI too).
3. `po` and `analyst` have no dedicated "spec" / "spec check" sections: they rely on the `spec` skill and `src/modes/sdd.md`; add them if specs lack rigor.
4. `to-generalize/`: recommended to generalize `review-assistant`, `ux-ui`; keep `ci`, `clean-branch` as project templates; drop `bilan` — not decided.
5. FR translation of the CLI is fragment-based: new messages need an entry in the `FR` table.
6. The global extensions path is written absolute in compiled agents: moving `~/.rico` needs `rico update`.
