<p align="center"><img src="assets/logo.svg" alt="Rico, a penguin with a walkie-talkie" width="180"></p>

# Rico 🐧

<p align="center"><a href="https://www.npmjs.com/package/rico-agent"><img src="https://img.shields.io/npm/v/rico-agent?label=npm&color=cb3837" alt="npm version"></a> <a href="LICENSE"><img src="https://img.shields.io/npm/l/rico-agent?color=blue" alt="MIT license"></a></p>

<p align="center"><b>English</b> · <a href="README.fr.md">Français</a></p>

**A team of AI agents for your tickets, in the AI tool you already use.**

You give a ticket. Rico's agents analyze it, write a plan, code it step by step, review the code, test it and prepare the pull request. You validate at each stop: nothing is committed, pushed or published without your yes.

Rico works with [four AI tools](docs/ai-tools.md): Claude Code, OpenCode, Codex and Antigravity. It adds nothing to your repository that your team can see.

<p align="center"><img src="assets/rico-demo.gif" alt="Terminal: rico install in a git repository, the Rico skills appear in .claude, and git status stays clean" width="760"></p>

## Install

You need macOS, Linux or Windows, Python 3.9 or later, git, and at least one AI tool. On Windows, turn on Developer Mode first (Settings, System, For developers): Rico installs links, and Windows allows them only in that mode.

```sh
npm install -g rico-agent
```

Then, in the git repository of your project:

```sh
rico install
```

`rico install` asks a few questions (language, AI tool). Press Enter to keep each default. Nothing is written before the final confirmation.

No Node? Clone the repository and run `./install.sh` instead. To try without installing: `npx rico-agent install`.

## First steps

Open your AI tool in the project and type:

| Step | Command | What happens |
|---|---|---|
| 1 | `/rico-init` | Once per project. Rico reads your code and writes down how the project works: zones, commands, conventions, architecture decisions. |
| 2 | `/rico-quick fix the typo on the login page` | A first small change: a short plan, the code, a review. Two validations. |
| 3 | `/rico-build PROJ-123` | A full ticket: analysis, plan, code, review, tests, pull request. |
| any time | `/rico-help` | What to do now, and every command. `/rico-status` for where a ticket stands. |

A ticket can be a key from your ticket tool (Jira, Linear, GitHub issues…) or a sentence.

## Who does what

The agents write, the `rico` command checks, you decide. Here is `/rico-build` with the expected tests, which are optional. The **mutants** are fake mistakes that the tests must catch:

<p align="center"><img src="assets/workflow.svg" alt="You, the agents and the rico command, from the plan to the pull request" width="720"></p>

<details>
<summary>What the command does, from the lock to the selftest</summary>

<p align="center"><img src="assets/expected-tests.svg" alt="From rico expect lock to rico expect selftest: what the command does" width="720"></p>

</details>

More: [Lock the expected tests](docs/cli.md#lock-the-expected-tests).

## The commands

**Every day**

| Command | Use it to |
|---|---|
| `/rico-build <ticket>` | Do a ticket from start to finish. Add `auto`, here or to `/rico-quick`, and it runs alone from the validated plan to the pull request ready to send. |
| `/rico-quick <ticket or sentence>` | Do a small fix fast. Rico switches to the full path if it grows. |
| `/rico-review` | Review a diff, a branch or a pull request. |
| `/rico-pr` | Write the pull request and, on your yes, push and open it; then handle its comments. On someone else's pull request: review it. |
| `/rico-status` | See where a ticket stands. |
| `/rico-help [question]` | Know what to do now, or which command does something. |

**Before the code**

| Command | Use it to |
|---|---|
| `/rico-discover <idea>` | Turn a vague idea into a clear problem and a chosen option. |
| `/rico-design <topic>` | Describe user journeys, or read a mockup from your design tool. |
| `/rico-epics <topic>` | Cut a big subject into epics, then into stories. |
| `/rico-refinement <ticket>` | Clarify a ticket and slice it before planning. |

**Step by step, if you prefer**

| Command | Use it to |
|---|---|
| `/rico-plan <ticket>` | Get the analysis and the plan only. Nothing is coded. |
| `/rico-do <ticket>` | Code a validated plan. Resumes where it stopped. |
| `/rico-acceptance-testing` | Test what was built against the ticket. |
| `/rico-architecture` | Record or revise an architecture decision. `verify`: check the architecture and the project sheet still match the code. |
| `/rico-retro` | Keep what was learned for the next tickets. |
| `/rico-clean` | Delete the folders of merged tickets, after their retro. |

Each command, with its stops and its agents: [docs/commands.md](docs/commands.md).

## The agents

Each agent has one job. The commands call them for you, and a badge in the terminal shows who is working.

| Agent | Job |
|---|---|
| 🐧🧭 `pm` | Frames the problem, compares options, cuts epics. |
| 🐧📋 `po` | Writes and slices tickets. |
| 🐧🎨 `designer` | User journeys, mockups, design review. |
| 🐧📐 `architect` | Architecture decisions. |
| 🐧🔍 `analyst` | Reads the code, finds the risks, writes the plan. |
| 🐧🔨 `dev` | Writes the code, one step at a time. |
| 🐧🤝 `dev-assistant` | Guides you when you want to code yourself. |
| 🐧👓 `reviewer` | Reviews the code. Never modifies it. |
| 🐧🧪 `qa` | Tests against the ticket. |
| 🐧📣 `publisher` | Pull requests and review comments. |
| 🐧🔁 `retro` | Keeps the lessons. |

`/rico-init` can also create dev agents that know one zone of your project (for example your API or your mobile app).

## What Rico does to your project

- **Your repository stays clean.** Rico's files live in `~/.rico/`, outside git. Your repository only gets links, hidden from git on your machine. `git status` does not change and your team sees nothing.
- **Your files are never replaced.** If a file or a setting already exists, Rico leaves it alone and tells you.
- **Nothing public without you.** Commits, pushes, pull requests and comments all wait for your "Validate".
- **No secrets.** Rico never installs a tool for you, never logs in, and never stores a token.

To remove everything: `rico uninstall`. Your project notes in `~/.rico/` are kept.

## In the terminal

```sh
rico install            # install Rico in the current repository
rico update          # after updating Rico, or after changing an agent
rico status          # your projects and their tickets in progress
rico connect         # your code host, ticket tool and design tool
rico tool            # switch to another AI tool
rico provider        # change whose models run the agents
rico model           # change a model
rico uninstall       # remove Rico from a project
```

Update Rico itself with `npm update -g rico-agent`, then `rico update` (or `rico install`, which offers the update first where Rico is already installed). All commands and options: [docs/cli.md](docs/cli.md).

## Status

**Early days.** The `rico` command is covered by automated tests. The agents have not yet run on enough real tickets to call their behavior proven: expect rough edges, and please [report them](https://github.com/rico-agency/rico-agent/issues).

Claude Code, OpenCode and Codex are the reference tools. Antigravity is written from its documentation and not yet run: the first time, follow the short checklist in [docs/ai-tools.md](docs/ai-tools.md).

## Learn more

- [Commands in detail](docs/commands.md): each command, its agents and its stops.
- [AI tools](docs/ai-tools.md): supported tools and the first-run checklist.
- [The `rico` command](docs/cli.md): init step by step, integrations, your own rules.
- [How Rico works](docs/how-it-works.md): files, links, the agent format.
- [The files agents share](contracts/README.md): who writes what, and what each file holds.
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)

> "Rico, the tool!" — and he spits out the right agent.
