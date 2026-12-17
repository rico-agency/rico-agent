# How Rico works

You do not need this page to use Rico. It explains where the files are and why your repository stays clean.

## The idea

- **Written once.** Agents and commands are plain Markdown, in a neutral format that names no AI tool and no project.
- **Built for each tool.** `rico install` and `rico update` turn them into the files each AI tool expects.
- **Kept outside your repository.** Everything lives in `~/.rico/`. Your repository gets links, hidden from git on your machine.
- **Your project is described once.** The agents know nothing about your project: they read a project sheet that `/rico-init` fills.

## Three places

**1. Rico itself**: what you installed.

```
rico                 the launcher of the command
rico_cli/            the code of the command
src/agents/          the eleven agents
src/skills/          one folder per command: its procedure
src/commands/        the entry of each command
src/modes/sdd.md     what Spec Driven Development adds
config/              the catalogs: AI tools, models, integrations
templates/project/   the files of a new project folder
contracts/           the files the agents share
```

**2. Your project folder**: `~/.rico/<project>/`, outside git.

```
PROJECT.md           the project sheet: parts of the code, commands, conventions
ARCHITECTURE.md      the decisions to respect (in your repository in Spec Driven Development)
AGENTS.md            your team rules
INTEGRATIONS.md      your code host, ticket tool and design tool
rules/  memory/      rules per part of the code (in your repository in Spec Driven Development), lessons from past tickets
agents/              your own agents, for example one per part of the code
extensions/          your own rules for Rico's agents and commands
tickets/<KEY>/       the working files of each ticket
discovery/<topic>/   briefs, epics, stories
dist/                generated: every agent and command, per AI tool
```

**3. Your repository**: links only.

```
.rico                                → ~/.rico/<project>
.claude/agents/rico-dev.md           → ~/.rico/<project>/dist/claude/agents/rico-dev.md
… one link per file, in the folders of each AI tool you chose
CLAUDE.local.md or AGENTS.md         a few lines pointing to .rico/
```

Each of these is listed in `.git/info/exclude`, a git file that stays on your machine. Nothing is added to your `.gitignore`, and `git status` does not change. In Spec Driven Development, the specs, `ARCHITECTURE.md` and `rules/` are the one exception: they are real files in your repository, in one folder, committed on your validation.

What each working file holds and who writes it: [contracts](../contracts/README.md).

## An agent, in the neutral format

```markdown
---
name: reviewer
description: "Code review. Never modifies the code."
icon: 👓                # the penguin's accessory, shown in the terminal
color: red              # red | blue | green | yellow | purple | orange | pink | cyan
tier: strong            # strong | standard | fast: turned into a model per AI tool
effort: high            # optional: low | medium | high
readonly: true          # may not write
writes: [.rico/pr/**]   # except in these folders
---
The prompt, in plain words.
```

From this one file Rico builds the agent for every AI tool you chose: the right folder, the right format, the model of that tool for the level asked, and the tool's own way to forbid writing. See [AI tools](ai-tools.md).

Your own agents use the same format, in `~/.rico/<project>/agents/`. When an agent of yours covers a part of the code, it is the one that codes there instead of the general `dev`.

## Badges

Each agent has a badge: the penguin and its accessory, for example `🐧🔍 rico-analyst`. The session shows it before running an agent and the agent starts its answer with it, so you always see who is working. Claude Code and OpenCode also show the agent's color.

## If you know BMAD

Rico takes the mechanics of BMAD: roles, a plan in steps, a review, a retrospective. The main difference is that nothing is committed in your repository, unless you choose Spec Driven Development.

| BMAD | Rico |
|---|---|
| Rendering scripts, templates, personas | `rico update`, and Markdown you can read as it is |
| PRD, project context | the project sheet, the rules and the memory, outside the repository |
| Architecture spine | `ARCHITECTURE.md` and its decisions, the `architect` agent, `/rico-architecture` |
| Product owner | `po` |
| Versioned story and plan | the working files of a ticket, outside git; or a spec in the repository |
| Developer and build | `/rico-build` and your project's dev agents |
| Autonomous build | the `auto` mode |
| Code review with lenses | `/rico-review` and the `reviewer` agent |
| Test architect | `/rico-acceptance-testing` and the `qa` agent |
| Retrospective | `/rico-retro` and the memory |

---

Back to the [README](../README.md).
