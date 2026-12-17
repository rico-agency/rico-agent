#!/usr/bin/env python3
"""Tests of the rico CLI. Standard library only; everything runs in a throwaway HOME.

    python3 tests/test_rico.py          # all tests
    python3 tests/test_rico.py -k mcp   # those whose name contains "mcp"
"""
import importlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.dont_write_bytecode = True  # the tests import rico_cli: leave no cache files in the sources

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
RICO = ROOT / "rico"
TOOLS = json.loads((ROOT / "config/tools.json").read_text())
# answers to `rico init`, in order: language, way of working, project name, [spec folder in sdd], AI tools; then defaults
AGENTIC = "en\n1\n\n{tools}\n"
SDD = "en\n2\n\n{specs}\n{tools}\n"


def frontmatter(path):
    text = path.read_text()
    m = re.match(r"\A---\n(.*?)\n---\n", text, re.S)
    return m.group(1) if m else None


class Sandbox(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="rico-test-")).resolve()
        self.home = self.tmp / "h"
        self.repo = self.home / "repo"
        self.repo.mkdir(parents=True)
        self.git("init", "-q")
        self.data = self.home / ".rico"
        self.dist = self.data / "repo" / "dist"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def git(self, *args):
        env = dict(os.environ, HOME=str(self.home), GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
        return subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              capture_output=True, text=True, env=env).stdout

    def rico(self, *args, stdin="", cwd=None):
        env = dict(os.environ, HOME=str(self.home), RICO_HOME=str(self.data))
        r = subprocess.run([sys.executable, "-B", str(RICO), *args], input=stdin, capture_output=True, text=True,
                           env=env, cwd=str(cwd or self.repo))
        out = r.stdout + r.stderr
        self.assertNotIn("Traceback", out, out[-2000:])
        return out

    def init(self, answers=AGENTIC, tools="all", specs=""):
        out = self.rico("init", str(self.repo), stdin=answers.format(tools=tools, specs=specs))
        self.assertNotIn("skipped", out)
        return out

    def cfg(self):
        return json.loads((self.data / "repo" / "rico.json").read_text())

    def links(self):
        return [Path(p) for p in self.cfg()["installed"]]

    def built(self, pattern):
        return sorted(self.dist.glob(pattern))


