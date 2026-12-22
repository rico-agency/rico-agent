"""Guards: make each AI tool ask before a push, a pull request or a public comment.

Rico's skills already stop and ask before anything public, but a model can ignore a written rule. A permission rule
of the AI tool cannot be ignored: the tool itself asks. Each tool has its own format (`guard` in config/tools.json):
a settings file where Rico adds its rules next to the user's (after a backup, never replacing one), or a file that
belongs to Rico alone. What was added is recorded in rico.json, so `rico uninstall` removes exactly that.

The same way, an AI tool can be let write in the project folder without a question per file: `.rico` is a link out of
the repository, and a tool asks before a change of a file outside it (Claude Code with no "don't ask again" for a link).
"""
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

from .core import DATA, HOME, TOOLS, tpath
from .install import foreign_link
from .integrations import _json, existing_mcps

# what leaves the machine: commands of git and of the code hosts' CLIs, as argv prefixes
SHELL = ("git push", "gh pr create", "gh pr merge", "gh pr comment", "gh pr review", "gh issue comment",
         "glab mr create", "glab mr merge", "glab mr note",
         # not public, but the user's alone: opening the lock of the expected tests
         "rico expect unlock", "npx rico-agent expect unlock")
# the tools of a code host's MCP server that publish something; a name the server does not have is harmless
MCP_TOOLS = {"github": ("create_pull_request", "update_pull_request", "merge_pull_request", "add_issue_comment", "push_files",
                        "create_or_update_file", "pull_request_review_write", "add_comment_to_pending_review"),
             "gitlab": ("create_merge_request", "merge_merge_request", "create_note", "push_files", "create_or_update_file"),
             "bitbucket": ("create_pull_request", "merge_pull_request", "add_pull_request_comment")}
OWN_MARK = "Written by Rico (rico guard): ask before a push, a pull request or a public comment."


def mcp_pairs(h, repo):
    """[(server, tool)] to guard: the publishing tools of each code host MCP this AI tool has."""
    pairs = []
    for tool, name, _, _ in existing_mcps(repo):
        host = next((k for k in MCP_TOOLS if k in name.lower()), None)
        if tool == h and host:
            pairs += [(name, t) for t in MCP_TOOLS[host] if (name, t) not in pairs]
    return pairs


def wanted(fmt, pairs):
    """The rules of one format: (key path, [items]) pairs; an item is a value to add to a list, or (key, value) for a map."""
    if fmt == "claude":
        return [(["permissions", "ask"], [f"Bash({c}{end})" for c in SHELL for end in ("", " *")] + [f"mcp__{s}__{t}" for s, t in pairs])]
    if fmt == "antigravity":
        return [(["permissions", "ask"], [f"command({c})" for c in SHELL] + [f"mcp({s}/{t})" for s, t in pairs])]
    if fmt == "map":  # OpenCode before its version 2: {"permission": {"bash": {pattern: decision}}}
        return [(["permission", "bash"], [(f"{c}{end}", "ask") for c in SHELL for end in ("", " *")]),
                (["permission"], [(f"{s}_{t}", "ask") for s, t in pairs])]
    if fmt == "array":  # OpenCode 2: {"permissions": [{action, resource, effect}]}, the last matching rule wins
        return [(["permissions"], [{"action": "shell", "resource": f"{c}{end}", "effect": "ask"} for c in SHELL for end in ("", " *")]
                 + [{"action": f"{s}_{t}", "resource": "*", "effect": "ask"} for s, t in pairs])]
    raise ValueError(fmt)


def own_text(fmt, pairs):
    """The content of a file that belongs to Rico alone."""
    if fmt == "codex":  # a rules file of Codex; its MCP approvals live in each server's table of config.toml, left to the user
        return f"# {OWN_MARK}\n\n" + "".join(f'prefix_rule(pattern={json.dumps(c.split())}, decision="prompt")\n' for c in SHELL)
    raise ValueError(fmt)


def backup(cfg, f):
    """Copy a settings file before changing it: next to it, or in Rico's folder for a file of the repository (git must not see it)."""
    if not f.exists():
        return
    stamp = time.strftime(".rico-backup-%Y%m%d%H%M%S")
    if Path(cfg["repo"]) in f.parents:
        dest = DATA / cfg["project"] / "backups" / (f.name + stamp)
        dest.parent.mkdir(parents=True, exist_ok=True)
    else:
        dest = f.with_name(f.name + stamp)
    shutil.copy2(f, dest)


def tracked(repo, f):
    r = subprocess.run(["git", "-C", str(repo), "ls-files", "--error-unmatch", str(f)], capture_output=True, text=True)
    return r.returncode == 0


