# The `rico` command

Everything you type in the terminal: installing Rico in a project, updating it, connecting your tools, adding your own rules.

## `rico init`, step by step

`rico init` asks for the language (English or French); agents then answer and write their files in that language, while all sources stay in English.

```sh
cd ~/Projects/my-project
rico init                            # interactive flow below
```

1. **Detection**: repository, project name, installed AI tools, existing `.opencode`/`.claude`… folders (a link not owned by Rico is never modified).
2. **AI tool**: one or more, from `config/tools.json` (see [AI tools](ai-tools.md)).
3. **Generic agents** to install: all or a selection.
4. **Language** of outputs and name **prefix**: `rico-` by default, so every agent, skill and command is installed as `rico-<name>` (`/rico-plan`, `/rico-build`…) and never takes the name of a command the AI tool ships itself (`/plan`, `/review`, `/feedback` in Claude Code). `-` installs the bare names (`/plan`, `/build`…).
5. **Model and effort** per agent and per AI tool: table of recommendations, Enter = keep all (flagged), otherwise "model effort"; warning if the model is unknown.
6. **Scope**: `project` (links in the repository) or `global` (all projects).
7. **Summary** then confirmation: nothing is written before.
8. **Installation**: per-file links, git exclusion, optional `post-checkout` hook for worktrees.
9. **Scan** (if accepted): open the AI tool and run `/rico-init`, which fills `PROJECT.md`, `rules/`, `memory/`, checks the MCPs, suggests code agents with examples, asks for their model and effort (`rico set`) then runs `rico update`.

## Other commands

```sh
rico init --yes                      # rerun without questions using saved choices (rico.json)
rico update [projet]                 # recompile and reinstall after a change
rico set <projet> <agent> <AI tool> <model|-> [effort|-]
rico models [AI tool]                # models, efforts and recommendations
rico mode [agentic|sdd]              # change the way of working
rico connect [projet]                # code host, ticket tool, design tool
rico extend <name> [--global]        # add your own rules to an agent or a command
rico --version
rico link <projet> <worktree>        # if the hook is not installed
rico status                          # projects, links, dead links, tickets in progress
rico backup [file.tgz]               # back up ~/.rico (without dist/)
rico uninstall <projet>              # removes links, hook and exclusion lines; keeps data
```

## Extensions

Add rules to any agent or skill without touching Rico: `rico extend <name>` (this project, `.rico/extensions/`) or `rico extend <name> --global` (all projects, `~/.rico/extensions/`). Each agent and skill reads them at every run (global first, project wins). They add to the prompt and never lift a safety rule. `retro` and `/feedback` may propose a line, written only after your validation.

## Integrations

`rico connect` (also run by `rico init`) sets, per project, the code host (GitHub, GitLab, Bitbucket…), the ticket tool (Jira, Linear, Notion, issues…) and the design platform (Figma…), or any other tool you name. For each one, in this order:

1. an MCP already configured in one of your AI tools → reuse it (and offer to add it to the others);
2. the tool's official MCP → offered, added only on your yes, after a backup of the config file;
3. direct access (CLI, API + token) → information only: Rico lists the ways, installs nothing, and you run `rico connect` again once it is set up.

The result is written to `.rico/INTEGRATIONS.md`, read by every agent; a tool not set up yet is marked so agents ask you instead of trying to install it. Tokens stay in your shell profile or keychain, never in `.rico`. New tools or ways: add them to `config/integrations.json`.

---

Back to the [README](../README.md).
