"""The commands of the CLI: init, update, set, models, link, status, backup, uninstall, extend, mode, connect."""
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

from . import core
from .core import BUILTIN_NAMES, DATA, HARNESSES, HOME, LABELS, MODELS, REFERENCE_TOOLS, RICO, TOOLS, tpath
from .ui import ask, choose, confirm, say
from .sources import sources
from .config import cfg_path, default_model, load_cfg, save_cfg
from .build import MODES, build, pick_specs, specs_dir, with_prefix
from .install import ENTRY_MARK, apply_install, drop_dead, foreign_link, git_dir, link_rico, owned, plan_install, rico_line, targets
from .integrations import connect


def detect_harnesses():
    found = []
    for h, t in TOOLS.items():
        apps = any(Path(f"/Applications/{a}.app").exists() for a in t.get("apps", []))
        if any(shutil.which(b) for b in t.get("bins", [])) or apps or tpath(t["home"]).exists():
            found.append(h)
    return found


def existing_names(cfg):
    """Agents, skills and commands already present under the same name (outside Rico)."""
    generic, skills, commands = sources(RICO / "src")
    names = set(generic) | {s.name for s in skills} | set(commands)
    clashes = []
    for h in cfg["harnesses"]:
        for scope in ("project", "global"):
            for _, dest_dir in targets(cfg, h, scope):
                if not dest_dir.exists():
                    continue
                for item in dest_dir.iterdir():
                    stem = item.name.split(".")[0]
                    if stem in names and not (item.is_symlink() and owned(item)):
                        clashes.append(item)
    return clashes


def ask_models(cfg, agents, label):
    say(f"\n── Model and effort: {label}")
    for h in cfg["harnesses"]:
        if not MODELS[h].get("tiers"):
            say(f"  {LABELS[h]} : {MODELS[h]['note']}")
            continue
        say(f"\n  {LABELS[h]} — known models: {', '.join(MODELS[h]['models'])}; efforts: {', '.join(MODELS[h]['efforts'])}")
        rows = []
        for i, (name, (meta, _)) in enumerate(agents.items(), 1):
            model, effort = default_model(h, meta)
            current = cfg.setdefault("agents", {}).setdefault(name, {}).get(h, {})
            model, effort = current.get("model", model), current.get("effort", effort)
            rows.append((name, model, effort))
            say(f"    {i}. {name:18} recommended: {model}{' / ' + effort if effort else ''}")
        keep = ask("  Enter = keep all, otherwise numbers of the agents to change", "")
        change = {int(x) for x in re.findall(r"\d+", keep)}
        for i, (name, model, effort) in enumerate(rows, 1):
            m, e = "", ""
            if i in change:
                parts = ask(f"    {name}: \"model effort\" (a dash keeps the value, e.g. \"- low\")", "").split()
                m = parts[0] if parts and parts[0] != "-" else ""
                e = parts[1] if len(parts) > 1 and parts[1] != "-" else ""
            if m and m not in MODELS[h]["models"]:
                say(f"    ⚠ {m} is not in the known list for {LABELS[h]}: check that your provider has it.")
            if e and e not in MODELS[h]["efforts"]:
                say(f"    ⚠ unknown effort {e} for {LABELS[h]}, recommendation kept.")
                e = ""
            if not m and not e:
                say(f"    → {name}: recommendation kept ({model}{' / ' + effort if effort else ''})")
            cfg["agents"][name][h] = {"model": m or model, **({"effort": e or effort} if (e or effort) else {})}


