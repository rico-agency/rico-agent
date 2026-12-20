#!/usr/bin/env python3
"""Every check of Rico in one command: the sources, the catalogs, the contracts, the docs, then the tests.

  python3 scripts/validate.py            all the checks, then the tests
  python3 scripts/validate.py --fast     the checks only (a second or two)
  python3 scripts/validate.py --write    regenerate contracts/README.md from contracts/files.json, then check

Standard library only. Exit code 0 when everything passes.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from rico_cli.core import VERSION  # noqa: E402
from rico_cli.sources import parse  # noqa: E402

COLORS = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
TIERS = {"strong", "standard", "fast"}
EFFORTS = {"low", "medium", "high", "max"}
NOT_AGENTS = {"session", "rico", "user"}
FRENCH = re.compile(r"[àâçéèêëîïôùûœÀÂÇÉÈÊËÎÏÔÙÛŒ]")


def agents():
    return {p.stem: (parse(p)[0], p.read_text()) for p in sorted((ROOT / "src/agents").glob("*.md"))}


def check_agents():
    """Each agent has the neutral frontmatter the build relies on."""
    errors = []
    for name, (meta, _) in agents().items():
        where = f"src/agents/{name}.md"
        if meta.get("name") != name:
            errors.append(f"{where}: `name` must be `{name}`")
        if not meta.get("description"):
            errors.append(f"{where}: no `description`")
        if not meta.get("icon"):
            errors.append(f"{where}: no `icon`")
        if meta.get("color") not in COLORS:
            errors.append(f"{where}: `color` must be one of {', '.join(sorted(COLORS))}")
        if meta.get("tier") not in TIERS:
            errors.append(f"{where}: `tier` must be one of {', '.join(sorted(TIERS))}")
        if meta.get("effort") and meta["effort"] not in EFFORTS:
            errors.append(f"{where}: `effort` must be one of {', '.join(sorted(EFFORTS))}")
        if not isinstance(meta.get("readonly"), bool):
            errors.append(f"{where}: `readonly` must be true or false")
        for path in meta.get("writes") or []:
            if not path.startswith(".rico/"):
                errors.append(f"{where}: `writes` may only name folders of .rico/, not `{path}`")
    return errors


def check_commands():
    """Every command has its skill or says which one it loads, and every `/command` named in the sources exists."""
    errors = []
    skills = {p.parent.name for p in (ROOT / "src/skills").glob("*/SKILL.md")}
    commands = {p.stem for p in (ROOT / "src/commands").glob("*.md")}
    for name in sorted(commands - skills):
        text = (ROOT / "src/commands" / f"{name}.md").read_text()
        if not any(f"`{s}`" in text for s in skills) and not any(f"`{a}`" in text for a in agents()):
            errors.append(f"src/commands/{name}.md: has no skill of its name and names no skill or agent to run")
    known = skills | commands | {s[5:] for s in skills if s.startswith("rico-")}
    for f in sorted([*(ROOT / "src").rglob("*.md"), *(ROOT / "templates").rglob("*.md")]):
        for name in set(re.findall(r"`/([a-z][a-z-]+)[ `]", f.read_text())):
            if name not in known:
                errors.append(f"{f.relative_to(ROOT)}: `/{name}` is not a command of Rico")
    return errors


def check_english():
    """Sources stay in English: the French of the CLI lives only in the FR table of rico_cli/ui.py."""
    errors = []
    files = [*(ROOT / "src").rglob("*.md"), *(ROOT / "templates").rglob("*.md"), *(ROOT / "config").glob("*.json"),
             *(ROOT / "rico_cli").glob("*.py"), *(ROOT / "docs").glob("*.md"), *(ROOT / "contracts").glob("*"),
             ROOT / "README.md", ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md", ROOT / "CHANGELOG.md", ROOT / "install.sh", ROOT / "bin/rico.js"]
    for f in sorted(p for p in files if p.is_file()):
        text = f.read_text()
        if f.name == "ui.py":  # the FR table is the one place for French
            start, end = text.index("FR = ["), text.index("\n]\n", text.index("FR = ["))
            text = text[:start] + text[end:]
        for n, line in enumerate(text.splitlines(), 1):
            if FRENCH.search(line) and "README.fr.md" not in line:  # the link to the French README is named in French
                errors.append(f"{f.relative_to(ROOT)}:{n}: French text in a source: {line.strip()[:70]}")
    return errors


def contract_entries():
    data = json.loads((ROOT / "contracts/files.json").read_text())
    return [(group, e) for group, entries in data["groups"].items() for e in entries]


def covers(pattern, path):
    """Whether a `writes` pattern of an agent (.rico/tickets/**) allows writing this path of the project folder."""
    pattern = pattern[len(".rico/"):]
    return path == pattern or (pattern.endswith("/**") and path.startswith(pattern[:-2]))


def readers(entry, all_agents):
    name = entry["path"].rsplit("/", 1)[-1]
    if "<" in name:  # a file named after its ticket or feature: look for its folder instead
        name = entry["path"].rsplit("/", 1)[0] + "/"
    return [a for a, (_, text) in all_agents.items() if name in text and a not in entry["written_by"] and a not in entry.get("then_filled_by", [])]


def check_contracts():
    """contracts/files.json and the prompts agree: who writes each file, with which rights, in which shape."""
    errors, all_agents = [], agents()
    declared = set()
    for _, e in contract_entries():
        path, name = e["path"], e["path"].rsplit("/", 1)[-1]
        declared.add(name)
        for who in e["written_by"] + e.get("then_filled_by", []):
            if who in NOT_AGENTS:
                continue
            if who not in all_agents:
                errors.append(f"contracts/files.json: `{path}` names an unknown agent `{who}`")
                continue
            meta, text = all_agents[who]
            needle = name if "<" not in name else path.rsplit("/", 1)[0].split("/")[0] + "/"
            if needle not in text:
                errors.append(f"contracts/files.json: `{who}` is said to write `{path}` but its prompt never names `{needle}`")
            if meta.get("readonly") and not any(covers(w, path) for w in meta.get("writes") or []):
                errors.append(f"src/agents/{who}.md: writes `{path}` but its `writes` does not allow it")
        writers = "".join(all_agents[w][1] for w in e["written_by"] + e.get("then_filled_by", []) if w in all_agents)
        writers += "".join(p.read_text() for p in (ROOT / "src/skills").glob("*/SKILL.md")) if not writers else ""
        for text in e.get("must", []):
            if text not in writers:
                errors.append(f"contracts/files.json: `{path}` must hold \"{text}\" but the prompt of its writer does not say so")
    sources = "".join(p.read_text() for p in [*(ROOT / "src").rglob("*.md")])
    for name in sorted(set(re.findall(r"\.rico/[\w<>/*-]*?([A-Z][A-Z-]+\.md)", sources))):
        if name not in declared:
            errors.append(f"contracts/files.json: `{name}` is written or read under .rico/ in the sources but is not declared")
    page = ROOT / "contracts/README.md"
    if not page.exists() or page.read_text() != contracts_page():
        errors.append("contracts/README.md is out of date: run `python3 scripts/validate.py --write`")
    return errors


def contracts_page():
    all_agents = agents()
    out = ["# Contracts: the files Rico's agents share", "",
           "<!-- Generated from contracts/files.json by `python3 scripts/validate.py --write`. Do not edit by hand. -->", "",
           "Agents do not talk to each other: one writes a file, the next one reads it. This page lists every such file, who writes it and what it must hold. "
           "Paths are inside the project folder, `.rico/`, which is outside git unless said otherwise.", "",
           "\"session\" is the main session of the AI tool, which writes only on the user's validation; \"rico\" is the `rico` command; \"user\" is you. \"Read by\" lists the agents whose prompt names the file.", ""]
    for group, entries in json.loads((ROOT / "contracts/files.json").read_text())["groups"].items():
        out += [f"## {group}", "", "| File | Written by | Then filled by | Read by | Kept for |", "|---|---|---|---|---|"]
        for e in entries:
            git = " (in the repository, committed)" if e.get("git") else ""
            out.append(f"| `{e['path'].replace('|', ' or ')}` | {', '.join(e['written_by'])} | {', '.join(e.get('then_filled_by', [])) or '—'} | "
                       f"{', '.join(readers(e, all_agents)) or '—'} | the {e['kept']}{git} |".replace("the until", "until"))
        out.append("")
        for e in entries:
            out += [f"**`{e['path']}`** — {e['purpose']}", ""]
            if e.get("holds"):
                out += [f"- {h}" for h in e["holds"]] + [""]
    return "\n".join(out).rstrip("\n") + "\n"


def check_catalogs():
    """The JSON catalogs parse, every tool has what the build needs, and the two version numbers agree."""
    errors = []
    try:
        tools = json.loads((ROOT / "config/tools.json").read_text())
        models = json.loads((ROOT / "config/models.json").read_text())
        json.loads((ROOT / "config/integrations.json").read_text())
        pkg = json.loads((ROOT / "package.json").read_text())
    except ValueError as err:
        return [f"a JSON catalog does not parse: {err}"]
    for h, t in tools.items():
        for key in ("label", "home"):
            if not t.get(key):
                errors.append(f"config/tools.json: `{h}` has no `{key}`")
    for h in models:
        if h not in tools:
            errors.append(f"config/models.json: `{h}` is not a tool of config/tools.json")
    if pkg["version"] != VERSION:
        errors.append(f"package.json says {pkg['version']} but rico_cli/core.py says {VERSION}")
    for rel in pkg["files"] + list(pkg["bin"].values()):
        if not list(ROOT.glob(rel)):
            errors.append(f"package.json: `{rel}` does not exist")
    return errors


def check_docs():
    """Every link of the README and the docs resolves, every command and agent they name exists, and the README names every agent."""
    errors = []
    known = {p.stem for p in (ROOT / "src/commands").glob("*.md")} | {p.parent.name for p in (ROOT / "src/skills").glob("*/SKILL.md")}
    pages = [ROOT / "README.md", ROOT / "README.fr.md", ROOT / "CONTRIBUTING.md", ROOT / "SECURITY.md", *sorted((ROOT / "docs").glob("*.md")), ROOT / "contracts/README.md"]
    for f in (p for p in pages if p.exists()):
        text = f.read_text()
        for target in re.findall(r"\]\(([^)#]+)\)", text):
            if not target.startswith("http") and not (f.parent / target).exists():
                errors.append(f"{f.relative_to(ROOT)}: broken link `{target}`")
        for name in set(re.findall(r"`/rico-([a-z-]+)", text)):
            if name not in known and f"rico-{name}" not in known:
                errors.append(f"{f.relative_to(ROOT)}: `/rico-{name}` is not a command of Rico")
    readme = (ROOT / "README.md").read_text()
    for name in agents():
        if f"`{name}` |" not in readme:
            errors.append(f"README.md: the agent `{name}` is missing from the table of agents")
    return errors


CHECKS = [("agents", check_agents), ("commands", check_commands), ("sources in English", check_english),
          ("contracts", check_contracts), ("catalogs and versions", check_catalogs), ("docs", check_docs)]


def main(argv):
    if "-h" in argv or "--help" in argv:
        print(__doc__)
        return 0
    if "--write" in argv:
        (ROOT / "contracts/README.md").write_text(contracts_page())
        print("contracts/README.md written.")
    failed = 0
    for label, check in CHECKS:
        errors = check()
        print(f"{'✗' if errors else '✓'} {label}" + (f": {len(errors)} problem(s)" if errors else ""))
        for e in errors:
            print(f"    {e}")
        failed += bool(errors)
    if "--fast" not in argv:
        r = subprocess.run([sys.executable, "-B", str(ROOT / "tests/run.py")], capture_output=True, text=True)
        summary = (r.stderr.strip().splitlines() or ["no output"])
        print(f"{'✗' if r.returncode else '✓'} tests: {summary[-3] if len(summary) > 2 else summary[-1]}")
        if r.returncode:
            for line in r.stderr.splitlines():  # every failing test first: the end of the output shows only the last ones
                if line.startswith(("FAIL:", "ERROR:")):
                    print(f"    {line}")
            print(r.stderr[-6000:])
            failed += 1
    print("\nAll checks passed." if not failed else f"\n{failed} check(s) failed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
