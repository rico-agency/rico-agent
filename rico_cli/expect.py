"""`rico expect`: lock the expected tests of a ticket, then check that nobody changed them.

The lock is `.rico/tickets/<KEY>/EXPECT.lock`, outside git: one line per file, `sha256:<hash>  <path from the repo root>`.
When every file is committed and unchanged at lock time, the commit is kept too (`# revision <sha>`), so that `check`
shows the exact change against the locked version. A new lock replaces the fingerprints and keeps one dated line of
history per file that changed, left or joined the lock. The check is done here, by the CLI, never by an agent.

A locked file is also read-only on the disk, and the AI tools that have a rule for it refuse to edit it (`lock_rules` in
guards.py). A lock is only changed after `unlock`, a command `rico guard` makes the AI tool ask the user about.

`selftest` proves the locked tests catch mistakes: once the code makes them pass, each fake of
`.rico/tickets/<KEY>/fakes/<name>.fake` puts one plausible mistake in the code (an exact text, replaced), the tests run,
and the code comes back byte for byte. A fake the tests do not catch is a missing test. The original is copied in the
ticket folder first: after a kill or a power cut, the next `rico expect` puts it back (`recover`).
"""
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

from . import guards
from .config import save_cfg
from .core import DATA
from .ui import say, tr

KEY = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*\Z")
LINE = re.compile(r"sha256:([0-9a-f]{64})  (.+)\Z")
REVISION = "# revision "
UNLOCKED = re.compile(r"# \S+ unlocked(  reason: .*)?\Z")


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


def is_open(history):
    """True after `unlock`, until the next `lock`."""
    return bool(history) and bool(UNLOCKED.match(history[-1]))


def read_only(path, on):
    """Take the right to write away from everyone, or give it back to the owner. Git records neither."""
    mode = path.stat().st_mode
    new = mode & ~0o222 if on else mode | 0o200
    if new != mode:
        path.chmod(new)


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
    opened = is_open(history)
    moved = [p for p, h in old.items() if new.get(p) != h]
    if moved and not opened:
        fail(f"Already locked: {', '.join(moved)}. To change a lock, open it first: `rico expect unlock {target.parent.name} --reason \"<why>\"`.")
    when, why = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime()), f"  reason: {reason}" if reason else ""
    if old:
        for p, h in old.items():
            if p not in new:
                history.append(f"# {when} removed {p} was sha256:{h}{why}")
            elif new[p] != h:
                history.append(f"# {when} relock {p} was sha256:{h}{why}")
        history += [f"# {when} added {p}{why}" for p in new if p not in old]
    if opened:
        history.append(f"# {when} locked again{why}")
    revision = committed(root, paths)
    lines = [f"sha256:{h}  {p}" for p, h in new.items()] + ([REVISION + revision] if revision else []) + history
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text("\n".join(lines) + "\n")
    for p in new:
        read_only(root / p, True)
    if revision:
        return f"Locked {len(new)} file(s) at {revision[:7]} in {target}"
    return f"Locked {len(new)} file(s) in {target}, not committed: a change will be shown against the last commit"


def unlock(target, reason=""):
    """Open the lock: its files may change until the next `lock`. The fingerprints stay, and so does a dated line."""
    if not target.exists():
        fail(f"No lock for this ticket: {target}. `rico expect lock` writes it.")
    files, _, history = parse(target.read_text())
    if not is_open(history):
        when = time.strftime("%Y-%m-%dT%H:%MZ", time.gmtime())
        with open(target, "a") as f:
            f.write(f"# {when} unlocked{f'  reason: {reason}' if reason else ''}\n")
    return f"Unlocked {len(files)} file(s). Lock them again once they are right: `rico expect lock {target.parent.name} <file>...`"


def closed_files(root, target):
    """The files a lock holds, [] when there is none or it is open."""
    if not target.exists():
        return []
    files, _, history = parse(target.read_text())
    return [] if is_open(history) else [root / p for p in files]


def hold(cfg, key, files):
    """Keep in rico.json which files the lock of a ticket holds, give the others back, and make the AI tool's rules follow."""
    locks = cfg.setdefault("locks", {})
    before = [Path(p) for p in locks.pop(key, [])]
    if files:
        locks[key] = sorted({str(p) for p in files} | {str(p) for p in before if p.exists()})
    held = {p for paths in locks.values() for p in paths}
    for p in before:
        if str(p) not in held and p.is_file():  # another ticket may lock the same file
            read_only(p, False)
    done = guards.sync_locks(cfg)
    save_cfg(cfg)
    return done


