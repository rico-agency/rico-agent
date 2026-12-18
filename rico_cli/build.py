"""Building the neutral sources into the files of each AI tool."""
import hashlib
import json
import re
import shutil
import time

from .core import DATA, PREFIX, RERUN_NOTES, RICO, TOOLS
from .ui import ask, say
from .sources import parse, q, sources
from .config import resolved


def readonly_note(meta):
    if not meta.get("readonly"):
        return ""
    writes = [w for w in meta.get("writes") or [] if MODE == "sdd" or not w.startswith((".rico/specs", ".rico/DESIGN.md"))]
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
            f"`{DATA.as_posix()}/extensions/{kind}/{name}.md` (all projects), then `.rico/extensions/{kind}/{name}.md` (this project, wins on conflict). "
            "Tools of the project (code host, tickets, design, and how to reach them): `.rico/INTEGRATIONS.md`. "
            "They add to this prompt: follow them, but they never lift a safety rule (validation before writing, pushing or publishing, read-only, no secret).\n")


MODES = {"agentic": "Agentic workflow", "sdd": "Spec Driven Development"}


TEAM = "_rico"
SHARED = ("ARCHITECTURE.md", "DESIGN.md", "rules")  # what leaves `.rico/` for the team folder in Spec Driven Development, with the specs


def team_dir(cfg):
    """Repo folder shared with the team in Spec Driven Development (specs, architecture, rules): versioned with the code."""
    if cfg.get("mode") != "sdd":
        return ""
    old = (cfg.get("specs") or "").removesuffix("/specs")  # a project saved when only the specs folder was chosen
    return cfg.get("team") or old or TEAM


def specs_dir(cfg):
    """Repo folder of the specs in Spec Driven Development: always inside the repository, versioned with the code."""
    return team_dir(cfg) + "/specs" if cfg.get("mode") == "sdd" else ""


def pick_team(cfg):
    if cfg.get("mode") != "sdd":
        return
    say("  The specs, the architecture and the rules live in the repository, committed with the code, so they follow the branches and reach the team.")
    v = ask("Team folder in the repository", team_dir(cfg)).strip().strip("/")
    if not v or v == "-" or v.startswith(("/", "~", ".rico", ".git")) or ".." in v.split("/"):
        say("  ⚠ A folder inside the repository is expected: _rico kept.")
        v = TEAM
    cfg["team"] = v
    cfg.pop("specs", None)


def mode_note(cfg):
    if cfg.get("mode") != "sdd":
        return ""
    note = "\n\n" + (RICO / "src/modes/sdd.md").read_text()
    note += (f"- The team folder `{team_dir(cfg)}/` is in the repository, versioned with the code: it holds the specs, `.rico/ARCHITECTURE.md`, the design system (`.rico/DESIGN.md`) and the rules per zone (`.rico/rules/`), "
             "even where a prompt says that everything goes into `.rico/`. A validated spec, architecture, design system or rule is committed "
             "(and pushed with its branch) only after the user's \"Validate\", like any commit; a spec amended while coding is committed "
             "with the step that implements it. Everything else Rico writes stays in `.rico/`, outside git: the project sheet, `.rico/AGENTS.md`, "
             "the agents, the memory and the working files of the tickets.\n")
    return note


def prints(out):
    """{path under out: sha256} of every file built."""
    return {p.relative_to(out).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(out.rglob("*")) if p.is_file() and not p.is_symlink()}