def folder_rules(cfg, fmt):
    """The rules that let an AI tool write in the project folder, in its format. Claude Code: the folder as a working
    directory of the project, and Edit and Write allowed on both paths a change goes through, the link in the repository
    and the folder it points to. OpenCode and Antigravity: the folder itself, by its real path."""
    home = (DATA / cfg["project"]).resolve()
    try:
        tilde = "~/" + home.relative_to(HOME.resolve()).as_posix()
    except ValueError:
        tilde = None
    if fmt == "claude":
        far = tilde or "/" + home.as_posix()  # `//…`: an absolute path in Claude Code's rules
        return [(["permissions", "additionalDirectories"], [str(home)]),
                (["permissions", "allow"], [f"{t}({p}/**)" for p in ("/.rico", far) for t in ("Edit", "Write")])]
    if fmt == "antigravity":
        return [(["permissions", "allow"], [f"{t}({home})" for t in ("read_file", "write_file")])]
    if fmt == "map":
        return [(["permission", "external_directory"], [(f"{tilde or home}/**", "allow")])]
    if fmt == "array":
        return [(["permissions"], [{"action": "external_directory", "resource": f"{tilde or home}/*", "effect": "allow"}])]
    raise ValueError(fmt)


def folder_plan(cfg):
    """The entries that let the AI tools of the project write in the project folder, in the shape of `plan`'s: one per
    tool whose settings file Rico adds rules to. Codex has none: its sandbox is set in a TOML file Rico does not change."""
    out = []
    for e in plan(cfg):
        if e["own"]:
            continue
        e["sets"], e["todo"] = [], 0
        if not e["why"]:
            d = _json(e["file"]) if e["file"].exists() else {}
            e["sets"] = folder_rules(cfg, e["fmt"])
            if not (e["fmt"] == "map" and _at(d, ["permission", "external_directory"]) == "allow"):  # already open to every folder
                e["todo"] = sum(len(_missing(d, path, items)) for path, items in e["sets"])
        out.append(e)
    return out


def plan(cfg):
    """What `rico guard` would do, one entry per AI tool of the project:
    {tool, file, scope ("project" | "global"), own, fmt, pairs, todo (rules still to add), why (reason Rico cannot, or None)}.
    A tool with no entry has no rule that asks: see `note` in its `guard`, read by `notes`."""
    repo, out = Path(cfg["repo"]), []
    for h in cfg["harnesses"]:
        g = TOOLS[h].get("guard") or {}
        if "file" not in g:
            continue
        f = tpath(g["file"], repo)
        if not f.exists() and f.with_suffix(".jsonc").exists():  # the same settings, in the variant that takes comments
            f = f.with_suffix(".jsonc")
        e = {"tool": h, "file": f, "scope": "global" if g["file"].startswith("~/") else "project", "own": bool(g.get("own")),
             "fmt": g["format"], "pairs": mcp_pairs(h, repo), "todo": 0, "why": None}
        if e["own"]:
            text = own_text(e["fmt"], e["pairs"])
            if f.exists() and OWN_MARK not in f.read_text(errors="ignore"):
                e["why"] = f"{f} exists and is not Rico's"
            else:
                e["todo"] = 0 if f.exists() and f.read_text() == text else text.count("prefix_rule(")
        else:
            d = _json(f) if f.exists() else {}
            if d is None or not isinstance(d, dict):
                e["why"] = f"{f} could not be read"
            elif f.exists() and not _plain_json(f):
                e["why"] = f"{f} has comments Rico would lose"
            elif e["scope"] == "project" and tracked(repo, f):
                e["why"] = f"{f} is versioned: a change there would show in git"
            elif e["scope"] == "project" and foreign_link(f.parent):
                e["why"] = f"{f.parent} is a link to a folder shared with other projects"
            else:
                e["fmt"] = _variant(e["fmt"], d)
                e["todo"] = sum(len(_missing(d, path, items)) for path, items in wanted(e["fmt"], e["pairs"]))
        out.append(e)
    return out


def notes(cfg):
    """[(tool, note)] for the AI tools of the project where Rico writes no rule: what protects the user there."""
    return [(h, TOOLS[h].get("guard", {}).get("note", "")) for h in cfg["harnesses"] if "file" not in TOOLS[h].get("guard", {})]


def _plain_json(f):
    try:
        json.loads(f.read_text())
        return True
    except ValueError:
        return False


def _variant(fmt, d):
    """OpenCode has two formats: keep the one the file already uses, else the one of version 2."""
    if fmt == "opencode":
        return "map" if "permission" in d and "permissions" not in d else "array"
    return fmt


