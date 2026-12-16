"""The plugin's wiring: every hook script, skill and agent a file names exists, and nothing is left over."""
import json
import re
import unittest

from testkit import HOOKS

ROOT = HOOKS.parent


class Wiring(unittest.TestCase):
    def test_hooks_json_names_existing_scripts_and_every_script_is_used(self):
        # gcp: the root hooks.json (Antigravity) runs hooks/agy.py.
        files = [HOOKS / "hooks.json", ROOT / "hooks.json"]
        for f in files:
            json.loads(f.read_text())
        named = {s for f in files for s in re.findall(r"hooks/(\w+\.py)", f.read_text())}
        tests = {p.name for p in HOOKS.glob("test_*.py") if (HOOKS / p.name[5:]).exists()} | {"test_plugin.py"}
        scripts = {p.name for p in HOOKS.glob("*.py")} - tests - {"common.py", "testkit.py"}
        self.assertEqual(named, scripts)

    def test_agent_skills_exist(self):
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        for agent in (ROOT / "agents").glob("*.md"):
            line = re.search(r"^skills: \[(.*)\]$", agent.read_text(), re.M)
            for name in line.group(1).split(", ") if line and line.group(1) else []:
                if name.startswith("aolidev-ai:"):
                    self.assertIn(name.split(":")[1], skills, agent.name)
            # gcp: Antigravity format, a list of paths relative to the agent file.
            paths = re.search(r"^skills:\n((?:  - .*\n)+)", agent.read_text(), re.M)
            for path in re.findall(r"  - (.*)", paths.group(1)) if paths else []:
                self.assertTrue((agent.parent / path / "SKILL.md").is_file(), f"{agent.name}: {path}")

    def test_named_agents_and_skills_exist(self):
        # A backticked agent or Skill name in a skill or agent file must exist, so a rename leaves no dead link.
        agents = {p.stem for p in (ROOT / "agents").glob("*.md")} | {"model-author"}  # model-author is a project agent
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        for f in [*(ROOT / "skills").glob("*/SKILL.md"), *(ROOT / "agents").glob("*.md"), ROOT / "CLAUDE.md"]:
            text = f.read_text()
            # gcp: generated text names a skill as the `name` skill, or `/name` when a person types it.
            refs = re.findall(r"Skill `(?:aolidev-ai:)?([\w-]+)`", text) + re.findall(r"the `([\w-]+)` skill", text)
            for name in refs + re.findall(r"`/([\w-]+)`", text):
                self.assertIn(name, skills, f"{f.name}: Skill `{name}`")
            for name in re.findall(r"`aolidev-ai:([\w-]+)`", text):
                self.assertIn(name, skills | agents, f"{f.name}: aolidev-ai:{name}")

    def test_one_plugin_name(self):
        # A rename leaves no old prefix: every `<plugin>:<name>` reference uses this plugin or a dependency.
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        name = manifest["name"]
        self.assertEqual([name, name], [market["name"], market["plugins"][0]["name"]])
        allowed = {name, "caveman", "ponytail"}  # installed apart, from their own kits
        for f in [*(ROOT / "skills").glob("*/SKILL.md"), *(ROOT / "agents").glob("*.md"), ROOT / "CLAUDE.md", ROOT / "README.md"]:
            text = f.read_text()
            line = re.search(r"^skills: \[(.*)\]\s*$", text, re.M)
            refs = line.group(1).split(", ") if line and line.group(1) else []
            # A backticked `x:y` is a plugin reference only when y is one of this plugin's skills or agents.
            names = {s.parent.name for s in (ROOT / "skills").glob("*/SKILL.md")} | {a.stem for a in (ROOT / "agents").glob("*.md")}
            refs += [r for r in re.findall(r"`([\w-]+:[\w-]+)`", text) if r.split(":")[1] in names]
            for prefix in {r.split(":")[0] for r in refs}:
                self.assertIn(prefix, allowed, f"{f.name}: {prefix}:")

    def test_tools_come_from_their_own_kits(self):
        # rtk, caveman and ponytail install from their own kits, with their own hooks (REC-2211).
        manifest = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        self.assertNotIn("dependencies", manifest)
        self.assertNotIn("network", manifest)
        self.assertNotIn("rtk", (HOOKS / "hooks.json").read_text())

    def test_agents_keep_the_mode_skills(self):
        # gcp: agents inherit rules/AGENTS.md, which carries the mode lines (no caveman or ponytail skills on Antigravity).
        rules = (ROOT / "rules" / "AGENTS.md").read_text()
        for line in ("CAVEMAN MODE ACTIVE", "PONYTAIL MODE ACTIVE"):
            self.assertIn(line, rules)

    def test_two_commands(self):
        commands = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")
                          if re.search(r"^user-invocable: true$", p.read_text(), re.M))
        self.assertEqual(commands, ["author", "develop"])


if __name__ == "__main__":
    unittest.main()
