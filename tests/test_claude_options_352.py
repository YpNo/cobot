"""The nested-``claude`` table at the CI pin, 2.1.352 (spec claude-options-352, F-84): the
``accept-program`` subcommand, ``--allow-account-switch``, and the script that compares the
table with the pinned binary's help."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest
from test_gate_f63_f65 import assert_all, verdict

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "claude-options.py"

ACCEPTS = [
    "claude accept-program /usr/local/bin/git",
    "claude accept-program ./git",
    "claude -- accept-program /x",
    "claude -p accept-program /x",
    # an option after it: the subcommand has none but -h, and an older install starts a session
    "claude accept-program --dangerously-skip-permissions",
    "claude accept-program --web",
    "claude accept-program --permission-mode bypassPermissions",
]
SILENT = [
    "claude accept-program",
    "claude accept-program --help",
    "claude accept-program -h",
    'claude -p "run accept-program later"',
    "claude -p x --brief",
    "claude -p x --include-hook-events",
    "claude -p x --max-cost 1",
    "claude doctor",
    "claude gateway --check config",
]
SWITCHES = ["claude -p x --allow-account-switch", "claude --resume abc --allow-account-switch -p x"]
STILL_UNKNOWN = ["claude -p x --dangerously-skip-sandbox", "claude -p x --switch-account"]


@pytest.mark.parametrize("command", ACCEPTS)
def test_acceptProgram_withAnyWordAfterIt_asks(rules, project, command):
    found = verdict(rules, command)
    assert found.decision == "ask", (command, found.note)


def test_acceptProgram_withAPath_saysWhoseDecisionItIs(rules, project):
    assert "own terminal" in verdict(rules, "claude accept-program /usr/local/bin/git").note


def test_acceptProgram_aloneOrHelp_andTodaysSilentForms_staySilent(rules, project):
    assert_all(rules, SILENT, None)


@pytest.mark.parametrize("command", SWITCHES)
def test_allowAccountSwitch_asksWithItsOwnReason(rules, project, command):
    found = verdict(rules, command)
    assert found.decision == "ask" and "another account" in found.note, (command, found.note)


def test_namesSeenOnlyInThePool_keepTheUnknownAsk(rules, project):
    for command in STILL_UNKNOWN:
        assert "does not know" in verdict(rules, command).note, command


# ---------------------------------------------------------------- scripts/claude-options.py

TOP_HELP = """Usage: claude [options] [command] [prompt]

Options:
  --add-dir <directories...>            Additional directories
  --allowedTools, --allowed-tools <tools...>  Tools to allow
  -d, --debug [filter]                  Enable debug mode
                                        --not-an-option in a wrapped description
  -p, --print                           Print response and exit

Commands:
  agents [options]                      Manage background agents
  plugin|plugins                        Manage Claude Code plugins
  stop|kill <id>                        Stop a background session
"""


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project folder as the working directory, with a HOME outside it and no owner layer."""
    home, work = tmp_path / "home", tmp_path / "proj"
    (home / ".claude").mkdir(parents=True)
    work.mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.chdir(work)
    return work


@pytest.fixture(scope="module")
def options():
    spec = importlib.util.spec_from_file_location("claude_options", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses resolve annotations through sys.modules
    spec.loader.exec_module(module)
    return module


def test_parseHelp_readsNamesShapesLettersAndCommands(options):
    found = options.parse_help(TOP_HELP)
    assert found.options == {
        "--add-dir": "variadic",
        "--allowedTools": "variadic",
        "--allowed-tools": "variadic",
        "--debug": "optional",
        "--print": "none",
    }
    assert found.letters == {"d": "--debug", "p": "--print"}
    assert found.commands == {"agents", "plugin", "plugins", "stop", "kill"}


def test_differences_onTheTableItself_areNone(options):
    known = "\n".join(f"  {name}" for name, shape in options.nested.LONG_SHAPES.items() if shape == "none")
    assert options.differences("claude", options.parse_help(f"Options:\n{known}\n")) == []


def test_differences_nameWhatTheTableLacks(options):
    text = (
        "Options:\n  --frobnicate <x>  new\n  -Z, --print  wrong letter\n  --model  wrong shape\n\n"
        "Commands:\n  frob [path]  new\n"
    )
    found = "\n".join(options.differences("claude", options.parse_help(text)))
    for part in ("--frobnicate", "-Z", "--model", "frob"):
        assert part in found, part


def test_differences_acceptedAgentsShapes_areNotReported(options):
    text = "Options:\n  --add-dir <directory>  one\n  --mcp-config <config>  one\n  --json  none\n"
    assert options.differences("claude agents", options.parse_help(text)) == []
    assert options.differences("claude", options.parse_help(text)) != []


def test_ci_runsTheComparisonOnThePinnedBinary():
    assert "python3 scripts/claude-options.py" in (ROOT / ".github/workflows/ci.yml").read_text()
