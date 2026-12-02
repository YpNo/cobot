"""Every `esphome` subcommand that reaches a device or its broker is a device step (spec
expert-esphome, story 3; ADR-0010: a documented plain form got the wrong answer).

`esphome upload`, `run` and `logs` asked already. `rename` compiles and flashes under the new
name, `update-all` flashes every device of a folder, `clean-mqtt` clears the device's retained
messages on the broker and `discover` publishes to it (esphome/__main__.py and
esphome/cli/rename.py at 2026.11.1, read on 2026-12-02); `aioesphomeapi-logs` is the log reader the
command line guide documents beside `esphome logs`. They were silent. No allow and no grant answers
a device step (decision 34)."""

from __future__ import annotations

import pytest

NEW_DEVICE_FORMS = [
    "esphome rename living.yaml kitchen",
    "esphome update-all .",
    "esphome update-all devices/",
    "esphome clean-mqtt living.yaml",
    "esphome discover living.yaml",
    "aioesphomeapi-logs 192.168.1.9",
    "aioesphomeapi-logs living.local --noise-psk c2VjcmV0",
    "esphome -v rename living.yaml kitchen",
    "esphome -s room attic update-all .",
    "python3 -m esphome update-all .",
    "python3 -m esphome rename living.yaml kitchen",
    "uvx esphome update-all .",
    "pipx run esphome clean-mqtt living.yaml",
    "docker exec esphome esphome update-all /config",
]
LOCAL_FORMS = [
    "esphome config living.yaml",
    "esphome compile living.yaml",
    "esphome clean living.yaml",
    "esphome version",
    "esphome wizard new.yaml",
    "esphome config rename.yaml",  # a file named like a subcommand
    "esphome compile update-all.yaml",
    "esphome compile clean-mqtt.yaml",
    "esphome config logs.yaml",
    "esphome log living.yaml",  # argparse takes the alias, the dispatcher answers "Unknown command"
    "aioesphomeapi-discover",  # an mDNS browse of the local network
    "esphome clean-all",
    "esphome config-hash living.yaml",
]


def decide(rules, command, agent=None, extra=()):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, [*extra, *loaded], agent)[0]


@pytest.mark.parametrize("command", NEW_DEVICE_FORMS)
def test_esphomeDeviceSubcommand_asksAsADeviceStep(rules, command):
    answer = decide(rules, command)
    assert answer.decision == "ask"
    assert "device step" in answer.reason()


@pytest.mark.parametrize("command", NEW_DEVICE_FORMS[:6])
@pytest.mark.parametrize("pattern", ["*", "esphome*", "esphome update-all*"])
def test_esphomeDeviceSubcommand_noOwnerAllowAnswersIt(rules, command, pattern):
    owner = rules.Rule("allow", "Bash", pattern, None, "owner", 1, "")
    assert decide(rules, command, extra=[owner]).decision == "ask"


@pytest.mark.parametrize("command", LOCAL_FORMS)
def test_esphomeLocalSubcommand_staysSilentForTheLead(rules, command):
    assert decide(rules, command).decision is None


@pytest.mark.parametrize("command", ["esphome update-all .", "esphome rename living.yaml kitchen"])
def test_esphomeDeviceSubcommand_asksForAReadOnlyAgentToo(rules, command):
    assert decide(rules, command, "cobot:investigator").decision == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "python3 -m pytest esphome/ -k run",  # a folder named like the tool, under another module
        "python3 -m pytest esphome/ -k rename",
        "python3 -m unittest esphome.tests.discover",
        "python3 -m venv esphome",
        "uv run -m pytest esphome/ -k run",
    ],
)
def test_aFolderNamedEsphome_underAnotherModule_isNotTheTool(rules, command):
    assert decide(rules, command).decision is None


@pytest.mark.parametrize(
    "command",
    [
        "python3 -m esphome run living.yaml",
        "python3 -u -m esphome run living.yaml",
        "python3 -mesphome logs living.yaml",
        "python3 -m pipx run esphome run living.yaml",  # a launcher module still reaches the tool
        "python3 espota.py -i 192.168.1.9 -f firmware.bin",
        "python3 -m esptool erase_flash",
        # the tool's own -m is not Python's: espota.py --md5-target, pyocd reset --method
        "python3 espota.py -i 192.168.1.9 -f firmware.bin -m",
        "python3 espota.py -m -i 192.168.1.9 -f firmware.bin",
        "uvx pyocd reset -m hw",
        "pipx run pyocd reset -m hw",
        "uv run mosquitto_pub -t home/x -m ON",
    ],
)
def test_theToolBehindPython_stillAsks(rules, command):
    assert decide(rules, command).decision == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "esphome config living.yaml --show-secrets",
        "esphome -s room attic config living.yaml --show-secrets",  # -s before the subcommand, as documented
        "esphome -q config --show-secrets living.yaml",
        "python3 -m esphome config living.yaml --show-secrets",
        "python3 -mesphome config living.yaml --show-secrets",
    ],
)
def test_showSecrets_asksInEverySpelling(rules, command):
    answer = decide(rules, command)
    assert answer.decision == "ask" and "prints every secret" in answer.reason()
