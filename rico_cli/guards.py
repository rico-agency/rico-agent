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


def lock_rules(cfg):
    """What Claude Code refuses while tests are locked: editing them (its edit tools, `sed`, a redirection), and the
    commands that would make them writable, delete or replace them. The lock itself is refused too. A script that opens
    the file is stopped by the file being read-only, not by a rule."""
    def edit(path):  # `//…`: an absolute path in Claude Code's rules; the marks of a pattern are taken as they are
        return "Edit(/" + re.sub(r"([\\*?\[\]])", r"\\\1", Path(path).as_posix()) + ")"
    out, home = [], DATA / cfg["project"] / "tickets"
    for key, files in sorted(cfg.get("locks", {}).items()):
        for f in files:
            out += [edit(f)] + [f"Bash({c} *{Path(f).name}*)" for c in ("chmod", "rm", "mv")]
        out += [edit((home / key).resolve() / "EXPECT.lock"), edit(Path(cfg["repo"]) / ".rico/tickets" / key / "EXPECT.lock")]
    return list(dict.fromkeys(out))


def sync_locks(cfg):
    """Make Claude Code's rules follow the locks. Only where the user accepted `rico guard`'s rules, the one that asks
    before an unlock among them. Returns True when Claude Code holds the locks, None when the project does not use it."""
    if "claude" not in cfg["harnesses"]:
        return None
    r = next((r for r in cfg.get("guards", []) if r["tool"] == "claude"), None)
    f = Path(r["file"]) if r else None
    d = _json(f) if f and f.exists() else None
    if not isinstance(d, dict) or not _plain_json(f) or "Bash(rico expect unlock)" not in (_at(d, ["permissions", "ask"]) or []):
        return False
    path, want = ["permissions", "deny"], lock_rules(cfg)
    ours = next((x for x in r["rules"] if x.get("locks")), None)
    had = ours["items"] if ours else []
    box = _at(d, path)
    if box is not None and not isinstance(box, list):
        return False
    users = [x for x in box or [] if x not in had]
    new = [x for x in want if x not in users]
    if users + new != (box or []):
        backup(cfg, f)
        if users + new:
            _at(d, path, create=True, leaf=[])[:] = users + new
        else:
            d["permissions"]["deny"] = []
            _prune(d, path)
        f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    r["rules"] = [x for x in r["rules"] if not x.get("locks")] + ([{"path": path, "items": new, "locks": True}] if new else [])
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
