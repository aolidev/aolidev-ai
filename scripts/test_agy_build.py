"""The Antigravity files are up to date with the Claude files, and use only documented names (REC-2202)."""
import json
import re
import unittest

from agy_build import ROOT, TOOLS, outputs

# https://antigravity.google/docs/subagents/: "an unmapped or misspelled tool name ... may cause the subagent process to hang".
AGY_TOOLS = set(TOOLS.values()) - {None}
TIERS = {"inherit", "flash", "pro"}  # both docs pages list these; flash_lite only one


def frontmatter(text):
    return text.split("---\n", 2)[1]


class Build(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        stale = [str(p.relative_to(ROOT)) for p, text in outputs().items() if not p.exists() or p.read_text() != text]
        self.assertEqual(stale, [], "run: python3 scripts/agy_build.py")

    def test_agents_use_documented_tools_models_and_existing_skills(self):
        agents = sorted((ROOT / "agents").glob("*/agent.md"))
        self.assertEqual([a.parent.name for a in agents], sorted(p.stem for p in (ROOT / "agents").glob("*.md")))
        for agent in agents:
            head = frontmatter(agent.read_text())
            self.assertIn(f"name: {agent.parent.name}\n", head)
            self.assertIn("subagent: true\n", head)
            self.assertIn(re.search(r"^model: (\w+)$", head, re.M).group(1), TIERS, agent)
            tools = re.search(r"^tools:\n((?:  - .*\n)+)", head, re.M).group(1)
            for tool in re.findall(r"  - (.*)", tools):
                self.assertIn(tool, AGY_TOOLS, agent)
            skills = re.search(r"^skills:\n((?:  - .*\n)+)", head, re.M)
            for path in re.findall(r"  - (.*)", skills.group(1)) if skills else []:
                self.assertTrue((agent.parent / path / "SKILL.md").is_file(), f"{agent}: {path}")

    def test_d2_models(self):
        want = {"architect": "pro", "debugger": "pro", "reviewer": "pro", "design-import": "flash",
                "engineer": "inherit", "tester": "inherit", "visual": "inherit", "writer": "inherit"}
        got = {a.parent.name: re.search(r"^model: (\w+)$", a.read_text(), re.M).group(1)
               for a in (ROOT / "agents").glob("*/agent.md")}
        self.assertEqual(got, want)

    def test_claude_loads_only_the_flat_agent_files(self):
        # Claude scans agents/ with subfolders; the manifest list keeps it off agents/<name>/agent.md.
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertEqual(sorted(manifest["agents"]), sorted(f"./agents/{p.name}" for p in (ROOT / "agents").glob("*.md")))

    def test_skills_keep_antigravity_rules(self):
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            head = frontmatter(skill.read_text())
            self.assertIn(f"name: {skill.parent.name}\n", head)
            self.assertLessEqual(len(re.search(r"^description: (.*)$", head, re.M).group(1)), 1024, skill)
            if "user-invocable: false\n" in head:
                self.assertIn("disable-slash-command: true\n", head, skill)

    def test_rules_hold_the_core_and_both_modes(self):
        text = (ROOT / "rules" / "AGENTS.md").read_text()
        self.assertTrue(text.startswith((ROOT / "CLAUDE.md").read_text()))
        self.assertIn("CAVEMAN MODE ACTIVE — mode: ultracave\nPONYTAIL MODE ACTIVE — level: ultra", text)

    def test_manifest_has_only_documented_keys(self):
        manifest = json.loads((ROOT / ".antigravity-plugin" / "plugin.json").read_text())
        self.assertEqual(sorted(manifest), ["description", "name", "version"])
        self.assertEqual((manifest["name"], manifest["version"]), ("aolidev-ai", "5.0.0"))


if __name__ == "__main__":
    unittest.main()
