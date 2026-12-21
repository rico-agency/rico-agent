"""The commands of the CLI: init, update, tool, provider, model, set, models, link, status, backup, uninstall, extend, mode, connect."""
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

from . import core
from .core import DATA, HARNESSES, HOME, LABELS, MODELS, PREFIX, REFERENCE_TOOLS, RICO, TOOLS, tpath
from .ui import ask, choose, confirm, interactive, say, tr
from .sources import sources
from .config import cfg_path, default_model, load_cfg, resolved, save_cfg, tiers_of
from .build import MODES, SHARED, TEAM, build, in_mode, pick_team, specs_dir, team_dir, with_prefix
from . import expect, guards
from .install import (ENTRY_MARK, apply_install, blocked, drop_dead, foreign_link, git_dir, link_rico, owned, plan_install, rico_line,
                      exclude_in_git, shared_lines, targets, unexclude)
from .integrations import connect


def detect_harnesses():
    found = []
    for h, t in TOOLS.items():
        apps = any(Path(f"/Applications/{a}.app").exists() for a in t.get("apps", []))
        if any(shutil.which(b) for b in t.get("bins", [])) or apps or tpath(t["home"]).exists():
            found.append(h)
    return found


LEVELS = (("strong", "the hardest work: analysis, architecture, review"), ("standard", "everyday code"), ("fast", "simple and quick tasks"))


def ask_tiers(cfg, h, agents):
    """A tool with no models of its own: ask which models are behind it, then the model of each level. Returns the models to offer afterwards."""
    say(f"  {MODELS[h]['note']}")
    families, known = MODELS[h]["families"], MODELS[h]["models"]
    before = dict(tiers_of(h, cfg))
    saved = cfg.get("tiers", {}).get(h) or {}
    default = cfg.get("family", {}).get(h) or []
    default = [default] if isinstance(default, str) else list(default)  # one name in earlier versions
    question = f"  Which models behind {LABELS[h]}?"
    if interactive():
        options = [(k, f["label"]) for k, f in families.items()]
        if MODELS[h].get("other", True):
            options.append(("levels", tr("another provider: I name the models")))
        options.append(("", tr("the model of your session (none set)")))  # one maker, then its models
        keys = [k for k in choose(question, options, default[:1] or [""], raw=True, multi=False) if k]
    else:
        typed = ask(f"{question} One of: {', '.join(families)}, levels, or \"-\" = the model of your session".replace(", levels" if not MODELS[h].get("other", True) else "\0", ""),
                    ",".join(default) or "-")
        keys = [k for k in dict.fromkeys(re.split(r"[,\s]+", typed.strip())) if k in families or k == "levels"][:1]
        keys = keys if keys or typed.strip() == "-" else default
    mine = [k for k in keys if k in families]
    chosen = {level: "" for level, _ in LEVELS}
    if keys:
        offered = list(dict.fromkeys(m for k in mine for m in families[k]["models"]))  # the models of every provider checked
        say(f"  The names come from the public catalog models.dev. If one is refused, `/models` in {LABELS[h]} lists yours.")
        for level, what in LEVELS:
            names = [n for n, (meta, _) in agents.items() if meta.get("tier", "standard") == level]
            if not names:
                continue
            same = keys == default  # asked again for the same providers: start from what was chosen
            current = saved.get(level, "") if same and level in saved else families[mine[0]]["examples"][level] if mine else ""
            ask_level = f"  Model for {what} ({', '.join(names)})?"
            if interactive():
                options = [(x, x) for x in dict.fromkeys(offered + ([current] if current else []))]
                options += [("?", tr("another model…")), ("", tr("the model of your session (none set)"))]
                model = choose(ask_level, options, [current], raw=True, multi=False)[0]
                if model == "?":
                    model = ask("    Model name", current)
            else:
                model = ask(f"{ask_level} \"-\" = the model of your session", current or "-")
                model = "" if model == "-" else model
            chosen[level] = model
    else:
        say("  Each agent will run on the model of your session. To choose models later: `rico models choose`.")
    cfg.setdefault("tiers", {})[h] = chosen
    cfg.setdefault("family", {})[h] = keys
    for name, (meta, _) in agents.items():  # an agent that followed its level keeps following it
        entry = cfg.get("agents", {}).get(name, {}).get(h)
        if entry and entry.get("model") == before.get(meta.get("tier", "standard")):
            entry.pop("model")
    return list(dict.fromkeys(known + [m for m in chosen.values() if m]))


