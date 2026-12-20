"""`rico expect`: lock the expected tests of a ticket, then check that nobody changed them.

The lock is `.rico/tickets/<KEY>/EXPECT.lock`, outside git: one line per file, `sha256:<hash>  <path from the repo root>`.
When every file is committed and unchanged at lock time, the commit is kept too (`# revision <sha>`), so that `check`
shows the exact change against the locked version. A new lock replaces the fingerprints and keeps one dated line of
history per file that changed, left or joined the lock. The check is done here, by the CLI, never by an agent.

`selftest` proves the locked tests catch mistakes: once the code makes them pass, each fake of
`.rico/tickets/<KEY>/fakes/<name>.fake` puts one plausible mistake in the code (an exact text, replaced), the tests run,
and the code comes back byte for byte. A fake the tests do not catch is a missing test.
"""
import hashlib
import os
import re
import signal
import subprocess
import sys
import time
from pathlib import Path

from .core import DATA
from .ui import say, tr

KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
LINE = re.compile(r"sha256:([0-9a-f]{64})  (.+)\Z")
REVISION = "# revision "


def fail(msg, code=2):
    """Code 2: the command could not run (bad key, no lock, refused path). Code 1 is kept for "a file changed"."""
    print(tr(msg), file=sys.stderr)
    sys.exit(code)


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True)


def lock_file(project, key):
    if not KEY.match(key) or ".." in key:
        fail(f"Invalid ticket key: {key}")
    return DATA / project / "tickets" / key / "EXPECT.lock"


def repo_root(cfg):
    """The repository the paths are relative to: the one we are in when its .rico is this project's (the main checkout
    or a worktree linked with `rico link`), otherwise the repository of the project."""
    out = git(Path.cwd(), "rev-parse", "--show-toplevel")
    if not out.returncode:
        top = Path(out.stdout.strip())
        if (top / ".rico").resolve() == (DATA / cfg["project"]).resolve():
            return top.resolve()
    return Path(cfg["repo"]).resolve()


def relative(root, arg):
    """The path of a file to lock, from the repo root. Refused: outside the repository, a folder, a missing file."""
    p = Path(arg).expanduser()
    p = (p if p.is_absolute() else Path.cwd() / p).resolve()
    try:
        rel = p.relative_to(root)
    except ValueError:
        fail(f"{arg}: outside the repository {root}")
    if p.is_dir():
        fail(f"{arg}: a folder, not a file. Name its files.")
    if not p.is_file():
        fail(f"{arg}: no such file")
    return rel.as_posix()


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def parse(text):
    """The fingerprints {path: hash} in order, the locked revision or None, and the history lines."""
    files, revision, history = {}, None, []
    for line in text.splitlines():
        m = LINE.match(line)
        if m:
            files[m.group(2)] = m.group(1)
        elif line.startswith(REVISION):
            revision = line[len(REVISION):].strip() or None
        elif line.startswith("# "):
            history.append(line)
    return files, revision, history


def committed(root, paths):
    """The commit the files are locked at: every one tracked by git and unchanged since HEAD, otherwise None."""
    if git(root, "ls-files", "--error-unmatch", "--", *paths).returncode:
        return None
    if git(root, "diff", "--quiet", "HEAD", "--", *paths).returncode:
        return None
    out = git(root, "rev-parse", "HEAD")
    return None if out.returncode else out.stdout.strip()


def lock(root, target, args, reason=""):
    """Write the lock of these files; return what to tell the user."""
    paths = list(dict.fromkeys(relative(root, a) for a in args))  # every path checked before anything is written
    if not paths:
        fail("Name at least one file to lock.")
    new = {p: digest(root / p) for p in paths}
    old, _, history = parse(target.read_text()) if target.exists() else ({}, None, [])
    when, why = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), f"  reason: {reason}" if reason else ""
    if old:
        for p, h in old.items():
            if p not in new:
                history.append(f"# {when} removed {p} was sha256:{h}{why}")
            elif new[p] != h:
                history.append(f"# {when} relock {p} was sha256:{h}{why}")
        history += [f"# {when} added {p}{why}" for p in new if p not in old]
    revision = committed(root, paths)
    lines = [f"sha256:{h}  {p}" for p, h in new.items()] + ([REVISION + revision] if revision else []) + history
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n")
    if revision:
        return f"Locked {len(new)} file(s) at {revision[:7]} in {target}"
    return f"Locked {len(new)} file(s) in {target}, not committed: a change will be shown against the last commit"


