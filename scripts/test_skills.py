"""Each skill meets the upload rules of claude.ai, each file it links to exists, and both workflows keep the three tools on."""
import json
import re
from pathlib import Path

import pytest

SKILLS = Path(__file__).resolve().parents[1] / ".claude/skills"
FOLDERS = sorted(p.parent for p in SKILLS.glob("*/SKILL.md"))
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}


def test_the_three_skills_are_there():
    assert [p.name for p in FOLDERS] == ["author", "develop", "my-voice"]


@pytest.mark.parametrize("skill", FOLDERS, ids=lambda p: p.name)
def test_skill_can_be_uploaded(skill):
    head = re.match(r"---\n(.*?)\n---\n", (skill / "SKILL.md").read_text(), re.S)
    assert head, "no frontmatter"
    fields = dict(line.split(": ", 1) for line in head.group(1).splitlines())
    assert set(fields) <= ALLOWED
    assert fields["name"] == skill.name
    assert 0 < len(fields["description"].strip('"')) <= 1024


@pytest.mark.parametrize("doc", sorted(SKILLS.rglob("*.md")), ids=lambda p: str(p.relative_to(SKILLS)))
def test_linked_files_exist(doc):
    for link in re.findall(r"\]\(([^)#:]+)\)", doc.read_text()):
        assert (doc.parent / link).is_file(), link


@pytest.mark.parametrize("name", ["author", "develop"])
def test_workflows_keep_the_tools_on(name):
    text = (SKILLS / name / "SKILL.md").read_text()
    section = text.split("## Always on\n")[1].split("\n## ")[0]
    for tool in ("**caveman**, level `ultracave`", "**ponytail**, version 5 or newer, level `ultra`", "**rtk**"):
        assert tool in section
    assert "**Gate.**" in section and "**Agents.**" in section
    assert "then go on" not in section  # a missing tool stops the work


def test_project_settings_turn_the_tools_on():
    settings = json.loads((SKILLS.parent / "settings.json").read_text())
    assert settings["env"] == {"CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra"}
    assert settings["enabledPlugins"] == {"caveman@caveman": True, "ponytail@ponytail": True}