def ask_models(cfg, agents, label):
    """One table per AI tool: agent, model, effort. The user checks the agents to change, then picks a model and an effort for each."""
    say(f"\n── Model and effort: {label}")
    for h in cfg["harnesses"]:
        if not MODELS[h].get("tiers"):
            say(f"  {LABELS[h]} : {MODELS[h]['note']}")
            continue
        say(f"\n  {LABELS[h]}")
        models, efforts, session = MODELS[h]["models"], MODELS[h]["efforts"], tr("(session)")
        if MODELS[h].get("ask"):
            models = ask_tiers(cfg, h, agents)
        rows = {}
        for name, (meta, _) in agents.items():
            rec = default_model(h, meta, cfg)
            current = cfg.setdefault("agents", {}).setdefault(name, {}).get(h, {})
            rows[name] = (current.get("model", rec[0]), current.get("effort", rec[1]), rec)
        a, m, e = tr("Agent|Model|Effort").split("|")
        wide = max(len(a), *(len(n) for n in rows)) + 2
        wide_m = max(len(m), *(len(r[0] or session) for r in rows.values())) + 2
        line = lambda name, model, effort: f"{name:<{wide}}{model or session:<{wide_m}}{effort or '—'}"
        if interactive():
            change = choose("  Check the agents to change. Enter with none checked keeps them all.", [(n, line(n, r[0], r[1])) for n, r in rows.items()], [],
                            raw=True, required=False, header=line(a, m, e), summary=list(rows), empty="all kept")
            picked = {name: pick_model(h, name, rows[name], models, efforts) for name in change}
        else:  # no terminal to draw in: the table, then numbers typed on a line
            print(f"       {line(a, m, e)}")
            for i, (n, r) in enumerate(rows.items(), 1):
                print(f"   {i:>2}. {line(n, r[0], r[1])}")
            numbers = {int(x) for x in re.findall(r"\d+", ask("  Numbers of the agents to change, or Enter to keep them all", ""))}
            picked = {}
            for i, (name, (model, effort, _)) in enumerate(rows.items(), 1):
                if i not in numbers:
                    continue
                parts = ask(f"    {name}: \"model effort\" (a dash keeps the value, e.g. \"- low\")", "").split()
                new_m = parts[0] if parts and parts[0] != "-" else model
                new_e = parts[1] if len(parts) > 1 and parts[1] != "-" else effort
                if new_e and new_e not in efforts:
                    say(f"    ⚠ unknown effort {new_e} for {LABELS[h]}, recommendation kept.")
                    new_e = effort
                picked[name] = (new_m, new_e)
        for name, (model, effort, rec) in rows.items():
            new_m, new_e = picked.get(name, (model, effort))
            if new_m and new_m not in models:
                say(f"    ⚠ {new_m} is not in the known list for {LABELS[h]}: check that your provider has it.")
            if name in picked:
                say(f"    → {line(name, new_m, new_e)}")
            follows = MODELS[h].get("ask") and new_m == rec[0]  # left to its level: a later change of the level reaches it
            cfg["agents"][name][h] = {**({"model": new_m} if new_m and not follows else {}), **({"effort": new_e} if new_e else {})}


def pick_model(h, name, row, models, efforts):
    """The model then the effort of one agent, each from a list where the recommended value is marked."""
    model, effort, (rec_model, rec_effort) = row
    mark = lambda value, rec: f"{value}{tr('  (recommended)') if value == rec else ''}"
    options = [(x, mark(x, rec_model)) for x in dict.fromkeys(models + ([model] if model else []))] + [("?", tr("another model…"))]
    if MODELS[h].get("ask"):
        options.append(("", tr("the model of your session (none set)")))
    new_m = choose(f"  {name}: which model?", options, [model or ""], raw=True, multi=False)[0]
    if new_m == "?":
        new_m = ask("    Model name", model or "")
    options = [("", tr("the tool's default"))] + [(x, mark(x, rec_effort)) for x in efforts]
    new_e = choose(f"  {name}: which effort?", options, [effort or ""], raw=True, multi=False)[0]
    return new_m, new_e


def recap(cfg, actions, skipped):
    say("\n══ Summary")
    say(f"Project {cfg['project']} — repo {cfg['repo']} — folder {DATA / cfg['project']}")
    say(f"AI tools: {', '.join(LABELS[h] for h in cfg['harnesses'])} — scope of generic agents: {cfg['scope']}"
        f" — language: {cfg.get('lang', 'en')} — mode: {MODES[cfg.get('mode', 'agentic')]}")
    metas = {**sources(RICO / "src")[0], **sources(DATA / cfg["project"])[0]}
    for name, per in sorted(cfg.get("agents", {}).items()):
        shown = []
        for h, v in per.items():
            if h in cfg["harnesses"]:
                model, effort = resolved(cfg, name, h, metas[name][0]) if name in metas else (v.get("model"), v.get("effort"))
                shown.append(f"{LABELS[h]} {model or tr('(session)')}{'/' + effort if effort else ''}")
        say(f"  {name:18} " + " · ".join(shown))
    say(f"\nTo install: {len(actions)} links")
    for _, dest in actions[:40]:
        say(f"  + {dest}")
    if len(actions) > 40:
        say(f"  … and {len(actions) - 40} more")
    say_skipped(cfg, skipped)


def say_skipped(cfg, skipped):
    """What Rico will not install: one paragraph per link that leads to a shared folder, then the other files.
    Returns the blocked links."""
    links = blocked(cfg)
    under = {folder for pairs in links.values() for _, folder in pairs}
    for link, pairs in links.items():
        n = sum(1 for dest, _ in skipped if any(dest.parent == f for _, f in pairs))
        tools = ", ".join(dict.fromkeys(LABELS[h] for h, _ in pairs))
        kinds = ", ".join(dict.fromkeys(f.name for _, f in pairs))
        say(f"\n  ⚠ {tools}: {n} files not installed yet ({kinds}).")
        say(f"    {link} is a link to {link.resolve()}, a folder that other projects may share.")
        say("    Rico can add its own links (rico-*) there, next to your files, without replacing any of them."
            " Every project that uses this folder will then see Rico's commands.")
    for dest, why in skipped:
        if dest.parent not in under:
            say(f"  ⚠ skipped: {dest} ({why})")
    return links


def allow_shared(cfg):
    """Ask, for each link that leads to a shared folder, whether Rico may add its links there. Returns True if one was allowed."""
    allowed = False
    for link in blocked(cfg):
        if confirm(f"\nAdd Rico's links into {link.resolve()} (the folder {link} leads to)?", default=False):
            cfg.setdefault("shared", []).append(str(link))
            allowed = True
    return allowed