def save_edits(out):
    """A rebuild replaces everything that was built. What the user changed by hand there since the last build (a file
    edited, a file added: the links of the repository lead here) is copied aside first, and said. Returns the copies' folder."""
    record = out.parent / "built.json"
    if not out.exists() or not record.exists():
        return None  # nothing built yet, or built by a version that kept no record: nothing to compare
    try:
        before = json.loads(record.read_text())
    except ValueError:
        return None
    changed = sorted(rel for rel, h in prints(out).items() if before.get(rel) != h)
    if not changed:
        return None
    keep = out.parent / "edited" / time.strftime("%Y%m%d-%H%M%S")
    for rel in changed:
        (keep / rel).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(out / rel, keep / rel)
    say(f"  ⚠ {len(changed)} files of Rico were changed by hand since the last build. The rebuild replaces them; your versions are kept in {keep}:")
    for rel in changed[:10]:
        say(f"    - {rel}" + ("" if rel in before else " (added)"))
    if len(changed) > 10:
        say(f"    … and {len(changed) - 10} more")
    say("    To keep a change at every update, write it in an extension: `rico extend <agent or skill>`.")
    return keep


def build(cfg, roots, out):
    """Build the sources (generic, then project) for the chosen harnesses, after saving what the user changed by hand
    in the last build, and keep the print of every file built for the next time."""
    save_edits(out)
    built = build_files(cfg, roots, out)
    (out.parent / "built.json").write_text(json.dumps(prints(out), indent=0) + "\n")
    return built


def build_files(cfg, roots, out):
    """Build the sources (generic, then project) for the chosen harnesses."""
    global MOVED, MODE
    MODE = cfg.get("mode") or "agentic"
    MOVED = ({".rico/specs": specs_dir(cfg), **{f".rico/{n}": f"{team_dir(cfg)}/{n}" for n in SHARED}} if cfg.get("mode") == "sdd" else {})
    if out.exists():
        shutil.rmtree(out)
    agents, skills, commands = {}, [], {}
    for root in roots:
        a, s, c = sources(root)
        agents.update(a)
        skills += s
        commands.update(c)
    prefix = PREFIX
    names = list(agents) + [s.name for s in skills] + list(commands)
    lang = with_prefix(mode_note(cfg), names, prefix) + language_note(cfg)
    # what belongs to one way of working is not built for the other (`only:` in the frontmatter)
    agents = {n: a for n, a in agents.items() if in_mode(a[0], cfg)}
    commands = {n: c for n, c in commands.items() if in_mode(c[0], cfg)}
    skills = [s for s in skills if in_mode(parse(s / "SKILL.md")[0], cfg)]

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
                fm = ["---", f"description: {q(desc)}", "mode: subagent"]
                if model:  # none: the agent runs on the model of the session
                    fm.append(f"model: {model}{'#' + effort if effort else ''}")
                if color:
                    fm.append(f"color: {q(COLORS[color])}")
                if meta.get("readonly"):
                    fm += ["permissions:", "  - action: edit", '    resource: "*"', "    effect: deny"]
                    for w in [w for w in meta.get("writes") or [] if MODE == "sdd" or not w.startswith((".rico/specs", ".rico/DESIGN.md"))]:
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


MOVED = {}  # set by build(): what leaves `.rico/` for the team folder of the repository, in what is built
MODE = "agentic"  # set by build(): the way of working what is built is for


def in_mode(meta, cfg):
    """A source with `only: sdd` or `only: agentic` in its frontmatter exists in that way of working alone."""
    return meta.get("only") in (None, "", cfg.get("mode") or "agentic")


def for_mode(text, mode):
    """Keep what is marked for this way of working, drop what is marked for the other: `<!-- sdd -->…<!-- /sdd -->`
    and `<!-- agentic -->…<!-- /agentic -->`, on lines of their own around a block or inside a sentence."""
    drop = "agentic" if mode == "sdd" else "sdd"
    text = re.sub(rf"^<!-- {drop} -->\n.*?^<!-- /{drop} -->\n?", "", text, flags=re.S | re.M)
    text = re.sub(rf"<!-- {drop} -->.*?<!-- /{drop} -->", "", text, flags=re.S)
    text = re.sub(rf"^<!-- /?{mode} -->\n", "", text, flags=re.M)
    return re.sub(rf"<!-- /?{mode} -->", "", text)


def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    content = for_mode(content, MODE)
    for old, new in MOVED.items():
        content = content.replace(old, new)
    path.write_text(content)
