"""Rico 🐧 — agents, skills and commands written once, installed for Claude Code, OpenCode, Codex and many other AI tools.

  rico install [repo] [--yes]         interactive setup: language, AI tools, agents, models, scope, install
  rico update [project]            rebuild and reinstall with the saved choices
  rico tool [tool] [project] [--yes]  switch to another AI tool: backup, old links removed, new tool installed
  rico provider [provider] [project]  whose models run the agents (claude, gpt, gemini…), for the tools that let you choose
  rico model <strong|standard|fast|agent> <model|-> [project]
                                   change the model of a level or of one agent; without arguments, asks for all
  rico set <project> <agent> <tool> <model|-> [effort|-]
                                   set an agent's model and effort (used by the rico-init skill)
  rico models [tool]               known models, efforts and tiers per AI tool
  rico models choose [project]     choose again the model and effort of the agents
  rico link <project> <folder>     link a worktree to the project
  rico status                      projects, AI tools, agents, tickets in progress
  rico mode [agentic|sdd] [project]  switch between Agentic workflow and Spec Driven Development
  rico connect [project]           code host (GitHub/GitLab), tickets (Jira, Linear, Notion…), design (Figma): check and set up
  rico guard [project]             make your AI tools ask before a push, a pull request or a public comment
  rico extend <agent|skill> [--global] [project]
                                   create or open the extension read by an agent or skill at every run
  rico backup [file.tgz]           back up ~/.rico
  rico uninstall [project]         remove everything Rico installed for this project (its data is kept)
  rico --version                   version of Rico

Nothing is written before the summary and your confirmation. Rico never replaces an existing file.

In your AI tool: /rico-help says what to do now and lists the commands of the work (/rico-quick, /rico-build…).
"""
import sys

from .core import VERSION
from .ui import say
from .commands import (cmd_backup, cmd_connect, cmd_extend, cmd_guard, cmd_install, cmd_link, cmd_mode, cmd_model, cmd_models, cmd_provider, cmd_set, cmd_status,
                       cmd_tool, cmd_uninstall, cmd_update)


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "help"):
        say(__doc__)
        return
    if argv[0] in ("-V", "--version", "version"):
        print(f"rico {VERSION}")
        return
    commands = {"install": cmd_install, "update": cmd_update, "set": cmd_set, "models": cmd_models, "link": cmd_link,
                "status": cmd_status, "backup": cmd_backup, "uninstall": cmd_uninstall, "extend": cmd_extend, "connect": cmd_connect, "guard": cmd_guard, "mode": cmd_mode,
                "tool": cmd_tool, "provider": cmd_provider, "model": cmd_model}
    if argv[0] == "init":  # the name the command had; /rico-init is now only the scan, in the AI tool
        sys.exit("`rico init` is now `rico install`. The scan of the project is /rico-init, in your AI tool.")
    if argv[0] not in commands:
        sys.exit(f"Unknown command: {argv[0]}. Commands: {', '.join(commands)}. `rico --help` for the details.")
    try:
        commands[argv[0]](argv[1:])
    except KeyboardInterrupt:
        sys.exit("\nStopped. Nothing more was written.")