def guard(cfg):
    """Offer, for each AI tool of the project, the rules that make it ask before a push, a pull request or a public comment."""
    entries, told = guards.plan(cfg), False
    for e in entries:
        label = LABELS[e["tool"]]
        if e["why"]:
            say(f"  ⚠ {label}: {e['why']}. Rico leaves it alone.")
        elif not e["todo"]:
            say(f"  ✓ {label}: already asks before a push or a pull request ({e['file']}).")
        else:
            if not told:
                say("  A model can ignore a written rule; a rule of the AI tool cannot be ignored: the tool itself asks you.")
                told = True
            where = ("a file of Rico's own" if e["own"] else "next to your rules, after a backup") + (", for all your projects" if e["scope"] == "global" else ", for this project only, hidden from git")
            # a rule that reaches all the user's projects is theirs to open: Enter, and --yes, say no there
            if confirm(f"  {label}: {e['todo']} rules to add to {e['file']} ({where}). Add them?", e["scope"] == "project"):
                n = guards.apply(cfg, e)
                if e["scope"] == "project":
                    hide_guards(cfg)
                say(f"    + {n} rules added")
    for h, note in guards.notes(cfg):
        say(f"  ℹ {LABELS[h]} {note or 'has no rule that forces the question'}.")
    save_cfg(cfg)


def offer_folder(cfg, update=False):
    """An AI tool asks before a change of a file outside the repository, and `.rico` is a link out of it: offer the rules
    that let each tool write in the project folder. At `rico update`, only a project never asked, in a terminal; a no is kept."""
    entries, codex = guards.folder_plan(cfg), "codex" in cfg["harnesses"]
    if not (entries or codex) or (update and (cfg.get("folder") is not None or core.YES or not sys.stdin.isatty())):
        return
    home, answers = DATA / cfg["project"], []
    if not update:
        say("\n── Let your AI tools write in the project folder")
    if any(e["todo"] for e in entries):
        say("  An AI tool asks before each change of a file outside the repository, and .rico is a link out of it:"
            "\n  without these rules, it asks for every plan, analysis or note Rico writes.")
    for e in entries:
        label = TOOLS[e["tool"]]["label"]
        if e["why"]:
            say(f"  ⚠ {label}: {e['why']}. Rico leaves it alone: it will ask before each change in .rico.")
            answers.append(False)
        elif not e["todo"]:
            say(f"  ✓ {label} already writes in the project folder without asking ({e['file']}).")
            answers.append(True)
        else:
            where = "for this project only, hidden from git" if e["scope"] == "project" else "in your settings of all projects, for this folder only"
            answers.append(confirm(f"  {label}: {e['todo']} rules to add to {e['file']}, to write in {home} only "
                                   f"(next to your rules, after a backup, {where}). Add them?"))
            if answers[-1]:
                say(f"    + {guards.apply(cfg, e)} rules added")
                hide_guards(cfg)
    if codex:
        say(f"  Codex: its sandbox writes in the repository only, and Rico does not change its settings. If it asks or refuses when Rico"
            f"\n  writes its files, start it with `codex --add-dir {home}`.")
    cfg["folder"] = bool(answers) and all(answers)
    save_cfg(cfg)


def hide_guards(cfg):
    """The settings files Rico created in the repository stay out of git, like its links."""
    repo = Path(cfg["repo"])
    names = [Path(r["file"]).relative_to(repo).as_posix() for r in cfg.get("guards", []) if r["created"] and repo in Path(r["file"]).parents]
    if names:
        exclude_in_git(repo, names)


EXPECT_USAGE = ("rico expect lock <KEY> <file>... [--reason <text>] [project]\n       rico expect check <KEY> [project]\n"
                "       rico expect selftest <KEY> --run \"<test command>\" [--timeout <minutes>] [project]")


def cmd_expect(args):
    """rico expect lock|check: the expected tests of a ticket, locked, then checked by the CLI (exit 1 when one changed)."""
    opts = {}
    for name in ("--reason", "--run", "--timeout"):
        if name in args:
            i = args.index(name)
            if i + 1 >= len(args):
                expect.fail(EXPECT_USAGE)
            opts[name], args = args[i + 1], args[:i] + args[i + 2:]
    if len(args) < 2 or args[0] not in ("lock", "check", "selftest"):
        expect.fail(EXPECT_USAGE)
    action, key, rest = args[0], args[1], args[2:]
    # [project] comes last: taken as the project only when it names one and is not a file of the folder we are in
    project = rest.pop() if rest and not Path(rest[-1]).exists() and load_cfg(rest[-1]) else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    root, target = expect.repo_root(cfg), expect.lock_file(project, key)
    if action == "lock":
        say(expect.lock(root, target, rest, opts.get("--reason", "")))
    elif rest:
        expect.fail(EXPECT_USAGE)
    elif action == "check" and expect.check(root, target):
        sys.exit(1)
    elif action == "selftest":
        try:
            minutes = float(opts.get("--timeout", 10))
        except ValueError:
            minutes = 0
        if not opts.get("--run") or minutes <= 0:
            expect.fail(EXPECT_USAGE)
        if expect.selftest(root, target, opts["--run"], minutes * 60):
            sys.exit(1)


def cmd_guard(args):
    """rico guard [project]"""
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    say("── Ask before a push, a pull request or a public comment")
    guard(cfg)


