"""A builder cannot edit the spec it is judged by (spec builder-spec-lock, F-83): one default
``never`` row per builder and per edit tool, as for ``git commit``."""

from __future__ import annotations

import json

import pytest
from conftest import PLUGIN

BUILDERS = sorted(path.stem for path in (PLUGIN / "agent-defs").glob("*builder.md"))
EDIT_TOOLS = ("Edit", "Write", "MultiEdit", "NotebookEdit")
OTHER_AGENTS = (None, "cobot:challenger", "cobot:consultant", "general-purpose", "my-own-agent")
OTHER_FILES = (
    "src/app.py",
    "tests/test_app.py",
    "specs/api.md",
    ".agent/CONTEXT.md",
    ".agent/knowledge/python.md",
    "docs/specs/x.md",
)


def decision_of(rules, tool: str, path: str, agent: str | None, cwd: str) -> str | None:
    key = "notebook_path" if tool == "NotebookEdit" else "file_path"
    extra = {"agent_type": agent, "agent_id": "a1"} if agent else {}
    out = rules.gate(json.dumps({"tool_name": tool, "tool_input": {key: path}, "cwd": cwd, **extra}))
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else None


@pytest.fixture
def repo(tmp_path):
    (tmp_path / ".agent" / "specs").mkdir(parents=True)
    (tmp_path / ".agent" / "specs" / "x.md").write_text("# spec\n")
    return tmp_path


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("tool", ["Edit", "Write"])
def test_defaultRules_everyBuilder_hasItsSpecRows(rules, builder, tool):
    rows = {rule.text() for rule in rules.load_rules(None)[0] if rule.layer == "default"}
    assert f"never {tool}(.agent/specs/*) @{builder}" in rows


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("tool", EDIT_TOOLS)
def test_gate_builderEditsASpec_isDenied(rules, repo, builder, tool):
    assert decision_of(rules, tool, ".agent/specs/x.md", f"cobot:{builder}", str(repo)) == "deny"
    assert decision_of(rules, tool, ".agent/specs/x.md", builder, str(repo)) == "deny"


@pytest.mark.parametrize(
    "path",
    [
        "{repo}/.agent/specs/x.md",
        "./.agent/specs/x.md",
        ".agent/specs/new.md",
        ".agent/specs/sub/y.md",
        "src/../.agent/specs/x.md",
        "tests/fixtures/.agent/specs/x.md",
        ".Agent/Specs/x.md",
        ".claude/worktrees/lane/.agent/specs/x.md",
    ],
)
def test_gate_builderEditsASpec_byAnySpelling_isDenied(rules, repo, path):
    spelled = path.format(repo=repo)
    assert decision_of(rules, "Edit", spelled, "cobot:python-builder", str(repo)) == "deny"


def test_gate_builderEditsASpec_throughALinkedFolder_isDenied(rules, repo):
    (repo / "notes").symlink_to(repo / ".agent" / "specs")
    assert decision_of(rules, "Write", "notes/x.md", "cobot:go-builder", str(repo)) == "deny"


def test_gate_builderEditsASpec_fromASubfolder_isDenied(rules, repo):
    (repo / "src").mkdir()
    assert decision_of(rules, "Edit", "../.agent/specs/x.md", "cobot:builder", str(repo / "src")) == "deny"


@pytest.mark.parametrize("agent", OTHER_AGENTS)
@pytest.mark.parametrize("tool", ["Edit", "Write"])
def test_gate_anyoneElseEditsASpec_isSilent(rules, repo, agent, tool):
    assert decision_of(rules, tool, ".agent/specs/x.md", agent, str(repo)) is None


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("path", OTHER_FILES)
def test_gate_builderEditsAnotherFile_isSilent(rules, repo, builder, path):
    assert decision_of(rules, "Edit", path, f"cobot:{builder}", str(repo)) is None


@pytest.mark.parametrize("command", ["cat .agent/specs/x.md", "grep -n T01 .agent/specs/x.md"])
def test_gate_builderReadsASpec_isSilent(rules, repo, command):
    payload = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(repo)}
    assert not rules.gate(json.dumps({**payload, "agent_type": "cobot:python-builder", "agent_id": "a1"}))


def test_gate_builderEditsASpec_reasonSaysWhoOwnsIt(rules, repo):
    payload = {"tool_name": "Edit", "tool_input": {"file_path": ".agent/specs/x.md"}, "cwd": str(repo)}
    out = json.loads(
        rules.gate(json.dumps({**payload, "agent_type": "cobot:rust-builder", "agent_id": "a1"}))
    )
    assert "the lead owns the spec" in out["hookSpecificOutput"]["permissionDecisionReason"]


def test_builderPrompts_keepTheSentenceTheRowsEnforce():
    for builder in BUILDERS:
        text = (PLUGIN / "agent-defs" / f"{builder}.md").read_text()
        assert "specs" in text, builder
