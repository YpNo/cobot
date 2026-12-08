"""The command uvx, uv tool run and pipx run start is judged beside today's ask (spec
fetched-tool-commands, F-50).

The whole segment keeps its opaque ask, which an owner allow on it lifts; the started command is
judged like a command typed alone, so its never rows refuse.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest


def decide(rules, command, agent=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, agent)[0].decision


@pytest.mark.parametrize(
    "command",
    [
        "uvx --from homeassistant-cli hass-cli --token x state list",
        "uvx hass-cli --token x",
        "uvx hass-cli@1.0.0 --token x state list",
        "uv tool run --from homeassistant-cli hass-cli --token x",
        "pipx run hass-cli --token x",
        "pipx run --spec homeassistant-cli hass-cli --password x state list",
        "pipx run --spec=homeassistant-cli==1.0.0 hass-cli --token x",
        "uvx --from homeassistant-cli@1.0.0 hass-cli --token=x state list",
        "uvx -q --python 3.13 --from homeassistant-cli hass-cli --token x",
        "uvx 'hass-cli>=1.0' --token x state list",
        "uvx 'hass-cli[extra]~=1.0' --token x",
        "uvx --isolated hass-cli --token x",
        "uvx --from homeassistant-cli hass-cli --token x *.json",
        "uv tool run --from homeassistant-cli hass-cli --token x *.json",
        # options uvx 0.13.13 lists that the 0.12.23 table missed
        "uvx -C k=v hass-cli --token x",
        "uvx --config-setting k=v --from homeassistant-cli hass-cli --token x",
        "uvx --allow-insecure-host h --no-build-isolation hass-cli --token x",
        "uvx --upgrade-group g --require-build-hashes hass-cli --token x",
        "uvx --exclude-newer-package p=2026-01-01 --fork-strategy fewest hass-cli --token x",
    ],
)
def test_fetchedCommand_neverRowOfStartedCommand_isRefused(rules, command):
    assert decide(rules, command) == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "uvx ruff check .",
        "pipx run cowsay hi",
        "uvx --from homeassistant-cli hass-cli state list",
        "uvx --directory /x ruff check",
        "pipx run --path ./app.py",
        "uvx git+https://example.com/r.git",
        "uvx --unknown-option ruff check",
        "uv tool run ruff check .",
        "uvx --env-file .env hass-cli --token x",
        "uvx --project /x ruff check",
        "pipx run",
        "uvx",
    ],
)
def test_fetchedCommand_keepsTodaysAsk(rules, command):
    assert decide(rules, command) == "ask"


def test_fetchedCommand_ownerAllowOnWholeCommand_stillLiftsTheAsk(rules):
    Path(os.environ["COBOT_RULES_OWNER"]).write_text("allow Bash(uvx ruff*)\n")
    assert decide(rules, "uvx ruff check .") is None


def test_fetchedCommand_ownerAllowOnWholeCommand_doesNotLiftStartedCommandsNever(rules):
    Path(os.environ["COBOT_RULES_OWNER"]).write_text("allow Bash(uvx --from homeassistant-cli*)\n")
    assert decide(rules, "uvx --from homeassistant-cli hass-cli --token x state list") == "deny"


def test_fetchedCommand_ownerAllowOnLauncher_keepsStartedCommandsAsk(rules):
    """As under ``uv run --with``: an allow on the launcher lifts its own ask, not the rows of the
    command it starts (challenger 2; before, ``allow Bash(uvx*)`` silenced both)."""
    Path(os.environ["COBOT_RULES_OWNER"]).write_text("allow Bash(uvx*)\n")
    assert decide(rules, "uvx ansible-playbook site.yml") == "ask"
    assert decide(rules, "uvx hass-cli --token x") == "deny"
    assert decide(rules, "uvx ruff check .") is None


@pytest.mark.parametrize(
    ("command", "expected"),
    [
        ("uvx --version", None),
        ("uvx --help", None),
        ("uvx bash -c 'rm -rf /'", "deny"),
        ("uvx gh pr merge 1", "ask"),
    ],
)
def test_fetchedCommand_otherAnswers(rules, command, expected):
    assert decide(rules, command) == expected