def hook_text(cfg):
    """The post-checkout hook: the path of this install first; if it is gone (a moved clone, an `npx` cache), the `rico` of the PATH;
    without one, the copy npx still keeps (`--no`: nothing is downloaded during a checkout)."""
    project, here = cfg["project"], (RICO / "rico").as_posix()
    return ("#!/bin/sh\n# Rico: link every new worktree\n[ -e .rico ] && exit 0\n"
            f"R=\"{here}\"; [ -x \"$R\" ] || R=\"$(command -v rico 2>/dev/null)\"\n"
            f"if [ -n \"$R\" ]; then \"$R\" link {project} \"$(pwd)\" >/dev/null 2>&1\n"
            f"elif command -v npx >/dev/null 2>&1; then npx --no rico-agent link {project} \"$(pwd)\" >/dev/null 2>&1\n"
            "fi\nexit 0\n")


HOOK_QUESTION = "Link every new worktree automatically (git post-checkout hook)?"


def offer_hook(cfg):
    """`rico update` offers the hook to a project that was never asked (installed before the question, or by an older version).
    Only in a terminal, where someone can answer; never over a hook of the user's; never again after a no."""
    g = git_dir(Path(cfg["repo"]))
    if cfg.get("hook") is not None or core.YES or not sys.stdin.isatty() or not g or (g / "hooks/post-checkout").exists():
        return
    if confirm(HOOK_QUESTION):
        install_hook(cfg)
    else:
        cfg["hook"] = False
        say(f"  ℹ No hook. To link a worktree yourself: `rico link {cfg['project']} <folder>`.")


def install_hook(cfg, quiet=False):
    g = git_dir(Path(cfg["repo"]))
    if not g:
        return
    hook = g / "hooks/post-checkout"
    if hook.exists() and "# Rico: link every new worktree" in hook.read_text():
        if hook.read_text() != hook_text(cfg):  # ours, from an earlier version or another copy of Rico: brought up to date
            hook.write_text(hook_text(cfg))
        cfg["hook"] = str(hook)
        return
    if quiet:
        return
    if hook.exists():
        say(f"  ⚠ {hook} already exists: hook not installed. Link a worktree with `rico link {cfg['project']} <folder>`.")
        return
    hook.parent.mkdir(parents=True, exist_ok=True)
    hook.write_text(hook_text(cfg))
    hook.chmod(0o755)
    cfg["hook"] = str(hook)
    say(f"  + hook {hook}")


def adopt(cfg, repo):
    """The project folder came from another machine (`rico restore`) or the repository moved: its repository is this one
    now. What Rico installed is kept where it came along with the repository, and forgotten where it is gone, so that
    it is installed and offered again here."""
    old = Path(cfg["repo"])
    if old == repo or old.exists():
        return False
    say(f"  The repository of {cfg['project']} used to be in {old}: it is here now.")

    def here(path):  # the same file in the repository here, a file outside it as it is; None when it is gone
        p = Path(path)
        p = repo / p.relative_to(old) if old in p.parents else p
        return str(p) if p.exists() or p.is_symlink() else None

    guards_here = [dict(r, file=here(r["file"])) for r in cfg.get("guards", []) if here(r["file"])]
    lost = len(guards_here) < len(cfg.get("guards", []))
    cfg.update(repo=str(repo), installed=sorted(filter(None, map(here, cfg.get("installed", [])))),
               entries=sorted(filter(None, map(here, cfg.get("entries", [])))), guards=guards_here)
    if lost or not guards_here:
        cfg.pop("folder", None)  # rules that are gone are offered again
    if isinstance(cfg.get("hook"), str):
        cfg["hook"] = here(cfg["hook"])
        if cfg["hook"] is None:
            del cfg["hook"]
    return True


