# Changelog

## 0.3.3 — 2026-12-28

You validate the scenarios before any test is written, and the plan says what it took from the refinement. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Changed

- **You validate the scenarios before any test is written.** The qa agent used to write the tests and their scenarios together, and you validated both at once. It now writes the scenarios alone, in sentences; the reviewer checks them; you validate or correct them; only then are the tests written, one per validated scenario and none more. The reviewer then checks that each test says what its scenario says. A scenario that would change after your validation comes back to you: no agent adds, removes or rewrites one.
- **The plan says what it took from the refinement.** When a ticket went through `/rico-refinement`, the analysis has a "From the refinement" section: each criterion of the story and each answer obtained, with the rule or the step that takes it, or the reason it was not taken. The reviewer checks it, and you see it when you validate the plan.

## 0.3.2 — 2026-12-24

The command now checks that every rule of a ticket is followed, and that the code stayed in the plan. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Added

- **The command checks the follow-up of a ticket.** The table that follows each rule of a ticket to its step and its test was written by agents and checked by an agent. `rico trace check <ticket>` now reads `TRACE.md`, `PLAN.md` and `SCENARIOS.md` and says which rule has no step, which step does not exist, and which rule has neither a scenario nor a reason. `rico trace files <ticket>` compares what git says changed since the plan was validated with the files the plan names: a file outside the plan is named, and you decide whether it stays. The plan, the code and the review run them; nothing is written and no AI is asked.

### Changed

- **The form of the plan and of the table is fixed.** The steps are the first table of the plan, each line starting with its number and naming its rules; the files a step touches are written with their path; a rule's steps are numbers separated by commas. The agents wrote them this way most of the time: it is now asked, so that the command can read them. The lock of the expected tests does not change.

## 0.3.1 — 2026-12-23

The scenarios you validate are kept in a file. To get it: `npm update -g rico-agent`, then in each project `rico update`.

### Added

- **The validated scenarios are kept in a file.** The scenarios of the expected tests were only shown in the session. The qa agent now also writes them in `.rico/tickets/<ticket>/SCENARIOS.md`, one heading per criterion, each scenario in given, when and then; the reviewer checks that the file says what the tests say, and its first line says when you validated them.

## 0.3.0 — 2026-12-22

The expected tests are really locked, the review names the files to read yourself, and Spec Driven Development is gone. To get it: `npm update -g rico-agent`, then in each project `rico update`, and `rico guard` once: it adds the rule that asks you before the lock of the expected tests is opened.

### Added

- **The expected tests are really locked.** `rico expect lock` makes the files read-only on the disk. With the rules of `rico guard`, Claude Code, OpenCode and Antigravity also refuse to edit them; Claude Code and OpenCode refuse to run `chmod`, `rm` or `mv` on them too. The lock file itself is refused as well. In Codex, the files are read-only and `rico expect check` sees a change.
- **`rico expect unlock <KEY>`** is the only way to change a lock: `rico expect lock` now refuses a locked file that changed. Your AI tool asks you before it runs `unlock`, and the lock keeps a dated line of it. `rico clean` and `rico uninstall` make the files writable again.
- **Files sorted by risk.** The review names at most five files to read yourself, because a mistake there costs much and does not show on the screen: money, data saved, access, what leaves, what cannot be undone. Each comes with the question to ask while reading and the test that checks it, if there is one. `/rico-build` starts its guided walk with them; `/rico-quick` shows them before the commit.
- **Two diagrams** in the README and the docs: who does what in `/rico-build`, and what the command does from the lock to the selftest. The docs also name the known ideas behind them: scenarios, tests first, mutants.
- **`auto` goes up to the pull request.** `/rico-build <ticket> auto` asked no question while coding; it now also runs the review, the fixes that have one clear answer, the mutants and the draft of the pull request without a question, then stops once: you decide what is sent. `/rico-quick <ticket> auto` does the same after its plan. A problem still stops it (a red test, a locked test that changed, a behavior nobody described), and nothing is pushed without your yes.
- **The mutants also run at the end of `/rico-do`.** They ran only in `/rico-build`. Coding a plan with `/rico-do` on its own now ends the same way when the ticket has locked tests: the qa agent writes plausible mistakes and `rico expect selftest` says which ones the tests miss.

### Changed

- **The expected tests look behind the screen.** For each ticket, the qa agent also asks what must be saved and who must not have access, and the reviewer checks that it did.
- **`rico guard` also asks before `rico expect unlock`.**

### Removed

