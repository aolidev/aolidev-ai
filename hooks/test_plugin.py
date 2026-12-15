"""The plugin's wiring: every hook script, skill and agent a file names exists, and nothing is left over."""
import json
import re
import unittest

from testkit import HOOKS

ROOT = HOOKS.parent


class Wiring(unittest.TestCase):
    def test_hooks_json_names_existing_scripts_and_every_script_is_used(self):
        named = set(re.findall(r"hooks/(\w+\.py)", (HOOKS / "hooks.json").read_text()))
        json.loads((HOOKS / "hooks.json").read_text())
        tests = {p.name for p in HOOKS.glob("test_*.py") if (HOOKS / p.name[5:]).exists()} | {"test_plugin.py"}
        scripts = {p.name for p in HOOKS.glob("*.py")} - tests - {"common.py", "testkit.py"}
        self.assertEqual(named, scripts)

    def test_agent_skills_exist(self):
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        for agent in (ROOT / "agents").glob("*.md"):
            line = re.search(r"^skills: \[(.*)\]$", agent.read_text(), re.M)
            for name in line.group(1).split(", ") if line and line.group(1) else []:
                if name.startswith("oa-agents:"):
                    self.assertIn(name.split(":")[1], skills, agent.name)

    def test_named_agents_and_skills_exist(self):
        # A backticked agent or Skill name in a skill or agent file must exist, so a rename leaves no dead link.
        agents = {p.stem for p in (ROOT / "agents").glob("*.md")} | {"model-author"}  # model-author is a project agent
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        for f in [*(ROOT / "skills").glob("*/SKILL.md"), *(ROOT / "agents").glob("*.md"), ROOT / "CLAUDE.md"]:
            text = f.read_text()
            for name in re.findall(r"Skill `(?:oa-agents:)?([\w-]+)`", text):
                self.assertIn(name, skills, f"{f.name}: Skill `{name}`")
            for name in re.findall(r"`oa-agents:([\w-]+)`", text):
                self.assertIn(name, skills | agents, f"{f.name}: oa-agents:{name}")

    def test_two_commands(self):
        commands = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")
                          if re.search(r"^user-invocable: true$", p.read_text(), re.M))
        self.assertEqual(commands, ["author", "develop"])


if __name__ == "__main__":
    unittest.main()
