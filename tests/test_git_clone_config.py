"""A command-running key set through git clone's own -c or --config asks, as through git's global -c
(spec git-clone-config, F-72's git half)."""

from __future__ import annotations

import pytest


def decide(rules, command):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, None)[0].decision


@pytest.mark.parametrize(
    "command",
    [
        "git -c core.sshCommand=x clone u d",
        "git clone -c core.sshCommand=x u d",
        'git clone --config core.sshCommand="ssh -i ~/.ssh/k" u d',
        "git clone --config=core.fsmonitor=x u d",
        "git clone -ccore.sshCommand=x u d",
        "git clone u d -c core.sshCommand=x",
        "git -C /tmp clone -c core.sshCommand=x u d",
        "gh repo clone a/b -- -c core.fsmonitor=x",
        "git clone -c core.pager=less u d",
        "git clone -c core.editor=vim u d",
        "git clone --template=/tmp/t u d",
        "git clone --template /tmp/t u d",
    ],
)
def test_gitClone_commandRunningKey_asks(rules, command):
    assert decide(rules, command) == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "git clone u d",
        "git clone -c user.name=x u d",
        "git clone --depth 1 u d",
        "gh repo clone a/b -- --depth 1",
        "git clone -c core.autocrlf=input u d",
        "git clone -c http.sslVerify=false u d",
        "git clone -b -c u d",
        "git clone -o -c u d",
        "git clone u -- -c",
    ],
)
def test_gitClone_otherConfig_staysSilent(rules, command):
    assert decide(rules, command) is None


def test_gitClone_note_namesTheLaterRun(rules):
    loaded, _, _ = rules.load_rules(None)
    verdict = rules.judge_bash("git clone -c core.sshCommand=x u d", loaded, None)[0]
    assert "git runs later" in verdict.note
