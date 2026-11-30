"""No cobot agent commits: one default ``never`` row per builder and per read-only scope, so the
owner's ``allow Bash(git commit*)`` silences the lead's commits and leaves every agent refused."""

from __future__ import annotations

import json
import os
import re

import pytest
from conftest import PLUGIN

BUILDERS = sorted(path.stem for path in (PLUGIN / "agent-defs").glob("*builder.md"))
COMMIT_FORMS = (
    "git commit -m x",
    "git commit --amend --no-edit",
    "git add -A && git commit -m x",
    "git -C sub commit -m x",
)
READ_ONLY_SCOPES = ("consultant", "learner")
READ_ONLY_AGENTS = ("cobot:consultant", "cobot:learner", "cobot:auditor", "cobot:investigator")
OTHER_GIT_WORK = ("git status", "git add -A", "git diff --stat", "git log --oneline -3")
OWNER_ALLOW = "allow Bash(git commit*)\n"


def payload(command: str, **extra) -> str:
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": os.getcwd(), **extra})


def decision_of(rules, command: str, agent: str | None = None) -> str | None:
    extra = {"agent_type": agent, "agent_id": "a1"} if agent else {}
    out = rules.gate(payload(command, **extra))
    return json.loads(out)["hookSpecificOutput"]["permissionDecision"] if out else None


@pytest.fixture
def owner_allows_commits(monkeypatch, tmp_path):
    owner = tmp_path / "cobot.rules"
    owner.write_text(OWNER_ALLOW)
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner))


def test_builders_areTheSixAgentDefinitions():
    assert BUILDERS == [
        "builder",
        "go-builder",
        "python-builder",
        "rust-builder",
        "terraform-builder",
        "typescript-builder",
    ]


@pytest.mark.parametrize("scope", [*BUILDERS, *READ_ONLY_SCOPES])
def test_defaultRules_everyAgentScope_hasItsCommitRow(rules, scope):
    rows = {rule.text() for rule in rules.load_rules(None)[0] if rule.layer == "default"}
    assert f"never Bash(git commit*) @{scope}" in rows


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("command", COMMIT_FORMS)
def test_gate_builderCommit_isDenied(rules, builder, command):
    assert decision_of(rules, command, f"cobot:{builder}") == "deny"
    assert decision_of(rules, command, builder) == "deny"


@pytest.mark.parametrize("builder", BUILDERS)
def test_gate_builderCommit_withOwnerAllow_staysDenied(rules, owner_allows_commits, builder):
    assert decision_of(rules, "git commit -m x", f"cobot:{builder}") == "deny"


def test_gate_leadCommit_withOwnerAllow_isSilent(rules, owner_allows_commits):
    assert decision_of(rules, "git commit -m x") is None
    assert decision_of(rules, "git add -A && git commit -m x") is None


def test_gate_leadCommit_withoutOwnerAllow_stillAsks(rules):
    assert decision_of(rules, "git commit -m x") == "ask"


def test_gate_leadCommit_withOwnerAllow_keepsTheTrailerNever(rules, owner_allows_commits):
    assert decision_of(rules, "git commit -m 'x\n\nCo-Authored-By: a <a@b.c>'") == "deny"


@pytest.mark.parametrize("builder", BUILDERS)
@pytest.mark.parametrize("command", OTHER_GIT_WORK)
def test_gate_builderOtherGitWork_isSilent(rules, builder, command):
    assert decision_of(rules, command, f"cobot:{builder}") is None


def test_gate_builderCommit_reasonSaysWhoCommits(rules):
    out = json.loads(rules.gate(payload("git commit -m x", agent_type="cobot:python-builder", agent_id="a1")))
    assert "the lead commits" in out["hookSpecificOutput"]["permissionDecisionReason"]


def agents_with_bash() -> list[str]:
    """Every agent cobot ships whose tool list holds Bash, by its definition's file name."""
    definitions = sorted((PLUGIN / "agent-defs").glob("*.md"))
    return [path.stem for path in definitions if re.search(r"^tools:.*\bBash\b", path.read_text(), re.M)]


@pytest.mark.parametrize("name", agents_with_bash())
def test_gate_everyShippedAgentWithBash_cannotCommitUnderTheOwnerAllow(rules, owner_allows_commits, name):
    assert decision_of(rules, "git commit -m x", f"cobot:{name}") == "deny"


def test_agentsWithBash_areTheTenKnown():
    assert len(agents_with_bash()) == 10
    assert "challenger" not in agents_with_bash()


@pytest.mark.parametrize("agent", READ_ONLY_AGENTS)
def test_gate_readOnlyAgentCommit_withOwnerAllow_isDenied(rules, owner_allows_commits, agent):
    assert decision_of(rules, "git commit -m x", agent) == "deny"


@pytest.mark.parametrize("agent", ["general-purpose", "my-own-agent"])
def test_gate_foreignAgentCommit_followsThePlainRow(rules, agent):
    assert decision_of(rules, "git commit -m x", agent) == "ask"
