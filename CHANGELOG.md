# Changelog

## 0.1.0 — 2026-12-17

First version. Written and tested as a tool (31 automated tests); the agents themselves have not yet been run on a real ticket.

- **AI tools**: 22, from a declarative catalog (`config/tools.json`). Claude Code, OpenCode and Codex are the reference; the others are written from their documentation and not yet run.
- **Install**: per-file links excluded from git one by one, never a file replaced, names prefixed `rico-` by default, worktree hook, `rico update`, `rico uninstall`.
- **Two ways of working**: Agentic workflow (the ticket is the source) and Spec Driven Development (a versioned spec is the source, the agents write all the code).
- **Agents**: pm, po, designer, architect, analyst, dev, dev-assistant, reviewer, qa, publisher, retro; project agents and extensions on top.
- **Before the ticket**: `/discover` (brief), `/design` (journeys, mockup, visual review), `/epics`.
- **A ticket**: `/refinement`, `/plan`, `/do`, `/review`, `/acceptance-testing`, `/pr`, `/feedback`, `/retro`, chained by `/build`; `/quick` for a small one; `/status` to know where things stand.
- **Guards**: traceability table per ticket, readiness gate before coding, change along the way, nothing committed, pushed or published without "Validate".
- **Spec Driven Development**: `/spec`, `/spec import`, `/spec audit`, `/spec product`.
- **Choices in the terminal**: the AI tool, the way of working and the model provider are picked in a list, preselected (arrows, Enter); agents are checked in a list with checkboxes. Numbers typed on a line remain where there is no terminal.
- **OpenCode models**: `rico install` asks which models are behind OpenCode (Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter, another provider, or the session's model: one choice), then proposes the model of each level of work. The default is the model of the session instead of a fixed provider.
- **`rico install`**: the terminal command `rico init` is renamed `rico install` (the old name says so). It ends by pointing to `/rico-init` in your AI tool, which is now the only "init": the scan of the project, proposing the architecture, the project sheet, the rules and dev agents specific to your code.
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
