"""Models: tools with their own models, and tools such as OpenCode whose models come from the user's providers."""
import json
import unittest

from support import AGENTIC, ROOT, Sandbox

MODELS = json.loads((ROOT / "config/models.json").read_text())


class Models(Sandbox):
    def model(self, agent, tool="opencode", ext=".md"):
        lines = [l for l in self.built(f"{tool}/agents/rico-{agent}{ext}")[0].read_text().splitlines() if l.startswith("model:")]
        return lines[0] if lines else None

    def test_opencode_runs_on_the_session_model_unless_told(self):
        out = self.init(tools="1")                      # Enter at "Which models behind OpenCode?"
        self.assertIn("Which models behind OpenCode?", out)
        self.assertIn("rico models choose", out)        # how to choose later
        self.assertIsNone(self.model("analyst"))        # no model line: the model of the session
        self.assertIsNone(self.model("dev"))
        self.assertEqual(self.cfg()["family"], {"opencode": []})

    def test_a_family_sets_the_model_of_each_level(self):
        out = self.init(answers=AGENTIC + "claude\n", tools="1")
        self.assertIn("models.dev", out)
        self.assertEqual(self.model("analyst"), "model: anthropic/claude-opus-5-5#medium")
        self.assertEqual(self.model("dev"), "model: anthropic/claude-sonnet-5-5#medium")
        self.assertNotIn("model", self.cfg()["agents"]["dev"]["opencode"])  # dev follows its level
        self.init(answers="2\n" + AGENTIC + "gemini\n", tools="1")          # 2: change the choices; the family reaches every agent
        self.assertEqual(self.model("analyst"), "model: google/gemini-4-neon#medium")
        self.assertEqual(self.model("dev"), "model: google/gemini-4-hydrogen#medium")

    def test_a_level_of_a_family_can_be_changed(self):
        self.init(answers=AGENTIC + "deepseek\n\nacme/coder\n", tools="1")   # keep the strong model, name the standard one
        self.assertEqual(self.model("analyst"), "model: deepseek/deepseek-v4-pro#medium")
        self.assertEqual(self.model("dev"), "model: acme/coder#medium")
        self.init(answers=AGENTIC + "\n", tools="1")                          # same family again: starts from what was chosen
        self.assertEqual(self.model("dev"), "model: acme/coder#medium")

    def test_one_provider_only_and_another_model_can_still_be_named(self):
        self.init(answers=AGENTIC + "claude, deepseek\n\ndeepseek/deepseek-v4-flash\n", tools="1")
        self.assertEqual(self.cfg()["family"], {"opencode": ["claude"]})                    # the first one only
        self.assertEqual(self.model("analyst"), "model: anthropic/claude-opus-5-5#medium")
        self.assertEqual(self.model("dev"), "model: deepseek/deepseek-v4-flash#medium")            # typed at its level

    def test_fable_and_every_copilot_model_are_offered(self):
        self.assertIn("fable", MODELS["claude"]["models"])
        families = MODELS["opencode"]["families"]
        self.assertIn("anthropic/claude-fable-5-2", families["claude"]["models"])
        copilot = families["copilot"]["models"]
        for word in ("claude-fable-5.2", "claude-opus", "gpt-", "gemini-", "grok-", "kimi-", "mai-code"):   # not only Claude
            self.assertTrue(any(word in m for m in copilot), word)
        for family in families.values():
            for model in family["examples"].values():
                self.assertIn(model, family["models"])
        self.init(answers=AGENTIC, tools="2")
        self.rico("set", "repo", "analyst", "claude", "fable")
        self.rico("update", "repo")
        self.assertEqual(self.model("analyst", "claude"), "model: fable")

    def test_copilot_asks_its_models_and_they_can_be_switched(self):
        out = self.init(answers=AGENTIC, tools="8")
        self.assertIn("Which models behind GitHub Copilot?", out)
        self.assertIsNone(self.model("analyst", "copilot", ".agent.md"))      # nothing chosen: the model of the session
        self.rico("models", "choose", stdin="claude\n")
        self.assertEqual(self.model("analyst", "copilot", ".agent.md"), "model: claude-opus-5.5")
        self.assertEqual(self.model("dev", "copilot", ".agent.md"), "model: claude-sonnet-5.5")
        self.rico("models", "choose", stdin="gpt\n")                           # switch
        self.assertEqual(self.model("analyst", "copilot", ".agent.md"), "model: gpt-6.3-astra")
        self.assertEqual(sorted(m for f in MODELS["copilot"]["families"].values() for m in f["models"]), sorted(MODELS["copilot"]["models"]))

    def test_kilo_asks_its_models_too(self):
        number = str(list(json.loads((ROOT / "config/tools.json").read_text())).index("kilo") + 1)
        out = self.init(answers=AGENTIC + "kilo-claude\n", tools=number)
        self.assertIn("Which models behind Kilo Code?", out)
        self.assertEqual(self.model("analyst", "kilo"), "model: kilo/anthropic/claude-opus-5.5")
        self.rico("models", "choose", stdin="claude\n")                        # switch to one's own Anthropic key
        self.assertEqual(self.model("analyst", "kilo"), "model: anthropic/claude-opus-5-5")
        self.rico("models", "choose", stdin="-\n")
        self.assertIsNone(self.model("analyst", "kilo"))

    def test_every_family_has_a_model_per_level(self):
        families = MODELS["opencode"]["families"]
        for key in ("claude", "gpt", "gemini", "copilot", "deepseek", "mistral", "grok", "openrouter"):
            self.assertIn(key, families)
            for level in ("strong", "standard", "fast"):
                self.assertRegex(families[key]["examples"][level], r"^[\w.-]+/[\w.:/@-]+$", f"{key} {level}")

    def test_models_can_be_chosen_again(self):
        self.init(tools="1,2")
        self.assertIsNone(self.model("analyst"))
        out = self.rico("models", "choose", stdin="gpt\n")
        self.assertIn("rebuilt", out)
        self.assertEqual(self.model("analyst"), "model: openai/gpt-6.3-astra#medium")
        self.assertEqual(self.model("analyst", "claude"), "model: opus")
        self.assertEqual(self.git("status", "--short"), "")

    def test_a_model_per_level_and_a_tool_with_its_own_models(self):
        self.init(answers=AGENTIC + "levels\nacme/big\nacme/small\n", tools="1,2")
        self.assertEqual(self.model("analyst"), "model: acme/big#medium")
        self.assertEqual(self.model("dev"), "model: acme/small#medium")
        self.assertEqual(self.model("analyst", "claude"), "model: opus")    # Claude Code is not asked: it has its models


if __name__ == "__main__":
    unittest.main(verbosity=1)
