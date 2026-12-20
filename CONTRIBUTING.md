# Contributing to Rico

Thanks for helping. Rico is small on purpose: a few Python modules with no dependency, a few JSON catalogs, and prompts written once for every AI tool. Read `README.md` first, then `docs/how-it-works.md` for the layout.

## Set up

Needs macOS, Linux or Windows (with Developer Mode on, for the links), Python 3.9 or later and git (Node only to try the npm launcher). `install.sh` is for macOS and Linux; on Windows, install with npm. No dependency to install.

```sh
git clone https://github.com/rico-agency/rico-agent.git
cd rico-agent
python3 scripts/validate.py        # every check, then the tests (about 25 s)
python3 scripts/validate.py --fast # the checks only
python3 tests/run.py mcp           # one test file (here tests/test_mcp.py)
```

Never try a change on your real projects. Use a throwaway home:

```sh
T=$(mktemp -d); mkdir -p $T/h/repo; git -C $T/h/repo init -q
HOME=$T/h RICO_HOME=$T/h/.rico ./rico install $T/h/repo --yes
```

## Where things are

| You want to change | Edit |
|---|---|
| What an agent does | `src/agents/<name>.md` |
| A flow (the steps of a command) | `src/skills/<name>/SKILL.md` |
| A command's entry | `src/commands/<name>.md` |
| What Spec Driven Development adds | `src/modes/sdd.md` |
| An AI tool: folders, formats, MCP file | `config/tools.json` |
| Models per tool and tier | `config/models.json` |
| Code hosts, ticket and design tools | `config/integrations.json` |
| The files of a new project folder | `templates/project/` |
| A file the agents share (who writes it, what it holds) | `contracts/files.json`, then `python3 scripts/validate.py --write` |
| Something that belongs to one way of working | `only: sdd` or `only: agentic` in the frontmatter of an agent, a skill or a command; inside a prompt, `<!-- sdd -->…<!-- /sdd -->` or `<!-- agentic -->…<!-- /agentic -->`, on lines of their own around a block or inside a sentence. Nothing marked for one is built for the other (`tests/test_modes.py`) |
| A check every change must pass | `scripts/validate.py` |
| A test | `tests/test_<subject>.py`; shared helpers in `tests/support.py`. What is drawn in the terminal is tested through a pty (`tests/test_picker.py`) |
| What Rico says and asks in the terminal, and its French | `rico_cli/ui.py` |
| Building the files of each AI tool | `rico_cli/build.py` |
| Links, git exclusion | `rico_cli/install.py` |
| A command of the CLI (`init`, `update`, `status`…) | `rico_cli/commands.py` |
| MCP servers and `rico connect` | `rico_cli/integrations.py` |

`rico` itself is only the launcher. In `rico_cli/` a module imports only the ones below it, in this order: `core`, `ui`, `sources`, `config`, `build`, `install`, `integrations`, `guards`, `expect`, `commands`, `cli`. A test checks it.

`dist/` is generated: never edit it.

## Rules that do not bend

These come from how Rico is used; a change that breaks one is not merged.

- **Sources are in English.** The user picks English or French at `rico install`; translations of the CLI go in the `FR` table of `rico_cli/ui.py`.
- **Sources are neutral.** An agent or a skill never names an AI tool, a model or a project. What differs per tool goes in `config/tools.json`; what differs per project is read from `.rico/PROJECT.md`.
- **Never touch what belongs to the user.** Rico never replaces, edits or deletes a file it did not write, in a repository or in a tool's own configuration. A config file with comments is not rewritten.
- **Nothing visible to git in a project**, except the specs in Spec Driven Development. Everything else is a link or a file excluded through `.git/info/exclude`, line by line.
- **Nothing public without the user's "Validate".** No commit, push, pull request, comment or ticket is created by an agent on its own. Agents cannot ask questions: they write them at the top of their output and the main session asks.
- **Every stop offers "Validate", "Correct", "Stop"**, at most one more option, and a free answer.
- **Rico never installs a tool, logs in, or stores a token.** Direct accesses (a CLI, an API token) are information only.
- **Do not invent a format.** A folder, a frontmatter key or a model name for an AI tool comes from that tool's documentation; link it in the pull request. If the documentation does not say, leave it out.

## Common changes

**An agent.** Create `src/agents/<name>.md` with the neutral frontmatter:

```markdown
---
name: <name>
description: "What it does and when to use it."
icon: 🔧
color: blue
tier: strong | standard | fast
effort: low | medium | high
readonly: true | false
writes: [.rico/<folder>/**]
---
```

`readonly: true` without `writes` forbids every write; with `writes`, only those folders. `color` is one of red, blue, green, yellow, purple, orange, pink, cyan. Refer to other agents and commands by their bare name in backticks (`` `analyst` ``, `/plan`): the build adds the prefix.

**A command.** A skill in `src/skills/<name>/SKILL.md` holds the procedure; `src/commands/<name>.md` only loads it. Say which stops ask the user and with which options.

**An AI tool.** Rico keeps four tools on purpose (Claude Code, OpenCode, Codex, Antigravity), so that each one is really checked. To propose another, open an issue first. A tool is an entry of `config/tools.json`, its tiers in `config/models.json` if an agent can choose its model there, and the code that writes its agents in `rico_cli/build.py`. Say in the pull request what you ran in the real tool and what you only read in its documentation.

## Before you open a pull request

1. `python3 scripts/validate.py` passes: agents, commands, sources in English, contracts, catalogs, docs, then the tests. Add a test for what you changed: a bug gets the test that would have caught it.
2. A sandbox `rico install` shows nothing skipped and no error, and `git status` of the sandbox repository is empty.
3. `README.md`, the pages of `docs/` and `CHANGELOG.md` say what changed, when the user can see it. The README stays short: details go in `docs/`.
4. One subject per pull request. The title says what changes for the user, in the imperative or as a noun phrase, like the existing commits.

The tests check the tool, not how an agent behaves. If you changed a prompt, say in the pull request on which AI tool and which kind of ticket you tried it.

## Releasing

For maintainers. The version lives in two places that a test keeps equal: `VERSION` in `rico_cli/core.py` and `version` in `package.json`.

1. Bump both, and add the entry to `CHANGELOG.md`.
2. `python3 scripts/validate.py`, then `npm pack --dry-run` to read the list of files that would ship.
3. Commit and push to `master`. A push never publishes, and do not tag by hand: the workflow below does both.
4. Run the `release` workflow (`.github/workflows/release.yml`) by hand: Actions tab, `release`, "Run workflow" on `master`, and type the version. It refuses a version that differs from `package.json`, is already on npm, already has its tag, or has no entry in `CHANGELOG.md`. Then it runs the tests, runs `npm publish`, tags the commit `v<version>`, and creates the GitHub release of that tag with the entry of `CHANGELOG.md` as its notes. Tick "Dry run" first to stop after the tests and `npm publish --dry-run`. If the tag or the release fails after the publication, "Re-run failed jobs" redoes only that part. It needs no secret: the package trusts that workflow (trusted publisher, in the package settings on npmjs.com, with "Allow npm publish" checked; keep the file name). By hand instead: `npm login`, then `npm publish`. A published version cannot be replaced: a mistake means a new version.

## Reporting a problem

A security problem goes through `SECURITY.md`, not a public issue. For anything else, open an issue with the AI tool and its version, the way of working (Agentic workflow or Spec Driven Development), the command you ran, what you expected and what happened. Remove anything private from what you paste: ticket content, code, tokens.

## License

By contributing, you agree that your contribution is released under the MIT license of this repository.
