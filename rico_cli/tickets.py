"""`rico tickets` lists the ticket folders of a project and where each stands; `rico clean` deletes the ones that are done."""
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import core, expect
from .config import load_cfg
from .core import DATA
from .ui import confirm, say

STEP = re.compile(r"^(to do|in progress|done(?: \(([0-9a-f]{4,40})\))?)$")  # the status cell of a PLAN.md row
FLAGS = {"--yes", "--merged", "--no-retro", "--force", "--project"}


def plan_steps(plan):
    """The rows of PLAN.md: a list of (status, commit) where status is `to do`, `in progress` or `done`."""
    rows = []
    for line in plan.read_text(errors="ignore").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or not cells[0].isdigit():
            continue
        for cell in cells[1:]:
            m = STEP.match(cell)
            if m:
                rows.append((cell.split()[0] if cell.startswith("done") else cell, m.group(2)))
                break
    return rows


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def target_branch(repo):
    """The branch the pull requests land on: the remote's default, else main or master."""
    code, out = git(repo, "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD")
    if code == 0 and out:
        return out
    for name in ("origin/main", "origin/master", "main", "master"):
        if git(repo, "rev-parse", "-q", "--verify", name)[0] == 0:
            return name
    return None


def ticket_state(folder, repo, target):
    """What the ticket folder says: steps done out of all, and whether every commit of those steps is in the target branch."""
    plan = folder / "PLAN.md"
    steps = plan_steps(plan) if plan.is_file() else []
    state = {"steps": len(steps), "done": sum(1 for s, _ in steps if s == "done"), "retro": (folder / "RETRO.md").is_file()}
    if not steps:
        state["stage"] = "no plan"
    elif state["done"] < len(steps):
        state["stage"] = "in progress"
    else:
        commits = [c for s, c in steps if s == "done" and c]
        codes = [git(repo, "merge-base", "--is-ancestor", c, target)[0] for c in commits] if target and commits else []
        state["stage"] = "merged" if codes and all(c == 0 for c in codes) else "not merged" if codes and 1 in codes and 128 not in codes else "unknown"
    return state


def describe(state):
    text = {"no plan": "no plan", "in progress": f"{state['done']}/{state['steps']} steps"}.get(state["stage"], f"{state['steps']}/{state['steps']} steps, {state['stage']}")
    return text.replace("steps, unknown", "steps, merge unknown")


def project_of(args):
    """`--project NAME`, else the project of the current folder; None when there is neither."""
    if "--project" in args and args.index("--project") + 1 < len(args):
        return args[args.index("--project") + 1]
    here = Path(os.getcwd()) / ".rico"
    return here.resolve().name if here.is_symlink() else None


def tickets_of(project):
    cfg = load_cfg(project) or sys.exit(f"Unknown project: {project}")
    folder = DATA / project / "tickets"
    repo = Path(cfg["repo"])
    names = sorted(p.name for p in folder.iterdir() if p.is_dir() and not p.is_symlink()) if folder.is_dir() else []
    target = target_branch(repo) if repo.is_dir() else None
    return folder, names, {n: ticket_state(folder / n, repo, target) for n in names}, target


def cmd_tickets(args):
    """rico tickets [project]: every ticket folder, where it stands and whether its retro is done."""
    named = [a for a in args if not a.startswith("--")]
    projects = named[:1] or ([project_of(args)] if project_of(args) else sorted(h.name for h in DATA.iterdir() if (h / "tickets").is_dir()) if DATA.exists() else [])
    if not projects:
        say("No tickets.")
        return
    todo = False
    for project in projects:
        folder, names, states, target = tickets_of(project)
        say(f"{project}" + (f" (target branch: {target})" if target else ""))
        if not names:
            say("  No tickets.")
        for name in names:
            s = states[name]
            say(f"  {name:<14} {describe(s):<26} {'retro done' if s['retro'] else 'retro not done'}")
            todo = todo or (s["stage"] == "merged" and not s["retro"])
    if todo:
        say("To keep what a merged ticket taught you: /rico-retro <ticket> in your AI tool. Then `rico clean --merged`.")


def folder_size(folder):
    files = [p for p in folder.rglob("*") if p.is_file()]
    return len(files), sum(p.stat().st_size for p in files)


def cmd_clean(args):
    """rico clean <ticket>... | --merged [--no-retro] [--force] [--yes] [--project NAME]: delete ticket folders, never anything else."""
    core.YES = "--yes" in args
    project = project_of(args) or sys.exit("No .rico here: give --project NAME.")
    skip = {args[args.index("--project") + 1]} if "--project" in args and args.index("--project") + 1 < len(args) else set()
    keys = [a for a in args if a not in FLAGS and a not in skip]
    if not keys and "--merged" not in args:
        sys.exit("rico clean <ticket>... or rico clean --merged. Nothing is deleted without a name.")
    folder, names, states, _ = tickets_of(project)
    for key in keys:
        if key not in names:
            sys.exit(f"No ticket {key} in {project}. `rico tickets` lists them.")
    chosen = list(dict.fromkeys(keys + ([n for n in names if states[n]["stage"] == "merged"] if "--merged" in args else [])))
    if not chosen:
        say("No merged ticket to clean.")
        return
    unfinished = [n for n in chosen if states[n]["stage"] != "merged"]
    if unfinished and "--force" not in args:
        sys.exit(f"Not merged: {', '.join(unfinished)}. If it is merged (a squash merge is not seen), add --force; if it is not, finish it first.")
    no_retro = [n for n in chosen if not states[n]["retro"]]
    if no_retro and "--no-retro" not in args:
        sys.exit(f"No retro yet: {', '.join(no_retro)}. Run /rico-retro <ticket> in your AI tool, or add --no-retro to delete without it.")
    say(f"To delete from {folder}:")
    for name in chosen:
        count, size = folder_size(folder / name)
        say(f"  - {name}: {describe(states[name])}, {count} files, {size // 1024 + 1} KB")
    say("Kept: the memory, the rules, your agents, and the folders of the pull requests and acceptance tests.")
    if not (core.YES or confirm("Delete these ticket folders? This cannot be undone.", default=False)):
        say("Nothing deleted.")
        return
    cfg = load_cfg(project)
    for name in chosen:
        if name in cfg.get("locks", {}):
            expect.hold(cfg, name, [])  # its tests are writable again
        shutil.rmtree(folder / name)
    say(f"Deleted: {', '.join(chosen)}.")
