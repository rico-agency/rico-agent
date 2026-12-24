"""The layout of the code in rico_cli/."""
import re
import subprocess
import sys
import unittest

from support import RICO, ROOT


class Layout(unittest.TestCase):
    ORDER = ("core", "ui", "sources", "config", "build", "install", "integrations", "guards", "expect", "trace", "tickets", "commands", "cli")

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


if __name__ == "__main__":
    unittest.main(verbosity=1)
