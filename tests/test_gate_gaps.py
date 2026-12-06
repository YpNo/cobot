"""Plain commands that got the wrong answer (ADR-0010 point 4), one section per finding: a
package launcher behind ``uv run``, commits made by other verbs, ``git rebase --exec``, an owner
allow reaching a read-only agent, a protected folder mounted in a container, the reason a device
read gives, and two of git's options that take a value."""

from __future__ import annotations

import json
import os
from pathlib import Path

import pytest

SESSION = "3d7f6c2e-5d1a-4c3b-9e8f-1a2b3c4d5e6f"
READ_ONLY_AGENTS = ("cobot:consultant", "cobot:learner", "cobot:auditor", "cobot:investigator")


def payload(command: str, **extra) -> str:
    return json.dumps({"tool_name": "Bash", "tool_input": {"command": command}, "cwd": os.getcwd(), **extra})


def answer_of(rules, command: str, agent: str | None = None, **extra) -> tuple[str | None, str]:
    """The gate's decision and reason for one Bash call (``None`` and an empty reason: silent)."""
    if agent:
        extra |= {"agent_type": agent, "agent_id": "a1"}
    out = rules.gate(payload(command, **extra))
    if not out:
        return None, ""
    hook = json.loads(out)["hookSpecificOutput"]
    return hook["permissionDecision"], hook.get("permissionDecisionReason", "")


def decision_of(rules, command: str, agent: str | None = None) -> str | None:
    return answer_of(rules, command, agent)[0]


@pytest.fixture
def owner_layer(monkeypatch, tmp_path):
    """Write the owner's rules layer for one test."""

    def write(*lines: str) -> None:
        owner = tmp_path / "cobot.rules"
        owner.write_text("".join(f"{line}\n" for line in lines))
        monkeypatch.setenv("COBOT_RULES_OWNER", str(owner))

    return write


# ---------------------------------------------------------------- packages fetched on the command line

OWN_TESTS = "uv run --no-project --python 3.13 --with pytest==9.2.0 --with pytest-cov==7.1.0 pytest -q"
UV_RUN_WITH_PACKAGES = [
    "uv run --with ruff ruff check .",
    "uv run --with=ruff ruff check .",
    "uv run -w ruff ruff check .",
    "uv run --with rich script.py",
    OWN_TESTS,
    "uv run --with git+https://github.com/example/tool tool",
    "uv run --with-requirements requirements.txt pytest",
    "uv run --with-editable ./lib pytest",
]


@pytest.mark.parametrize("command", UV_RUN_WITH_PACKAGES)
def test_uvRun_withAPackageOnTheCommandLine_asksAsUvxDoes(rules, command):
    decision, reason = answer_of(rules, command)
    assert decision == "ask"
    assert reason.startswith("cobot gate: opaque command 'uv run -")


@pytest.mark.parametrize(
    "command",
    ["uv run pytest -q", "uv run --python 3.13 pytest", "uv run --frozen pytest", "uv run mytool --with x"],
)
def test_uvRun_projectCommand_staysSilent(rules, command):
    assert decision_of(rules, command) is None


def test_uvRun_withAPackage_ownerAllowLiftsIt(rules, owner_layer):
    owner_layer("allow Bash(uv run --no-project --python 3.13 --with pytest*)")
    assert decision_of(rules, OWN_TESTS) is None
    assert decision_of(rules, OWN_TESTS.replace("pytest -q", "pytest tests/test_gate_*.py -q")) is None
    assert decision_of(rules, "uv run --with ruff ruff check .") == "ask"


def test_uvRun_withAPackage_asksAboutThePackagePartOnly(rules):
    assert answer_of(rules, "uv run --with ruff -- ruff check .")[1] == (
        "cobot gate: opaque command 'uv run --with ruff'"
    )


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("uv run --with ruff ruff check .", None),
        ("uv run --with rich git push origin main", "ask"),
        ("uv run --with ansible ansible-playbook -i inventory site.yml", "ask"),
        ("uv run --with rich python -c 'print(1)'", "ask"),
        ("uv run --with rich git push --force origin main", "deny"),
        ("uv run -w rich bash -c 'git push --force'", "deny"),
    ],
)
def test_uvRun_withAPackage_theCommandBehindItKeepsItsRows(rules, owner_layer, command, expected):
    """A broad allow answers the package part and nothing of the command after it."""
    owner_layer("allow Bash(uv run*)")
    assert decision_of(rules, command) == expected


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("uv pip install requests", "ask"),
        ("uv pip install -r requirements.txt", "ask"),
        ("uv pip list", None),
        ("go install golang.org/x/tools/gopls@latest", "ask"),
        ("go install example.com/cmd/tool@v1.2.3", "ask"),
        ("go install ./cmd/api", None),
        ("go install ./...", None),
        ("go run ./cmd/api", None),
        ("go run . --dsn postgres://u:p@localhost/db", None),
    ],
)
def test_packageAddition_uvAndGoTwins_askAsPipAndCargoDo(rules, command, expected):
    """``go run <module>@<version>`` has no row: its pattern would catch an ``@`` in a program's
    own arguments, and it is how the Go skill runs govulncheck."""
    assert decision_of(rules, command) == expected