- **Spec Driven Development.** Rico has one way of working: the ticket, its scenarios validated and locked before the code, then the code. `rico mode` and `/rico-spec` are gone, and so is the design system file of `/rico-design`. A project that used it goes on at its next `rico update`: its architecture and rules are copied back to `.rico/`; the folder of the repository, specs included, is left as it is and no longer read.

### Fixed

- **A selftest killed in the middle no longer leaves a mistake in your code.** The original is copied in the ticket folder before each fake; the next `rico expect` command puts it back and says so. A file you changed since is never overwritten.
- **The selftest keeps Windows line endings** when a fake covers several lines.

## 0.2.6 — 2026-12-21

Bring your work in progress to a new machine with `rico restore`, and let every AI tool write in the project folder. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Added

- **`rico restore <file.tgz>`**: brings back the project folders of a `rico backup` file, on a new machine or after a loss. A project already there is replaced only on your yes, and saved first. `rico install` then takes the restored folder for the repository you run it in, even at another path, and a repository that moved on your machine is followed the same way.
- **OpenCode and Antigravity write in the project folder without a question per file**: `rico install` offers them the rule that Claude Code already had, each in its own settings file, for that folder only. Codex is told the option to start it with, `--add-dir`: Rico does not change its settings.

### Fixed

- **Claude desktop app: the files of Rico open in the file pane.** `.rico` is a link to a folder outside the repository, which the pane refused to open. At its start, each command now asks the app once per session to add that folder to the session's folders, when the app has a tool for it.

## 0.2.5 — 2026-12-21

Step by step, you can review the files of each step one by one. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Added

- **Step by step: review the files of each step one by one, if you want.** At the stop of a step, `/rico-do` asks "Do you want to review this step's files one by one?". On yes, it shows a table of the files, then each file with what was done and why, its diff and what deserves your eye, and stops after each one: validate, correct or stop. Without a yes, nothing changes.

## 0.2.4 — 2026-12-21

Tests that say what the code must do, written and locked before the code, and a cleanup of finished tickets. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Added

- **`/rico-clean`, `rico tickets` and `rico clean`**: list the ticket folders, see which are merged and which had their retro, and delete the ones you choose. The retro is offered first, because it reads the folder. `/rico-retro` now leaves a `RETRO.md` in the ticket folder, which `rico clean` asks for. Nothing is deleted without a name and a yes.
- **An id always says what it means**: every agent and command writes `criterion C-2 (no discount at exactly 100 €)`, never `C-2` alone, in what you read: tables, verdicts, questions, summaries.
- **Claude Code writes in the project folder without a question per file**: `rico install` offers the rules that allow it, in `.claude/settings.local.json`, for that folder only; `rico update` offers them once to a project installed earlier. Without them, Claude Code asks before every plan, analysis or note Rico writes, because `.rico` is a link out of the repository.
- **`rico expect lock` and `rico expect check`**: lock the expected tests of a ticket, then check that none changed. A fingerprint per file, outside git; the check exits 1 with the diff of each changed file.
- **`rico expect selftest`**: once the code passes, puts fake mistakes in it, one at a time (each a small text replacement in `.rico/tickets/<KEY>/fakes/`), and runs the tests: a fake they do not catch is a missing test. The code comes back byte for byte. `/rico-build` runs it after the review: the qa agent writes the fakes, and a mistake the tests let through becomes a scenario to add, on your yes.
- **Expected tests before the code**: once the plan is validated, `/rico-plan` (and `/rico-build`) offers them. The qa agent writes the tests, following the rules of each zone and the tests already there; it shows the scenarios grouped by criterion, each as given, when, then. The reviewer checks that nothing is missing and that they fail without the code; you validate the scenarios, then Rico commits and locks them. 
- **The lock is checked while coding**: before each commit, `/rico-do` runs `rico expect check`. A locked test changed stops the work, even in autonomous mode: you bring the locked version back, or accept the change with a reason. The review runs the check too, and the pull request lists each change of the lock.

### Fixed

- **Claude Code: the files an agent may not write are written all the same.** Claude Code refuses a subagent the writing of a file that looks like a report, such as `ANALYSIS.md` or `REPORT.md`. The agent now returns the file in its answer, and the session writes it as it is.

## 0.2.3 — 2026-12-20

Check that the architecture still matches the code. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Added

- **`/rico-architecture verify`**: checks that the architecture, the project sheet and the rules of each part still match the code, after changes made outside Rico. The architect lists each difference with a correction; you validate, correct or ignore them one by one.

### Changed

- **`rico update` offers the worktree hook** to a project that has none and was never asked, for example one installed before the question existed. Only in a terminal, never over a hook of yours, and once: a no, at install or here, is kept.

## 0.2.2 — 2026-12-20

