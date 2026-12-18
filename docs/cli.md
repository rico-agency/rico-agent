# The `rico` command

`rico` is what you type in the terminal. It installs Rico in a project and keeps it up to date. The work on tickets happens elsewhere: in your AI tool, with the [commands](commands.md).

## All the commands

| Command | What it does |
|---|---|
| `rico install` | Installs Rico in the repository you are in. Where Rico is already installed, it first offers to update with your choices kept (the default, same as `rico update`) or to answer every question again. |
| `rico install --yes` | Where Rico is already installed: updates, without questions. |
| `rico update` | Rebuilds and reinstalls. Run it after updating Rico or changing an agent. |
| `rico status` | Lists your projects, their AI tools and their tickets in progress. |
| `rico mode [agentic\|sdd]` | Changes the [way of working](spec-driven-development.md). |
| `rico connect` | Sets your code host, ticket tool and design tool. |
| `rico guard` | Makes your AI tools ask before a push, a pull request or a public comment. Asked at the end of `rico install` too. |
| `rico extend <name>` | Adds your own rules to an agent or a command. |
| `rico tool [tool]` | Switches the project to another AI tool: saves the project folder in a file, removes the links of the old tool, installs the new one. `--yes` asks nothing. |
| `rico provider [provider]` | Changes whose models run the agents (`claude`, `gpt`, `gemini`…), for the tools that let you choose: OpenCode, Kilo Code, GitHub Copilot. |
| `rico model <level\|agent> <model>` | Changes the model of a level (`strong`, `standard`, `fast`) or of one agent, then rebuilds. A dash as model goes back to the default. Without arguments: same as `rico models choose`. |
| `rico models [tool]` | Shows the models Rico knows for each AI tool. |
| `rico models choose [project]` | Asks again the model and effort of the agents, then rebuilds. Without a name: the project of the current folder. |
| `rico set <project> <agent> <tool> <model> [effort]` | Names the model of one agent. |
| `rico link <project> <folder>` | Links a git worktree to a project. |
| `rico backup [file.tgz]` | Saves your project folders in one file. |
| `rico uninstall [project]` | Removes Rico from a project. Your notes are kept. |
| `rico --version` | Shows the version. |

`update`, `connect`, `mode`, `tool`, `provider`, `model` and `uninstall` take the project of the folder you are in when you do not name one.

## `rico install`, question by question

Press Enter to keep a default. Nothing is written before the summary at the end.

Choices are lists you move in with the arrows. Where the terminal cannot draw them (a script, a pipe), Rico asks for numbers on a line instead.

1. **Language**: English or French. The agents answer you and write their files in that language.
2. **Way of working**: Agentic workflow or Spec Driven Development.
3. **Project**: Rico finds the repository and proposes a name. In Spec Driven Development, it also asks where the specs go in your repository.
4. **AI tool**: a list where you pick one. The tool found on your machine is already selected: move with the arrows, confirm with Enter. Without a terminal to draw in (a script, a pipe), Rico shows numbers to type instead, and several tools can be given there.
5. **Models**: OpenCode, Kilo Code and GitHub Copilot give access to the models of several makers, so Rico first asks which ones you use. For OpenCode it asks which ones are behind it: Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter, or another provider. Pick one, or the model of your session. The model of each level of work is then proposed among those of that provider, and you keep it, pick another, or type one. Then, for each AI tool, a table of the agents with their model and effort. Enter keeps them all. To change some, check them with Space, then pick the model and the effort of each in a list where the recommended value is marked. You can also type the name of a model Rico does not know.
6. **Scope**: `project` installs in this repository only; `global` makes the agents available in all your projects.
7. **Summary and confirmation.** Then Rico installs.
8. **Worktrees**: Rico offers a git hook that links new worktrees on their own.
9. **Your tools**: code host, ticket tool, design tool. See "Connect your tools" below.

`rico install` does not read your code: that needs your AI tool. So it ends by telling you the next step, the architecture scan. Open your AI tool in the project and run `/rico-init` once. It reads your code and proposes, for your approval:

- the architecture: the parts of the project, the layers, the decisions that hold the code together;
- the project sheet and the rules of each part;
- dev agents specific to your code, one per distinct part (for example `rico-dev-mobile` for a Flutter app and `rico-dev-api` for a Go service), when the project has several.

## What `rico install` installs

