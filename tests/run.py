#!/usr/bin/env python3
"""Runs the tests of Rico. Standard library only; everything runs in a throwaway HOME.

    python3 tests/run.py              # all the tests
    python3 tests/run.py mcp install  # the files test_mcp.py and test_install.py
    python3 tests/run.py -k worktree  # the tests whose name contains "worktree"
    python3 tests/run.py -v           # one line per test
"""
import sys
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def main(argv):
    verbosity = 2 if "-v" in argv else 1
    words = [a for a in argv if a != "-v"]
    loader = unittest.TestLoader()
    if "-k" in words:
        i = words.index("-k")
        loader.testNamePatterns = [f"*{words[i + 1]}*"]
        del words[i:i + 2]
    known = sorted(p.stem for p in HERE.glob("test_*.py"))
    wanted = [f"test_{w}" for w in words] or known
    unknown = [w for w in wanted if w not in known]
    if unknown:
        sys.exit(f"No such test file: {', '.join(unknown)}. Files: {', '.join(k[5:] for k in known)}.")
    suite = unittest.TestSuite(loader.loadTestsFromName(name) for name in wanted)
    return 0 if unittest.TextTestRunner(verbosity=verbosity).run(suite).wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