def cmd_install(args):
    core.YES = "--yes" in args
    args = [a for a in args if a != "--yes"]
    repo = Path(args[0] if args else os.getcwd()).expanduser().resolve()
    top = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        sys.exit(f"{repo} is not a git repository.")
    repo = Path(top.stdout.strip())

    prev = next((load_cfg(p.resolve().name) for p in [repo / ".rico"] if p.is_symlink()), None) or {}
    if prev.get("harnesses"):
        # already installed here: updating, with the choices kept, is what is wanted most of the time
        core.LANG = prev.get("lang", "en")
        say("🐧 Rico, the tool!\n")
        say(f"  Rico is already installed in this repository: project {prev['project']}, "
            f"{', '.join(LABELS.get(h, h) for h in prev['harnesses'])}, {MODES.get(prev.get('mode', 'agentic'), prev.get('mode'))}.")
        what = choose("What do you want to do?", [("update", "Update: keep your choices, rebuild and relink"),
                                                  ("redo", "Change the choices: ask every question again")],
                      ["update"], multi=False)
        if what != ["redo"]:
            if adopt(prev, repo):
                save_cfg(prev)
            if blocked(prev):  # a shared folder not answered yet: ask now, or the update would leave it out again
                say_skipped(prev, plan_install(prev)[1])
                if allow_shared(prev):
                    save_cfg(prev)
            update_project(prev["project"])
            return
        say()

    say("🐧 Rico, the tool!\n\n── 0. Language")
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
    if not adopt(cfg, repo) and Path(cfg["repo"]) != repo and not (repo / ".rico").is_symlink():
        sys.exit(tr(f"{project} is already the project of {cfg['repo']}. Run `rico install` again and give this repository another project name."))
    cfg["mode"] = mode
    pick_team(cfg)
    if "harnesses" in cfg:
        say(f"  Existing configuration found ({cfg_path(project)}): its choices are the defaults.")
    found = detect_harnesses()
    say(f"  Repo {repo}\n  Installed AI tools: {', '.join(LABELS[h] for h in found) or 'none'}")
    for h in HARNESSES:
        p = repo / TOOLS[h]["dir"]
        if h not in (cfg.get("harnesses") or found):
            continue
        if p.is_symlink() and foreign_link(p, cfg.get("shared", [])):
            say(f"  ℹ {p} is a link to {p.resolve()}: Rico will ask before adding its links there.")
        elif p.exists():
            say(f"  ℹ {p} exists: Rico will add links without replacing anything.")

    say("\n── 2. AI tools")
    wanted = cfg.get("harnesses") or found or ["opencode"]
    # one AI tool in the terminal; several remain possible by numbers, for scripts
    cfg["harnesses"] = choose("Which AI tool do you use (OpenCode, Claude Code…)?", [(h, LABELS[h]) for h in HARNESSES],
                              wanted[:1] if interactive() else wanted, multi=not interactive())

    unrun = [LABELS[h] for h in cfg["harnesses"] if h not in REFERENCE_TOOLS]
    if unrun:
        say(f"  ℹ {', '.join(unrun)}: written from their documentation, not yet run: check the five points of \"First run in an AI tool\" (docs/ai-tools.md).")
    for h in cfg["harnesses"]:
        if TOOLS[h].get("note"):
            say(f"  ℹ {LABELS[h]}: {TOOLS[h]['note']}")

    # every agent of the chosen way of working is installed (`only:` in its frontmatter leaves it out of the other)
    generic = {n: a for n, a in sources(RICO / "src")[0].items() if in_mode(a[0], cfg)}
    for old in ("generic_agents", "known_agents"):  # choices of earlier versions
        cfg.pop(old, None)

    cfg.pop("prefix", None)  # a choice of earlier versions: names are always rico-<name>

    say("\n── 3. Models")
    ask_models(cfg, generic, "generic agents")

    say("\n── 4. Scope")
    say("  project: generic agents linked in this repo only · global: available in all your projects")
    cfg["scope"] = ask("Scope (project/global)", cfg.get("scope", "project"))

    home = DATA / project
    if not home.exists():
        shutil.copytree(RICO / "templates/project", home)
        g_agents, g_skills, g_commands = sources(RICO / "src")
        g_names = list(g_agents) + [s.name for s in g_skills] + list(g_commands)
        for f in home.rglob("*.md"):
            text = f.read_text().replace("{{projet}}", project).replace("{{depot}}", str(repo))
            f.write_text(with_prefix(text, g_names, PREFIX))
    cfg["installed"] = cfg.get("installed", [])
    _, proj_skills, _ = sources(home)
    proj_agents, _, _ = sources(home)
    build(cfg, [RICO / "src", home], home / "dist")
    actions, skipped = plan_install(cfg)

    say("\n── 5. Summary")
    recap(cfg, actions, skipped)
    if allow_shared(cfg):
        actions, skipped = plan_install(cfg)
        say(f"\nTo install now: {len(actions)} links")
    if blocked(cfg):
        say("  ℹ Without them, Rico's commands are missing from that AI tool. To add them later: `rico install` again.")
    if not confirm("\nInstall?"):
        save_cfg(cfg)
        say(f"Nothing installed. Choices saved in {cfg_path(project)}.")
        return

    say("\n── 6. Install")
    created = link_rico(project, repo)
    drop_dead(cfg)
    apply_install(cfg, actions, prune=True)
    if confirm(HOOK_QUESTION):
        install_hook(cfg)
    else:
        cfg["hook"] = False  # a no is kept: `rico update` does not ask again
    save_cfg(cfg)
    say(f"  {'+ ' + str(repo / '.rico') if created else '.rico already present'} · {len(actions)} links · excluded from git")

    ensure_team(cfg)

    connect(cfg)

    say("\n── Ask before a push, a pull request or a public comment")
    guard(cfg)
    offer_folder(cfg)

    say(f"\n── 7. Done\n  Project folder: {home}\n  Backup: `rico backup` · Remove: `rico uninstall {project}`")
    say(f"\n  ➜ Next, the architecture scan: open {', '.join(LABELS[h] for h in cfg['harnesses'])} in {repo} and run /rico-init."
        "\n    It reads your code, proposes the architecture, the project sheet and the rules,"
        "\n    and dev agents specific to your code when the project has distinct parts. Nothing is written without your approval.")
    if "_npx" in RICO.parts or "/_npx/" in str(RICO):
        say("  ℹ Run through npx: this copy of Rico is temporary. Later, run its commands as `npx rico-agent <command>`, or install it once with `npm install -g rico-agent` to get `rico`.")


def cmd_update(args):
    update_project(args[0] if args else current_project())