class Install(Sandbox):
    def test_yes_mode_installs_and_leaves_git_clean(self):
        out = self.rico("init", str(self.repo), "--yes")
        self.assertNotIn("skipped", out)
        self.assertTrue((self.repo / ".rico").is_symlink())
        self.assertEqual(self.git("status", "--short"), "")

    def test_all_tools_every_link_resolves_inside_rico(self):
        self.init()
        links = self.links()
        self.assertGreater(len(links), 300)
        for p in links:
            self.assertTrue(p.is_symlink(), p)
            self.assertTrue(p.exists(), f"dead link {p}")
            self.assertTrue(str(p.resolve()).startswith(str(self.data.resolve())), p)
        self.assertEqual(self.git("status", "--short"), "")

    def test_every_tool_gets_something(self):
        self.init()
        installed = "\n".join(self.cfg()["installed"])
        for h, t in TOOLS.items():
            where = [d for d in ((t.get("agents") or {}).get("project"), (t.get("skills") or {}).get("project")) if d]
            self.assertTrue(any(f"/{d}/" in installed for d in where), f"nothing installed for {h}")

    def test_built_files_are_well_formed(self):
        self.init()
        mds = [p for p in self.built("**/*.md") if "/agents/" in str(p) or p.name == "SKILL.md"]
        self.assertGreater(len(mds), 100)
        for p in mds:
            fm = frontmatter(p)
            self.assertIsNotNone(fm, f"no frontmatter: {p}")
            self.assertRegex(fm, r"(?m)^description: \"", f"description not quoted: {p}")
            for line in fm.splitlines():
                self.assertRegex(line, r"^(\s+\S.*|[A-Za-z_][\w-]*:( .*)?|- .*)$", f"{p}: {line!r}")
        for p in self.built("**/*.toml"):
            tomllib.loads(p.read_text())

    def test_exclude_block_is_single_and_link_by_link(self):
        self.init(tools="2")
        text = (self.repo / ".git/info/exclude").read_text()
        self.assertEqual(text.count("# Rico"), 1)
        block = text.split("# Rico", 1)[1].split()
        self.assertIn("/.rico", block)
        self.assertNotIn("/.claude/", block)
        self.assertIn("/CLAUDE.local.md", block)  # the entry file, hidden like the links
        self.assertTrue(all("rico" in line for line in block if line != "/CLAUDE.local.md"), block)

    def test_update_is_idempotent(self):
        self.init(tools="2")
        before = self.links()
        self.assertIn("0 new links, 0 dead links", self.rico("update"))
        self.assertEqual(before, self.links())

    def test_second_init_keeps_choices_and_warns_nothing(self):
        self.init(tools="2")
        out = self.rico("init", str(self.repo), "--yes")
        self.assertNotIn("skipped", out)
        self.assertNotIn("hook not installed", out)
        self.assertEqual(self.cfg()["harnesses"], ["claude"])

    def test_versioned_tool_folder_is_respected(self):
        mine = self.repo / ".claude/agents/mine.md"
        mine.parent.mkdir(parents=True)
        mine.write_text("mine\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "user files")
        self.init(tools="2")
        self.assertEqual(self.git("status", "--short"), "")
        (self.repo / ".claude/agents/new.md").write_text("new\n")
        self.assertIn(".claude/agents/new.md", self.git("status", "--short"))  # the user's own files stay visible
        (self.repo / ".claude/agents/new.md").unlink()
        self.rico("uninstall", "repo")
        self.assertEqual(mine.read_text(), "mine\n")
        self.assertFalse((self.repo / ".rico").exists())
        self.assertFalse([p for p in (self.repo / ".claude").rglob("*") if p.is_symlink()])
        self.assertNotIn("# Rico", (self.repo / ".git/info/exclude").read_text())
        self.assertEqual(self.git("status", "--short"), "")

    def test_existing_user_file_is_never_overwritten(self):
        theirs = self.repo / ".claude/agents/rico-dev.md"
        theirs.parent.mkdir(parents=True)
        theirs.write_text("theirs\n")
        out = self.rico("init", str(self.repo), stdin=AGENTIC.format(tools="2"))
        self.assertIn("skipped", out)
        self.assertEqual(theirs.read_text(), "theirs\n")


class Entry(Sandbox):
    def test_entry_file_is_written_hidden_and_removed(self):
        self.init(tools="1,2")
        for name in ("CLAUDE.local.md", "AGENTS.md"):
            f = self.repo / name
            self.assertTrue(f.is_file() and not f.is_symlink(), name)
            self.assertIn(".rico/PROJECT.md", f.read_text())
            self.assertIn("/rico-build", f.read_text())
        self.assertEqual(self.git("status", "--short"), "")
        self.assertIn("0 new links", self.rico("update"))
        self.rico("uninstall", "repo")
        self.assertFalse((self.repo / "CLAUDE.local.md").exists())
        self.assertFalse((self.repo / "AGENTS.md").exists())
        self.assertNotIn("# Rico", (self.repo / ".git/info/exclude").read_text())
        self.assertNotIn("AGENTS.md", (self.repo / ".git/info/exclude").read_text())

    def test_existing_entry_file_is_left_alone(self):
        mine = self.repo / "AGENTS.md"
        mine.write_text("# My rules\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "rules")
        out = self.init(tools="1")
        self.assertIn("AGENTS.md already exists", out)
        self.assertEqual(mine.read_text(), "# My rules\n")
        self.assertNotIn("/AGENTS.md", (self.repo / ".git/info/exclude").read_text())
        self.assertNotIn("already exists", self.rico("update"))  # said once
        self.rico("uninstall", "repo")
        self.assertEqual(mine.read_text(), "# My rules\n")

    def test_entry_file_follows_the_tools_and_the_way_of_working(self):
        self.init(tools="2")
        self.assertFalse((self.repo / "AGENTS.md").exists())  # Claude Code only: no AGENTS.md
        self.assertIn("/rico-quick", (self.repo / "CLAUDE.local.md").read_text())
        self.rico("mode", "sdd", stdin="\n")
        self.assertIn("/rico-spec", (self.repo / "CLAUDE.local.md").read_text())
        self.assertEqual(self.git("status", "--short"), "")


class Names(Sandbox):
    def test_everything_is_prefixed_by_default(self):
        self.init(tools="2")
        for p in self.links():
            if p.name != ".rico":
                self.assertTrue(p.name.startswith("rico-"), p)
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        for name in ("plan", "do", "build", "review", "spec", "refinement", "epics", "discover", "design", "status", "quick"):
            self.assertNotRegex(text, rf"(?<![\w-])/{name}\b(?!/)", f"unprefixed /{name}")
        for agent in ("analyst", "reviewer", "po", "pm", "designer"):
            self.assertNotIn(f"`{agent}`", text)

    def test_prefix_can_be_removed_then_put_back(self):
        self.init(tools="2")
        cfg_path = self.data / "repo" / "rico.json"
        cfg = self.cfg()
        cfg["prefix"] = ""
        cfg_path.write_text(json.dumps(cfg))
        self.rico("update")
        self.assertTrue(any(p.name == "reviewer.md" for p in self.links()))
        # `rico-init` keeps its own name: only names that do not start with "rico" get the prefix
        self.assertFalse([p.name for p in self.links() if p.name.startswith("rico-") and not p.name.startswith("rico-init")])
        cfg = self.cfg()
        cfg["prefix"] = "rico-"
        cfg_path.write_text(json.dumps(cfg))
        self.rico("update")
        self.assertFalse(any(p.name == "reviewer.md" for p in self.links()))
        self.assertFalse([p for p in (self.repo / ".claude").rglob("*") if p.is_symlink() and not p.exists()])
        self.assertNotIn("/reviewer.md", (self.repo / ".git/info/exclude").read_text().replace("rico-reviewer.md", ""))

    def test_commands_point_to_something_that_exists(self):
        agents = {p.stem for p in (ROOT / "src/agents").glob("*.md")}
        skills = {p.name for p in (ROOT / "src/skills").iterdir() if (p / "SKILL.md").exists()}
        for p in (ROOT / "src/commands").glob("*.md"):
            fm = frontmatter(p)
            target = re.search(r"(?m)^(skill|agent): (\S+)", fm)
            self.assertIsNotNone(target, p)
            self.assertIn(target.group(2), skills if target.group(1) == "skill" else agents, p)

    def test_sources_have_the_neutral_frontmatter(self):
        for p in (ROOT / "src/agents").glob("*.md"):
            fm = frontmatter(p)
            for key in ("name", "description", "tier", "readonly"):
                self.assertRegex(fm, rf"(?m)^{key}: ", f"{p}: {key}")
            self.assertRegex(fm, rf"(?m)^name: {p.stem}$")
        for p in (ROOT / "src/skills").glob("*/SKILL.md"):
            self.assertRegex(frontmatter(p), rf"(?m)^name: {p.parent.name}$")


class Modes(Sandbox):
    def test_agentic_has_no_spec_command(self):
        self.init(tools="2")
        self.assertFalse(self.built("claude/skills/rico-spec"))
        self.assertNotIn("Workflow mode", self.built("claude/agents/rico-dev.md")[0].read_text())

    def test_sdd_puts_specs_in_the_repository(self):
        self.init(SDD, tools="2")
        self.assertEqual(self.cfg()["specs"], "docs/specs")
        text = "\n".join(p.read_text() for p in self.built("claude/**/*.md"))
        self.assertIn("docs/specs/<feature>/SPEC.md", text)
        self.assertNotIn(".rico/specs", text)
        self.assertTrue(self.built("claude/skills/rico-spec/SKILL.md"))
        self.assertEqual(self.git("status", "--short"), "")

    def test_sdd_spec_folder_can_be_chosen_or_kept_outside_git(self):
        self.init(SDD, tools="2", specs="product/specs")
        self.assertIn("product/specs/INDEX.md", self.built("claude/skills/rico-spec/SKILL.md")[0].read_text())
        self.rico("mode", "sdd", stdin="-\n")
        text = self.built("claude/skills/rico-spec/SKILL.md")[0].read_text()
        self.assertIn(".rico/specs/INDEX.md", text)
        self.assertNotIn("product/specs", text)
        self.rico("mode", "sdd", stdin="../outside\n")
        self.assertEqual(self.cfg()["specs"], "docs/specs")

    def test_switching_modes_adds_and_removes_links(self):
        self.init(tools="2")
        n = len(self.links())
        self.rico("mode", "sdd", stdin="\n")
        self.assertGreater(len(self.links()), n)
        self.assertTrue((self.repo / ".claude/skills/rico-spec").exists())
        self.rico("mode", "agentic")
        self.assertEqual(len(self.links()), n)
        self.assertFalse((self.repo / ".claude/skills/rico-spec").is_symlink())

    def test_status_is_installed_in_both_modes_and_runs_no_agent(self):
        self.init(tools="2")
        skill = self.repo / ".claude/skills/rico-status/SKILL.md"
        self.assertTrue(skill.exists())
        self.assertIn("no agent", skill.read_text())
        self.rico("mode", "sdd", stdin="\n")
        self.assertIn("docs/specs/INDEX.md", skill.read_text())

    def test_sdd_agents_write_all_the_code(self):
        self.init(tools="2")
        assistant = self.repo / ".claude/agents/rico-dev-assistant.md"
        self.assertTrue(assistant.exists())
        self.rico("mode", "sdd", stdin="\n")
        self.assertFalse(assistant.is_symlink())  # no guided coding in Spec Driven Development
        self.assertIn("agents write all the code", (self.repo / ".claude/skills/rico-do/SKILL.md").read_text())
        self.assertTrue((self.repo / ".claude/agents/rico-dev.md").exists())
        self.rico("mode", "agentic")
        self.assertTrue(assistant.exists())

    def test_french_adds_the_language_note(self):
        self.rico("init", str(self.repo), stdin="fr\n1\n\n2\n")
        self.assertIn("in French", self.built("claude/agents/rico-dev.md")[0].read_text())


class Agents(Sandbox):
    def test_claude_read_only_agents_keep_their_mcp_tools(self):
        self.init(tools="2")
        for name, locked in (("reviewer", True), ("retro", True), ("analyst", False), ("designer", False), ("dev", False)):
            fm = frontmatter(self.built(f"claude/agents/rico-{name}.md")[0])
            self.assertNotRegex(fm, r"(?m)^tools:", name)  # an allow-list would cut the MCP tools
            self.assertEqual("disallowedTools: Write, Edit, NotebookEdit" in fm, locked, name)

    def test_every_agent_has_a_badge_and_a_color(self):
        colors = {"red", "blue", "green", "yellow", "purple", "orange", "pink", "cyan"}
        for p in (ROOT / "src/agents").glob("*.md"):
            fm = frontmatter(p)
            self.assertRegex(fm, r"(?m)^icon: \S+$", p)
            self.assertIn(re.search(r"(?m)^color: (\S+)$", fm).group(1), colors, p)
        self.init(tools="1,2")
        claude = self.built("claude/agents/rico-analyst.md")[0].read_text()
        self.assertIn("\ncolor: yellow\n", claude)
        self.assertIn("🐧🔍 rico-analyst", claude)
        self.assertRegex(frontmatter(self.built("opencode/agents/rico-analyst.md")[0]), r'color: "#[0-9a-f]{6}"')
        skill = self.built("claude/skills/rico-build/SKILL.md")[0].read_text()
        for name in ("rico-dev", "rico-reviewer", "rico-pm"):
            self.assertRegex(skill, rf"`🐧\S+ {name}`")

    def test_opencode_write_permissions_follow_the_sources(self):
        self.init(tools="1")
        fm = frontmatter(self.built("opencode/agents/rico-po.md")[0])
        self.assertIn('resource: "*"', fm)
        self.assertIn('resource: ".rico/discovery/**"', fm)
        self.assertNotIn("permissions:", frontmatter(self.built("opencode/agents/rico-dev.md")[0]))

    def test_project_agent_is_built_for_every_chosen_tool(self):
        self.init(tools="2,5,7")
        (self.data / "repo/agents").mkdir(exist_ok=True)
        (self.data / "repo/agents/dev-front.md").write_text(
            '---\nname: dev-front\ndescription: "Front-end code agent."\ntier: standard\nreadonly: false\n---\n\nYou code the front.\n')
        self.rico("update")
        for d in (".claude/agents", ".cursor/agents", ".gemini/agents"):
            self.assertTrue((self.repo / d / "rico-dev-front.md").exists(), d)

    def test_new_generic_agent_reaches_an_existing_install(self):
        self.init(tools="2")
        path = self.data / "repo" / "rico.json"
        cfg = self.cfg()
        cfg.pop("known_agents")
        cfg["generic_agents"] = [a for a in cfg["generic_agents"] if a not in ("pm", "designer", "retro")]
        path.write_text(json.dumps(cfg))
        out = self.rico("update")
        self.assertIn("new agent: pm", out)
        self.assertIn("new agent: designer", out)
        self.assertNotIn("new agent: retro", out)  # known before, removed by the user: stays removed
        self.assertNotIn("new agent", self.rico("update"))

    def test_extension_files_are_created_and_read(self):
        self.init(tools="2")
        self.rico("extend", "reviewer")
        self.assertTrue((self.data / "repo/extensions/agents/reviewer.md").exists())
        self.assertIn(".rico/extensions/agents/reviewer.md", self.built("claude/agents/rico-reviewer.md")[0].read_text())


class Mcp(Sandbox):
    def load(self):
        os.environ.update(HOME=str(self.home), RICO_HOME=str(self.data))
        for name in [n for n in sys.modules if n == "rico_cli" or n.startswith("rico_cli.")]:
            del sys.modules[name]  # paths are read at import: load the package again under this HOME
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        return importlib.import_module("rico_cli.integrations")

    def setUp(self):
        super().setUp()
        self._env = {k: os.environ.get(k) for k in ("HOME", "RICO_HOME")}
        for rel, text in {
            ".config/goose/config.yaml": 'GOOSE_MODEL: x\nextensions:\n  jira:\n    type: streamable_http\n    uri: "https://a/mcp"\nother: 1\n',
            ".config/kilo/kilo.jsonc": '// mine\n{"mcp": {"gitlab": {"type": "remote", "url": "https://gl/mcp"}}}\n',
            ".config/zed/settings.json": '{"theme": "x", "context_servers": {"figma": {"url": "https://f/mcp"}}}\n',
            ".vibe/config.toml": 'x = 1\n[[mcp_servers]]\nname = "linear"\ntransport = "streamable-http"\nurl = "https://l/mcp"\n',
            ".config/crush/crush.json": '{"mcp": {"notion": {"type": "http", "url": "https://n/mcp"}}}\n',
        }.items():
            p = self.home / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(text)
        self.m = self.load()

    def tearDown(self):
        for k, v in self._env.items():
            os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v)
        super().tearDown()

    def found(self):
        return {(h, n) for h, n, _, _ in self.m.existing_mcps(self.repo)}

    def test_existing_servers_are_found(self):
        self.assertEqual(self.found(), {("goose", "jira"), ("kilo", "gitlab"), ("zed", "figma"), ("vibe", "linear"), ("crush", "notion")})

    def test_add_writes_a_valid_file_with_a_backup(self):
        for h, rel in (("goose", ".config/goose/config.yaml"), ("vibe", ".vibe/config.toml"), ("zed", ".config/zed/settings.json")):
            self.assertEqual(self.m.add_mcp(h, "demo", {"url": "https://d/mcp"}), "ok", h)
            self.assertIn((h, "demo"), self.found())
            self.assertTrue(list((self.home / rel).parent.glob("*.rico-backup-*")), h)
        tomllib.loads((self.home / ".vibe/config.toml").read_text())
        self.assertEqual(json.loads((self.home / ".config/zed/settings.json").read_text())["theme"], "x")
        self.assertIn("other: 1", (self.home / ".config/goose/config.yaml").read_text())

    def test_commented_or_unknown_formats_are_left_alone(self):
        before = (self.home / ".config/kilo/kilo.jsonc").read_text()
        self.assertNotEqual(self.m.add_mcp("kilo", "demo", {"url": "https://d/mcp"}), "ok")
        self.assertEqual((self.home / ".config/kilo/kilo.jsonc").read_text(), before)
        self.assertNotEqual(self.m.add_mcp("crush", "demo", {"url": "https://d/mcp"}), "ok")

    def test_every_remote_template_carries_the_url(self):
        for h, t in TOOLS.items():
            remote = (t.get("mcp") or {}).get("remote")
            if remote:
                self.assertIn("$URL", remote.values(), h)


class Cli(Sandbox):
    def run_raw(self, *args):
        env = dict(os.environ, HOME=str(self.home), RICO_HOME=str(self.data))
        return subprocess.run([sys.executable, "-B", str(RICO), *args], input="", capture_output=True, text=True, env=env, cwd=str(self.tmp))

    def test_version_and_help(self):
        self.assertRegex(self.run_raw("--version").stdout, r"^rico \d+\.\d+\.\d+\n$")
        self.assertIn(self.run_raw("--version").stdout.split()[1], (ROOT / "CHANGELOG.md").read_text())
        self.assertIn("rico init", self.run_raw("--help").stdout)

    def test_bad_input_gives_a_message_never_a_traceback(self):
        for args in (["nope"], ["uninstall"], ["uninstall", "ghost"], ["link"], ["link", "x"], ["set"], ["set", "a", "b", "c", "d"],
                     ["extend"], ["update"], ["update", "ghost"], ["mode", "sdd"], ["connect", "ghost"], ["init", str(self.tmp)]):
            r = self.run_raw(*args)
            self.assertNotEqual(r.returncode, 0, args)
            self.assertNotIn("Traceback", r.stderr + r.stdout, args)
            self.assertTrue((r.stderr + r.stdout).strip(), args)

    def test_docs_only_tools_are_announced(self):
        out = self.rico("init", str(self.repo), stdin=AGENTIC.format(tools="2,5"))
        self.assertRegex(out, r"Cursor.*not yet run")
        self.assertNotRegex(out, r"Claude Code[^\n]*not yet run")


class Npm(Sandbox):
    def test_package_version_matches_the_cli(self):
        pkg = json.loads((ROOT / "package.json").read_text())
        out = self.rico("--version")
        self.assertEqual(out.strip(), f"rico {pkg['version']}")
        for rel in pkg["files"] + list(pkg["bin"].values()):
            self.assertTrue(list(ROOT.glob(rel)), rel)

    @unittest.skipUnless(shutil.which("node"), "node is not installed")
    def test_node_launcher_runs_rico(self):
        env = dict(os.environ, HOME=str(self.home), RICO_HOME=str(self.data))
        r = subprocess.run(["node", str(ROOT / "bin/rico.js"), "--version"], capture_output=True, text=True, env=env)
        self.assertRegex(r.stdout, r"^rico \d+\.\d+\.\d+")
        r = subprocess.run(["node", str(ROOT / "bin/rico.js"), "nope"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 1)  # the exit code of Rico comes through

    @unittest.skipUnless(shutil.which("npm"), "npm is not installed")
    def test_packed_files_are_the_tool_and_nothing_private(self):
        env = dict(os.environ, npm_config_cache=str(self.tmp / "npm-cache"), npm_config_update_notifier="false")
        r = subprocess.run(["npm", "pack", "--dry-run", "--json"], capture_output=True, text=True, cwd=str(ROOT), env=env)
        files = {f["path"] for f in json.loads(r.stdout)[0]["files"]}
        for must in ("rico", "rico_cli/cli.py", "rico_cli/core.py", "docs/commands.md", "bin/rico.js", "config/tools.json", "src/agents/dev.md", "src/skills/build/SKILL.md",
                     "templates/project/PROJECT.md", "README.md", "LICENSE", "package.json"):
            self.assertIn(must, files)
        for rel in files:
            self.assertFalse(rel.startswith(("tests/", ".github/", ".idea/", "dist/")) or rel.endswith((".DS_Store", ".pyc")), rel)

    def test_worktree_hook_survives_a_moved_install(self):
        self.init(tools="2")
        hook = (self.repo / ".git/hooks/post-checkout").read_text()
        self.assertIn("command -v rico", hook)
        self.assertIn("# Rico: link every new worktree", hook)


class Layout(unittest.TestCase):
    ORDER = ("core", "ui", "sources", "config", "build", "install", "integrations", "commands", "cli")

    def test_modules_only_import_the_ones_below_them(self):
        files = {p.stem for p in (ROOT / "rico_cli").glob("*.py")} - {"__init__"}
        self.assertEqual(files, set(self.ORDER))
        for i, name in enumerate(self.ORDER):
            text = (ROOT / "rico_cli" / f"{name}.py").read_text()
            for used in re.findall(r"(?m)^from \.(\w+) import", text):
                self.assertLess(self.ORDER.index(used), i, f"{name}.py imports {used}.py")

    def test_running_rico_leaves_no_cache_files(self):
        subprocess.run([sys.executable, str(RICO), "--version"], capture_output=True)
        self.assertFalse((ROOT / "rico_cli" / "__pycache__").exists())


class Docs(unittest.TestCase):
    def test_readme_and_docs_point_to_things_that_exist(self):
        commands = {p.stem for p in (ROOT / "src/commands").glob("*.md")} | {p.parent.name for p in (ROOT / "src/skills").glob("*/SKILL.md")}
        for f in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
            text = f.read_text()
            for target in re.findall(r"\]\(([^)#]+)\)", text):
                if not target.startswith("http"):
                    self.assertTrue((f.parent / target).exists(), f"{f.name}: {target}")
            for name in re.findall(r"`/rico-([a-z-]+)", text):
                self.assertTrue(name in commands or f"rico-{name}" in commands, f"{f.name}: /rico-{name}")
        readme = (ROOT / "README.md").read_text()
        for agent in (ROOT / "src/agents").glob("*.md"):
            self.assertIn(f"`{agent.stem}` |", readme)


class Catalogs(unittest.TestCase):
    def test_tools_catalog_is_coherent(self):
        models = json.loads((ROOT / "config/models.json").read_text())
        for h, t in TOOLS.items():
            self.assertIn("label", t, h)
            self.assertTrue(t.get("agents") or t.get("skills"), f"{h} installs nothing")
            for kind in ("agents", "commands", "skills"):
                for scope in ("project", "global"):
                    d = (t.get(kind) or {}).get(scope)
                    if d and scope == "project":
                        self.assertFalse(d.startswith(("/", "~")), f"{h} {kind}: {d}")
        for h in models:
            if not h.startswith("_"):
                self.assertIn(h, TOOLS, f"models.json names an unknown tool: {h}")

    def test_no_secret_and_no_personal_path_in_the_repository(self):
        tracked = subprocess.run(["git", "-C", str(ROOT), "ls-files"], capture_output=True, text=True).stdout.split()
        for rel in tracked:
            p = ROOT / rel
            if p.suffix in (".png", ".svg") or not p.is_file():
                continue
            text = p.read_text(errors="ignore")
            self.assertNotRegex(text, r"(ghp_|glpat-|sk-ant-|xox[bp]-)[A-Za-z0-9_-]{12,}", rel)
            self.assertNotRegex(text, r"/Users/[a-z]+/", rel)


if __name__ == "__main__":
    unittest.main(verbosity=1)
