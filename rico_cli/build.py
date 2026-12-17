"""Building the neutral sources into the files of each AI tool."""
import json
import re
import shutil

from .core import DATA, RERUN_NOTES, RICO, TOOLS
from .ui import ask, say
from .sources import q, sources
from .config import resolved


def readonly_note(meta):
    if not meta.get("readonly"):
        return ""
    writes = meta.get("writes") or []
    extra = f" Only files you may write: {', '.join(writes)}." if writes else ""
    return f"\n\nRead-only: do not modify any file, commit or publish anything.{extra}\n"


def pre(name, prefix):
    return name if name.startswith("rico") else prefix + name


def with_prefix(body, names, prefix):
    if not prefix:
        return body
    for n in sorted((n for n in names if not n.startswith("rico")), key=len, reverse=True):
        body = re.sub(rf"`{re.escape(n)}`", f"`{prefix}{n}`", body)
        body = re.sub(rf"(?<![\w-])/{re.escape(n)}\b", f"/{prefix}{n}", body)
    return body


COLORS = {"red": "#e5484d", "blue": "#3e7bfa", "green": "#30a46c", "yellow": "#d9a400", "purple": "#8e4ec6", "orange": "#f76808",
          "pink": "#d6409f", "cyan": "#12a5b8"}  # Claude Code's color names, and their hex for the tools that take one


def badge(name, meta, prefix):
    """The penguin with the role's accessory, then the installed name: what the terminal shows when the agent runs."""
    return f"🐧{meta.get('icon') or ''} {pre(name, prefix)}"


def badge_note(agents, prefix):
    if not agents:
        return ""
    rows = "\n".join(f"- `{badge(n, m, prefix)}`" for n, (m, _) in sorted(agents.items()))
    return ("\n\n## Badges\n\nEach time you run an agent, first write on a line of its own its badge and, in a few words, what it is about to do "
            "(for instance `" + badge(*next(iter((n, m) for n, (m, _) in sorted(agents.items()))), prefix) + " — …`), so the user sees who is working. "
            "An agent that is not in this list gets `🐧` and its name.\n\n" + rows + "\n")


def language_note(cfg):
    return "\n\nAnswer the user and write every file in French.\n" if cfg.get("lang", "en") == "fr" else ""


def extension_note(kind, name):
    return (f"\n\n## Extensions\n\nBefore starting, read these files if they exist, in this order: "
            f"`{DATA}/extensions/{kind}/{name}.md` (all projects), then `.rico/extensions/{kind}/{name}.md` (this project, wins on conflict). "
            "Tools of the project (code host, tickets, design, and how to reach them): `.rico/INTEGRATIONS.md`. "
            "They add to this prompt: follow them, but they never lift a safety rule (validation before writing, pushing or publishing, read-only, no secret).\n")


MODES = {"agentic": "Agentic workflow", "sdd": "Spec Driven Development"}


def specs_dir(cfg):
    """Repo folder of the specs in Spec Driven Development ("" = outside git, in the project folder)."""
    return cfg.get("specs", "docs/specs") if cfg.get("mode") == "sdd" else ""


def pick_specs(cfg):
    if cfg.get("mode") != "sdd":
        return
    say("  Specs live in the repository, committed with the code, so they follow the branches and reach the team.")
    v = ask('Spec folder in the repository ("-" = keep the specs outside git)', cfg.get("specs", "docs/specs") or "-").strip().strip("/")
    if v in ("-", "none", "aucun", ""):
        cfg["specs"] = ""
    elif v.startswith(("/", "~", ".rico", ".git")) or ".." in v.split("/"):
        say("  ⚠ A folder inside the repository is expected: docs/specs kept.")
        cfg["specs"] = "docs/specs"
    else:
        cfg["specs"] = v


def mode_note(cfg):
    if cfg.get("mode") != "sdd":
        return ""
    note = "\n\n" + (RICO / "src/modes/sdd.md").read_text()
    if specs_dir(cfg):
        note += ("- The specs folder is versioned with the code: a validated spec is committed (and pushed with its branch) only after the user's "
                 "\"Validate\", like any commit; a spec amended while coding is committed with the step that implements it. "
                 "Everything else Rico writes stays in `.rico/`, outside git.\n")
    return note


