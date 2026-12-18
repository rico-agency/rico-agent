"""Code host, ticket tool and design tool: finding and adding their MCP servers."""
import json
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from .core import DATA, HARNESSES, INTEGRATIONS, LABELS, TOOLS, tpath
from .ui import ask, choose, confirm, say
from .config import save_cfg


def _json(path):
    """The content of a JSON settings file, or None when it cannot be read. Never raises: a file of the user that is
    not strict JSON must not stop a command."""
    try:
        text = path.read_text()
    except (OSError, ValueError):  # ValueError: not a text file in UTF-8
        return None
    try:
        return json.loads(text)
    except ValueError:
        pass
    # the settings files of several AI tools take comments and a comma after the last item: read them without both
    loose = re.sub(r",(\s*[}\]])", r"\1", re.sub(r"^\s*//.*$", "", text, flags=re.M))
    try:
        return json.loads(loose)
    except ValueError:
        return None  # not a file Rico can read: the caller goes on without it, and never writes into it


def _servers(d):  # also accepts httpUrl (Gemini CLI, Qwen Code)
    """Flatten {name: spec} where spec has url or command (one nested level allowed)."""
    out = {}
    for k, v in (d or {}).items():
        if isinstance(v, dict) and any(x in v for x in ("url", "serverUrl", "httpUrl", "command")):
            out[k] = v
        elif isinstance(v, dict):
            out.update({kk: vv for kk, vv in v.items() if isinstance(vv, dict) and any(x in vv for x in ("url", "serverUrl", "httpUrl", "command"))})
    return out


def mcp_files(h, repo):
    return [tpath(f, repo) for f in TOOLS[h].get("mcp", {}).get("files", [])]


def mcp_target(h):
    """Where an MCP is added: the tool's user config (the first one that exists, else the first listed)."""
    files = [tpath(f) for f in TOOLS[h]["mcp"]["files"] if f.startswith("~/")] or mcp_files(h, Path("."))
    return next((f for f in files if f.exists()), files[0])


def existing_mcps(repo):
    """[(tool, name, normalized spec, file)] for every MCP already configured in any AI tool."""
    found = []
    for h in HARNESSES:
        m = TOOLS[h].get("mcp") or {}
        for f in mcp_files(h, repo):
            if m.get("toml"):
                try:
                    import tomllib
                    servers = tomllib.loads(f.read_text()).get(m["key"], {})
                except Exception:
                    continue
                if isinstance(servers, list):  # [[mcp_servers]] with a name (Mistral Vibe)
                    servers = {x.get("name", "?"): x for x in servers if isinstance(x, dict)}
            elif m.get("yaml"):
                servers = _yaml_children(f, m["key"])
            else:
                d = _json(f)
                if not d or not isinstance(d, dict):
                    continue
                servers = _servers(d.get(m["key"]))
                if h == "claude":
                    projects = d.get("projects")
                    here = projects.get(str(repo)) if isinstance(projects, dict) else None
                    servers.update(_servers(here.get("mcpServers") if isinstance(here, dict) else None))
            for name, spec in servers.items():
                found.append((h, name, normalize(spec), f))
    return found


def _yaml_children(path, key):
    """{name: {field: value}} for the two levels under a top-level key of a simple YAML file (Goose extensions)."""
    out, inside, name = {}, False, None
    try:
        lines = path.read_text().splitlines()
    except OSError:
        return out
    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        if indent == 0:
            inside = line.rstrip() == f"{key}:"
        elif inside and indent == 2 and line.rstrip().endswith(":"):
            name = line.strip()[:-1]
            out[name] = {}
        elif inside and indent == 4 and name and ":" in line:
            k, v = line.strip().split(":", 1)
            out[name][k] = v.strip().strip("\"'")
    return {n: v for n, v in out.items() if v.get("uri") or v.get("cmd")}


def normalize(spec):
    url = spec.get("url") or spec.get("serverUrl") or spec.get("httpUrl") or spec.get("uri")
    if url:
        return {"url": url}
    if spec.get("cmd"):
        return {"command": [spec["cmd"]], "env": {}}
    cmd = spec.get("command")
    cmd = cmd if isinstance(cmd, list) else [cmd] + list(spec.get("args", []))
    return {"command": cmd, "env": spec.get("environment") or spec.get("env") or {}}


def backup(f):
    if f.exists():
        shutil.copy2(f, f.with_name(f.name + time.strftime(".rico-backup-%Y%m%d%H%M%S")))


