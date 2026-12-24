# The `rico` command

`rico` is what you type in the terminal. It installs Rico in a project and keeps it up to date. The work on tickets happens elsewhere: in your AI tool, with the [commands](commands.md).

## All the commands

| Command | What it does |
|---|---|
| `rico install` | Installs Rico in the repository you are in. Where Rico is already installed, it first offers to update with your choices kept (the default, same as `rico update`) or to answer every question again. |
| `rico install --yes` | Where Rico is already installed: updates, without questions. |
| `rico update` | Rebuilds and reinstalls. Run it after updating Rico or changing an agent. |
| `rico status` | Lists your projects, their AI tools and their tickets in progress. |
| `rico tickets` | Lists the ticket folders of the project: steps done, merged or not, retro done or not. |
| `rico clean <ticket>…` or `rico clean --merged` | Deletes ticket folders. See [Clean the tickets](#clean-the-tickets). |
| `rico connect` | Sets your code host, ticket tool and design tool. |
| `rico guard` | Makes your AI tools ask before a push, a pull request or a public comment. Asked at the end of `rico install` too. |
| `rico expect lock <KEY> <file>...` | Locks the expected tests of a ticket. `rico expect check <KEY>` then says whether one changed, and `rico expect selftest <KEY> --run "<command>"` whether they catch mistakes. `rico expect unlock <KEY>` opens the lock. |
| `rico trace check <KEY>` | Checks the follow-up of a ticket: each rule has its plan step and its scenario. `rico trace files <KEY>` checks that each changed file is named by the plan. [Details](#check-the-follow-up-of-a-ticket). |
| `rico extend <name>` | Adds your own rules to an agent or a command. |
| `rico tool [tool]` | Switches the project to another AI tool: saves the project folder in a file, removes the links of the old tool, installs the new one. `--yes` asks nothing. |
| `rico provider [provider]` | Changes whose models run the agents (`claude`, `gpt`, `gemini`…), for the tool that lets you choose: OpenCode. |
| `rico model <level\|agent> <model>` | Changes the model of a level (`strong`, `standard`, `fast`) or of one agent, then rebuilds. A dash as model goes back to the default. Without arguments: same as `rico models choose`. |
| `rico models [tool]` | Shows the models Rico knows for each AI tool. |
| `rico models choose [project]` | Asks again the model and effort of the agents, then rebuilds. Without a name: the project of the current folder. |
| `rico set <project> <agent> <tool> <model> [effort]` | Names the model of one agent. |
| `rico link <project> <folder>` | Links a git worktree to a project. |
| `rico backup [file.tgz]` | Saves your project folders in one file. |
| `rico restore <file.tgz>` | Brings them back from that file, on a new machine or after a loss. See [Back up and restore](#back-up-and-restore). |
| `rico uninstall [project]` | Removes Rico from a project. Your notes are kept. |
| `rico --version` | Shows the version. |

`update`, `connect`, `mode`, `tool`, `provider`, `model` and `uninstall` take the project of the folder you are in when you do not name one.

## `rico install`, question by question

Press Enter to keep a default. Nothing is written before the summary at the end.

Choices are lists you move in with the arrows. Where the terminal cannot draw them (a script, a pipe), Rico asks for numbers on a line instead.

1. **Language**: English or French. The agents answer you and write their files in that language.
2. **Project**: Rico finds the repository and proposes a name.
3. **AI tool**: a list where you pick one. The tool found on your machine is already selected: move with the arrows, confirm with Enter. Without a terminal to draw in (a script, a pipe), Rico shows numbers to type instead, and several tools can be given there.
4. **Models**: OpenCode gives access to the models of several makers, so Rico first asks which ones are behind it: Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter, or another provider. Pick one, or the model of your session. The model of each level of work is then proposed among those of that provider, and you keep it, pick another, or type one. Then, for each AI tool, a table of the agents with their model and effort. Enter keeps them all. To change some, check them with Space, then pick the model and the effort of each in a list where the recommended value is marked. You can also type the name of a model Rico does not know.
5. **Scope**: `project` installs in this repository only; `global` makes the agents available in all your projects.
6. **Summary and confirmation.** Then Rico installs.
7. **Worktrees**: Rico offers a git hook that links new worktrees on their own. A project that was never asked, installed before this question, gets it at its next `rico update` in a terminal; a no is not asked again.
8. **Your tools**: code host, ticket tool, design tool. See "Connect your tools" below.
9. **Rules that ask before a push**: see "Ask before a push" below.
10. **Your AI tools in the project folder**: `.rico` is a link out of your repository, and an AI tool asks before a change of a file outside it. Rico offers the rules that let each tool write in the project folder, and only there, next to your rules and after a backup:
    - Claude Code: in `.claude/settings.local.json` (hidden from git), the folder as a working directory and four rules to edit and write there.
    - OpenCode: in `~/.config/opencode/opencode.json`, one `external_directory` rule for that folder. Nothing is added when OpenCode is already open to every folder.
    - Antigravity: in `~/.gemini/antigravity-cli/settings.json`, a rule to read and a rule to write in that folder.
    - Codex: Rico does not change its settings. If its sandbox asks or refuses, start it with `codex --add-dir ~/.rico/<project>`.

    A project installed earlier is asked at its next `rico update` in a terminal; a no is not asked again. The rules of OpenCode and Antigravity come from their documentation and were not checked against a real run.

`rico install` does not read your code: that needs your AI tool. So it ends by telling you the next step, the architecture scan. Open your AI tool in the project and run `/rico-init` once. It reads your code and proposes, for your approval:

- the architecture: the parts of the project, the layers, the decisions that hold the code together;
- the project sheet and the rules of each part;
- dev agents specific to your code, one per distinct part (for example `rico-dev-mobile` for a Flutter app and `rico-dev-api` for a Go service), when the project has several.

## What `rico install` installs

- A folder for the project in `~/.rico/`, outside any repository.
- All of Rico's agents and commands, each named `rico-<name>` (`/rico-build`, `rico-reviewer`…), so none takes the name of a command your AI tool already has, such as `/plan` or `/review`. There is nothing to pick.
- Links to it in your repository, one per file, each hidden from git on your machine. Rico adds them next to your own files and never replaces one.
- Where a folder of your AI tool (`.opencode`, `.claude`…) is itself a link to a folder you share between projects, Rico asks before adding its links there, next to your files. Every project that uses that folder then sees Rico's commands. If that folder is in a git repository of its own (your dotfiles), Rico's links are hidden from its git too. Answer no, or install with `--yes`, and Rico writes nothing there.
- If you accept it, a git hook that links new worktrees on their own.
- If you accept them, the rules of your AI tools that ask before a push, and the rules that let them write in the project folder.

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

Rico's commands stop and ask before anything public. But a model can ignore a written rule. A permission rule of the AI tool cannot be ignored: the tool itself asks you, whatever the model decided. `rico guard` adds such rules for `git push`, the creation, merge, comment and review of a pull request with `gh` or `glab`, and the tools of your code host's connector that do the same. It also covers `rico expect unlock`: opening the lock of the [expected tests](#lock-the-expected-tests) is yours to decide.

For each AI tool of the project, Rico shows the file and the number of rules, and writes on your yes only:

| AI tool | File | Reaches |
|---|---|---|
| OpenCode | `~/.config/opencode/opencode.json` | all your projects |
| Claude Code | `.claude/settings.local.json` | this project, hidden from git |
| Codex | `~/.codex/rules/rico.rules` | a file of Rico's own, all your projects |
| Antigravity | `~/.gemini/antigravity-cli/settings.json` | all your projects |

- In a settings file of yours, Rico adds its rules next to yours, after a backup, and replaces none. The backup of a file of the repository goes to the project's folder in `~/.rico/`, so git sees nothing.
- Rico leaves a file alone, and says so, when it has comments, cannot be read, is versioned in git, or sits in a tool folder that is a link to a folder shared with other projects.
- A rule for this project only is offered by default. A rule that reaches all your projects is yours to open: Enter, and `--yes`, say no.
- `rico uninstall` removes exactly the rules Rico added, and nothing of yours.

## Lock the expected tests

```sh
rico expect lock PROJ-42 test/discount_test.dart test/fixtures/cart.json
rico expect check PROJ-42
```

Tests written before the code say what the code must do. A model that cannot make one pass may change the test instead of the code. `rico expect lock` keeps a fingerprint of each file you name in `.rico/tickets/<KEY>/EXPECT.lock`, outside git, and `rico expect check` compares the files with it. The CLI checks, not an agent.

<p align="center"><img src="../assets/expected-tests.svg" alt="From rico expect lock to rico expect selftest: what the command does" width="720"></p>

- `check` exits 0 and says "Unchanged" when every file matches. It exits 1 and names each file changed or missing, with its diff: against the locked version when the files were committed at lock time, otherwise against the last commit. It exits 2 when there is no lock or the key is invalid.
- Name the files the tests depend on too: fixtures, mocks, test configuration, reference images.
- A path outside the repository, a folder or a missing file is refused, and nothing is written.
- Only the files you name are locked. The code of the application stays free.
- The project is the one of the folder you are in, the main checkout or a linked worktree; name it last otherwise.
- The lock keeps a dated line per unlock, and per file that changed, left or joined it.

### What stops the AI

| | Claude Code | OpenCode | Antigravity | Codex |
|---|---|---|---|---|
| Writing into the file: a redirection, a script that opens it | read-only file | read-only file | read-only file | read-only file |
| The edit tools, which put a new file in its place | refused by a rule | refused by a rule | refused by a rule | not always stopped |
| `sed -i` on the file | refused by a rule | refused by a rule | not stopped | not stopped |
| `chmod`, `rm`, `mv` on the file | refused by a rule | refused by a rule | not stopped | not stopped |
| `rico expect unlock` | the tool asks you | the tool asks you | the tool asks you | the tool asks you |

What is not stopped is still seen: `rico expect check` shows it before the commit.

- **Where the rules are**: with those of `rico guard`, or for OpenCode in `.opencode/opencode.json` of the project, hidden from git. Rico adds them at each lock, for these files only, and removes them at the unlock.
- **They need `rico guard`** (or the same question of `rico install`). Without it, the files are only read-only. A project installed before this version runs it once.
- **OpenCode**: open it at the root of the repository. Its rules name a file by its path from the folder it is opened in.
- **Tried for real**: OpenCode 2.3.0 refused to edit a locked test, even with `--auto`. The rules of Claude Code and Antigravity follow their documentation; they were not checked against a real run yet.
- **Codex** has no rule for one file that Rico could add without changing your `config.toml`.

It is a lock, not a vault. The AI runs with your rights: a script made to get around it (rights changed, then file rewritten) still can. That is what `rico expect check` is for: it compares the fingerprints before each commit and shows the diff.

To change a locked test on purpose:

```sh
rico expect unlock PROJ-42 --reason "limit moved to 99"
# change the test, then
rico expect lock PROJ-42 test/discount_test.dart test/fixtures/cart.json
```

While the lock is open, `check` exits 1. `rico clean`, once the ticket is merged, and `rico uninstall` make the files writable again. Your own editor also sees them as read-only until then.

### Do the tests catch mistakes?

A locked test can still miss a mistake. Once the code makes the tests pass, `rico expect selftest` puts fake mistakes in the code, one at a time, and runs the tests: each must make them fail. These fakes are what mutation testing calls **mutants**: a mutant the tests let through shows a missing test.

Each fake is a file of `.rico/tickets/<KEY>/fakes/`, named after the mistake it makes:

```
file: lib/cart.dart
-   if (amount > 100)
+   if (amount >= 100)
```

```sh
rico expect selftest PROJ-42 --run "flutter test test/discount_test.dart"
```

- First the tests run on the code as it is: they must pass, otherwise nothing is judged (exit 2).
- Then, per fake: the exact text is replaced, the tests run, and the file comes back byte for byte, even after an error or Ctrl-C. `✓ caught`: the tests failed. `✗`: they passed with the mistake in the code, so a test is missing.
- A fake whose text is not exactly once in the file, or that names a locked test, is not applicable: a fake changes the code, never the tests.
- A selftest killed in the middle (closed terminal, power cut) leaves a mistake in the code. The original is copied in the ticket folder first: the next `rico expect` command puts it back and says so. If you changed the file in between, it touches nothing and shows you both.
- `--timeout <minutes>` (10 by default) bounds each run; a run out of time is not judged.
- Exit 0 when every fake is caught, 1 otherwise. At the end, `git status` and the lock must be as they were.

### The ideas behind it

None of these is new. Rico puts them together for a case where the one who writes the code may also be tempted to change the tests.

| Known as | In Rico |
|---|---|
| Scenarios in "given, when, then" (behavior-driven development, BDD) | the qa agent writes them from the ticket, and you validate them |
| Tests before the code (test-driven development, TDD) | the expected tests, which must fail first |
| Fingerprints of files | `rico expect lock` and `rico expect check` |
| Mutants (mutation testing) | the fakes, and `rico expect selftest` |

A mutation testing tool (Stryker, PIT…) makes many mutants on its own, from small changes of the code: `>` becomes `>=`. In Rico, the qa agent writes a few for the ticket, close to its rules: "the discount also applies under 100 €". So a good result speaks for these mistakes, not for every possible one. If your project already has such a tool, keep it: the two complete each other.

## Check the follow-up of a ticket

```bash
rico trace check PROJ-42
rico trace files PROJ-42
```

A ticket is cut into rules, numbered `C-1`, `C-2`… Each one is followed in a table, `TRACE.md`: its step of the plan, its code, its test. The agents write that table. These two commands check it, so that "every rule is covered" is said by the command, not by an agent.

`rico trace check` reads three files of the ticket and compares them:

- each rule has a step, and that step exists in the plan;
- the plan and the table name the same rules, step by step;
- once the scenarios are written, each rule has one in `SCENARIOS.md`, or a line that says why not.

`rico trace files` compares what git says changed since the plan was validated with the files the plan names. A file nobody planned is where the AI improvised: it is named, and you decide whether it stays.

```text
✗ C-3: no plan step in TRACE.md. An item without a step is not built.
✗ config.py: changed since the plan was validated, and no step of the plan names it.
```

- **When**: `/rico-plan` runs the first one after the plan and before the lock of the expected tests; `/rico-do` runs the first before coding and the second before each commit; the review runs both.
- **Exit 0** when everything holds, **1** when a link is missing or a file is outside the plan, **2** when a file of the ticket is missing. A line the command cannot read counts as a problem, never as a success.
- **Nothing is written, and no AI is asked.** The commands only read. They do not stop the AI from writing a file: they see it afterwards, before the commit.
- **What they do not check**: that the test named for a rule really checks that rule. That stays the reviewer's reading, then the mutants'.
- An expected test that is locked counts as planned. A file you accept outside the plan is written in the plan with your reason, and the command passes.

## Add your own rules

```sh
rico extend reviewer            # for this project
rico extend reviewer --global   # for all your projects
```

This creates a file and shows its path (and opens it in your editor when `EDITOR` is set). Write your rules there in plain words, for example "always check the database migrations". The agent or the command reads them at every run. Your rules add to Rico's: they cannot remove a safety rule, such as asking before a push.

Do not edit a file Rico installed (`.claude/skills/rico-quick/SKILL.md`…): it is a link to what Rico built, and the next `rico update` builds it again. If you did, nothing is lost: before it rebuilds, Rico copies every file you changed or added to `~/.rico/<project>/edited/`, lists them, and reminds you of `rico extend`.

## Clean the tickets

Each ticket keeps its working files in `~/.rico/<project>/tickets/<KEY>/`. Once the ticket is merged you do not need them any more, except for one thing: the retro reads them.

```sh
rico tickets                 # each ticket: steps done, merged or not, retro done or not
rico clean --merged          # deletes the merged tickets whose retro is done
rico clean SHOP-1            # deletes one ticket
```

In your AI tool, `/rico-clean` does it in order: it lists the tickets, offers the retro of each merged one, then asks before it deletes.

- **Merged** means that every commit of the plan's steps is in the target branch (the remote's default, else `main` or `master`). Rico does not fetch: run `git fetch` first. A squash merge leaves no trace of those commits: Rico does not see the ticket as merged, and you name it with `--force`.
- **The retro comes first.** Without the `RETRO.md` that `/rico-retro` leaves in the folder, `rico clean` refuses. `--no-retro` deletes without it; its lessons are then lost.
- **Nothing is deleted without a name.** `rico clean` alone does nothing. It lists what it deletes, asks, and says that it cannot be undone. `--yes` skips the question.
- **Only the ticket folder goes.** The memory, the rules, your agents, and the folders of the pull requests and acceptance tests stay.

## Update and remove

```sh
npm update -g rico-agent   # a new version of Rico
rico update                # then, in each project
```

```sh
rico uninstall             # removes the links and the hook
```

Your project folder in `~/.rico/` is kept.

## Back up and restore

The work in progress of your tickets (analyses, plans, locks), the memory, the rules and your agents live in `~/.rico/`, outside git: a new machine does not get them with a `git clone`.

```sh
rico backup                        # ~/rico-backup-<date>.tgz
rico backup ~/Dropbox/rico.tgz     # or where you say: a synced folder, a USB key
```

On the new machine, once Rico is installed:

```sh
rico restore rico.tgz              # the project folders come back in ~/.rico/
cd my-project && rico install      # in each repository: Rico finds the folder and links it here
```

- **Nothing is replaced without a yes.** A project already there is kept; if you say yes, the one that was there is saved first in a file of its own. `--yes` keeps every project already there.
- **The repository can be elsewhere.** `rico install` takes the restored folder for the repository you run it in, and offers again what belongs to the machine: the hook, the rules of your AI tools. Give the project the same name as before.
- **Not in the backup**: your code and the locked tests, which are in git, and what is built from the rest and built again. Tokens are never in `~/.rico/`.
- `rico restore` only writes files and folders into `~/.rico/`: a link or a path leading elsewhere in the file is left out.

---

Back to the [README](../README.md).
