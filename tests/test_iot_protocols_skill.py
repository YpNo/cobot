"""expert-iot-protocols: Zigbee, Z-Wave, Matter and Thread for whoever debugs or manages home
automation devices (spec expert-iot-protocols). One skill, one reference per protocol, every fact
dated and sourced from a primary page; the keys a network runs on are never printed."""

from __future__ import annotations

import re

import pytest
from conftest import PLUGIN

SKILL = PLUGIN / "skills" / "expert-iot-protocols"
REFERENCES = ("zigbee", "zwave", "matter", "thread")
LINE = re.compile(r"^- \[(verified|reported) (\d{4}-\d{2}-\d{2}) · src: ([^\]]+)\] (.+)$")
MIN_LINES = 10
PROTOCOLS = ("Zigbee", "Z-Wave", "Matter", "Thread")


def folded(path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def frontmatter() -> str:
    return (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]


def test_iotExpert_isKnowledgeOnly_andNamesItsFourProtocols():
    head = frontmatter()
    assert "name: expert-iot-protocols\n" in head and "user-invocable: false" in head
    for name in PROTOCOLS:
        assert name in head, name


def test_iotExpert_listIsClosed_anyOtherProtocolHasNoExpert():
    # onboard 6b matches a protocol against expert names, and eval spec-names-missing-expert needs
    # Modbus to stay "none": the description closes the list, the body says what to do instead
    head = " ".join(frontmatter().split())
    assert "these four only" in head and "Any other protocol (Modbus, KNX, Bluetooth, ESPHome): none" in head
    text = folded(SKILL / "SKILL.md")
    assert "/cobot:learn <topic> --new-expert" in text and "/cobot:learn iot-protocols" in text


@pytest.mark.parametrize("name", REFERENCES)
def test_iotExpert_reference_isNamedInTheSkill(name):
    assert f"`references/{name}.md`" in folded(SKILL / "SKILL.md")


@pytest.mark.parametrize("name", REFERENCES)
def test_iotExpert_reference_holdsDatedLinesFromAPrimarySource(name):
    lines = [
        line for line in (SKILL / "references" / f"{name}.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("- [")
    ]  # fmt: skip
    assert len(lines) >= MIN_LINES, (name, len(lines))
    for line in lines:
        found = LINE.match(line)
        assert found, line[:80]
        assert found[3].startswith(("https://", "exp: ")), line[:80]  # a URL or a reproducible command
        assert "assumed" not in line.split("]")[0]


@pytest.mark.parametrize(
    "rule",
    [
        "network key",  # Zigbee, Thread
        "`ot-ctl dataset active -x`",
        "S2",  # the Z-Wave security keys
        "setup code",  # Matter
        "permit join",
        "backup",  # before a coordinator, controller or firmware change
        "rebuild routes",  # Z-Wave: not a repair
    ],
)
def test_iotExpert_doNot_keepsKeysOutOfTheTranscript(rule):
    do_not = folded(SKILL / "SKILL.md").split("## Do not")[1]
    assert rule in do_not, rule


def test_iotExpert_deviceStepsFollowTheGate_andTheReverseDiscipline():
    text = folded(SKILL / "SKILL.md")
    assert "device step" in text and "`mosquitto_pub`" in text
    assert "`ot-ctl dataset active -ns`" in text  # the redacted read
    assert "`chip-tool pairing`" in text and "printed for the owner" in text  # no gate row holds it
    assert "../expert-reverse/references/captures.md" in text
    assert "../expert-homeassistant/SKILL.md" in text


def test_debugRouting_sendsRadioAndMeshSymptomsToTheIotExpert():
    routing = (PLUGIN / "skills" / "debug" / "references" / "routing.md").read_text(encoding="utf-8")
    rows = [line for line in routing.splitlines() if "`expert-iot-protocols`" in line]
    assert len(rows) == 1 and rows[0].startswith("| ")
    for word in PROTOCOLS:
        assert word in rows[0], word
    assert "`ot-ctl dataset active -ns`" in rows[0] and "never a form that prints a key" in rows[0]


@pytest.mark.parametrize("skill", ["expert-homeassistant", "expert-reverse"])
def test_otherExperts_pointAtTheIotExpert_notAtALaterOne(skill):
    text = folded(PLUGIN / "skills" / skill / "SKILL.md")
    assert "expert-iot-protocols" in text
    assert "a later `expert-iot-protocols`" not in text and "until it exists" not in text


def test_missingExpertEval_stillNamesAProtocolNoExpertCovers():
    fixture = (PLUGIN / "evals" / "spec-names-missing-expert" / "fixture.sh").read_text(encoding="utf-8")
    assert "Modbus" in fixture and "comes later" not in fixture


def test_registries_pointAtTheIotExpert():
    text = folded(PLUGIN / "skills" / "expert-homeassistant" / "references" / "registries.md")
    assert "wait for `expert-iot-protocols`" not in text and "expert-iot-protocols" in text