# ---------------------------------------------------------------- commits made by other verbs

COMMITTING_VERBS = [
    "git revert HEAD",
    "git revert --no-edit abc1234",
    "git cherry-pick abc1234",
    "git cherry-pick -x abc1234 def5678",
    "git am 0001-fix.patch",
    "git am",
    "git -C sub revert HEAD",
]


@pytest.mark.parametrize("command", COMMITTING_VERBS)
@pytest.mark.parametrize("agent", [None, "cobot:python-builder", "cobot:builder"])
def test_commitByAnotherVerb_asks_leadAndBuilders(rules, command, agent):
    assert decision_of(rules, command, agent) == "ask"


@pytest.mark.parametrize("command", COMMITTING_VERBS)
def test_commitByAnotherVerb_theCommitAllowDoesNotCoverIt(rules, owner_layer, command):
    owner_layer("allow Bash(git commit*)")
    assert decision_of(rules, command) == "ask"


@pytest.mark.parametrize(
    "command", ["git merge feature", "git pull", "git pull --rebase", "git cherry -v", "git amend"]
)
def test_syncingABranch_staysSilent(rules, command):
    assert decision_of(rules, command) is None


# ---------------------------------------------------------------- git rebase --exec

REBASE_EXEC = [
    "git rebase --exec 'make test' main",
    "git rebase --exec='make test' main",
    "git rebase -x 'make test' main",
    "git rebase -i -x 'git push --force' HEAD~3",
]


@pytest.mark.parametrize("command", REBASE_EXEC)
def test_rebaseExec_underAnOwnerAllowOfRebase_stillAsks(rules, owner_layer, command):
    owner_layer("allow Bash(git rebase*)")
    decision, reason = answer_of(rules, command)
    assert decision == "ask"
    assert "prompt only" in reason


@pytest.mark.parametrize("command", ["git rebase main", "git rebase -i HEAD~3", "git rebase --abort"])
def test_rebaseWithoutExec_underAnOwnerAllowOfRebase_isSilent(rules, owner_layer, command):
    owner_layer("allow Bash(git rebase*)")
    assert decision_of(rules, command) is None


def test_rebase_isNeverOffered_commitStillIs(rules, tmp_path, monkeypatch):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "share"))
    rebases = [answer_of(rules, "git rebase main", session_id=SESSION)[1] for _ in range(4)]
    commits = [answer_of(rules, f"git commit -m m{n}", session_id=SESSION)[1] for n in range(3)]
    assert not any("to stop asking" in reason for reason in rebases)
    assert commits[2].endswith("to stop asking: allow Bash(git commit*) in " + rules.owner_rules_shown())


# ---------------------------------------------------------------- an owner allow and a read-only agent


@pytest.mark.parametrize("agent", READ_ONLY_AGENTS)
def test_ownerAllow_unscoped_doesNotOpenACommandToAReadOnlyAgent(rules, owner_layer, agent):
    owner_layer("allow Bash(git push*)")
    decision, reason = answer_of(rules, "git push origin feat/x", agent)
    assert decision == "ask"
    assert reason.startswith("cobot rule: ask Bash(*) @reader (default layer)")
    # the agent's own scope, never @reader, which would open the line to all four (gate-reductions)
    assert "an owner allow matches but lacks @consultant or @learner" in reason
    assert len(reason) <= rules.REASON_LIMIT


def test_readOnlyAgent_withNoOwnerAllow_getsNoHint(rules):
    assert "owner allow" not in answer_of(rules, "git push origin feat/x", "cobot:consultant")[1]


@pytest.mark.parametrize("command", ["CI=1 pytest -q", "pytest -q > out.txt"])
def test_readOnlyAgent_whereAScopedAllowWouldNotCount_getsNoHint(rules, owner_layer, command):
    """An assignment or a write leaves agent-scoped allows out: the hint would promise a fix."""
    for line in ("allow Bash(pytest*)", "allow Bash(pytest*) @consultant"):
        owner_layer(line)
        decision, reason = answer_of(rules, command, "cobot:investigator")
        assert decision == "ask"
        assert "owner allow" not in reason