def check(root, target):
    """Compare the files with their lock and say what changed, a diff where git has one; return the number of problems."""
    if not target.exists():
        fail(f"No lock for this ticket: {target}. `rico expect lock` writes it.")
    files, revision, _ = parse(target.read_text())
    if not files:
        fail(f"The lock is empty: {target}")
    problems = 0
    for p, h in files.items():
        f = root / p
        if f.is_file() and digest(f) == h:
            continue
        problems += 1
        say(f"✗ {p} " + ("changed since the lock" if f.is_file() else "is missing"))
        if revision and not git(root, "cat-file", "-e", f"{revision}:{p}").returncode:
            say(f"  Change since the locked version, commit {revision[:7]}")
            print(git(root, "diff", revision, "--", p).stdout.rstrip())  # the diff is code: never translated
        elif not git(root, "ls-files", "--error-unmatch", "--", p).returncode:
            say("  Change since the last commit (the locked version was not committed)")
            print(git(root, "diff", "HEAD", "--", p).stdout.rstrip())
    if not problems:
        say(f"Unchanged: {len(files)} locked file(s) match their lock.")
    return problems


def read_fake(path):
    """A fake: blocks of `file: <path>`, then the exact lines to replace (`- `), then the lines that replace them (`+ `)."""
    blocks, block = [], None
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("file:"):
            block = [line[5:].strip(), [], []]
            blocks.append(block)
        elif line[:2] in ("- ", "+ ") or line in ("-", "+"):
            if block is None or (line[0] == "-" and block[2]):
                fail(f"{path.name}, line {n}: a fake is `file: <path>`, then `- ` lines, then `+ ` lines")
            block[1 if line[0] == "-" else 2].append(line[2:])
        elif line.strip() and not line.startswith("#"):
            fail(f"{path.name}, line {n}: a fake is `file: <path>`, then `- ` lines, then `+ ` lines")
    if not blocks or any(not b[0] or not b[1] for b in blocks):
        fail(f"{path.name}: no change in it. Write `file: <path>`, then the `- ` lines to replace and the `+ ` lines.")
    return [(f, "\n".join(old), "\n".join(new)) for f, old, new in blocks]


def run_tests(root, command, timeout):
    """Run the test command in the repository, its output hidden: its exit code, or None when it ran out of time."""
    p = subprocess.Popen(command, shell=True, cwd=str(root), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         stdin=subprocess.DEVNULL, start_new_session=os.name != "nt")
    try:
        return p.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        if os.name != "nt":
            os.killpg(p.pid, signal.SIGKILL)  # the command and every process it started
        else:
            p.kill()
        p.wait()
        return None


def apply_fake(root, locked, changes):
    """The originals {path: bytes} after putting the fake in the code, or why it cannot be put: (None, reason)."""
    texts = {}
    for rel, old, new in changes:
        f = (root / rel).resolve()
        if not f.is_relative_to(root):
            return None, f"{rel} is outside the repository"
        rel = f.relative_to(root).as_posix()
        if rel in locked:
            return None, f"{rel} is a locked test: a fake changes the code, never the tests"
        if not f.is_file():
            return None, f"{rel} does not exist"
        text = texts.get(rel, f.read_text())
        if text.count(old) != 1:
            return None, f"the text to replace is not exactly once in {rel}"
        texts[rel] = text.replace(old, new)
    originals = {rel: (root / rel).read_bytes() for rel in texts}
    for rel, text in texts.items():
        (root / rel).write_text(text)
    return originals, ""


def selftest(root, target, command, timeout):
    """Run the tests once per fake; return the number of fakes not caught (passed, not applicable or out of time)."""
    if not target.exists():
        fail(f"No lock for this ticket: {target}. `rico expect lock` writes it.")
    locked = parse(target.read_text())[0]
    fakes = sorted((target.parent / "fakes").glob("*.fake"))
    if not fakes:
        fail(f"No fake for this ticket in {target.parent / 'fakes'}: one `<name>.fake` file per mistake to put in the code.")
    changes = {f.stem: read_fake(f) for f in fakes}
    status, lock_text = git(root, "status", "--porcelain").stdout, target.read_text()
    say(f"Tests on the code as it is: {command}")
    code = run_tests(root, command, timeout)
    if code != 0:
        fail("They do not pass on the code as it is" + (" (out of time)" if code is None else f" (exit {code})") +
             ": selftest needs them green, so run it once the code is written.")
    problems = 0
    for name, change in changes.items():
        originals, why = apply_fake(root, locked, change)
        if originals is None:
            problems += 1
            say(f"? {name}: not applicable, {why}")
            continue
        try:
            code = run_tests(root, command, timeout)
        finally:  # the code comes back byte for byte, even after an error or Ctrl-C
            for rel, data in originals.items():
                (root / rel).write_bytes(data)
        if code is None:
            problems += 1
            say(f"? {name}: not judged, the tests ran out of time")
        elif code:
            say(f"✓ {name}: caught")
        else:
            problems += 1
            say(f"✗ {name}: the tests pass with this mistake in the code. A test is missing.")
    if git(root, "status", "--porcelain").stdout != status or target.read_text() != lock_text:
        fail("The repository or the lock changed during the selftest: look at `git status` before going on.")
    say(f"Fakes caught: {len(changes) - problems}/{len(changes)}.")
    return problems