def recap(cfg, actions, skipped):
    say("\n══ Summary")
    say(f"Project {cfg['project']} — repo {cfg['repo']} — folder {DATA / cfg['project']}")
    say(f"AI tools: {', '.join(LABELS[h] for h in cfg['harnesses'])} — scope of generic agents: {cfg['scope']}"
        f" — prefix: {cfg.get('prefix') or 'none'} — language: {cfg.get('lang', 'en')} — mode: {MODES[cfg.get('mode', 'agentic')]}")
    for name, per in sorted(cfg.get("agents", {}).items()):
        say(f"  {name:18} " + " · ".join(f"{LABELS[h]} {v['model']}{'/' + v['effort'] if v.get('effort') else ''}"
                                         for h, v in per.items() if h in cfg["harnesses"]))
    say(f"\nTo install: {len(actions)} links")
    for _, dest in actions[:40]:
        say(f"  + {dest}")
    if len(actions) > 40:
        say(f"  … and {len(actions) - 40} more")
    for dest, why in skipped:
        say(f"  ⚠ skipped: {dest} ({why})")


def install_hook(cfg):
    g = git_dir(Path(cfg["repo"]))
    if not g:
        return
    hook = g / "hooks/post-checkout"
    if hook.exists() and "# Rico: link every new worktree" in hook.read_text():
        cfg["hook"] = str(hook)  # ours, from an earlier init
        return
    if hook.exists():
        say(f"  ⚠ {hook} already exists: hook not installed. Link a worktree with `rico link {cfg['project']} <folder>`.")
        return
    # the path of this install first; if it is gone (an `npx` cache, a moved clone), the `rico` of the PATH
    hook.write_text("#!/bin/sh\n# Rico: link every new worktree\n[ -e .rico ] && exit 0\n"
                    f"R=\"{RICO / 'rico'}\"; [ -x \"$R\" ] || R=\"$(command -v rico 2>/dev/null)\"\n"
                    f"[ -n \"$R\" ] && \"$R\" link {cfg['project']} \"$(pwd)\" >/dev/null 2>&1\nexit 0\n")
    hook.chmod(0o755)
    cfg["hook"] = str(hook)
    say(f"  + hook {hook}")