def check(root, target):
    """Compare the files with their lock and say what changed, a diff where git has one; return the number of problems."""
    if not target.exists():
        fail(f"No lock for this ticket: {target}. `rico expect lock` writes it.")
    files, revision, history = parse(target.read_text())
    if not files:
        fail(f"The lock is empty: {target}")
    problems = 0
    if is_open(history):
        problems += 1
        say(f"✗ The lock is open: {history[-1][2:]}. Lock the files again with `rico expect lock`.")
    for p, h in files.items():
        f = root / p
        if f.is_file() and digest(f) == h:
            if not is_open(history):
                read_only(f, True)  # a checkout writes the file anew, without it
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
    for n, line in enumerate(path.read_text(encoding="utf-8", errors="surrogateescape").splitlines(), 1):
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


RESCUE = "selftest-originals"  # in the ticket folder: the code as it was, while a fake is in it


def claim(target):
    """The selftest of a ticket runs alone: a file held as long as the process lives, let go by the system even when it
    is killed. None when another one holds it. Windows has no such lock here: always given."""
    try:
        import fcntl
    except ImportError:
        return True
    held = open(target.parent / "selftest.running", "w")
    try:
        fcntl.flock(held, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        held.close()
        return None
    return held


def keep_originals(target, root, originals, texts):
    """Copy the originals before the fake is written. The list comes last: without it, nothing was changed yet."""
    box = target.parent / RESCUE
    shutil.rmtree(box, ignore_errors=True)
    box.mkdir(parents=True)
    files = []
    for n, (rel, data) in enumerate(originals.items()):
        (box / str(n)).write_bytes(data)
        files.append({"path": rel, "copy": str(n), "fake": hashlib.sha256(texts[rel]).hexdigest()})
    part = box / "files.part"
    part.write_text(json.dumps({"root": str(root), "files": files}))
    part.replace(box / "files.json")


def drop_originals(target):
    box = target.parent / RESCUE
    (box / "files.json").unlink(missing_ok=True)  # first: a removal cut short never looks like a fake left in the code
    shutil.rmtree(box, ignore_errors=True)


def recover(target):
    """A selftest was stopped with a fake in the code: put the originals back and say so. A file changed since is the
    user's: neither version is lost, and the command stops until they choose."""
    box = target.parent / RESCUE
    if not box.exists():
        return
    held = claim(target)
    if held is None:
        fail("A selftest of this ticket is running: wait for its end, the code has a fake mistake in it.")
    try:
        if not (box / "files.json").exists():
            return drop_originals(target)
        kept = json.loads((box / "files.json").read_text())
        left = []
        for f in kept["files"]:
            path, original = Path(kept["root"]) / f["path"], (box / f["copy"]).read_bytes()
            now = path.read_bytes() if path.is_file() else None
            if now == original:
                continue
            if now is not None and hashlib.sha256(now).hexdigest() == f["fake"]:
                path.write_bytes(original)
                say(f"⚠ The last selftest was stopped with a fake mistake in the code: {path} is back as it was.")
            else:
                left.append(f"{path} (the original: {box / f['copy']})")
        if left:
            fail("The last selftest was stopped with a fake mistake in the code, and the file changed since: " + ", ".join(left) +
                 f". Keep the version you want, then delete {box}.")
        drop_originals(target)
    finally:
        if held is not True:
            held.close()


def apply_fake(root, target, locked, changes):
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
        text = texts.get(rel) or f.read_bytes().decode("utf-8", "surrogateescape")
        if "\r\n" in text:
            old, new = old.replace("\n", "\r\n"), new.replace("\n", "\r\n")
        if text.count(old) != 1:
            return None, f"the text to replace is not exactly once in {rel}"
        texts[rel] = text.replace(old, new)
    originals = {rel: (root / rel).read_bytes() for rel in texts}
    fakes = {rel: text.encode("utf-8", "surrogateescape") for rel, text in texts.items()}
    keep_originals(target, root, originals, fakes)
    for rel, data in fakes.items():
        (root / rel).write_bytes(data)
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
    held = claim(target)  # kept until the end of the function
    if held is None:
        fail("A selftest of this ticket is running: wait for its end, the code has a fake mistake in it.")
    status, lock_text = git(root, "status", "--porcelain").stdout, target.read_text()
    say(f"Tests on the code as it is: {command}")
    code = run_tests(root, command, timeout)
    if code != 0:
        fail("They do not pass on the code as it is" + (" (out of time)" if code is None else f" (exit {code})") +
             ": selftest needs them green, so run it once the code is written.")
    problems = 0
    for name, change in changes.items():
        originals, why = apply_fake(root, target, locked, change)
        if originals is None:
            problems += 1
            say(f"? {name}: not applicable, {why}")
            continue
        try:
            code = run_tests(root, command, timeout)
        finally:  # the code comes back byte for byte, even after an error or Ctrl-C
            for rel, data in originals.items():
                (root / rel).write_bytes(data)
            drop_originals(target)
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