def add_mcp(h, name, spec):
    """Add one MCP entry to an AI tool's user config, after a backup. Returns a message."""
    url, cmd, env = spec.get("url"), spec.get("command"), spec.get("env", {})
    if h == "claude" and shutil.which("claude"):
        args = ["claude", "mcp", "add", "--scope", "user"]
        args += ["--transport", "http", name, url] if url else [*sum([["-e", f"{k}={v}"] for k, v in env.items()], []), name, "--", *cmd]
        return "ok" if subprocess.run(args).returncode == 0 else "failed"
    m = TOOLS[h]["mcp"]
    f = mcp_target(h)
    if m.get("add") is False:
        return f"Rico does not write {f.name}: add it by hand"
    if m.get("toml") == "array":
        backup(f)
        block = f'\n[[mcp_servers]]\nname = "{name}"\n' + (f'transport = "streamable-http"\nurl = "{url}"\n' if url else
                f'transport = "stdio"\ncommand = "{cmd[0]}"\nargs = {json.dumps(cmd[1:])}\n')
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a") as fh:
            fh.write(block)
        return "ok"
    if m.get("yaml"):
        body = ([f"    type: streamable_http", f"    name: {name}", "    enabled: true", f'    uri: "{url}"'] if url else
                ["    type: stdio", f"    name: {name}", "    enabled: true", f"    cmd: {cmd[0]}", f"    args: {json.dumps(cmd[1:])}"])
        lines = f.read_text().splitlines() if f.exists() else []
        backup(f)
        if "extensions:" in lines:
            i = lines.index("extensions:") + 1
            lines[i:i] = [f"  {name}:"] + body
        else:
            lines += ["extensions:", f"  {name}:"] + body
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text("\n".join(lines) + "\n")
        return "ok"
    if m.get("toml"):
        backup(f)
        block = f'\n[mcp_servers.{name}]\n' + (f'url = "{url}"\n' if url else
                f'command = "{cmd[0]}"\nargs = {json.dumps(cmd[1:])}\n' + (f"env = {{ {', '.join(f'{k} = {json.dumps(v)}' for k, v in env.items())} }}\n" if env else ""))
        f.parent.mkdir(parents=True, exist_ok=True)
        with f.open("a") as fh:
            fh.write(block)
        return "ok"
    d = _json(f) if f.exists() else {}
    if d is None:
        return f"{f} could not be read: add it by hand"
    if f.exists():
        try:
            json.loads(f.read_text())
        except ValueError:  # comments: rewriting the file would lose them
            return f"{f} has comments Rico would lose: add it by hand"
    backup(f)
    if url:
        entry = {k: (url if v == "$URL" else v) for k, v in m["remote"].items()}
    elif m.get("local") == "list":
        entry = {"type": "local", "command": cmd, "environment": env}
    else:
        entry = {"command": cmd[0], "args": cmd[1:], "env": env}
    d.setdefault(m["key"], {})[name] = entry
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n")
    return "ok"


def remote_host(repo):
    r = subprocess.run(["git", "-C", str(repo), "remote", "get-url", "origin"], capture_output=True, text=True)
    url = r.stdout.lower()
    return next((k for k, v in INTEGRATIONS["code"].items() if v.get("remote", "§") in url), "none")


def pick(kind, question, default):
    keys = choose(question, [(k, v["label"]) for k, v in INTEGRATIONS[kind].items()], [default], multi=False)
    return keys[0] if keys else default


def offer_mcp(cfg, name, spec, have):
    """Add an MCP to the chosen AI tools that do not have it yet, each on approval. Returns True if at least one has it."""
    have = list(have)
    for h in cfg["harnesses"]:
        if h in have or "mcp" not in TOOLS[h]:
            continue
        where = "claude mcp add" if h == "claude" and shutil.which("claude") else str(mcp_target(h))
        if confirm(f"  Add the MCP {name} to {LABELS[h]} ({where}, backup first)?", False):
            res = add_mcp(h, name, spec)
            say(f"    {res}")
            if res == "ok":
                have.append(h)
    return any(h in have for h in cfg["harnesses"])


def access_ready(way):
    if "cli" in way and not (shutil.which(way["cli"]) and not subprocess.run(way.get("check", [way["cli"], "--version"]), capture_output=True).returncode):
        return False
    return not ("token" in way and not os.environ.get(way["token"]))


def describe(way):
    parts = []
    if "cli" in way:
        parts.append(f"CLI `{way['cli']}`" + (f" (`{way['install']}`" + (f", then `{way['login']}`" if way.get("login") else "") + ")" if way.get("install") else ""))
    if "api" in way:
        parts.append(f"API {way['api']}")
    if "token" in way:
        parts.append(f"token in `${way['token']}` (shell profile or keychain, never in .rico)")
    return " + ".join(parts)


def setup_access(info):
    """Last resort: only inform about the possible ways (CLI, API token…); nothing is installed."""
    ways = info.get("access", [])
    ready = [w for w in ways if access_ready(w)]
    for w in ways:
        say(f"  {'✓' if w in ready else '○'} {describe(w)}")
    if not ways:
        say("  No known direct access for this tool.")
    if not ready:
        say("  You can go through one of these ways yourself. Once it is set up, tell Rico: `rico connect`.")
    return {"ways": ways, "using": ready[0] if ready else None, "ready": bool(ready)}


