# The `rico` command

`rico` is what you type in the terminal. It installs Rico in a project and keeps it up to date. The work on tickets happens elsewhere: in your AI tool, with the [commands](commands.md).

## All the commands

| Command | What it does |
|---|---|
| `rico init` | Installs Rico in the repository you are in. |
| `rico init --yes` | Installs again with the choices you already made, without questions. |
| `rico update` | Rebuilds and reinstalls. Run it after updating Rico or changing an agent. |
| `rico status` | Lists your projects, their AI tools and their tickets in progress. |
| `rico mode [agentic\|sdd]` | Changes the [way of working](spec-driven-development.md). |
| `rico connect` | Sets your code host, ticket tool and design tool. |
| `rico extend <name>` | Adds your own rules to an agent or a command. |
| `rico models [tool]` | Shows the models Rico knows for each AI tool. |
| `rico set <project> <agent> <tool> <model> [effort]` | Names the model of one agent. |
| `rico link <project> <folder>` | Links a git worktree to a project. |
| `rico backup [file.tgz]` | Saves your project folders in one file. |
| `rico uninstall [project]` | Removes Rico from a project. Your notes are kept. |
| `rico --version` | Shows the version. |

`update`, `connect`, `mode` and `uninstall` take the project of the folder you are in when you do not name one.

## `rico init`, question by question

Press Enter to keep a default. Nothing is written before the summary at the end.

1. **Language**: English or French. The agents answer you and write their files in that language.
2. **Way of working**: Agentic workflow or Spec Driven Development.
3. **Project**: Rico finds the repository and proposes a name. In Spec Driven Development, it also asks where the specs go in your repository.
4. **AI tools**: one or several. Rico shows the ones it finds on your machine. See [AI tools](ai-tools.md).
5. **Prefix**: `rico-` by default, so the commands are `/rico-build`, `/rico-plan`… This keeps them apart from the commands your AI tool already has, such as `/plan` or `/review`. Answer `-` for no prefix.
6. **Models**: a table with a recommended model for each agent. Enter keeps them all.
7. **Scope**: `project` installs in this repository only; `global` makes the agents available in all your projects.
8. **Summary and confirmation.** Then Rico installs.
9. **Worktrees**: Rico offers a git hook that links new worktrees on their own.
10. **Your tools**: code host, ticket tool, design tool. See "Connect your tools" below.

After that, open your AI tool in the project and run `/rico-init` once: Rico reads your code and writes down how the project works.

## What `rico init` installs

- A folder for the project in `~/.rico/`, outside any repository.
- All of Rico's agents and commands. There is nothing to pick: only `dev-assistant` is left out in Spec Driven Development, where you do not code.
- Links to it in your repository, one per file, each hidden from git on your machine.
- A small entry file at the root (`CLAUDE.local.md` or `AGENTS.md`), also hidden, so that any session knows the project uses Rico. If you already have such a file, Rico leaves it alone and shows you the line to add.
- If you accept it, a git hook that links new worktrees on their own.

`rico uninstall` removes all of it and nothing else.

## Connect your tools

```sh
rico connect
```

For your code host (GitHub, GitLab, Bitbucket…), your ticket tool (Jira, Linear, Notion, issues…) and your design tool (Figma…), Rico looks for a way to reach it, in this order:

1. **A connection you already have** in one of your AI tools: Rico reuses it, and offers to add it to your other tools.
2. **The tool's official connector** (an MCP server): Rico offers it and adds it only on your yes, after a backup of the configuration file.
3. **A command-line tool or an API token**: Rico only tells you the options. It installs nothing and never logs in. Set it up yourself, then run `rico connect` again.

Tokens stay in your shell profile or your keychain, never in Rico's files. A tool that is not set up yet is marked as such, so the agents ask you instead of trying to install it.

## Add your own rules

```sh
rico extend reviewer            # for this project
rico extend reviewer --global   # for all your projects
```

This creates a file and shows its path (and opens it in your editor when `EDITOR` is set). Write your rules there in plain words, for example "always check the database migrations". The agent or the command reads them at every run. Your rules add to Rico's: they cannot remove a safety rule, such as asking before a push.

## Update and remove

```sh
npm update -g rico-agent   # a new version of Rico
rico update                # then, in each project
```

```sh
rico uninstall             # removes the links, the entry file and the hook
```

Your project folder in `~/.rico/` is kept. `rico backup` saves it in one file.

---

Back to the [README](../README.md).