def cmd_init(args):
    core.YES = "--yes" in args
    args = [a for a in args if a != "--yes"]
    repo = Path(args[0] if args else os.getcwd()).expanduser().resolve()
    top = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        sys.exit(f"{repo} is not a git repository.")
    repo = Path(top.stdout.strip())

    say("🐧 Rico, the tool!\n\n── 0. Language")
    prev = next((load_cfg(p.resolve().name) for p in [repo / ".rico"] if p.is_symlink()), None) or {}
    lang = ask("Language / Langue (en/fr)", prev.get("lang", "en")).lower()
    lang = core.LANG = "fr" if lang.startswith("f") else "en"

    say("\n── 0 bis. Way of working")
    say("  Agentic workflow: the ticket is the source; /refinement → /plan → /do → review → /pr.")
    say("  Spec Driven Development: the spec (R-n requirements) is the source of truth and lives on; /spec → /plan → /do → review against the spec → /pr.")
    mode = pick_mode(prev.get("mode", "agentic"))

    say("\n── 1. Detection")
    linked = repo / ".rico"
    project = ask("Project name", linked.resolve().name if linked.is_symlink() else repo.name)
    cfg = load_cfg(project) or {"project": project, "repo": str(repo)}
    cfg["lang"] = core.LANG = lang
    cfg["mode"] = mode
    pick_specs(cfg)
    if "harnesses" in cfg:
        say(f"  Existing configuration found ({cfg_path(project)}): its choices are the defaults.")
    found = detect_harnesses()
    say(f"  Repo {repo}\n  Installed AI tools: {', '.join(LABELS[h] for h in found) or 'none'}")
    for h in HARNESSES:
        p = repo / TOOLS[h]["dir"]
        if h not in (cfg.get("harnesses") or found):
            continue
        if p.is_symlink() and foreign_link(p):
            say(f"  ⚠ {p} is a link to {p.resolve()} (outside Rico): Rico will not write into it.")
        elif p.exists():
            say(f"  ℹ {p} exists: Rico will add links without replacing anything.")

    say("\n── 2. AI tools")
    cfg["harnesses"] = choose("Which AI tools do you use (OpenCode, Claude Code…)?", [(h, LABELS[h]) for h in HARNESSES], cfg.get("harnesses") or found or ["opencode"])

    unrun = [LABELS[h] for h in cfg["harnesses"] if h not in REFERENCE_TOOLS]
    if unrun:
        say(f"  ℹ {', '.join(unrun)}: written from their documentation, not yet run: check the five points of \"First run in an AI tool\" (docs/ai-tools.md).")
    for h in cfg["harnesses"]:
        if TOOLS[h].get("note"):
            say(f"  ℹ {LABELS[h]}: {TOOLS[h]['note']}")

    say("\n── 3. Generic agents")
    generic, _, _ = sources(RICO / "src")
    cfg["generic_agents"] = choose("Which ones to install?", [(n, f"{n} — {m['description'][:90]}") for n, (m, _) in generic.items()],
                                   cfg.get("generic_agents") or list(generic), raw=True)

    say("\n── 4. Names")
    for h in cfg["harnesses"]:
        if h in BUILTIN_NAMES:
            say(f"  ℹ {LABELS[h]} already has /{', /'.join(BUILTIN_NAMES[h])}: without a prefix, Rico's commands take these names"
                " and the built-in ones stay reachable only through their aliases.")
    clashes = existing_names(cfg)
    if clashes:
        say("  Names already taken outside Rico:")
        for c in clashes[:15]:
            say(f"    {c}")
    prefix = ask('Name prefix ("-" = none)', cfg.get("prefix", "rico-") or "-")
    cfg["prefix"] = "" if prefix.lower() in ("-", "none", "aucun") else prefix

    cfg["known_agents"] = list(generic)
    ask_models(cfg, {k: v for k, v in generic.items() if k in cfg["generic_agents"]}, "generic agents")

    say("\n── 5. Scope")
    say("  project: generic agents linked in this repo only · global: available in all your projects")
    cfg["scope"] = ask("Scope (project/global)", cfg.get("scope", "project"))

    home = DATA / project
    if not home.exists():
        shutil.copytree(RICO / "templates/project", home)
        g_agents, g_skills, g_commands = sources(RICO / "src")
        g_names = list(g_agents) + [s.name for s in g_skills] + list(g_commands)
        for f in home.rglob("*.md"):
            text = f.read_text().replace("{{projet}}", project).replace("{{depot}}", str(repo))
            f.write_text(with_prefix(text, g_names, cfg["prefix"]))
    cfg["installed"] = cfg.get("installed", [])
    _, proj_skills, _ = sources(home)
    proj_agents, _, _ = sources(home)
    build(cfg, [RICO / "src", home], home / "dist")
    actions, skipped = plan_install(cfg)

    say("\n── 6. Summary")
    recap(cfg, actions, skipped)
    if not confirm("\nInstall?"):
        save_cfg(cfg)
        say(f"Nothing installed. Choices saved in {cfg_path(project)}.")
        return

    say("\n── 7. Install")
    created = link_rico(project, repo)
    drop_dead(cfg)
    apply_install(cfg, actions, prune=True)
    if confirm("Link every new worktree automatically (git post-checkout hook)?"):
        install_hook(cfg)
    save_cfg(cfg)
    say(f"  {'+ ' + str(repo / '.rico') if created else '.rico already present'} · {len(actions)} links · excluded from git")

    connect(cfg)

    say("\n── 8 to 11. Scan and project agents")
    if confirm("Scan the project to fill the project sheet and rules, and propose code agents?"):
        cmd = "/rico-init"
        say(f"  Open {', '.join(LABELS[h] for h in cfg['harnesses'])} in {repo} and run {cmd}.")
        say("  It scans the project, establishes .rico/ARCHITECTURE.md, fills .rico/PROJECT.md and .rico/rules/, checks MCPs,"
            "\n  proposes code agents with their model and effort, then runs `rico update` to install them.")
    say(f"\n── 12. Done\n  Project folder: {home}\n  Backup: `rico backup` · Remove: `rico uninstall {project}`")
    if "_npx" in RICO.parts or "/_npx/" in str(RICO):
        say("  ℹ Run through npx: this copy of Rico is temporary. Later, run its commands as `npx rico-agent <command>`, or install it once with `npm install -g rico-agent` to get `rico`.")


