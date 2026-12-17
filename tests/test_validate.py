"""The static checks of scripts/validate.py."""
import subprocess
import sys
import unittest

from support import ROOT


class Validate(unittest.TestCase):
    def test_the_static_checks_pass(self):
        # sources, commands, English, contracts, catalogs and docs: see scripts/validate.py
        r = subprocess.run([sys.executable, "-B", str(ROOT / "scripts/validate.py"), "--fast"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=1)