One command around a pull request. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Changed

- **`/rico-feedback` is now part of `/rico-pr`**: one command for everything around a pull request. Rico looks at the pull request of the branch and takes the path that fits: none yet, it drafts and opens it; yours with comments, it handles them; someone else's, it reviews it or follows your review. An instruction chooses the path instead: `/rico-pr description`, `feedback`, `review` or `follow`. `/rico-feedback` is removed: `rico update` takes its links back.
- **The worktree hook works with npx too**: when Rico was installed with `npx rico-agent` and the npx cache was emptied, the git hook that links each new worktree did nothing, without a word. It now falls back on the copy npx still keeps, without downloading anything during a checkout. `rico update` brings a hook Rico wrote earlier up to date; a hook of yours is never touched.

## 0.2.1 — 2026-12-19

To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Changed

- **The designer works with a medium effort too**, like every other agent. A project already installed keeps the effort it recorded: `rico models choose` to change it.

## 0.2.0 — 2026-12-19

Rico now keeps four AI tools instead of twenty-two, and sizes each ticket before it plans. If a project of yours uses another tool, read "Removed" below before you update. To get it: `npm update -g rico-agent`, then `rico update` in each project.

### Removed

- **Eighteen AI tools**: Cursor, Gemini CLI, GitHub Copilot, Devin / Windsurf, Kilo Code, JetBrains Junie, Kiro, Qwen Code, Factory Droid, Augment, Pi, Cline, Grok Build, Amp, Goose, Zed, Crush and Mistral Vibe. Rico keeps Claude Code, OpenCode, Codex and Antigravity, to check each of them properly: the others were written from their documentation and never run. A project installed for one of them is told so by every command; `rico update` then removes what Rico had installed for that tool (its links, the folders left empty, the rules of `rico guard`) and touches nothing of yours, and `rico tool <tool>` moves the project to one of the four. Your agents, rules, memory and tickets stay in `.rico/`. To stay on the old tool, keep the previous version: `npm install -g rico-agent@0.1.4`.

### Changed

- **An estimate before the plan**: `/rico-plan` and `/rico-build` now size the ticket before running any agent, from its text and a quick look at what it touches. Rico proposes the path that fits (the short path of `/rico-quick`, the full plan, or a refinement first) and the effort the agents will work with, and you choose. A small ticket no longer starts a full analysis by default.
- **A medium effort by default**: every agent now asks for a medium reasoning effort, the designer excepted (high). The level of model does not change: the agents that frame, analyse and check stay on the strongest one. A project agent that plays a role takes the effort of its role. A project already installed keeps the efforts it recorded: `rico models choose` to change them.
- **The plan is checked by an agent that did not write it**: in `/rico-plan` and `/rico-build`, the reviewer now checks the plan point by point before you validate it (every rule has a step, the order of the zones, the architecture decisions, the tests, the blind spots) and its verdict is shown with the plan. This check was done by the main session until now. What fails goes back to the analyst once; what still fails is shown to you.
- **Less code read at each step**: each step of the plan now names the file to imitate, which the analyst already read, and the dev reads that one instead of searching for an example.

## 0.1.4 — 2026-12-19

The agents that check the work get stronger, and your own agents now follow the workflow. To get it: `npm update -g rico-agent`, then `rico update` in each project. If `/rico-init` already wrote dev agents for your project, `rico update` tells you to add `role: dev` to their header: do it, and remove from their text the paragraph that sums up the rules of the workflow, which Rico now adds itself.

### Added

- **Your own agents follow the workflow**: an agent of the project declares a role (`role: dev` for a dev of one part of the code) and holds only what is specific to it. Rico adds the rules of that role at each build, so your agents get every later change of the workflow with `rico update`, and one that plays a read-only role is read-only. `/rico-init` now writes its dev agents this way. `rico install` and `rico update` also check your agents and say what is wrong (unreadable header, unknown role, a `dev-<zone>` without a role, a dev agent the project sheet never names), without stopping.

### Changed

- **A stronger review**: the reviewer now runs the format check, the static analysis and the tests of the parts touched, instead of only reading them, and says what it could not run. It adds a security lens on what the change touches (unchecked input, missing access check, secrets, new dependencies, open defaults). And it challenges each finding before showing it: one it can prove wrong is dropped, each one kept is marked `confirmed` or `to check`, and a problem that was already there before the change is listed apart.
- **A retrospective that changes the next ticket**: `/rico-retro` now works on facts (the files the plan named against the files really changed, what the review and the tests caught, the steps done twice) and drops what it cannot back. It says whether the notes, rules and decisions that applied were followed, and whether a remark was already seen on another ticket. Each lesson goes to the one place where the agent that needs it reads it: the rules of a part of the code, the extension of an agent, the project sheet, an architecture decision, or a memory note that says when it applies. Nothing is written before you choose.
- **Two copies after a change of way of working are said**: going back and forth between Agentic workflow and Spec Driven Development can leave the architecture, the design system or the rules in two places, one of them no longer read. `rico mode` and `rico install` now say so when the two differ, which one the agents read and which is the most recent. Nothing is overwritten.

