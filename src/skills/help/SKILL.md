---
name: help
description: What to do now with Rico — reads where the project stands, says the next thing to do with the exact command, then lists Rico's commands by moment of the work; answers a question such as "how do I make a small fix?" with the right command. Changes nothing and runs no agent. Use when the user runs /help, is lost, or asks what to do, which command to use, or what Rico can do.
argument-hint: "[question]   (nothing: what to do now, and every command)"
---

# Help

Read-only, in the main session: no agent, no file written, nothing run in the repository except `git status --short` and `git branch --show-current`. No stop and no question: this skill only answers. Answer in less than a screen, in the user's language.

<!-- sdd -->The way of working of this project is Spec Driven Development: the agents write all the code, the user specifies, validates and reviews.<!-- /sdd --><!-- agentic -->The way of working of this project is Agentic workflow: the user and the agents code.<!-- /agentic -->

**Only this way of working.** Name it in the first line of the answer, then show and recommend only what it uses. Never list, name or compare the other way of working, its commands or its options, even to say they are left out.

## 1. A question given

When the argument is a question ("how do I fix a small bug?", "how do I review a PR?"), answer it first: the one command that does it, with its arguments, and in two lines what it will do and where it stops. Use the table of section 3. If no command of Rico does it, say so plainly and do not invent one. Then stop: no next step, no list.

## 2. What to do now

Without a question, read only what tells where the project stands, then give **one** next thing to do, the command first:

| Seen | Next |
|---|---|
| `.rico/PROJECT.md` still holds the template's placeholders (the key `XXX-1234`, empty zones) | `/rico-init`: once per project, it reads the code and writes how the project works. Nothing else is worth running before. |
| `.rico/INTEGRATIONS.md` missing, and the user mentions a ticket key, a PR or a mockup | In the terminal: `rico connect`, so the agents reach the code host, the ticket tool and the design tool. |
| Work in progress in `.rico/tickets/` or `.rico/discovery/` (changed in the last two weeks) | The most recent one: its key, its stage in a few words, and `/status <KEY>` for the detail and its next command. |
<!-- sdd -->
| No spec in `.rico/specs/` and features already built | `/spec import` to give the existing features their spec, or `/spec <feature>` for a new one. |
<!-- /sdd -->
| Nothing in progress | `/quick <sentence>` for a small fix, `/build <ticket>` for a full ticket<!-- sdd -->, `/spec <feature>` first for a new behavior<!-- /sdd -->, `/discover <idea>` for an idea that is not a ticket yet. |

Several rows apply: the first one wins, then name the second in one line. A dirty tree or a branch that does not match the work in progress: say so in one line.

## 3. The commands

Then the commands of Rico for this way of working, one line each, grouped by moment of the work, in this order. Show only the rows below, with their words: they are already those of this way of working.

| Moment | Command | Use it to |
|---|---|---|
| Start | `/rico-init` | Once per project: read the code, write the project sheet, the rules and the architecture. |
| Start | `/help [question]` | Know what to do now, or which command does something. |
| Start | `/status [ticket]` | See where a ticket or the project stands and its next command. |
| Before the code | `/discover <idea>` | Turn a vague idea into a clear problem and a chosen option. |
| Before the code | `/design <topic>` | Describe journeys and screens, read a mockup, or review what was built. |
| Before the code | `/epics <topic>` | Cut a big subject into epics, then into stories. |
| Before the code | `/refinement <ticket>` | Clarify a ticket and slice it before planning. |
<!-- sdd -->
| Before the code | `/spec <feature>` | Write or update the spec of a feature, before any plan; `import`, `audit`, `product`. |
<!-- /sdd -->
<!-- agentic -->
| Code | `/quick <ticket or sentence>` | Do a small fix fast; switches to the full path if it grows. |
| Code | `/build <ticket>` | Do a ticket from start to finish. |
| Code | `/plan <ticket>` | Only the analysis and the plan. |
| Code | `/do <ticket>` | Code a validated plan, step by step, in one go, or yourself with a guide. |
<!-- /agentic -->
<!-- sdd -->
| Build | `/quick <ticket or sentence>` | A small change that leaves the spec true: a bug, a refactor, a wording; the agents code it. |
| Build | `/build <ticket>` | A ticket from its validated spec to the pull request; the agents code, you validate. |
| Build | `/plan <ticket>` | Only the analysis and the plan, from the spec. |
| Build | `/do <ticket>` | The agents code a validated plan, step by step or in one go. |
<!-- /sdd -->
| Check and deliver | `/review` | Review a diff, a branch or a pull request. |
| Check and deliver | `/acceptance-testing <ticket>` | Play the journeys of a ticket, with screenshots. |
| Check and deliver | `/pr` | Write the pull request and, on your yes, push and open it; then handle its comments. On someone else's pull request: review it. |
| Keep in shape | `/architecture` | Record or revise an architecture decision; `/architecture verify` checks that the architecture, the project sheet and the rules still match the code. |
| Keep in shape | `/retro <ticket>` | What to remember after a ticket. |
| Keep in shape | `/clean` | Delete the folders of merged tickets, after their retro. |
<!-- sdd -->
| Keep in shape | `/spec audit <feature>` | List where the code and a validated spec disagree. |
<!-- /sdd -->

End with one line on the terminal: `rico help` lists the commands to run there (update Rico, change the models or the AI tool).

No advice beyond the next thing to do, no summary of the files' content, and no offer to run a command: the user runs it.
