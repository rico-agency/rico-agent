"""Reading the neutral sources: agents, skills and commands."""
import re


def parse(path):
    text = path.read_text()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        if ":" not in line:
            continue
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("[") and v.endswith("]"):
            v = [x.strip() for x in v[1:-1].split(",") if x.strip()]
        elif v in ("true", "false"):
            v = v == "true"
        elif len(v) >= 2 and v[0] == v[-1] == '"':
            v = v[1:-1].replace('\\"', '"')
        meta[k.strip()] = v
    return meta, text[m.end():]


def q(s):
    return '"' + str(s).replace("\\", "\\\\").replace('"', '\\"') + '"'


def sources(root):
    agents = {p.stem: parse(p) for p in sorted((root / "agents").glob("*.md"))} if (root / "agents").exists() else {}
    skills = sorted(p.parent for p in (root / "skills").glob("*/SKILL.md")) if (root / "skills").exists() else []
    commands = {p.stem: parse(p) for p in sorted((root / "commands").glob("*.md"))} if (root / "commands").exists() else {}
    return agents, skills, commands
