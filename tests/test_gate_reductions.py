"""Gate reductions (spec gate-reductions): A1 writes the read rows the consultant and the learner
share once, under ``@reader``; A4 drops rows a broader row of the same answer already covers. Both
keep every answer; B2 stops reading loader variables and search paths (ADR-0010 point 3)."""

from __future__ import annotations

import re

import pytest
from conftest import PLUGIN

DEFAULT_RULES = PLUGIN / "policy" / "default.rules"
SCOPED_ROW = re.compile(r"^(\w+) (.+?) @(\w[\w:-]*)(.*)$")


def decide(rules, command, agent=None, extra=()):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, [*extra, *loaded], agent)[0]


def scoped_rows() -> dict[str, set[tuple[str, str, str]]]:
    found: dict[str, set[tuple[str, str, str]]] = {}
    for line in DEFAULT_RULES.read_text(encoding="utf-8").splitlines():
        match = SCOPED_ROW.match(line)
        if match:
            found.setdefault(match[3], set()).add((match[1], match[2], match[4].strip()))
    return found


def test_readRows_areWrittenOnce_neverTwiceAcrossTheReadScopes():
    rows = scoped_rows()
    assert not rows.get("learner"), rows.get("learner")  # every learner row is shared
    assert not rows["consultant"] & rows["reader"]
    assert ("ask", "Bash(*)", "") in rows["reader"]


@pytest.mark.parametrize(
    ("agent", "reaches"),
    [
        ("cobot:consultant", True),
        ("cobot:learner", True),
        ("cobot:auditor", True),
        ("cobot:investigator", True),
        ("consultant", True),
        ("learner", True),
        ("foo:consultant", True),  # as @consultant matches it
        ("reader", False),  # no agent carries the scope by its own name
        ("foo:reader", False),
        ("cobot:builder", False),
        (None, False),
    ],
)
def test_readerScope_reachesWhatConsultantOrLearnerReaches(rules, agent, reaches):
    assert rules.agent_matches("reader", agent) is reaches


READ_ONLY = ["cobot:consultant", "cobot:learner", "cobot:auditor", "cobot:investigator"]


@pytest.mark.parametrize("agent", READ_ONLY)
def test_readOnlyAgent_stillAsksOutsideItsList_andReadsItsList(rules, agent):
    assert decide(rules, "pip download x", agent).decision == "ask"
    assert decide(rules, "git status", agent).decision is None
    assert decide(rules, "git commit -m x", agent).decision == "deny"


def test_consultantOwnRows_doNotReachTheLearner(rules):
    own = sorted(scoped_rows()["consultant"])
    assert own, "the consultant keeps rows of its own"
    decision, body, _ = own[0]
    assert decision in ("allow", "never", "ask") and body.startswith(("Bash(", "WebFetch("))


def test_unscopedOwnerAllow_hintNamesTheAgentsScope_neverReader(rules):
    owner = rules.Rule("allow", "Bash", "pip download*", None, "owner", 1, "")
    answer = decide(rules, "pip download x", "cobot:learner", extra=[owner])
    assert answer.decision == "ask"
    assert "lacks @consultant or @learner" in answer.hint and "@reader" not in answer.hint


def test_ownerAllowScopedToReader_liftsForEveryReadOnlyAgent(rules):
    owner = rules.Rule("allow", "Bash", "pip download*", "reader", "owner", 1, "")
    for agent in ("cobot:consultant", "cobot:learner", "cobot:investigator"):
        assert decide(rules, "pip download x", agent, extra=[owner]).decision is None


@pytest.mark.parametrize(
    ("command", "decision"),
    [
        ("git push origin main --force-with-lease", "deny"),  # never git push * --force*
        ("npm config delete registry", "ask"),  # ask npm config del*, same note
        ("docker rmi alpine", "ask"),  # ask docker rm*
        ("glab issue delete 3", "deny"),  # kept: sync's del:* needs a word boundary on the host
        ("npm adduser", "ask"),  # kept: its note is the only reason text
    ],
)
def test_droppedCoveredRows_keepTheirFormsAnswer(rules, command, decision):
    assert decide(rules, command).decision == decision


def test_promptOnlyRebaseExec_isKept_soNoAllowLiftsIt(rules):
    owner = rules.Rule("allow", "Bash", "git rebase*", None, "owner", 1, "")
    assert decide(rules, "git rebase -i HEAD~3 --exec 'make test'", extra=[owner]).decision == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "NODE_OPTIONS=--require ./x.js node app.js",  # as unread as `node x.js`, which is silent
        "LD_PRELOAD=./x.so ls",
        "DYLD_INSERT_LIBRARIES=./x.dylib ls",
        "export JAVA_TOOL_OPTIONS=-javaagent:agent.jar",
        "PYTHONSTARTUP=./s.py python3 app.py",
        "PERL5OPT=-Mx perl app.pl",
        "GTK_PATH=/opt/x ls",
        "PYTHONPATH=/tmp/x python3 app.py",  # the search paths are no longer read by value
        "LD_LIBRARY_PATH=/opt/lib ./app",
        "NODE_PATH=/opt/node node app.js",
        "QEMU_LD_PREFIX=/usr/arm-linux-gnueabihf ls",
    ],
)
def test_loaderVariableOrSearchPath_isNotRead_staysSilent(rules, command):
    # ADR-0010 point 3 (spec gate-reductions, B2): asked before, as "makes a program read a file"
    assert decide(rules, command).decision is None


@pytest.mark.parametrize(
    "command",
    [
        "BASH_ENV=./x.sh ls",
        "HOME=/tmp/h ls",
        "XDG_CONFIG_HOME=/tmp/c ls",
        "ZDOTDIR=/tmp/z zsh -c ls",
        "PROMPT_COMMAND=x ls",
        "CURL_HOME=/tmp/c curl -s https://example.com",
        "TAR_OPTIONS=-C/tmp tar -xf a.tar",
        "GIT_SSH_COMMAND='ssh -i k' git fetch",
        "LESSOPEN='|x %s' git log",
        "CLAUDE_CONFIG_DIR=/tmp/c ls",
        "CLAUDE_CODE_SIMPLE=1 ls",
        "COBOT_RULES_OWNER=/tmp/r ls",
        "ANTHROPIC_BASE_URL=http://localhost:1 ls",
        "NODE_TLS_REJECT_UNAUTHORIZED=0 node app.js",
        "export BASH_FUNC_x%%='() { id; }'",
    ],
)
def test_shellOrClaudeStartVariable_stillAsks(rules, command):
    assert decide(rules, command).decision == "ask"


def test_readOnlyAgent_loaderVariable_stillAsksThroughItsCatchAll(rules):
    assert decide(rules, "NODE_OPTIONS=--require ./x.js npm audit", "cobot:consultant").decision == "ask"


def test_editorVariable_isStillRead(rules):
    assert decide(rules, "GIT_EDITOR=./e.sh git commit --amend").decision == "ask"