def update_project(project):
    """Rebuild a project with its saved choices and relink: new links added, dead ones removed."""
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    if not Path(cfg["repo"]).is_dir():
        sys.exit(tr(f"{project}: its repository is not in {cfg['repo']}. Go to the repository and run `rico install`."))
    home = DATA / project
    for old in ("generic_agents", "known_agents", "prefix"):  # choices of earlier versions: every agent, always rico-<name>
        cfg.pop(old, None)
    build(cfg, [RICO / "src", home], home / "dist")
    for f in guards.remove(cfg, keep=cfg["harnesses"]):  # the rules written for a tool that is no longer supported
        say(f"  - Rico's rules removed from {f}")
    if cfg.get("hook"):
        install_hook(cfg, quiet=True)  # a hook Rico wrote earlier gets the current text
    else:
        offer_hook(cfg)
    offer_folder(cfg, update=True)
    stale = drop_dead(cfg)
    actions, skipped = plan_install(cfg)
    apply_install(cfg, actions, prune=True)
    save_cfg(cfg)
    say(f"{project}: rebuilt, {len(actions)} new links, {len(stale)} dead links removed.")
    if not cfg["harnesses"]:
        say(f"  ➜ No AI tool left for this project: `rico tool <tool>` installs one ({', '.join(HARNESSES)}).")
    hide_guards(cfg)  # the rebuild rewrote Rico's block of .git/info/exclude
    if say_skipped(cfg, skipped):
        say("  ℹ To add them: `rico install`, which asks before writing into a shared folder.")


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
    if agent.startswith(PREFIX):
        agent = agent[len(PREFIX):]
    entry = cfg.setdefault("agents", {}).setdefault(agent, {}).setdefault(harness, {})
    if model != "-":
        entry["model"] = model
    if effort != "-":
        entry["effort"] = effort
    save_cfg(cfg)
    say(f"{agent} / {LABELS.get(harness, harness)} : {entry}")


def cmd_models(args):
    """rico models [tool] lists what Rico knows; rico models choose [project] asks again the models of a project."""
    if args[:1] == ["choose"]:
        project = args[1] if len(args) > 1 else current_project()
        cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
        ask_models(cfg, project_agents(cfg), "agents")
        save_cfg(cfg)
        return cmd_update([project])
    for h in args or HARNESSES:
        info = MODELS[h]
        if not info.get("tiers"):
            say(f"{LABELS[h]} : {info['note']}")
            continue
        if info.get("ask"):
            say(f"{LABELS[h]} : {info['note']} `rico models choose`\n  models: {', '.join(info['models'])}")
            continue
        say(f"{LABELS[h]} : strong={info['tiers']['strong']} standard={info['tiers']['standard']} fast={info['tiers']['fast']}"
            f"\n  models: {', '.join(info['models'])}\n  efforts: {', '.join(info['efforts'])}")


def project_agents(cfg):
    """The agents of the project in its way of working: Rico's and its own."""
    found = {**sources(RICO / "src")[0], **sources(DATA / cfg["project"])[0]}
    return {n: a for n, a in found.items() if in_mode(a[0], cfg)}


def split_project(args, known):
    """`[value] [project]`: the value is one of `known`; what is left names the project, else the one of the current folder."""
    value = next((a for a in args if a in known), None)
    rest = [a for a in args if a != value]
    project = rest[0] if rest else current_project()
    return value, project, load_cfg(project) or sys.exit(f"Unknown project: {project}")


def backup_project(cfg, tag):
    """One file with the project folder as it is now (choices, agents, rules, memory, tickets), before a change that redeploys."""
    dest = HOME / f"rico-backup-{cfg['project']}-{tag}-{time.strftime('%Y%m%d-%H%M%S')}.tgz"
    with tarfile.open(dest, "w:gz") as tar:
        tar.add(DATA / cfg["project"], arcname=cfg["project"], filter=lambda t: None if "/dist" in t.name else t)
    return dest


def cmd_tool(args):
    """rico tool [tool] [project]: switch the project to another AI tool. Backup, links of the old tool removed, new tool installed."""
    core.YES = "--yes" in args
    want, project, cfg = split_project([a for a in args if a != "--yes"], HARNESSES)
    old = list(cfg.get("harnesses", []))
    if not want:
        want = choose("Which AI tool do you switch to?", [(h, LABELS[h]) for h in HARNESSES], old[:1], multi=False)[0]
    if [want] == old:
        say(f"{project}: already on {LABELS[want]}. Nothing changed.")
        return
    names = lambda hs: ", ".join(LABELS[h] for h in hs) or "none"
    say(f"{project}: {names(old)} → {LABELS[want]}")
    say(f"  Backup: {backup_project(cfg, '-'.join(old) or 'none')}")
    cfg["harnesses"] = [want]  # the models chosen for the old tool stay saved: switching back finds them
    if want not in REFERENCE_TOOLS:
        say(f"  ℹ {LABELS[want]}: written from its documentation, not yet run: check the five points of \"First run in an AI tool\" (docs/ai-tools.md).")
    if TOOLS[want].get("note"):
        say(f"  ℹ {LABELS[want]}: {TOOLS[want]['note']}")
    ask_models(cfg, project_agents(cfg), "agents")
    home = DATA / project
    build(cfg, [RICO / "src", home], home / "dist")
    kept = {dest for scope in ("project", "global") for _, dest in targets(cfg, want, scope)}
    gone = [p for p in cfg.get("installed", []) if Path(p).name != ".rico" and Path(p).parent not in kept]
    for p in map(Path, gone):  # the links of the tool that is left
        if p.is_symlink():
            p.unlink()
            parent = p.parent
            while parent != HOME and parent.exists() and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent
    cfg["installed"] = [p for p in cfg.get("installed", []) if p not in gone]
    for f in guards.remove(cfg, keep=[want]):  # the rules written for the tool that is left
        say(f"  - Rico's rules removed from {f}")
    drop_dead(cfg)
    actions, skipped = plan_install(cfg)
    apply_install(cfg, actions, prune=True)
    hide_guards(cfg)
    save_cfg(cfg)
    say(f"  {len(gone)} links of {names(old)} removed, {len(actions)} links for {LABELS[want]}.")
    for dest, why in skipped:
        say(f"  ⚠ skipped: {dest} ({why})")
    if any(v.get("tool") not in (None, "none") for v in cfg.get("integrations", {}).values()):
        say(f"  ➜ Your code host, tickets and design tools were set up for {names(old)}: run `rico connect` to set them up for {LABELS[want]}.")
    guard(cfg)
    say(f"  ➜ Open {LABELS[want]} in {cfg['repo']}. To come back: `rico tool {old[0] if old else want}`.")