## 0.1.3 — 2026-12-18

A fix for `rico install`, which could stop with a Python error at its last step. To get it: `npm update -g rico-agent`. If your install stopped there, run `rico install` again in the project: it picks up where your choices were.

### Fixed

- **`rico install` and `rico guard` no longer stop on a settings file that is not strict JSON**: a file of an AI tool with a comma after its last item (`.mcp.json`, `~/.claude.json`, `~/.cursor/mcp.json`…) ended the install with a Python error, at the step "Ask before a push". Rico now reads such a file, and goes on without it when it cannot be read at all (not JSON, not UTF-8, not an object). It still never writes into a file it cannot read strictly.

## 0.1.2 — 2026-12-18

Rico now runs on Windows, makes your AI tool itself ask before a push, and tells you what to do next. To get it: `npm update -g rico-agent`, then `rico update` in each project, and `rico guard` to add the rules that ask before a push.

### New

- **Windows**: `npm install -g rico-agent` now works on Windows, with Developer Mode on (Rico installs links, which Windows allows only in that mode; without it, Rico says how to turn it on). Rico reads and writes its files in UTF-8 there too, and the tests run on Windows on every push. Not yet tried by hand with an AI tool on Windows.
- **`rico guard`**: makes the AI tool itself ask before a `git push`, a pull request or a public comment, with a permission rule a model cannot ignore. Offered at the end of `rico install`. Written on your yes, next to your own rules and after a backup, for Claude Code, OpenCode, Codex, Gemini CLI, Kilo Code, Qwen Code, Factory Droid, Auggie, Junie, Devin and Antigravity; `rico uninstall` removes exactly what was added. For the other tools, Rico says what protects you there. Only the format of Claude Code was checked beyond the tools' documentation.
- **`/rico-help`**: a new command in the AI tool. It says what to do now (the project scan first, the ticket in progress, or how to start one), lists the commands of your way of working by moment of the work, and answers a question with the command that does it. `rico help` in the terminal points to it.

### Improved

- **Ticket branch**: on the main branch, `/rico-quick`, `/rico-do` and `/rico-build` now propose the branch of the ticket and create it on your yes, instead of stopping with a remark. Uncommitted changes are listed, never stashed or discarded.
- **Hand edits are kept**: a file Rico installed and that you edited by hand, or a file you added next to it, was silently replaced by the next `rico update`. Rico now copies each one to `~/.rico/<project>/edited/` before it rebuilds, lists them, and points to `rico extend`, the place for a change that must last.
- **Shared tool folders**: where a folder of an AI tool (`.opencode`, `.claude`…) is a link to a folder shared between projects, `rico install` now offers to add Rico's links into it, next to your files, and hides them from that folder's own git. Before, it installed none of Rico's agents or commands there, and only said so in passing. `--yes` still writes nothing there.
- **`rico install` again**: in a repository where Rico is already installed, it first offers to update with your choices kept (the default, as `rico update` does) or to answer every question again. Before, it asked everything again and ended on "0 links", which read as if nothing had been updated.

### For maintainers

- **Release**: publishing to npm is a GitHub workflow a maintainer runs by hand, with the version to publish and an optional dry run. Pushing to `master` no longer publishes.

## 0.1.1 — 2026-12-17

- **License**: the copyright holder is `rico-agency`.
- **Release**: published to npm by a GitHub workflow when a tag `v<version>` is pushed, with npm trusted publishing and no stored token.

## 0.1.0 — 2026-12-17

First version. Written and tested as a tool (75 automated tests); the agents themselves have not yet been run on a real ticket.

