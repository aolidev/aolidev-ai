"""Both folders hold the same skills and agents, each file loads in its tool, and the three tools stay on."""
import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ["author", "develop", "my-voice"]
AGENTS = ["debugger", "engineer", "mechanic", "specialist"]
ALLOWED = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
both = pytest.mark.parametrize("home", [ROOT / "anthropic", ROOT / "gemini"], ids=lambda p: p.name)


def fields(path):
    head = re.match(r"---\n(.*?)\n---\n", path.read_text(), re.S)
    assert head, f"{path}: no frontmatter"
    return yaml.safe_load(head.group(1))


@both
def test_skills_load(home):
    assert sorted(p.name for p in (home / "skills").iterdir()) == SKILLS
    for name in SKILLS:
        head = fields(home / "skills" / name / "SKILL.md")
        assert set(head) <= ALLOWED  # claude.ai refuses the upload on any other key
        assert head["name"] == name
        assert 0 < len(head["description"]) <= 1024 and not set("<>") & set(head["description"])
        assert set(head["metadata"]) == {"author", "version", "repository"}
        assert all(isinstance(value, str) for value in head["metadata"].values())
        if name != "my-voice":  # it needs no tool
            assert 0 < len(head["compatibility"]) <= 500


def test_skills_pre_approve_reads_only():
    reads = r"Read|Grep|Glob|Bash\(rtk --version\)|mcp__(claude_ai_)?Finops_MCP__recfo_(find|export|verify|query|list|read)_\w+"
    for name in SKILLS:
        tools = fields(ROOT / "anthropic/skills" / name / "SKILL.md").get("allowed-tools", "")
        assert not re.sub(reads, "", tools).strip(), f"{name}: {tools}"


@both
def test_agents_load_and_set_a_model(home):
    assert sorted(p.stem for p in (home / "agents").iterdir()) == AGENTS
    models = {"anthropic": {"sonnet", "opus", "fable"}, "gemini": {"flash_lite", "flash", "pro"}}[home.name]
    develop = (home / "skills/develop/SKILL.md").read_text()
    for name in AGENTS:
        head = fields(home / "agents" / f"{name}.md")
        assert head["name"] == name
        assert head["model"] in models
        if name != "debugger":  # it commits nothing
            assert "`<type>: <what changes>`" in (home / "agents" / f"{name}.md").read_text()
        assert re.search(rf"\| `{name}` \| `{head['model']}`", develop), f"{name}: other model in develop"


@both
def test_linked_files_exist(home):
    for doc in [*home.rglob("*.md"), ROOT / "README.md", *(ROOT / "docs").rglob("*.md")]:
        for link in re.findall(r"\]\(([^)#:]+)\)", doc.read_text()):
            assert (doc.parent / link).is_file(), f"{doc}: {link}"


@both
@pytest.mark.parametrize("name", ["author", "develop"])
def test_workflows_keep_the_tools_on(home, name):
    text = (home / "skills" / name / "SKILL.md").read_text()
    section = text.split("## Always on\n")[1].split("\n## ")[0]
    for tool in ("**caveman**, level `ultracave`", "**ponytail**, version 5 or newer, level `ultra`", "**rtk**"):
        assert tool in section
    assert "**Gate.**" in section and "**Agents.**" in section
    assert "then go on" not in section  # a missing tool stops the work


def test_shared_files_are_identical():
    def shared(home):
        return {
            str(p.relative_to(home)): p.read_bytes()
            for p in (home / "skills").rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.parent.name not in ("author", "develop")
        }
    assert shared(ROOT / "anthropic") == shared(ROOT / "gemini")


def test_shared_text_is_identical():
    def body(path):
        return path.read_text().split("\n---\n", 1)[1]

    def sections(home):
        text = (home / "skills/develop/SKILL.md").read_text().replace("`AGENTS.md` or `CLAUDE.md`", "`AGENTS.md`")
        return [text.split(f"## {name}\n")[1].split("\n## ")[0] for name in ("Rules", "Names", "Start from dev")]
    claude, gemini = ROOT / "anthropic", ROOT / "gemini"
    for name in AGENTS:
        assert body(claude / f"agents/{name}.md") == body(gemini / f"agents/{name}.md")
    assert sections(claude) == sections(gemini)


def test_settings():
    settings = json.loads((ROOT / ".claude/settings.json").read_text())
    assert settings["env"] == {"CAVEMAN_DEFAULT_MODE": "ultracave", "PONYTAIL_DEFAULT_MODE": "ultra"}
    assert settings["enabledPlugins"] == {"caveman@caveman": True, "ponytail@ponytail": True}
    gemini = json.loads((ROOT / "gemini/settings.json").read_text())["permissions"]
    for command in ("git push --force", "git commit --no-verify"):
        assert {f"command({command})", f"command(rtk {command})"} <= set(gemini["deny"])