def ask_other(kind):
    """A tool missing from the catalog: the user names it and says how it is reached."""
    label = ask(f"  Name of the tool ({kind})", "")
    if not label:
        return None
    say("  How can agents reach it? Fill what applies, Enter to skip.")
    mcp = ask("  MCP name already configured", "")
    cli = ask("  CLI command", "")
    api = ask("  API base URL", "")
    token = ask("  Environment variable holding the token", "")
    way = {k: v for k, v in (("cli", cli), ("api", api), ("token", token)) if v}
    return {"label": label, "keywords": [label.lower()] + ([mcp.lower()] if mcp else []), "access": [way] if way else []}


def connect_one(cfg, kind, key):
    if key == "none":
        return {"tool": key}
    info = INTEGRATIONS[kind][key]
    if key == "other":
        info = ask_other(kind) or cfg.get("integrations", {}).get(kind, {}).get("custom")
        if not info:
            return {"tool": "none"}
    repo = Path(cfg["repo"])
    say(f"\n  {info['label']}")
    matches = [m for m in existing_mcps(repo) if any(w in (m[1] + json.dumps(m[2])).lower() for w in info.get("keywords", []))]
    # 1. existing MCP
    names = list(dict.fromkeys(m[1] for m in matches))
    for name in names:
        tools = [m[0] for m in matches if m[1] == name]
        say(f"  MCP found: {name} ({', '.join(LABELS[h] for h in tools)})")
        if confirm(f"  Use the existing MCP {name}?"):
            spec = next(m[2] for m in matches if m[1] == name)
            ready = offer_mcp(cfg, name, spec, tools)
            return {"tool": key, "via": "mcp", "name": name, "ready": ready, **({"custom": info} if key == "other" else {})}
    # 2. official MCP of the tool
    if "mcp" in info:
        m = info["mcp"]
        say(("  No MCP found. " if not names else "  ") + f"Official MCP: {m['name']} ({m['url']})")
        if confirm(f"  Use the official MCP {m['name']}?"):
            ready = offer_mcp(cfg, m["name"], {"url": m["url"]}, [])
            say("  Then sign in once from the AI tool (OAuth)." if ready else "  Not added: once you add it, tell Rico: `rico connect`.")
            return {"tool": key, "via": "mcp", "name": m["name"], "ready": ready}
    # 3. direct access (CLI or API token)
    say("  Direct access:")
    rec = {"tool": key, "via": "access", **setup_access(info)}
    if key == "other":
        rec["custom"] = info
    return rec


def write_integrations(cfg):
    home = DATA / cfg["project"]
    lines = [f"# Integrations — {cfg['project']}", "",
             "Generated by `rico connect`. Agents use these tools, GET-only unless a skill step validated by the user says otherwise.", ""]
    for kind, title in (("code", "Code host"), ("tickets", "Tickets"), ("design", "Design")):
        rec = cfg["integrations"].get(kind, {"tool": "none"})
        info = rec.get("custom") or INTEGRATIONS[kind].get(rec["tool"], {})
        if rec.get("via") == "mcp":
            how = f"MCP `{rec['name']}`"
        elif rec.get("via") == "access":
            how = describe(rec["using"]) if rec.get("using") else " or ".join(describe(w) for w in rec.get("ways", [])) or "none"
        else:
            how = "none: ask the user"
        extra = f" · key format `{info['key']}`" if "key" in info else ""
        if rec.get("ready") is False:
            extra += " · NOT SET UP YET: ask the user, do not try to install it"
        lines.append(f"- **{title}**: {info.get('label', rec['tool'])} — {how}{extra}")
    lines += ["", "Git itself (branch, commit, push) always uses the local `git`."]
    (home / "INTEGRATIONS.md").write_text("\n".join(lines) + "\n")


def connect(cfg):
    say("\n── Integrations")
    say("  Order: MCP already installed → official MCP of the tool → direct access (CLI or token, information only). Nothing is added without your yes.")
    cur = {k: (v if isinstance(v, str) else v.get("tool")) for k, v in cfg.get("integrations", {}).items()}
    choice = {
        "code": pick("code", "Code host (PR/MR)?", cur.get("code") or remote_host(Path(cfg["repo"]))),
        "tickets": pick("tickets", "Ticket tool?", cur.get("tickets", "none")),
        "design": pick("design", "Design platform?", cur.get("design", "none")),
    }
    cfg["integrations"] = {k: connect_one(cfg, k, v) for k, v in choice.items()}
    write_integrations(cfg)
    save_cfg(cfg)
    say(f"\n  Saved: {DATA / cfg['project'] / 'INTEGRATIONS.md'}")
