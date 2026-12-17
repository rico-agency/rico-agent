"""Installing what was built: links, entry files and git exclusion."""
import subprocess
from pathlib import Path

from .core import DATA, HOME, PREFIX, RICO, TOOLS, tpath
from .ui import say
from .sources import sources
from .build import architecture_file, pre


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


def foreign_link(path):
    """A link (or a parent link) that does not point to Rico: never write into it."""
    for p in [path, *path.parents]:
        if p.is_symlink():
            real = p.resolve()
            return not (owned(p) or real == RICO or RICO in real.parents)
        if p == HOME or p == p.parent:
            break
    return False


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
                    if foreign_link(dest_dir):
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
    for p in stale:
        Path(p).unlink()
    cfg["installed"] = [p for p in cfg.get("installed", []) if p not in stale]
    return stale


ENTRY_MARK = "<!-- Rico entry file: written by `rico`, hidden from git, removed by `rico uninstall`. Do not edit: your rules go in .rico/AGENTS.md. -->"


def entry_text(cfg):
    p = PREFIX
    sdd = cfg.get("mode") == "sdd"
    first = (f"`/{pre('spec', p)} <ticket>` first (the spec is the source of truth), then `/{pre('build', p)} <ticket>`" if sdd
             else f"`/{pre('quick', p)} <ticket or fix>` for a small one, `/{pre('build', p)} <ticket>` for a full one")
    return (f"{ENTRY_MARK}\n\n# This project uses Rico\n\n"
            "Before any work here, read `.rico/PROJECT.md` (the project sheet: zones, commands, conventions), `.rico/AGENTS.md` (the team rules) "
            f"and `{architecture_file(cfg)}` (the decisions to respect). `.rico/` is a link to files kept outside git: never commit it.\n\n"
            f"For a ticket, use Rico's commands rather than working freehand: {first}; `/{pre('status', p)}` says where things stand and what to run next.\n\n"
            "Nothing is committed, pushed or published without the user's explicit approval.\n"
            + ("\nAnswer the user in French.\n" if cfg.get("lang") == "fr" else ""))


def write_entries(cfg, repo):
    """The file each chosen AI tool reads at start (CLAUDE.local.md, AGENTS.md): created only if absent, refreshed only if ours."""
    ours, wanted = [], list(dict.fromkeys(TOOLS[h]["entry"] for h in cfg["harnesses"] if TOOLS[h].get("entry")))
    text = entry_text(cfg)
    for name in wanted:
        f = repo / name
        if f.is_symlink() or (f.exists() and not f.read_text(errors="ignore").startswith(ENTRY_MARK)):
            if name not in cfg.get("entry_told", []):
                cfg.setdefault("entry_told", []).append(name)
                say(f"  ℹ {name} already exists: Rico leaves it alone. To make sessions aware of Rico, add this line to it yourself: "
                    "\"Read .rico/PROJECT.md and .rico/AGENTS.md before any work.\"")
            continue
        if not f.exists() or f.read_text() != text:
            f.write_text(text)
        ours.append(name)
    known = set(cfg.get("entries", [])) | {str(repo / n) for n in ours}
    for path in sorted(known):  # an entry file of a tool that is no longer chosen
        f = Path(path)
        if f.parent == repo and f.name not in wanted and f.is_file() and f.read_text(errors="ignore").startswith(ENTRY_MARK):
            f.unlink()
            known.discard(path)
    cfg["entries"] = sorted(p for p in known if Path(p).exists())
    return ours


def apply_install(cfg, actions, prune=False):
    installed = set(cfg.get("installed", []))
    for item, dest in actions:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.symlink_to(item)
        installed.add(str(dest))
    cfg["installed"] = sorted(installed)
    repo = Path(cfg["repo"])
    dests = {dest_dir for h in cfg["harnesses"] for _, dest_dir in targets(cfg, h, "project")}
    names = [".rico"] + write_entries(cfg, repo) + sorted(str(Path(p).relative_to(repo)) for p in installed if Path(p).parent in dests)
    exclude_in_git(repo, names, prune)


def git_dir(repo):
    out = subprocess.run(["git", "-C", str(repo), "rev-parse", "--git-common-dir"], capture_output=True, text=True)
    if out.returncode:
        return None
    p = Path(out.stdout.strip())
    return p if p.is_absolute() else (repo / p).resolve()


def rico_line(line):
    """A line of Rico's block in .git/info/exclude: a dot folder or link, or one of the entry files."""
    return line.startswith("/.") or line[1:] in {t["entry"] for t in TOOLS.values() if t.get("entry")}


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
    p.symlink_to(DATA / project)
    return True
