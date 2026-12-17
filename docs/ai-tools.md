# AI tools

Which AI tools Rico installs for, what it writes in each, and what to check the first time you use one.

## Reference tools

Claude Code, OpenCode and Codex are the tools Rico is built and checked against first.

| Tool | Agents | Skills | Commands |
|---|---|---|---|
| OpenCode | `agents/*.md` (permissions) | `skills/` | `commands/` |
| Claude Code | `agents/*.md` (`tools`) | `skills/` | `commands/` |
| Codex | `agents/*.toml` | `.agents/skills/` | command → skill |
| Antigravity | role → skill `role-*` | `.agents/skills/` | command → skill |

## Other AI tools

**Not yet run.** Every tool of this section is written from its public documentation: folders, file formats, model names and read-only rules have not been checked in the tool itself. `rico init` says so when you choose one. The first time, go through "First run in an AI tool" below, and report what does not match.

Every tool is one entry of `config/tools.json`; adding one needs no code when it reads Markdown agents with a YAML frontmatter. Paths and fields come from each tool's documentation (link in the entry), none has been run yet.

| Tool | Agents | Commands | Skills |
|---|---|---|---|
| Cursor (Grok Build) | `.cursor/agents` | → skills | `.agents/skills` |
| Gemini CLI | `.gemini/agents` | `.gemini/commands` (TOML) | `.agents/skills` |
| GitHub Copilot | `.github/agents/*.agent.md` | → skills | `.agents/skills` |
| Devin / Windsurf | `.devin/agents` | `.devin/workflows` | `.agents/skills` |
| Kilo Code | `.kilo/agents` | `.kilo/commands` | `.agents/skills` |
| JetBrains Junie | `.junie/agents` | `.junie/commands` | `.agents/skills` |
| Kiro | `.kiro/agents` | `.kiro/prompts` | `.kiro/skills` |
| Qwen Code | `.qwen/agents` | `.qwen/commands` | `.agents/skills` |
| Factory Droid | `.factory/droids` | `.factory/commands` | `.agents/skills` |
| Augment (Auggie) | `.augment/agents` | `.augment/commands` | `.agents/skills` |
| Pi | role → skill `role-*` | `.pi/prompts` | `.agents/skills` |
| Cline | role → skill `role-*` | → skills | `.cline/skills` |
| Grok Build (terminal `grok`) | role → skill `role-*` | → skills | `.grok/skills` |
| Amp, Goose, Zed, Crush, Mistral Vibe | role → skill `role-*` | → skills | `.agents/skills` |

Models per tier are in `config/models.json` for Cursor, Gemini CLI, Devin, Junie, Qwen Code, Factory Droid and Augment (ids taken from their docs). Copilot, Kilo Code and Kiro have none (ids depend on the plan or the configured providers): their agents use the model of the session unless `rico set <project> <agent> <tool> <model> [effort]` names one. Read-only (agents that write no file: `reviewer`, `retro`, `dev-assistant`): a real switch in Cursor and Factory Droid; the file edit and write tools are removed in Claude Code, Kilo Code, Junie, Qwen Code, Augment and Gemini CLI (the shell stays); only the prompt note in Copilot, Devin and Kiro, where a tool list would also cut skills or MCP, or is not documented precisely enough. Agents that write their own documents under `.rico/` keep the write tools everywhere except OpenCode. Not supported: Aider and Continue (no documented skills or agents), Roo Code (discontinued).

## First run in an AI tool

Rico's files for a tool are written from that tool's documentation. The first time you use a tool, check these five points once, in the repository where you ran `rico init`:

1. **Commands and skills are listed**: type `/rico-` and look for `/rico-plan`, `/rico-build`… (in a tool without commands, look for the skills `rico-plan`, `rico-build`…).
2. **Agents are found**: ask "which agents do you have?" (or open the tool's agent list) and look for `rico-reviewer`, `rico-analyst`… In a tool without agents, look for the skills `rico-role-reviewer`, `rico-role-analyst`…
3. **An agent starts with its model**: run `/rico-review` on a small diff; the tool should hand the work to `rico-reviewer`. A refused model name shows here: fix it with `rico set <project> reviewer <tool> <model>`.
4. **Read-only holds**: in that review, nothing in the repository is modified (`git status` unchanged).
5. **The same agent is resumed**: answer one of its questions; the follow-up must come from the same agent, with what it already read, not from a new one.

If point 1 or 2 fails while `rico status` shows the links, the tool does not follow symbolic links: tell Rico's maintainer, that tool needs copies instead of links.

---

Back to the [README](../README.md).