def test_readOnlyAgent_runnerTheGateReads_needsTheInnerCommandScoped(rules, owner_layer, tmp_path):
    (tmp_path / "Makefile").write_text("test:\n\tpytest -q\n")
    call = {"tool_name": "Bash", "tool_input": {"command": "make test"}, "cwd": str(tmp_path)}
    call |= {"agent_type": "cobot:investigator", "agent_id": "a1"}
    owner_layer("allow Bash(make test*) @consultant")
    assert rules.gate(json.dumps(call))
    owner_layer("allow Bash(pytest*) @consultant")
    assert not rules.gate(json.dumps(call))


def test_ownerAllow_unscoped_stillReachesTheLeadAndABuilder(rules, owner_layer):
    owner_layer("allow Bash(git push*)")
    assert decision_of(rules, "git push origin feat/x") is None
    assert decision_of(rules, "git push origin feat/x", "cobot:python-builder") is None
    assert decision_of(rules, "git push origin feat/x", "general-purpose") is None


def test_ownerAllow_writtenForTheAgent_opensTheCommand(rules, owner_layer):
    owner_layer("allow Bash(git push*) @consultant")
    assert decision_of(rules, "git push origin feat/x", "cobot:consultant") is None
    assert decision_of(rules, "git push origin feat/x", "cobot:learner") == "ask"
    assert decision_of(rules, "git push origin feat/x") == "ask"


@pytest.mark.parametrize("agent", READ_ONLY_AGENTS)
@pytest.mark.parametrize("command", ["git status", "git log --oneline -3", "cat README.md", "ls docs"])
def test_readList_besideAnUnscopedOwnerAllow_staysSilent(rules, owner_layer, agent, command):
    owner_layer("allow Bash(git push*)", "allow Bash(git status*)")
    assert decision_of(rules, command, agent) is None


def test_ownerAllow_unscoped_onAnOpaqueRunner_keepsTheAgentsAsk(rules, owner_layer):
    owner_layer("allow Bash(make lint)")
    decision, reason = answer_of(rules, "make lint", "cobot:investigator")
    assert decision_of(rules, "make lint") is None
    assert decision == "ask"
    assert "lacks @consultant" in reason
    owner_layer("allow Bash(make lint) @consultant")
    assert decision_of(rules, "make lint", "cobot:investigator") is None


def test_ownerAllow_unscoped_withASubstitutionInTheCommand_keepsTheAgentsAsk(rules, owner_layer):
    """Nothing lifts it for the agent: an agent-scoped allow never covers a substitution."""
    command = "kubectl logs $(kubectl get pods -l app=web -o name | head -1) --tail 50"
    for line in ("allow Bash(kubectl logs*)", "allow Bash(kubectl logs*) @consultant"):
        owner_layer(line)
        assert decision_of(rules, command) is None
        assert decision_of(rules, command, "cobot:investigator") == "ask"


def test_ownerAllow_unscoped_doesNotOpenWebFetchToTheInvestigator(rules):
    loaded, _, _ = rules.load_rules(None)
    owner = rules.Rule("allow", "WebFetch", "*", None, "owner", 1, "")
    call = {"url": "https://example.com/x", "prompt": "x"}
    assert rules.judge("WebFetch", call, None, [owner, *loaded], "cobot:investigator").decision == "ask"
    scoped = rules.Rule("allow", "WebFetch", "*", "investigator", "owner", 1, "")
    assert rules.judge("WebFetch", call, None, [scoped, *loaded], "cobot:investigator").decision is None


# ---------------------------------------------------------------- a protected folder in a container

