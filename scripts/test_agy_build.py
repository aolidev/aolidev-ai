"""The Antigravity files are up to date with the Claude files, and use only documented names (REC-2202)."""
import json
import re
import unittest

from agy_build import ROOT, TOOLS, body, extra, outputs, skill

# https://antigravity.google/docs/subagents/: "an unmapped or misspelled tool name ... may cause the subagent process to hang".
# The tool list of https://antigravity.google/docs/hooks/ ("Supported tools"), read 2026-12-16.
AGY_TOOLS = {"read_file", "write_file", "edit_file", "search_web", "run_command", "manage_task", "schedule",
             "call_mcp_tool", "list_resources", "read_resource", "invoke_subagent", "define_subagent", "send_message",
             "manage_subagents", "ask_question", "generate_image"}
CLAUDE_WORDS = re.compile(r"aolidev-ai:|ToolSearch|mcp__|WebFetch|WebSearch|Skill `")
TIERS = {"inherit", "flash", "pro"}  # both docs pages list these; flash_lite only one


def frontmatter(text):
    return text.split("---\n", 2)[1]


class Build(unittest.TestCase):
    def test_generated_files_are_up_to_date(self):
        out = outputs()
        stale = [str(p.relative_to(ROOT)) for p, text in out.items() if not p.exists() or p.read_text() != text]
        self.assertEqual(stale + [str(p) for p in extra(out)], [], "run: python3 scripts/agy_build.py")

    def test_a_skill_the_ref_lacks_is_extra(self):
        ghost = ROOT / "skills" / "ghost-skill" / "SKILL.md"
        ghost.parent.mkdir()
        try:
            ghost.write_text("---\nname: ghost-skill\n---\n")
            self.assertIn(ghost, extra(outputs()))
        finally:
            ghost.unlink(); ghost.parent.rmdir()

    def test_skills_are_built_from_the_ref_not_in_place(self):
        # In place, an earlier rewrite would stick: main's Skill `intent` must give today's rewrite.
        out = outputs()
        self.assertIn("(the `intent` skill)", out[ROOT / "skills" / "develop" / "SKILL.md"])

    def test_agents_use_documented_tools_models_and_existing_skills(self):
        # Antigravity reads agents/<name>.md and agents/<name>/agent.md: only the generated flat files may exist.
        self.assertEqual([p for p in (ROOT / "agents").iterdir() if p.suffix != ".md"], [])
        agents = sorted((ROOT / "agents").glob("*.md"))
        self.assertEqual(len(agents), 8)
        for agent in agents:
            head = frontmatter(agent.read_text())
            self.assertIn(f"name: {agent.stem}\n", head)
            self.assertNotRegex(head, r"(?m)^(tools|skills): \S")  # no Claude-format list left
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
        got = {a.stem: re.search(r"^model: (\w+)$", a.read_text(), re.M).group(1)
               for a in (ROOT / "agents").glob("*.md")}
        self.assertEqual(got, want)

    def test_skills_keep_antigravity_rules(self):
        for skill in (ROOT / "skills").glob("*/SKILL.md"):
            head = frontmatter(skill.read_text())
            self.assertIn(f"name: {skill.parent.name}\n", head)
            self.assertLessEqual(len(re.search(r"^description: (.*)$", head, re.M).group(1)), 1024, skill)
            if "user-invocable: false\n" in head:
                self.assertIn("disable-slash-command: true\n", head, skill)
            self.assertNotRegex(head, r"(?m)^(when_to_use|allowed-tools):", skill)

    def test_rules_hold_the_core_and_both_modes(self):
        text = (ROOT / "rules" / "AGENTS.md").read_text()
        self.assertTrue(text.startswith(body((ROOT / "CLAUDE.md").read_text())))
        self.assertIn("web_guard refuses `search_web` and `browser_*` calls", text)
        self.assertIn("CAVEMAN MODE ACTIVE — mode: ultracave\nPONYTAIL MODE ACTIVE — level: ultra", text)

    def test_tool_map_names_only_documented_tools(self):
        self.assertLessEqual(set(TOOLS.values()) - {None}, AGY_TOOLS)

    def test_generated_text_has_no_claude_only_words(self):
        files = [ROOT / "rules" / "AGENTS.md", *(ROOT / "agents").glob("*.md"), *(ROOT / "skills").glob("*/SKILL.md")]
        for f in files:
            self.assertIsNone(CLAUDE_WORDS.search(f.read_text()), f)

    def test_body_rewrites(self):
        self.assertEqual(body("Skill `aolidev-ai:my-voice`. Never WebSearch or WebFetch."),
                         "The `my-voice` skill. Never `search_web` or the browser.")
        self.assertEqual(body("- Skill `a` first. Skill `b`, then"), "- The `a` skill first. The `b` skill, then")
        self.assertEqual(body("**Skill `v`**: go\n  Skill `x` here"), "**The `v` skill**: go\n  The `x` skill here")
        self.assertEqual(body("follows Skill `intent`, section 2 of Skill `plan`."), "follows the `intent` skill, section 2 of the `plan` skill.")
        self.assertEqual(body("2. Load the tools: ToolSearch `select:` the Composio tools (`mcp__Composio__COMPOSIO_SEARCH_TOOLS`)."),
                         "2. Load the tools: `call_mcp_tool` runs the Composio tools (`COMPOSIO_SEARCH_TOOLS`).")

    def test_skill_frontmatter(self):
        src = ('---\nname: x\ndescription: Does x. Use before y.\nwhen_to_use: "Before y: always."\n'
               'allowed-tools: "Read, Bash"\nuser-invocable: false\n---\n# X\nSee `aolidev-ai:z`.\n')
        out = skill(src)
        self.assertEqual(out, '---\nname: x\ndescription: "Does x. Use before y. When to use: Before y: always."\n'
                              'user-invocable: false\ndisable-slash-command: true\n---\n# X\nSee `z`.\n')
        self.assertEqual(skill(out), out)
        # main changes when_to_use after a merge: the old fold is replaced, not kept.
        merged = out.replace("user-invocable", 'when_to_use: "After y."\nuser-invocable', 1)
        self.assertIn('description: "Does x. Use before y. When to use: After y."\n', skill(merged))
        # The text is there already: no fold.
        self.assertIn("description: Does y.\n", skill('---\nname: x\ndescription: Does y.\nwhen_to_use: "Does y."\n---\n'))

    def test_manifest_has_only_documented_keys(self):
        manifest = json.loads((ROOT / ".antigravity-plugin" / "plugin.json").read_text())
        self.assertEqual(sorted(manifest), ["description", "name", "version"])
        claude = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        # One release, one version: agy_sync brings main's bump, this manifest is bumped by hand.
        self.assertEqual((manifest["name"], manifest["version"]), (claude["name"], claude["version"]))


if __name__ == "__main__":
    unittest.main()