- A folder for the project in `~/.rico/`, outside any repository.
- All of Rico's agents and commands, each named `rico-<name>` (`/rico-build`, `rico-reviewer`…), so none takes the name of a command your AI tool already has, such as `/plan` or `/review`. There is nothing to pick: only `dev-assistant` is left out in Spec Driven Development, where you do not code.
- Links to it in your repository, one per file, each hidden from git on your machine. Rico adds them next to your own files and never replaces one.
- Where a folder of your AI tool (`.opencode`, `.claude`…) is itself a link to a folder you share between projects, Rico asks before adding its links there, next to your files. Every project that uses that folder then sees Rico's commands. If that folder is in a git repository of its own (your dotfiles), Rico's links are hidden from its git too. Answer no, or install with `--yes`, and Rico writes nothing there.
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

## Ask before a push

```sh
rico guard
```

Rico's commands stop and ask before anything public. But a model can ignore a written rule. A permission rule of the AI tool cannot be ignored: the tool itself asks you, whatever the model decided. `rico guard` adds such rules for `git push`, the creation, merge, comment and review of a pull request with `gh` or `glab`, and the tools of your code host's connector that do the same.

For each AI tool of the project, Rico shows the file and the number of rules, and writes on your yes only:

| AI tool | File | Reaches |
|---|---|---|
| OpenCode | `~/.config/opencode/opencode.json` | all your projects |
| Claude Code | `.claude/settings.local.json` | this project, hidden from git |
| Codex | `~/.codex/rules/rico.rules` | a file of Rico's own, all your projects |
| Antigravity | `~/.gemini/antigravity-cli/settings.json` | all your projects |
| Gemini CLI | `~/.gemini/policies/rico.toml` | a file of Rico's own, all your projects |
| Devin / Windsurf | `.devin/config.local.json` | this project, hidden from git |
| Kilo Code | `~/.config/kilo/kilo.json` | all your projects |
| JetBrains Junie | `~/.junie/allowlist.json` | all your projects |
| Qwen Code | `~/.qwen/settings.json` | all your projects |
| Factory Droid | `.factory/settings.local.json` | this project, hidden from git |
| Augment (Auggie) | `.augment/settings.local.json` | this project, hidden from git |

- In a settings file of yours, Rico adds its rules next to yours, after a backup, and replaces none. The backup of a file of the repository goes to the project's folder in `~/.rico/`, so git sees nothing.
- Rico leaves a file alone, and says so, when it has comments, cannot be read, is versioned in git, or sits in a tool folder that is a link to a folder shared with other projects.
- A rule for this project only is offered by default. A rule that reaches all your projects is yours to open: Enter, and `--yes`, say no.
- `rico uninstall` removes exactly the rules Rico added, and nothing of yours.

Where Rico writes no rule:

- **Cursor (Grok Build)** asks for every command that is not in its allowlist: keep `git push` out of it.
- **Grok Build (terminal)** has such rules (`[permission]` in `~/.grok/config.toml`); Rico does not write them yet.
- **GitHub Copilot** asks before a command that changes something, except in autopilot; it has no rule that forces the question.
- **Kiro** has such rules (`~/.kiro/settings/permissions.yaml`); Rico does not write them yet.
- **Cline** asks before a command unless auto-approve is on; it has no rule that forces the question.
- **Amp** does not ask before running a command, and has no rule that forces the question.
- **Pi** has no permission system.
- **Goose** has no rule on a command: only its approve mode asks.
- **Zed** has such rules (`agent.tool_permissions` in its settings); Rico does not write them yet.
- **Crush** asks before every command by default; it has no rule that forces the question.
- **Mistral Vibe** asks before every shell command by default.

## Add your own rules

```sh
rico extend reviewer            # for this project
rico extend reviewer --global   # for all your projects
```

This creates a file and shows its path (and opens it in your editor when `EDITOR` is set). Write your rules there in plain words, for example "always check the database migrations". The agent or the command reads them at every run. Your rules add to Rico's: they cannot remove a safety rule, such as asking before a push.

Do not edit a file Rico installed (`.claude/skills/rico-quick/SKILL.md`…): it is a link to what Rico built, and the next `rico update` builds it again. If you did, nothing is lost: before it rebuilds, Rico copies every file you changed or added to `~/.rico/<project>/edited/`, lists them, and reminds you of `rico extend`.

## Update and remove

```sh
npm update -g rico-agent   # a new version of Rico
rico update                # then, in each project
```

```sh
rico uninstall             # removes the links and the hook
```

Your project folder in `~/.rico/` is kept. `rico backup` saves it in one file.

---

Back to the [README](../README.md).