def _at(d, path, create=False, leaf=None):
    """The container at a key path; a plain string found on the way of a map ("bash": "ask") becomes {"*": that string}."""
    for i, k in enumerate(path):
        last = i == len(path) - 1
        if k not in d:
            if not create:
                return None
            d[k] = (leaf if leaf is not None else {}) if last else {}
        elif isinstance(d[k], str) and (not last or isinstance(leaf, dict)):
            if not create:
                return None
            d[k] = {"*": d[k]}
        d = d[k]
    return d


def _missing(d, path, items):
    box = _at(d, path)
    if box is None:
        return list(items)
    maps = bool(items) and isinstance(items[0], tuple)
    if isinstance(box, str) and maps:
        return list(items)  # "bash": "allow": one decision for every command, Rico's patterns come after it
    if not items or isinstance(box, dict) != maps or not isinstance(box, (dict, list)):
        return []  # not the shape the format describes: nothing Rico can add safely
    if isinstance(box, dict):
        return [(k, v) for k, v in items if k not in box]  # a pattern the user already decided on is theirs
    return [x for x in items if x not in box]


def apply(cfg, e):
    """Write the rules of one entry of `plan`. Returns the number of rules added; records them in cfg["guards"]."""
    f, repo = e["file"], Path(cfg["repo"])
    created = not f.exists()
    record = next((r for r in cfg.setdefault("guards", []) if r["file"] == str(f)), None)
    if not record:
        record = {"tool": e["tool"], "file": str(f), "fmt": e["fmt"], "own": e["own"], "created": created, "rules": []}
        cfg["guards"].append(record)
    f.parent.mkdir(parents=True, exist_ok=True)
    if e["own"]:
        f.write_text(own_text(e["fmt"], e["pairs"]))
        return e["todo"]
    d = _json(f) if f.exists() else {}
    backup(cfg, f)
    added = 0
    for path, items in e.get("sets") or wanted(e["fmt"], e["pairs"]):
        new = _missing(d, path, items)
        if not new:
            continue
        maps = isinstance(new[0], tuple)
        box = _at(d, path, create=True, leaf={} if maps else [])
        if maps:
            box.update(dict(new))
        else:
            box.extend(new)
        record["rules"].append({"path": path, "items": [list(x) if maps else x for x in new]})
        added += len(new)
    f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return added


# OpenCode names a file of the project by its path from the folder it is opened in, so a rule in its global settings would
# also close the file of that name in every other project: its lock rules go in the settings of the project
LOCK_FILE = {"opencode": ".opencode/opencode.json"}
LOCK_FORMATS = ("claude", "antigravity", "map", "array")  # Codex has no rule for one file: read-only, then `rico expect check`


def lock_rules(cfg, fmt):
    """What an AI tool refuses while tests are locked, in its format, as (key path, [items]) pairs: editing them, and the
    commands that would make them writable, delete or replace them (not in Antigravity, whose command rules match a
    beginning, not a file name). The lock itself is refused too. A script that opens the file is stopped by the file
    being read-only, not by a rule."""
    repo, home = Path(cfg["repo"]), DATA / cfg["project"] / "tickets"
    files, own = [], []
    for key, paths in sorted(cfg.get("locks", {}).items()):
        files += [Path(p) for p in paths]
        own += [(home / key).resolve() / "EXPECT.lock", repo / ".rico/tickets" / key / "EXPECT.lock"]
    closed, names = list(dict.fromkeys(files + own)), list(dict.fromkeys(p.name for p in files))
    shell = [f"{c} *{n}*" for n in names for c in ("chmod", "rm", "mv")]
    if fmt == "claude":  # `//…`: an absolute path in Claude Code's rules; the marks of a pattern are taken as they are
        edit = ["Edit(/" + re.sub(r"([\\*?\[\]])", r"\\\1", p.as_posix()) + ")" for p in closed]
        return [(["permissions", "deny"], edit + [f"Bash({c})" for c in shell])]
    if fmt == "antigravity":
        return [(["permissions", "deny"], [f"write_file({p.as_posix()})" for p in closed])]
    inside = [p.relative_to(repo).as_posix() if repo in p.parents else p.as_posix() for p in closed]
    shell += [f"sed -i *{n}*" for n in names]  # Claude Code counts it as an edit, OpenCode as a command
    if fmt == "map":
        return [(["permission", "edit"], [(p, "deny") for p in inside]), (["permission", "bash"], [(c, "deny") for c in shell])]
    if fmt == "array":
        return [(["permissions"], [{"action": "edit", "resource": p, "effect": "deny"} for p in inside]
                 + [{"action": "shell", "resource": c, "effect": "deny"} for c in shell])]
    raise ValueError(fmt)


