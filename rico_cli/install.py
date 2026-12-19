"""Installing what was built: links and git exclusion."""
import os
import subprocess
import sys
from pathlib import Path

from .core import DATA, HOME, PREFIX, RICO, TOOLS, tpath
from .ui import say
from .sources import sources
from .build import pre


def targets(cfg, harness, scope):
    """Pairs (built folder, target folder) for a harness."""
    out = DATA / cfg["project"] / "dist"
    repo = Path(cfg["repo"])
    t, pairs = TOOLS[harness], []
    for kind in ("agents", "commands"):
        if kind in t:
            pairs.append((out / harness / kind, tpath(t[kind][scope], repo)))
    pairs.append((out / t["skills"]["build"] / "skills", tpath(t["skills"][scope], repo)))
    return pairs


def owned(path):
    """True when the path really lives in Rico's data folder (links resolved on both sides)."""
    real = path.resolve()
    root = DATA.resolve()
    return real == root or root in real.parents


def foreign_link(path, allowed=()):
    """The link (the path or a parent) that leads outside Rico, or None. Rico writes under such a link only when
    the user said yes (`allowed`, the links saved in `shared` of rico.json)."""
    for p in [path, *path.parents]:
        if p.is_symlink():
            real = p.resolve()
            return None if (owned(p) or real == RICO or RICO in real.parents or str(p) in allowed) else p
        if p == HOME or p == p.parent:
            break
    return None


def blocked(cfg):
    """{link: [(harness, folder)]} for the target folders Rico does not write into yet, because a link leads
    elsewhere (a folder shared with other projects) and the user has not said yes to it."""
    out = {}
    for h in cfg["harnesses"]:
        for scope in ("project", cfg["scope"]) if cfg["scope"] == "global" else ("project",):
            for src_dir, dest_dir in targets(cfg, h, scope):
                link = foreign_link(dest_dir, cfg.get("shared", [])) if src_dir.exists() else None
                if link and (h, dest_dir) not in out.get(link, []):
                    out.setdefault(link, []).append((h, dest_dir))
    return out


def plan_install(cfg):
    actions, skipped, seen = [], [], set()
    for h in cfg["harnesses"]:
        for scope in ("project", cfg["scope"]) if cfg["scope"] == "global" else ("project",):
            for src_dir, dest_dir in targets(cfg, h, scope):
                if not src_dir.exists():
                    continue
                for item in sorted(src_dir.iterdir()):
                    if scope == "global" and not is_generic(item, cfg):
                        continue
                    if scope == "project" and cfg["scope"] == "global" and is_generic(item, cfg):
                        continue
                    dest = dest_dir / item.name
                    if dest in seen:
                        continue
                    seen.add(dest)
                    if foreign_link(dest_dir, cfg.get("shared", [])):
                        skipped.append((dest, f"{dest_dir} is a link that does not belong to Rico"))
                    elif dest.exists() or dest.is_symlink():
                        if dest.is_symlink() and owned(dest):
                            continue
                        skipped.append((dest, "already exists"))
                    else:
                        actions.append((item, dest))
    return actions, skipped


def is_generic(item, cfg):
    generic, skills, commands = sources(RICO / "src")
    prefix = PREFIX
    names = set(generic) | {s.name for s in skills} | set(commands) | {f"role-{n}" for n in generic}
    stem = item.name.split(".")[0]
    return stem in names or (stem.startswith(prefix) and stem[len(prefix):] in names)


def drop_dead(cfg):
    """Remove Rico links whose target is gone (renamed or removed agent, skill or command)."""
    stale = [p for p in cfg.get("installed", []) if Path(p).is_symlink() and not Path(p).exists()]
    stops = (HOME.resolve(), Path(cfg["repo"]).resolve())
    for p in map(Path, stale):
        p.unlink()
        parent = p.parent  # a folder left empty goes with its last link: `.cursor/agents` of a tool that is no longer supported
        while parent.resolve() not in stops and parent != parent.parent and parent.is_dir() and not parent.is_symlink() and not any(parent.iterdir()):
            parent.rmdir()
            parent = parent.parent
    cfg["installed"] = [p for p in cfg.get("installed", []) if p not in stale]
    return stale


# first line of the entry files earlier versions wrote: how Rico tells its own from a file of the user
ENTRY_MARK = "<!-- Rico entry file: written by `rico`, hidden from git, removed by `rico uninstall`. Do not edit: your rules go in .rico/AGENTS.md. -->"


OLD_ENTRIES = ("CLAUDE.local.md", "AGENTS.md")  # the entry files earlier versions wrote at the root of the repository


def drop_entries(cfg, repo):
    """Rico writes no entry file at the root of the repository any more: remove those an earlier version wrote there
    (recognized by their first line), never a file of the user. Returns the names removed."""
    dropped = []
    for path in sorted(set(cfg.get("entries", [])) | {str(repo / n) for n in OLD_ENTRIES}):
        f = Path(path)
        if f.is_file() and not f.is_symlink() and f.read_text(errors="ignore").startswith(ENTRY_MARK):
            f.unlink()
            dropped.append(f.name)
    cfg["entries"] = []
    cfg.pop("entry_told", None)
    return dropped


