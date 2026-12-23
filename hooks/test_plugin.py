"""The plugin's wiring: every hook script, skill and agent a file names exists, and nothing is left over."""
import json
import os
import re
import subprocess
import textwrap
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
                if name.startswith("aolidev-ai:"):
                    self.assertIn(name.split(":")[1], skills, agent.name)

    def test_named_agents_and_skills_exist(self):
        # A backticked agent or Skill name in a skill or agent file must exist, so a rename leaves no dead link.
        agents = {p.stem for p in (ROOT / "agents").glob("*.md")} | {"model-author"}  # model-author is a project agent
        skills = {p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")}
        for f in [*(ROOT / "skills").glob("*/SKILL.md"), *(ROOT / "agents").glob("*.md"), ROOT / "CLAUDE.md"]:
            text = f.read_text()
            for name in re.findall(r"Skill `(?:aolidev-ai:)?([\w-]+)`", text):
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

    def test_agents_leave_the_mode_rules_to_the_plugin_hooks(self):
        # caveman and ponytail inject their rules into every subagent; a preloaded mode skill loaded them twice.
        for agent in (ROOT / "agents").glob("*.md"):
            line = re.search(r"^skills: \[(.*)\]$", agent.read_text(), re.M).group(1)
            self.assertFalse({"caveman:caveman", "ponytail:ponytail"} & set(line.split(", ")), agent.name)

    def test_no_composio(self):
        # The Composio connector is gone: a file that names it sends an agent to a missing tool.
        files = [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("agents/*.md"), HOOKS / "hooks.json", ROOT / "CLAUDE.md", ROOT / "README.md"]
        for f in files:
            self.assertNotIn("composio", f.read_text().lower(), str(f))

    def test_no_removed_agent_or_skill(self):
        # architect and the intent and plan skills gave way to plan mode; reviewer became qa.
        for f in [*ROOT.glob("skills/*/SKILL.md"), *ROOT.glob("agents/*.md"), ROOT / "CLAUDE.md", ROOT / "README.md"]:
            self.assertIsNone(re.search(r"`(architect|reviewer)`|intent\.md|[Vv]erify stage", f.read_text()), str(f))

    def test_ci_actions_are_pinned(self):
        for f in (ROOT / ".github" / "workflows").glob("*.yml"):
            for ref in re.findall(r"uses: (\S+)", f.read_text().split("jobs:", 1)[1]):
                self.assertTrue(ref.startswith("./") or re.search(r"@[0-9a-f]{40}$", ref), f"{f.name}: {ref}")

    def test_ai_review_gate(self):
        # The gate step itself: no result, a FAIL, or an Important finding stops the merge.
        text = (ROOT / ".github" / "workflows" / "ai-review.yml").read_text()
        script = textwrap.dedent(text.split("        run: |\n", 1)[1])
        finding = {"location": "a:1", "problem": "p", "fix": "f"}
        nit, important = {**finding, "severity": "Nit"}, {**finding, "severity": "Important"}
        for result, code in [("", 1), (json.dumps({"gate": "PASS", "summary": "s", "findings": [nit]}), 0),
                             (json.dumps({"gate": "FAIL", "summary": "s", "findings": []}), 1),
                             (json.dumps({"gate": "PASS", "summary": "s", "findings": [important]}), 1)]:
            env = {"PATH": os.environ["PATH"], "RESULT": result, "GITHUB_STEP_SUMMARY": "/dev/null"}
            done = subprocess.run(["bash", "-e", "-c", script], env=env, capture_output=True, text=True)
            self.assertEqual(done.returncode, code, result + done.stderr)

    def test_two_commands(self):
        commands = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md")
                          if re.search(r"^user-invocable: true$", p.read_text(), re.M))
        self.assertEqual(commands, ["author", "develop"])


if __name__ == "__main__":
    unittest.main()
