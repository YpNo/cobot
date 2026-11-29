"""Thread and ESPHome commands that print a network's keys ask (spec expert-iot-protocols, story 3;
ADR-0010 4a: a documented plain form was silent where its class, a credential printer, asks).

OpenThread's CLI prints the network key with `dataset active` and `networkkey`, and the PSKc with
`pskc` (src/cli/README.md and README_DATASET.md, read 2026-11-29); `-ns` redacts both. ESPHome's
`config --show-secrets` prints every `!secret` value (esphome/__main__.py)."""

from __future__ import annotations

import pytest


def decide(rules, command, agent=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, agent)[0].decision


@pytest.mark.parametrize(
    "command",
    [
        "ot-ctl dataset active",
        "ot-ctl dataset active -x",
        "ot-ctl dataset pending",
        "ot-ctl dataset pending -x",
        "ot-ctl dataset tlvs",
        "ot-ctl dataset networkkey",
        "ot-ctl dataset pskc",
        "ot-ctl networkkey",
        "ot-ctl networkkey 00112233445566778899aabbccddeeff",  # a key on the command line
        "ot-ctl pskc",
        "docker exec otbr ot-ctl dataset active -x",  # the border router's usual home
        "esphome config --show-secrets living.yaml",
        "esphome config living.yaml --show-secrets",
    ],
)
def test_keyPrinter_asksInTheMainThread(rules, command):
    assert decide(rules, command) == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "ot-ctl dataset active -ns",  # the redacted form is the one to use
        "ot-ctl dataset pending -ns",
        "ot-ctl state",
        "ot-ctl channel",
        "ot-ctl router table",
        "ot-ctl dataset channel",
        "esphome config living.yaml",
        "esphome compile living.yaml",
        "esphome version",
    ],
)
def test_threadAndEsphomeRead_withoutAKey_staysSilent(rules, command):
    assert decide(rules, command) is None


def test_keyPrinter_reasonNamesWhatIsPrinted(rules):
    loaded, _, _ = rules.load_rules(None)
    reason = rules.judge_bash("ot-ctl dataset active -x", loaded, None)[0].reason()
    assert "Thread network key" in reason and "-ns" in reason
