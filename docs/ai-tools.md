# AI tools

Rico writes its agents and commands once, then installs them in the format of each AI tool you choose at `rico install`. You can choose several: the same commands then work in each of them.

## How well each tool is known

| Level | Tools | What it means |
|---|---|---|
| Reference | Claude Code, OpenCode, Codex | Rico is built and checked against these first. |
| Not yet run | every other tool of the table below | Written from the tool's public documentation. Folders, file formats and model names have not been checked in the tool itself. |

`rico install` tells you when you choose a tool that has not been run yet. Please [report](https://github.com/rico-agency/rico-agent/issues) what does not match: it is the fastest way to make a tool a reference one.

## First run in an AI tool

The first time you use a tool, check these five points once, in a repository where you ran `rico install`:

1. **The commands are there.** Type `/rico-` and look for `/rico-plan`, `/rico-build`… In a tool without commands, look for skills of the same names.
2. **The agents are there.** Ask "which agents do you have?" and look for `rico-reviewer`, `rico-analyst`… In a tool without agents, look for the skills `rico-role-reviewer`, `rico-role-analyst`…
3. **An agent starts with its model.** Run `/rico-review` on a small change: the work should go to `rico-reviewer`. If the tool refuses the model name, fix it with `rico set <project> reviewer <tool> <model>`.
4. **Read-only holds.** After that review, `git status` shows no change.
5. **The same agent is resumed.** Answer one of its questions: the follow-up must come from the same agent, with what it already read.

If point 1 or 2 fails while `rico status` shows the links, the tool does not follow symbolic links. Please report it: that tool needs copies instead of links.

## Supported tools

"→ skills" means the tool has no such thing, so Rico installs a skill that does the same job.

| Tool | Agents | Commands | Skills |
|---|---|---|---|
| Claude Code | `.claude/agents` | `.claude/commands` | `.claude/skills` |
| OpenCode | `.opencode/agents` | `.opencode/commands` | `.opencode/skills` |
| Codex | `.codex/agents` (TOML) | → skills | `.agents/skills` |
| Antigravity | → skills | → skills | `.agents/skills` |
| Cursor | `.cursor/agents` | → skills | `.agents/skills` |
| Gemini CLI | `.gemini/agents` | `.gemini/commands` (TOML) | `.agents/skills` |
| GitHub Copilot | `.github/agents` | → skills | `.agents/skills` |
| Devin / Windsurf | `.devin/agents` | `.devin/workflows` | `.agents/skills` |
| Kilo Code | `.kilo/agents` | `.kilo/commands` | `.agents/skills` |
| JetBrains Junie | `.junie/agents` | `.junie/commands` | `.agents/skills` |
| Kiro | `.kiro/agents` | `.kiro/prompts` | `.kiro/skills` |
| Qwen Code | `.qwen/agents` | `.qwen/commands` | `.agents/skills` |
| Factory Droid | `.factory/droids` | `.factory/commands` | `.agents/skills` |
| Augment (Auggie) | `.augment/agents` | `.augment/commands` | `.agents/skills` |
| Pi | → skills | `.pi/prompts` | `.agents/skills` |
| Cline | → skills | → skills | `.cline/skills` |
| Grok Build (terminal) | → skills | → skills | `.grok/skills` |
| Amp, Goose, Zed, Crush, Mistral Vibe | → skills | → skills | `.agents/skills` |

Not supported: Aider and Continue (no documented skills or agents), Roo Code (discontinued).

## Models

Each agent has a level: strong, standard or fast. Rico turns that level into a model of your tool, and `rico install` shows the table before installing. To see or change it later:

```sh
rico models                                   # the models Rico knows, per tool
rico models choose                            # choose again the model and effort of the agents
rico model strong fable                       # change the model of a level: strong, standard or fast
rico model dev opus                           # or of one agent; a dash goes back to the default
rico set <project> <agent> <tool> <model>     # name a model for one agent, on a tool you name
```

## Switch tool or provider

```sh
rico tool opencode       # switch the project to another AI tool
rico provider gpt        # change whose models run the agents: claude, gpt, gemini…
```

`rico tool` first saves the project folder in `~/rico-backup-<project>-<old tool>-<date>.tgz`, then removes the links of the old tool from the repository, asks the models of the new one and installs it. Your agents, rules, memory and tickets do not move: they are in `.rico/`, shared by every tool. The models you chose for the old tool stay saved, so switching back finds them. Your own files in the old tool's folder are never touched. Run `rico connect` afterwards if your code host, tickets or design tool go through MCP servers: they are set per tool.

`rico provider` is for the tools whose models come from your own providers (OpenCode, Kilo Code, GitHub Copilot): it sets the three levels to the models of that provider, and every agent follows. A tool with its own models, such as Claude Code or Codex, has no provider to choose: change the tool instead.

Rico has a model list for Claude Code, Codex, Cursor, Gemini CLI, Devin, Junie, Qwen Code, Factory Droid and Augment. In the other tools, agents use the model of your session unless you name one with `rico set`.

**GitHub Copilot** gives access to models of several makers, so `rico install` asks which ones your agents use: Claude, GPT, Gemini, or Grok, Kimi and MAI Code. Pick one, then keep or change the model proposed for each level of work. Or keep the model of your session. Switch at any time with `rico models choose`.

**Kilo Code** works like OpenCode, with one more choice: the models of the Kilo Gateway, or those of a provider you hold a key for.

**OpenCode** is a case apart too: its models come from the providers you set up, so `rico install` asks which ones are behind it.

| Answer | What the agents use |
|---|---|
| One of Claude, GPT, Gemini, GitHub Copilot, DeepSeek, Mistral, Grok, OpenRouter | Rico proposes a model of that provider for each level of work: the hardest work, everyday code, quick tasks. You keep it, pick another, or type yours. GitHub Copilot lists every model it offers (Claude, GPT, Gemini, Grok, Kimi, MAI). The names come from the public catalog models.dev; if one is refused, `/models` in OpenCode lists yours. |
| Another provider | you name the model of each level yourself, as `provider/model` |
| The model of your session | no model is set: each agent runs on the model you are using. This is the default, and it always works. Choose models later with `rico models choose`. |

## Agents that must not write

Some agents, such as the reviewer, must never modify your code. How strongly that is enforced depends on the tool:

| Enforced by | Tools |
|---|---|
| A real switch of the tool | Cursor, Factory Droid, OpenCode (permissions) |
| The file writing tools are removed | Claude Code, Kilo Code, Junie, Qwen Code, Augment, Gemini CLI |
| An instruction in the prompt only | Codex, Copilot, Devin, Kiro, and the tools where agents are skills |

In the last group, keep your tool's own confirmation prompts on.

## Adding a tool

A tool is one entry of `config/tools.json`. When it reads Markdown agents with a YAML header, adding it needs no code: see [CONTRIBUTING](../CONTRIBUTING.md).

---

Back to the [README](../README.md).