WINDOWS_LINKS = ("Windows lets a program create links only with Developer Mode on: Settings, System, For developers, "
                 "Developer Mode. Turn it on, then run the same command again.")


def make_link(dest, target):
    """A symbolic link at dest to target. On Windows a link to a folder must say so, and creating any link needs
    Developer Mode (or an administrator): without it, stop with the way to turn it on rather than a traceback."""
    try:
        dest.symlink_to(target, target_is_directory=Path(target).is_dir())
    except OSError as e:
        if os.name == "nt" and getattr(e, "winerror", None) == 1314:  # ERROR_PRIVILEGE_NOT_HELD
            sys.exit(f"Could not create the link {dest}.\n{WINDOWS_LINKS}")
        raise


def apply_install(cfg, actions, prune=False):
    installed = set(cfg.get("installed", []))
    for item, dest in actions:
        dest.parent.mkdir(parents=True, exist_ok=True)
        make_link(dest, item)
        installed.add(str(dest))
    cfg["installed"] = sorted(installed)
    repo = Path(cfg["repo"])
    dests = {dest_dir for h in cfg["harnesses"] for _, dest_dir in targets(cfg, h, "project")}
    names = [".rico"] + sorted(Path(p).relative_to(repo).as_posix() for p in installed if Path(p).parent in dests)
    dropped = drop_entries(cfg, repo)
    exclude_in_git(repo, names, prune or bool(dropped))  # a removed entry file is no longer hidden from git either
    for top, lines in shared_lines(cfg).items():  # a shared folder in a repository of its own (dotfiles…)
        exclude_in_git(top, lines)


def shared_lines(cfg):
    """{repository: [paths]} of Rico's links that live, through a shared link, inside another git repository."""
    out = {}
    for path in cfg.get("installed", []):
        p = Path(path)
        if not p.is_symlink() or not any(Path(s) in p.parents for s in cfg.get("shared", [])):
            continue
        real = p.parent.resolve() / p.name
        top = subprocess.run(["git", "-C", str(real.parent), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode == 0:
            root = Path(top.stdout.strip()).resolve()
            out.setdefault(root, []).append(real.relative_to(root).as_posix())
    return out


def unexclude(top, paths):
    """Remove these paths from Rico's block in the .git/info/exclude of a repository, and the block if it is empty."""
    g = git_dir(top)
    exclude = g / "info/exclude" if g else None
    if not exclude or not exclude.exists():
        return
    gone = {f"/{p}" for p in paths}
    lines = [l for l in exclude.read_text().splitlines() if l not in gone]
    if "# Rico" in lines:
        i = lines.index("# Rico")
        if i + 1 >= len(lines) or not rico_line(lines[i + 1]):
            del lines[i]
    exclude.write_text("\n".join(lines) + ("\n" if lines else ""))


def git_dir(repo):
    out = subprocess.run(["git", "-C", str(repo), "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    if out.returncode:
        return None
    p = Path(out.stdout.strip())
    return p if p.is_absolute() else (repo / p).resolve()


def rico_line(line):
    """A line of Rico's block in .git/info/exclude: a dot folder or link, or an entry file of an earlier version."""
    return line.startswith("/.") or line[1:] in OLD_ENTRIES or Path(line).name.startswith(PREFIX)


def exclude_in_git(repo, names, prune=False):
    g = git_dir(repo)
    if not g:
        return
    exclude = g / "info/exclude"
    exclude.parent.mkdir(parents=True, exist_ok=True)
    lines = exclude.read_text().splitlines() if exclude.exists() else []
    add = [f"/{n}" for n in dict.fromkeys(names)]
    if prune and "# Rico" in lines:  # forget the links that are gone, or they would hide a file of the user later
        i = j = lines.index("# Rico") + 1
        while j < len(lines) and rico_line(lines[j]):
            j += 1
        kept = [l for l in lines[i:j] if l in add]
        if kept != lines[i:j]:
            lines[i:j] = kept
            exclude.write_text("\n".join(lines) + "\n")
    add = [a for a in add if a not in lines and a.strip("/") not in lines and a.rstrip("/") not in lines]
    if not add:
        return
    if "# Rico" in lines:  # keep one block: `rico uninstall` removes it as a whole
        j = lines.index("# Rico") + 1
        while j < len(lines) and rico_line(lines[j]):
            j += 1
        lines[j:j] = add
    else:
        lines += ["# Rico"] + add
    exclude.write_text("\n".join(lines) + "\n")


def link_rico(project, folder):
    p = Path(folder) / ".rico"
    if p.exists() or p.is_symlink():
        return False
    make_link(p, DATA / project)
    return True
