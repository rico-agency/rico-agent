"""Paths, catalogs and the few values shared by every module."""
import json
import os
from pathlib import Path


RICO = Path(__file__).resolve().parent.parent  # the folder that holds `rico`, src/, config/ and templates/
HOME = Path.home()
DATA = Path(os.environ.get("RICO_HOME", HOME / ".rico"))
MODELS = json.loads((RICO / "config/models.json").read_text())
TOOLS = json.loads((RICO / "config/tools.json").read_text())  # every AI tool Rico can install into
HARNESSES = tuple(TOOLS)
INTEGRATIONS = json.loads((RICO / "config/integrations.json").read_text())
LABELS = {h: t["label"] for h, t in TOOLS.items()}
for _h in HARNESSES:  # no model catalog: the agents use the session's model unless `rico set` names one
    MODELS.setdefault(_h, {"tiers": None, "note": "no model list in Rico: agents use the model of the session (`rico set` to name one)."})


def tpath(path, repo=None):
    """A path of config/tools.json: `~/…` under the home folder, anything else under the repo."""
    return HOME / path[2:] if path.startswith("~/") else (repo or Path(".")) / path


VERSION = "0.2.3"
# formats written and read back against a real install; the others come from each tool's documentation only
REFERENCE_TOOLS = ("opencode", "claude", "codex")
# every agent, skill and command is installed under this prefix, so none takes the name of a command an AI tool ships (/plan, /review…)
PREFIX = "rico-"
# How "rerun the same agent with its session ID" is done in each AI tool (appended to the skills).
RERUN_NOTES = {"claude": ("\n\n## In Claude Code\n\nAn agent's \"session ID\" is its agent ID. To rerun the same agent, continue it with "
                          "`SendMessage` to that ID: starting the agent again creates a new one with an empty context.\n"
                          + "\n**A file an agent could not write**: Claude Code may refuse a subagent the writing of a file that looks "
                          "like a report (`ANALYSIS.md`, `REPORT.md`…). The agent then returns its content under a heading `File: <path>`: "
                          "write it yourself, as it is, at that path, then read it back. Never rewrite or shorten it.\n")}
# Appended to every agent of these AI tools.
AGENT_NOTES = {"claude": ("\n\n## In Claude Code\n\nIf writing a file is refused with \"Subagents should return findings as text\", "
                          "do not try another way: put the whole content of the file in your output, under a heading `File: <path>` "
                          "(the full path), one per file, and say so at the top. The main session writes it.\n")}
YES = False   # --yes: no question asked
LANG = "en"   # language of what Rico says, set from the project's choices