def sync_locks(cfg):
    """Make the rules of the AI tools follow the locks. Only where the user accepted `rico guard`'s rules, the one that
    asks before an unlock among them. Returns the labels of the tools that hold the locks, and of those that could once
    `rico guard` has run."""
    held, could = [], []
    for h in cfg["harnesses"]:
        g = next((r for r in cfg.get("guards", []) if r["tool"] == h and not r.get("lock_file")), None)
        if not (g or TOOLS[h].get("guard", {}).get("format") in ("claude", "antigravity", "opencode")):
            continue
        if g and g["fmt"] not in LOCK_FORMATS:
            continue
        d = _json(Path(g["file"])) if g and Path(g["file"]).exists() else None
        if not isinstance(d, dict) or any(_missing(d, path, [x for x in items if "rico expect unlock" in str(x)])
                                          for path, items in wanted(g["fmt"], [])):
            could.append(TOOLS[h]["label"])
        elif _write_locks(cfg, h, g):
            held.append(TOOLS[h]["label"])
    return held, could


def _write_locks(cfg, h, g):
    """Write the lock rules of one AI tool, after the user's: they come last, where OpenCode reads the one that wins."""
    r, repo = g, Path(cfg["repo"])
    if h in LOCK_FILE:
        f = repo / LOCK_FILE[h]
        r = next((x for x in cfg["guards"] if x["file"] == str(f)), None)
        if not r and not cfg.get("locks"):
            return True
        if tracked(repo, f) or foreign_link(f.parent):  # a change there would show in git, or in other projects
            return False
        r = r or {"tool": h, "file": str(f), "fmt": g["fmt"], "own": False, "created": not f.exists(), "rules": [], "lock_file": True}
    f = Path(r["file"])
    d = _json(f) if f.exists() else {}
    if not isinstance(d, dict) or f.exists() and not _plain_json(f):
        return False
    before, rules = json.dumps(d), [x for x in r["rules"] if not x.get("locks")]
    for path, want in lock_rules(cfg, r["fmt"]):
        maps = r["fmt"] == "map"
        had = next((x["items"] for x in r["rules"] if x.get("locks") and x["path"] == path), [])
        box = _at(d, path, create=True, leaf={} if maps else [])
        if not isinstance(box, dict if maps else list):
            return False
        if maps:
            for k, v in had:
                if box.get(k) == v:
                    del box[k]
            new = [(k, v) for k, v in want if k not in box]
            box.update(new)
        else:
            box[:] = [x for x in box if x not in had]
            new = [x for x in want if x not in box]
            box.extend(new)
        if new:
            rules.append({"path": path, "items": [list(x) if maps else x for x in new], "locks": True})
        _prune(d, path)
    if json.dumps(d) != before:
        backup(cfg, f)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    r["rules"] = rules
    if r not in cfg["guards"]:
        cfg["guards"].append(r)
    if r.get("lock_file") and r["created"] and not d:  # the last lock is open: the file was Rico's alone
        f.unlink(missing_ok=True)
        cfg["guards"].remove(r)
    return True


def remove(cfg, keep=()):
    """Take back every rule Rico added, and the files that were Rico's alone, except for the AI tools to keep.
    Returns the files touched."""
    touched, kept = [], [r for r in cfg.get("guards", []) if r["tool"] in keep]
    for r in cfg.get("guards", []):
        f = Path(r["file"])
        if r in kept or not f.exists():
            continue
        if r["own"]:
            if OWN_MARK in f.read_text(errors="ignore"):
                f.unlink()
                touched.append(f)
            continue
        d = _json(f)
        if not isinstance(d, dict) or not _plain_json(f):
            continue  # changed by hand since: leave it alone
        backup(cfg, f)
        for rule in r["rules"]:
            box = _at(d, rule["path"])
            if isinstance(box, dict):
                for k, v in rule["items"]:
                    if box.get(k) == v:
                        del box[k]
            elif isinstance(box, list):
                box[:] = [x for x in box if x not in rule["items"]]
            _prune(d, rule["path"])
        if r["fmt"] == "droid" and d.get("permissionRules") == {"version": 1}:  # a record of a tool Rico no longer supports
            del d["permissionRules"]
        if r["created"] and not d:
            f.unlink()
            parent = f.parent  # a folder Rico made for this file alone goes with it
            while parent != HOME and Path(cfg["repo"]) in parent.parents and not parent.is_symlink() and not any(parent.iterdir()):
                parent.rmdir()
                parent = parent.parent
        else:
            f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
        touched.append(f)
    cfg["guards"] = kept
    return touched


def _prune(d, path):
    """Drop the containers a removal left empty, from the deepest up."""
    for depth in range(len(path), 0, -1):
        parent = _at(d, path[:depth - 1]) if depth > 1 else d
        if isinstance(parent, dict) and parent.get(path[depth - 1]) in ({}, []):
            del parent[path[depth - 1]]
        else:
            return