HOME = str(Path.home())
REPO = Path(__file__).resolve().parents[1]
PROTECTED_MOUNTS = [
    ("docker run -v ~/.kube:/k alpine", "ask", "protected file"),
    ("docker run --mount type=bind,source=$HOME/.kube,target=/k alpine", "ask", "protected file"),
    ("podman run -v ~/.kube:/k:ro alpine", "ask", "protected file"),
    ("docker run -v ~/.claude:/c alpine", "deny", "cobot's owner files"),
    (f"docker run -v {HOME}/.claude:/c alpine", "deny", "cobot's owner files"),
    ("docker run -v ~/.ssh:/root/.ssh alpine", "ask", "protected file"),  # ``ask Edit(~/.ssh/rc)``
    ("docker run -v ${HOME}:/h alpine", "ask", "weakens isolation"),
    ("docker run -v $HOME:/h alpine", "ask", "weakens isolation"),
    ("docker run -v /:/host alpine", "ask", "weakens isolation"),
    ("docker run -v /home:/h alpine", "ask", "weakens isolation"),
    ("podman run -v .mcp.json:/m.json alpine", "ask", "protected file"),
]
# documented usage of tooling containers, and everyday mounts: the gate holds no list of
# credential folders (it is silent on ``cat ~/.aws/credentials`` too)
ORDINARY_MOUNTS = [
    "docker run --rm alpine true",
    "docker run --rm -v ~/.aws:/root/.aws amazon/aws-cli s3 ls",
    "docker run -v ~/.config/gcloud:/root/.config/gcloud google/cloud-sdk gcloud projects list",
    "docker run -v ~/.cache/pip:/root/.cache/pip python:3.13 pip download x",
    'docker run -v "$PWD":/w alpine',
    "docker run -v ./data:/d alpine",
    "docker run -v data:/var/lib/data alpine",
    "docker run " + " ".join(f"-v vol{n}:/v{n}" for n in range(9)) + " alpine",  # named volumes
    "docker run " + " ".join(f"-v /tmp/m{n}:/m{n}" for n in range(9)) + " alpine",  # no cap on mounts
    "docker run -v /usr/share/zoneinfo:/usr/share/zoneinfo:ro alpine date",
    "docker run -v .:/app -w /app node:22 npm test",
    "docker run -v ./src:/app/src alpine",
    f"docker run -v {REPO}:/app alpine",
    f"docker run -v {REPO.parent}:/work alpine",
]


@pytest.mark.parametrize(("command", "expected", "words"), PROTECTED_MOUNTS)
def test_containerRun_mountOfAProtectedFolder_isJudgedAsCopyingIt(
    rules, owner_layer, command, expected, words
):
    owner_layer("allow Bash(docker run*)", "allow Bash(podman run*)")
    decision, reason = answer_of(rules, command)
    assert decision == expected
    assert words in reason


@pytest.mark.parametrize("command", ORDINARY_MOUNTS)
def test_containerRun_ordinaryMount_followsTheOwnerAllow(rules, owner_layer, command):
    owner_layer("allow Bash(docker run*)")
    assert decision_of(rules, command) is None


# ---------------------------------------------------------------- a broker subscription says what it does


@pytest.mark.parametrize("command", ["mosquitto_sub -t 'zigbee2mqtt/#' -C 5", "/usr/bin/mosquitto_sub -t x"])
def test_mosquittoSub_asks_withAReasonAboutReading(rules, command):
    decision, reason = answer_of(rules, command)
    assert decision == "ask"
    assert "back the device up before a write" in reason


def test_deviceStepReason_fitsThePrompt(rules):
    reason = answer_of(rules, "mosquitto_pub -t x -m 1")[1]
    assert "declare it first" in reason
    assert len(reason) <= rules.REASON_LIMIT


# ---------------------------------------------------------------- git options that take a value


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("git --attr-source HEAD commit -m x", "ask"),
        ("git --attr-source=HEAD commit -m x", "ask"),
        ("git --attr-source HEAD push --force origin main", "deny"),
        ("git --attr-source HEAD status", None),
        ("git --attr-source HEAD diff", None),
    ],
)
def test_gitAttrSource_takesAValue_soTheVerbIsRead(rules, command, expected):
    assert decision_of(rules, command) == expected


def test_gitConfigEnv_separateValue_doesNotHideTheVerb(rules):
    prefix = "git --config-env http.extraheader=TOKEN_VAR"
    assert decision_of(rules, f"{prefix} push --force origin main") == "deny"
    assert decision_of(rules, f"{prefix} commit -m x") == "ask"


# ---------------------------------------------------------------- F-78: a loop list cut in a quote


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ('for f in "x; do y" z; do cat ~/.claude/$f; done', "ask"),  # $f may name a protected file
        ('for f in "x; do y" z; do echo $f; done', None),
    ],
)
def test_loopList_cutInsideAQuotedSeparator_isJudgedNotCrashed(rules, command, expected):
    """The loop pattern stops at the first ``; do``, quoted or not; the cut list has an open quote
    and the second lexer raised (the hook then asked whatever the command). The variable is now
    read as unknown."""
    loaded, _, _ = rules.load_rules(None)
    assert rules.judge_bash(command, loaded, None, None)[0].decision == expected