def cmd_provider(args):
    """rico provider [provider] [project]: whose models run the agents (Anthropic, OpenAI, Google…), for the tools that let you choose."""
    askers = lambda cfg: [h for h in cfg.get("harnesses", []) if MODELS[h].get("ask")]
    known = {k for h in HARNESSES for k in MODELS[h].get("families", {})}
    if args and args[0] not in known and not cfg_path(args[0]).exists():  # a name Rico does not know: said below, per tool
        known = known | {args[0]}
    want, project, cfg = split_project(args, known)
    fixed = [h for h in cfg.get("harnesses", []) if h not in askers(cfg)]
    for h in fixed:
        say(f"{LABELS[h]}: its models are its own, there is no provider to choose. `rico model` changes a model; `rico tool` changes the tool.")
    if not askers(cfg):
        return
    agents = project_agents(cfg)
    for h in askers(cfg):
        families = MODELS[h]["families"]
        if not want:
            say(f"\n  {LABELS[h]}")
            ask_tiers(cfg, h, agents)
        elif want not in families:
            say(f"{LABELS[h]}: no provider named {want}. One of: {', '.join(families)}.")
            continue
        else:
            cfg.setdefault("family", {})[h] = [want]
            cfg.setdefault("tiers", {})[h] = dict(families[want]["examples"])
        own = [n for n in cfg.get("agents", {}) if cfg["agents"][n].get(h, {}).pop("model", None)]  # named for the provider that is left
        tiers = cfg["tiers"][h]
        say(f"{project} / {LABELS[h]}: {families[cfg['family'][h][0]]['label'] if cfg['family'][h] else 'the model of your session'}"
            f" — strong={tiers.get('strong') or '(session)'} standard={tiers.get('standard') or '(session)'} fast={tiers.get('fast') or '(session)'}")
        if own:
            say(f"  {len(own)} agents had a model of their own: they follow their level again ({', '.join(own)}).")
    save_cfg(cfg)
    cmd_update([project])


def cmd_model(args):
    """rico model [<strong|standard|fast|agent> <model|->] [project]: the model of a level or of one agent, on the tool in use."""
    if len(args) < 2:
        return cmd_models(["choose", *args])
    what, model = args[:2]
    project = args[2] if len(args) > 2 else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    what = what[len(PREFIX):] if what.startswith(PREFIX) else what
    agents = project_agents(cfg)
    if what not in dict(LEVELS) and what not in agents:
        sys.exit(f"{what}: neither a level ({', '.join(dict(LEVELS))}) nor an agent ({', '.join(agents)}).")
    for h in cfg.get("harnesses", []):
        if not MODELS[h].get("tiers"):
            say(f"{LABELS[h]} : {MODELS[h]['note']}")
            continue
        if model != "-" and model not in MODELS[h]["models"]:
            say(f"  ⚠ {model} is not in the known list for {LABELS[h]}: check that your provider has it.")
        if what in agents:
            entry = cfg.setdefault("agents", {}).setdefault(what, {}).setdefault(h, {})
            entry.pop("model", None) if model == "-" else entry.update(model=model)
        else:
            tiers = dict(tiers_of(h, cfg))
            for name, (meta, _) in agents.items():  # an agent on the model of its level follows the level
                entry = cfg.get("agents", {}).get(name, {}).get(h, {})
                if meta.get("tier", "standard") == what and entry.get("model") == tiers.get(what):
                    entry.pop("model")
            tiers[what] = MODELS[h]["tiers"].get(what, "") if model == "-" else model
            cfg.setdefault("tiers", {})[h] = tiers
            if tiers == MODELS[h]["tiers"]:  # back to the catalog: nothing of its own to keep
                cfg["tiers"].pop(h)
        shown = "the default" if model == "-" else model
        say(f"{project} / {LABELS[h]}: {what} → {shown}")
    save_cfg(cfg)
    cmd_update([project])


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
        say("No project. Run `rico install` in a repo.")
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