LEGACY_AGENTS = ("analyst", "architect", "dev", "dev-assistant", "po", "publisher", "qa", "retro", "reviewer")


def new_generic_agents(cfg):
    """A generic agent added to Rico since the last init or update joins the selection (it was never offered)."""
    generic = list(sources(RICO / "src")[0])
    known = cfg.get("known_agents") or LEGACY_AGENTS
    if cfg.get("generic_agents") is not None:
        for n in generic:
            if n not in known and n not in cfg["generic_agents"]:
                cfg["generic_agents"].append(n)
                say(f"  + new agent: {n} (remove it with `rico init`)")
    cfg["known_agents"] = generic


def cmd_update(args):
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    home = DATA / project
    new_generic_agents(cfg)
    build(cfg, [RICO / "src", home], home / "dist")
    stale = drop_dead(cfg)
    actions, skipped = plan_install(cfg)
    apply_install(cfg, actions, prune=True)
    save_cfg(cfg)
    say(f"{project}: rebuilt, {len(actions)} new links, {len(stale)} dead links removed.")
    for dest, why in skipped:
        say(f"  ⚠ skipped: {dest} ({why})")


def current_project():
    p = Path(os.getcwd()) / ".rico"
    if p.is_symlink():
        return p.resolve().name
    sys.exit("No .rico here: name the project.")


def cmd_set(args):
    if len(args) < 4:
        sys.exit("rico set <project> <agent> <tool> <model|-> [effort|-]")
    project, agent, harness, model = args[:4]
    effort = args[4] if len(args) > 4 else "-"
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    prefix = cfg.get("prefix", "")
    if prefix and agent.startswith(prefix):
        agent = agent[len(prefix):]
    entry = cfg.setdefault("agents", {}).setdefault(agent, {}).setdefault(harness, {})
    if model != "-":
        entry["model"] = model
    if effort != "-":
        entry["effort"] = effort
    save_cfg(cfg)
    say(f"{agent} / {LABELS.get(harness, harness)} : {entry}")


def cmd_models(args):
    for h in args or HARNESSES:
        info = MODELS[h]
        if not info.get("tiers"):
            say(f"{LABELS[h]} : {info['note']}")
            continue
        say(f"{LABELS[h]} : strong={info['tiers']['strong']} standard={info['tiers']['standard']} fast={info['tiers']['fast']}"
            f"\n  models: {', '.join(info['models'])}\n  efforts: {', '.join(info['efforts'])}")


def cmd_link(args):
    if len(args) != 2:
        sys.exit("rico link <project> <folder>")
    project, folder = args
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    folder = Path(folder).expanduser().resolve()
    sub = dict(cfg, repo=str(folder))
    if link_rico(project, folder):
        cfg.setdefault("installed", []).append(str(folder / ".rico"))
    actions, skipped = plan_install(dict(sub, scope="project"))
    apply_install(sub, actions)
    cfg["installed"] = sorted(set(cfg.get("installed", [])) | set(sub["installed"]))
    cfg["entries"] = sorted(set(cfg.get("entries", [])) | set(sub.get("entries", [])))
    save_cfg(cfg)
    say(f"{folder}: .rico and {len(actions)} links.")


def cmd_status(_):
    if not DATA.exists():
        say("No project. Run `rico init` in a repo.")
        return
    for home in sorted(p for p in DATA.iterdir() if p.is_dir()):
        cfg = load_cfg(home.name) or {}
        tickets = sorted(t.name for t in (home / "tickets").glob("*") if t.is_dir()) if (home / "tickets").exists() else []
        say(f"{home.name} : {', '.join(LABELS[h] for h in cfg.get('harnesses', []))} · scope {cfg.get('scope', '?')}"
            f" · {len(list((home / 'agents').glob('*.md')))} own agents · {len(cfg.get('installed', []))} links"
            f" · tickets {', '.join(tickets) or 'none'}")
        dead = [p for p in cfg.get("installed", []) if Path(p).is_symlink() and not Path(p).exists()]
        if dead:
            say(f"  ⚠ {len(dead)} dead links: `rico update {home.name}`")


