"""Help on a ``claude`` subcommand that changes Claude Code stays silent when ``-h`` or ``--help``
is the first word after it, with no ``--`` before (spec claude-subcommand-help, F-85)."""

from __future__ import annotations

import pytest
from test_claude_options_352 import project  # noqa: F401  (a fixture)
from test_gate_f63_f65 import assert_all, decide

HELP_ONLY = [
    "claude update --help",
    "claude upgrade -h",
    "claude install --help",
    "claude install -h",
    "claude purge --help",
    "claude import --help",
    "claude setup-token --help",
    "claude ultrareview --help",
    "claude -p update --help",
]
STILL_ASKS = [
    "claude update",
    "claude upgrade",
    "claude install",
    "claude install stable",
    "claude purge --all",
    "claude import",
    "claude setup-token",
    "claude ultrareview",
    # a word stands before help: it may be the value of an option the gate cannot list
    "claude ultrareview --timeout --help",
    "claude install --force --help",
    "claude install stable --help",
    # not help for the subcommand
    "claude update --helpx",
    "claude update --help=x",
    "claude update -hx",
    "claude --help update",
    # after ``--`` commander reads --help as an operand, not as help
    "claude -- update --help",
    "claude -- install --help",
    "claude accept-program /x",
]
SILENT_AS_BEFORE = [
    "claude auth login --help",
    "claude auth logout -h",
    "claude rm --discard-unpushed --help",
    "claude auto-mode reset --help",
    "claude accept-program --help",
    "claude help update",
    "claude doctor --help",
]


@pytest.mark.parametrize("command", HELP_ONLY)
def test_selfChangingSubcommand_helpFirst_isSilent(rules, project, command):  # noqa: F811
    assert decide(rules, command) is None, command


@pytest.mark.parametrize("command", STILL_ASKS)
def test_selfChangingSubcommand_anythingElse_stillAsks(rules, project, command):  # noqa: F811
    assert decide(rules, command) == "ask", command


def test_helpRowsOfTheOtherSubcommands_staySilent(rules, project):  # noqa: F811
    assert_all(rules, SILENT_AS_BEFORE, None)