def cmd_restore(args):
    """rico restore <file.tgz> [--yes]: bring back the project folders of a `rico backup` file, on a new machine or after
    a loss. A project already here is replaced only on a yes, after a backup of its own; `--yes` keeps it. Nothing is
    linked: `rico install` in each repository does that."""
    core.YES = "--yes" in args
    args = [a for a in args if a != "--yes"]
    if len(args) != 1:
        sys.exit("Usage: rico restore <file.tgz> [--yes]")
    src = Path(args[0]).expanduser()
    try:
        tar = tarfile.open(src)
    except (tarfile.TarError, OSError):
        sys.exit(f"{src} is not a backup file of Rico.")
    with tar:
        names = {}  # project folder -> its files and folders; links and anything outside `.rico/` are left out
        for m in tar.getmembers():
            parts = Path(m.name).parts
            if len(parts) >= 2 and parts[0] == ".rico" and ".." not in parts and (m.isfile() or m.isdir()):
                names.setdefault(parts[1], []).append((m, Path(*parts[1:])))
        if not names:
            sys.exit(f"{src} is not a backup file of Rico.")
        DATA.mkdir(parents=True, exist_ok=True)
        done = []
        for name in sorted(names):
            here = DATA / name
            if here.exists():
                if core.YES or not here.is_dir() or not confirm(f"  {name} is already here. Replace it with the one of the backup? (the one here is saved first)", False):
                    say(f"  = {name}: kept as it is here")
                    continue
                say(f"    saved first: {backup_project({'project': name}, 'before-restore')}")
                shutil.rmtree(here)
            for m, rel in names[name]:
                dest = DATA / rel
                if m.isdir():
                    dest.mkdir(parents=True, exist_ok=True)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    dest.write_bytes(tar.extractfile(m).read())
                    dest.chmod(m.mode & 0o777 or 0o644)
            done.append(name)
    say(f"Restored: {len(done)}/{len(names)} ({src})")
    for name in done:
        cfg = load_cfg(name)
        if not cfg:
            continue
        if Path(cfg["repo"]).is_dir():
            say(f"  ➜ {name}: `rico update {name}` links it again in {cfg['repo']}")
        else:
            say(f"  ➜ {name}: clone its repository (it was in {cfg['repo']}), then run `rico install` in it")


def cmd_uninstall(args):
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    links = [Path(p) for p in cfg.get("installed", [])]
    say(f"To remove: {len(links)} links, {Path(cfg['repo']) / '.rico'}" + (f", hook {cfg['hook']}" if cfg.get("hook") else ""))
    if not confirm("Remove? (the project's ~/.rico folder is kept)"):
        return
    shared = shared_lines(cfg)  # before the links go: where they are hidden from another repository's git
    for p in links + [Path(cfg["repo"]) / ".rico"]:
        if p.is_symlink():
            p.unlink()
            parent = p.parent
            while parent != HOME and parent.exists() and not parent.is_symlink() and not any(parent.iterdir()):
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
    for top, lines in shared.items():
        unexclude(top, lines)
    for f in guards.remove(cfg):
        say(f"  - Rico's rules removed from {f}")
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
    keys = choose("Which way of working?", list(MODES.items()), [default], multi=False)
    return keys[0] if keys else default


SPECS_INDEX = """# Specs

The list of the specs of this project, kept up to date by `/rico-spec`. One line per feature.

| Feature | Spec | Status | Tickets |
|---|---|---|---|
"""


def ensure_team(cfg):
    """What the team shares (architecture, rules) follows the way of working: in the repository in Spec Driven Development,
    where the specs folder also exists from the start; otherwise in the project folder. Never touches an existing file."""
    home, sdd = DATA / cfg["project"], cfg.get("mode") == "sdd"
    team = Path(cfg["repo"]) / (team_dir(cfg) if sdd else cfg.get("team") or TEAM)
    for name in SHARED:
        kept, shared = home / name, team / name
        if sdd and kept.exists() and not shared.exists():
            team.mkdir(parents=True, exist_ok=True)
            shutil.move(kept, shared)
            say(f"  + {team_dir(cfg)}/{name}: moved to the team folder, in the repository. Git sees it as new: commit it when you want, Rico never does it without your yes.")
        elif not sdd and shared.exists() and not kept.exists():
            shutil.copytree(shared, kept) if shared.is_dir() else shutil.copy(shared, kept)
            say(f"  + .rico/{name}: back in the project folder, outside git. The copy of the repository is left as it is.")
        elif kept.exists() and shared.exists() and content(kept) != content(shared):
            # a round trip between the two ways of working leaves two copies; one changed since: say it, overwrite none
            read, other = (shared, kept) if sdd else (kept, shared)
            newer = "the one the agents read" if changed(read) >= changed(other) else "the other one"
            say(f"  ⚠ {name} exists twice and the two differ. The agents read {read} and no longer {other}. "
                f"The most recent is {newer} ({time.strftime('%Y-%m-%d %H:%M', time.localtime(max(changed(read), changed(other))))}). "
                "Rico overwrites neither: copy what you want to keep into the one the agents read.")
    if sdd:
        ensure_specs(cfg)


def files_of(path):
    return [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())


def content(path):
    """What a file or a folder holds, to compare two copies."""
    return [(p.relative_to(path).as_posix(), p.read_bytes()) for p in files_of(path)]


def changed(path):
    """When a file, or the most recent file of a folder, was last changed."""
    return max((p.stat().st_mtime for p in files_of(path)), default=0)


def ensure_specs(cfg):
    """The specs folder and its index. Never touches an existing file."""
    inside = specs_dir(cfg)
    folder = Path(cfg["repo"]) / inside
    index = folder / "INDEX.md"
    if index.exists():
        return
    folder.mkdir(parents=True, exist_ok=True)
    index.write_text(SPECS_INDEX)
    say(f"  + {inside}/INDEX.md: the folder of your specs, in the repository. Git sees this file as new: commit it when you want, Rico never does it without your yes.")


def cmd_mode(args):
    """rico mode [agentic|sdd] [project]"""
    want = next((a for a in args if a in MODES), None)
    rest = [a for a in args if a not in MODES]
    project = rest[0] if rest else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    cfg["mode"] = want or pick_mode(cfg.get("mode", "agentic"))
    pick_team(cfg)
    save_cfg(cfg)
    say(f"{project}: {MODES[cfg['mode']]}" + (f" — {team_dir(cfg)}/" if cfg["mode"] == "sdd" else ""))
    cmd_update([project])
    ensure_team(cfg)


def cmd_connect(args):
    project = args[0] if args else current_project()
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    connect(cfg)