- **AI tools**: 22, from a declarative catalog (`config/tools.json`). Claude Code, OpenCode and Codex are the reference; the others are written from their documentation and not yet run.
- **Install**: per-file links excluded from git one by one, never a file replaced, every name prefixed `rico-`, worktree hook, `rico update`, `rico uninstall`.
- **Two ways of working**: Agentic workflow (the ticket is the source) and Spec Driven Development (a versioned spec is the source, the agents write all the code).
- **Agents**: pm, po, designer, architect, analyst, dev, dev-assistant, reviewer, qa, publisher, retro; project agents and extensions on top.
- **Before the ticket**: `/discover` (brief), `/design` (journeys, mockup, visual review), `/epics`.
- **A ticket**: `/refinement`, `/plan`, `/do`, `/review`, `/acceptance-testing`, `/pr`, `/feedback`, `/retro`, chained by `/build`; `/quick` for a small one; `/status` to know where things stand.
- **Guards**: traceability table per ticket, readiness gate before coding, change along the way, nothing committed, pushed or published without "Validate".
- **Spec Driven Development**: `/spec`, `/spec import`, `/spec audit`, `/spec product`.
- **Choices in the terminal**: the AI tool, the way of working and the model provider are picked in a list, preselected (arrows, Enter); agents are checked in a list with checkboxes. Numbers typed on a line remain where there is no terminal.
- **OpenCode models**: `rico install` asks which models are behind OpenCode (Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter, another provider, or the session's model: one choice), then proposes the model of each level of work. The default is the model of the session instead of a fixed provider.
- **`rico install`**: the terminal command `rico init` is renamed `rico install` (the old name says so). It ends by pointing to `/rico-init` in your AI tool, which is now the only "init": the scan of the project, proposing the architecture, the project sheet, the rules and dev agents specific to your code.
- **Team folder**: in Spec Driven Development, one folder of the repository (`_rico` by default) holds what the team shares: the specs, in `specs/` with their `INDEX.md`, `ARCHITECTURE.md`, the rules per zone (`rules/`) and, new, the design system `DESIGN.md` (`/rico-design system`: tokens, shared components, patterns and rules `U-n` that the specs and the UX reviews cite). A feature can also keep its `UX.md` next to its spec (journeys, screens and states tied to the requirements, written at `/rico-spec`). The folder is created at `rico install` or `rico mode sdd`, which moves the architecture and the rules there; the agents stay outside git. Specs are always in the repository: keeping them outside git is no longer offered.
- **Switching**: `rico tool` moves a project to another AI tool (backup of the project folder, links of the old tool removed, new tool installed, earlier choices kept for the way back); `rico provider` changes whose models run the agents where the tool lets you choose; `rico model` changes the model of a level or of one agent.
- **No entry file**: Rico no longer writes `CLAUDE.local.md` or `AGENTS.md` at the root of the repository, and `rico update` removes the ones an earlier version wrote (never a file of yours). Each command loads the project sheet, the architecture and the rules itself; a session that uses no Rico command is not told about Rico.
- **Two ways of working, kept apart**: what belongs to one is no longer built for the other. In Agentic workflow, no agent, skill or command mentions specs, requirements `R-n`, the product sheet or the design system; in Spec Driven Development, none mentions the "I code myself" mode or its agent.
- **Spec history**: each spec ends with a "History" table (date, ticket, what changed, why), one line per requirement touched, written at validation and never rewritten.
- **Spec Driven Development, small changes**: a change that leaves the spec true as written (bug, refactor, wording, dependency) skips `/rico-spec` and goes to `/rico-quick`; the review blocks a behavior change made without a spec change.
- **Kilo Code models**: the same question as OpenCode, with the Kilo Gateway as one more choice.
- **Copilot models**: with GitHub Copilot as AI tool, `rico install` asks which of its models the agents use; `rico models choose` switches later.
- **Model lists**: Fable 5.2 is offered for Claude Code and behind OpenCode; GitHub Copilot lists every model it offers; the OpenCode ids come from models.dev.
- **`rico models choose`**: asks the models and efforts again for a project, then rebuilds.
- **Models at init**: one table per AI tool (agent, model, effort); the agents to change are checked, then model and effort are picked from lists.
- **Names**: everything is installed as `rico-<name>`; the prefix is no longer a choice.
- **Agents**: `rico install` no longer asks which agents to install: all of them are, except `dev-assistant` in Spec Driven Development.
- **Contracts**: `contracts/files.json` declares every file the agents share (writer, readers, shape); `contracts/README.md` is generated from it.
- **Validation**: `python3 scripts/validate.py` runs every check, then the tests; it is what CI runs.
- **Security policy**: `SECURITY.md`.
- **Code layout**: the `rico` launcher and the `rico_cli/` package (core, ui, sources, config, build, install, integrations, commands, cli), each module importing only the ones below it.
- **Distribution**: npm package `rico-agent` (`npm install -g rico-agent`, or `npx rico-agent`), a thin Node launcher over the Python script; or a clone and `install.sh`.
- **Integrations**: `rico connect` for the code host, tickets and design; MCP servers read and added for most tools, tokens never stored by Rico.