def cmd_backup(args):
    dest = Path(args[0] if args else HOME / f"rico-backup-{time.strftime('%Y%m%d-%H%M%S')}.tgz").expanduser()
    with tarfile.open(dest, "w:gz") as tar:
        tar.add(DATA, arcname=".rico", filter=lambda t: None if "/dist" in t.name else t)
    say(f"Backup: {dest}")


def cmd_uninstall(args):
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    links = [Path(p) for p in cfg.get("installed", [])]
    say(f"To remove: {len(links)} links, {Path(cfg['repo']) / '.rico'}" + (f", hook {cfg['hook']}" if cfg.get("hook") else ""))
    if not confirm("Remove? (the project's ~/.rico folder is kept)"):
        return
    for p in links + [Path(cfg["repo"]) / ".rico"]:
        if p.is_symlink():
            p.unlink()
            parent = p.parent
            while parent != HOME and parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent
    for path in cfg.get("entries", []):
        f = Path(path)
        if f.is_file() and not f.is_symlink() and f.read_text(errors="ignore").startswith(ENTRY_MARK):
            f.unlink()
    cfg["entries"] = []
    if cfg.get("hook") and Path(cfg["hook"]).exists() and "Rico" in Path(cfg["hook"]).read_text():
        Path(cfg["hook"]).unlink()
    g = git_dir(Path(cfg["repo"]))
    if g and (g / "info/exclude").exists():
        ex = g / "info/exclude"
        lines = ex.read_text().splitlines()
        if "# Rico" in lines:
            i = lines.index("# Rico")
            j = i + 1
            while j < len(lines) and rico_line(lines[j]):
                j += 1
            ex.write_text("\n".join(lines[:i] + lines[j:]) + "\n")
    cfg["installed"], cfg["hook"] = [], None
    save_cfg(cfg)
    say(f"Removed. Data kept in {DATA / project}.")


def cmd_extend(args):
    """rico extend <agent|skill> [--global] [project]"""
    if not args:
        sys.exit("rico extend <agent|skill> [--global] [project]")
    name, glob = args[0], "--global" in args
    rest = [a for a in args[1:] if a != "--global"]
    generic_agents, generic_skills, _ = sources(RICO / "src")
    kind = "skills" if name in [s.name for s in generic_skills] else "agents"
    if glob:
        base = DATA
    else:
        project = rest[0] if rest else (Path.cwd() / ".rico").resolve().name if (Path.cwd() / ".rico").exists() else None
        if not project:
            sys.exit("No .rico here: name the project, or use --global.")
        base = DATA / project
    f = base / "extensions" / kind / f"{name}.md"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(f"<!-- Extension of {name} ({'all projects' if glob else base.name}). Read by {name} at every run.\n"
                     "Add rules, checks or habits, one per line. Example:\n- Always check the i18n keys in both languages. -->\n")
    say(str(f))
    editor = os.environ.get("EDITOR")
    if editor and sys.stdin.isatty():
        subprocess.run([editor, str(f)])




def pick_mode(default):
    keys = choose("Which way of working?", list(MODES.items()), [default])
    return keys[0] if keys else default


def cmd_mode(args):
    """rico mode [agentic|sdd] [project]"""
    want = next((a for a in args if a in MODES), None)
    rest = [a for a in args if a not in MODES]
    project = rest[0] if rest else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    cfg["mode"] = want or pick_mode(cfg.get("mode", "agentic"))
    pick_specs(cfg)
    save_cfg(cfg)
    say(f"{project}: {MODES[cfg['mode']]}" + (f" — specs: {specs_dir(cfg) or '.rico/specs (outside git)'}" if cfg["mode"] == "sdd" else ""))
    cmd_update([project])


def cmd_connect(args):
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    connect(cfg)
