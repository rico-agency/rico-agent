"""The JSON catalogs of config/."""
import json
import subprocess
import unittest

from support import ROOT, TOOLS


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