def build(cfg, roots, out):
    """Build the sources (generic, then project) for the chosen harnesses."""
    global SPECS
    SPECS = specs_dir(cfg)
    if out.exists():
        shutil.rmtree(out)
    agents, skills, commands = {}, [], {}
    for root in roots:
        a, s, c = sources(root)
        agents.update(a)
        skills += s
        commands.update(c)
    prefix = cfg.get("prefix", "")
    selected = cfg.get("generic_agents")
    if selected is not None:
        generic, _, _ = sources(RICO / "src")
        agents = {k: v for k, v in agents.items() if k not in generic or k in selected}
    names = list(agents) + [s.name for s in skills] + list(commands)
    lang = with_prefix(mode_note(cfg), names, prefix) + language_note(cfg)
    if cfg.get("mode") != "sdd":
        skills = [s for s in skills if s.name != "spec"]
        commands.pop("spec", None)
    else:
        agents.pop("dev-assistant", None)  # in Spec Driven Development the agents write all the code

    badges = badge_note(agents, prefix)

    for name, (meta, body) in agents.items():
        mark = badge(name, meta, prefix)
        body = (with_prefix(body, names, prefix) + f"\n\nStart every output with your badge on a line of its own: {mark}\n"
                + extension_note("agents", name) + lang)
        desc, pname = f"🐧{meta.get('icon') or ''} " + with_prefix(meta["description"], names, prefix), pre(name, prefix)
        color = meta.get("color") if meta.get("color") in COLORS else None
        for h in cfg["harnesses"]:
            model, effort = resolved(cfg, name, h, meta)
            if h == "opencode":
                fm = ["---", f"description: {q(desc)}", "mode: subagent", f"model: {model}{'#' + effort if effort else ''}"]
                if color:
                    fm.append(f"color: {q(COLORS[color])}")
                if meta.get("readonly"):
                    fm += ["permissions:", "  - action: edit", '    resource: "*"', "    effect: deny"]
                    for w in meta.get("writes") or []:
                        fm += ["  - action: edit", f"    resource: {q(w)}", "    effect: allow"]
                write(out / "opencode/agents" / f"{pname}.md", "\n".join(fm + ["---", ""]) + body)
            elif h == "claude":
                fm = ["---", f"name: {pname}", f"description: {q(desc)}", f"model: {model}"]
                if effort:
                    fm.append(f"effort: {effort}")
                if color:
                    fm.append(f"color: {color}")
                if meta.get("readonly") and not meta.get("writes"):
                    # a deny-list, not an allow-list: `tools:` would also cut the MCP tools (tickets, design, code host)
                    fm.append("disallowedTools: Write, Edit, NotebookEdit")
                write(out / "claude/agents" / f"{pname}.md", "\n".join(fm + ["---", ""]) + body + readonly_note(meta))
            elif h == "codex":
                toml = [f"name = {q(pname)}", f"description = {q(desc)}", f"model = {q(model)}"]
                if effort:
                    toml.append(f"model_reasoning_effort = {q(effort)}")
                text = (body + readonly_note(meta)).replace('"""', "'''").strip()
                toml.append(f'developer_instructions = """\n{text}\n"""')
                write(out / "codex/agents" / f"{pname}.toml", "\n".join(toml) + "\n")
            elif (TOOLS[h].get("agents") or {}).get("format") == "md":
                a = TOOLS[h]["agents"]
                fm = ["---"] + ([f"name: {pname}"] if a.get("name", True) else []) + [f"description: {q(desc)}"]
                if model:
                    fm.append(f"model: {model}[effort={effort}]" if effort and a.get("model") == "bracket" else f"model: {model}")
                if effort and a.get("effort") and (model or not a.get("effort_needs_model")):
                    fm.append(f"{a['effort']}: {effort}")
                fm += a.get("extra", []) + (a.get("readonly", []) if meta.get("readonly") and not meta.get("writes") else [])
                write(out / h / "agents" / f"{pname}{a.get('ext', '.md')}", "\n".join(fm + ["---", ""]) + body + readonly_note(meta))
            if "agents" not in TOOLS[h] or TOOLS[h].get("roles"):
                role = f"{prefix}role-{name}"
                write(out / "agents/skills" / role / "SKILL.md",
                      f"---\nname: {role}\ndescription: {q('Role ' + name + ' — ' + desc)}\n---\n\n"
                      f"Play this role (in a subagent if the tool allows it, otherwise in the session).\n\n{body}{readonly_note(meta)}")

    for skill in skills:
        for h in cfg["harnesses"]:
            dest = out / TOOLS[h]["skills"]["build"] / "skills" / pre(skill.name, prefix)
            if dest.exists():
                continue
            shutil.copytree(skill, dest)
            md = dest / "SKILL.md"
            text = with_prefix(md.read_text(), names, prefix)
            text = re.sub(r"^name: .*$", f"name: {pre(skill.name, prefix)}", text, count=1, flags=re.M)
            # a bare `: ` in the description would break the frontmatter: always quote it
            text = re.sub(r"^description: (?![\"'>|])(.*)$", lambda m: "description: " + q(m.group(1).strip()), text, count=1, flags=re.M)
            write(md, text + RERUN_NOTES.get(h, "") + badges + extension_note("skills", skill.name) + lang)

    for name, (meta, body) in commands.items():
        body, desc, pname = with_prefix(body, names, prefix), with_prefix(meta["description"], names, prefix), pre(name, prefix)
        for h in cfg["harnesses"]:
            c = TOOLS[h].get("commands")
            if c:
                text = body.replace("$ARGUMENTS", c.get("args") or "the user request")
                if c["format"] == "toml":
                    write(out / h / "commands" / f"{pname}.toml", f"description = {q(desc)}\nprompt = {json.dumps(text.strip(), ensure_ascii=False)}\n")
                elif c.get("frontmatter", True):
                    write(out / h / "commands" / f"{pname}.md", "\n".join(["---", f"description: {q(desc)}"] + c.get("extra", []) + ["---"]) + "\n" + text)
                else:
                    write(out / h / "commands" / f"{pname}.md", f"{desc}\n{text}")
            elif "agent" in meta:
                write(out / "agents/skills" / pname / "SKILL.md",
                      f"---\nname: {pname}\ndescription: {q(desc)}\n---\n{body.replace('$ARGUMENTS', 'the user request')}")
    return agents, skills, commands


SPECS = ""  # set by build(): repo folder that replaces `.rico/specs` in what is built


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.replace(".rico/specs", SPECS) if SPECS else content)
