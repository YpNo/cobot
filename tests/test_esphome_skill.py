"""expert-esphome: ESPHome device firmware for whoever builds, debugs and updates home automation
devices from a terminal (spec expert-esphome). One skill, four references, every fact dated and read
at a primary source; a device's secrets stay out of the transcript, and every step that reaches a
device or its broker goes through the gate's device layer."""

from __future__ import annotations

import re

import pytest
from conftest import PLUGIN

SKILL = PLUGIN / "skills" / "expert-esphome"
REFERENCES = ("config", "cli", "recovery", "homeassistant")
LINE = re.compile(r"^- \[(verified|reported) (\d{4}-\d{2}-\d{2}) · src: ([^\]]+)\] (.+)$")
MIN_LINES = 10
DESCRIPTION_MAX = 350  # scripts/check-plugin.py, KNOWLEDGE_DESCRIPTION_MAX


def folded(path) -> str:
    return " ".join(path.read_text(encoding="utf-8").split())


def frontmatter() -> str:
    return (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]


def test_esphomeExpert_isKnowledgeOnly_andItsDescriptionCarriesTheTriggers():
    head = frontmatter()
    assert "name: expert-esphome\n" in head and "user-invocable: false" in head
    described = " ".join(head.split("description: >-")[1].split("paths:")[0].split())
    assert len(described) <= DESCRIPTION_MAX, len(described)
    for trigger in ("ESPHome", "`esphome:`", "OTA", "safe mode", "Home Assistant"):
        assert trigger in described, trigger


def test_esphomeExpert_listIsClosed_otherFirmwareHasNoExpert():
    # onboard 6b matches a domain against the descriptions: a Tasmota, WLED or plain ESP-IDF
    # repository must keep answering "none"
    head = " ".join(frontmatter().split())
    assert "ESPHome only" in head
    assert "Tasmota, WLED, or ESP-IDF, Arduino and PlatformIO on their own: none" in head
    assert "/cobot:learn <topic> --new-expert" in folded(SKILL / "SKILL.md")
    assert '  - "**/esphome/**"\n' in frontmatter() and "*.yaml" not in frontmatter()


@pytest.mark.parametrize("name", REFERENCES)
def test_esphomeExpert_reference_isNamedInTheSkill(name):
    assert f"`references/{name}.md`" in folded(SKILL / "SKILL.md")


@pytest.mark.parametrize("name", REFERENCES)
def test_esphomeExpert_reference_holdsDatedLinesFromAPrimarySource(name):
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


@pytest.mark.parametrize("name", REFERENCES)
def test_esphomeExpert_reference_readsOnlyPrimarySources(name):
    text = (SKILL / "references" / f"{name}.md").read_text(encoding="utf-8")
    hosts = set(re.findall(r"src: https://([^/\]\s]+)", text))
    allowed = {
        "esphome.io",
        "raw.githubusercontent.com",
        "github.com",
        "api.github.com",
        "www.home-assistant.io",
        "developers.home-assistant.io",
        "developers.esphome.io",
        "web.esphome.io",
    }
    assert hosts <= allowed, hosts - allowed


@pytest.mark.parametrize(
    "rule",
    [
        "`secrets.yaml`",
        "`esphome config --show-secrets`",
        "`--noise-psk`",  # the API key as an argument of aioesphomeapi-logs
        "`esphome bundle`",  # the archive carries the referenced secrets
        "encryption key",  # the native API's
        "`.esphome/`",  # the build folder holds every secret, substituted
        "to see what happens",  # no upload as an experiment
        "`external_components`",  # code fetched and imported at validation
        "backup",  # the running firmware or the last good binary, before a write
    ],
)
def test_esphomeExpert_doNot_keepsSecretsOutAndWritesDeclared(rule):
    do_not = folded(SKILL / "SKILL.md").split("## Do not")[1]
    assert rule in do_not, rule


def test_esphomeExpert_deviceStepsFollowTheGate_andTheReverseDiscipline():
    text = folded(SKILL / "SKILL.md")
    gate = text.split("## Under the gate")[1].split("## Do not")[0]
    assert "device step" in gate
    for verb in (
        "run",
        "upload",
        "logs",
        "config",
        "compile",
        "rename",
        "update-all",
        "clean-mqtt",
        "discover",
    ):
        assert f"`esphome {verb}`" in gate, verb
    assert "`aioesphomeapi-logs`" in gate and "`esphome clean-all`" in gate
    # validation fetches and imports what the YAML names, and plain config prints an inline password
    assert (
        "grep -n -e external_components -e packages: -e github:// <file>" in gate
    )  # no pipe: the routing table would escape it
    assert "`esphome -q config`" in gate and "inline" in gate
    # a read-only agent is refused the build tree and the dashboard key, not the cloned components
    assert "`.esphome/build/`" in gate and "`.esphome/esphome.json`" in gate
    assert "`.esphome/external_components/`" in gate and "--exclude-dir=build --exclude=esphome.json" in gate
    assert "../expert-reverse/SKILL.md" in text
    assert "../expert-homeassistant/SKILL.md" in text and "../expert-iot-protocols/SKILL.md" in text
    assert "/cobot:learn esphome" in text


def test_esphomeExpert_hasASymptomTable_thatNamesAReferencePerRow():
    table = folded(SKILL / "SKILL.md").split("## First question, by symptom")[1].split("## Under the gate")[0]
    for symptom in ("will not compile", "OTA", "boot", "offline", "unavailable"):
        assert symptom in table, symptom
    for name in REFERENCES:
        assert f"`references/{name}.md`" in table, name


def test_debugRouting_sendsAnEsphomeDeviceToTheEsphomeExpert():
    routing = (PLUGIN / "skills" / "debug" / "references" / "routing.md").read_text(encoding="utf-8")
    rows = [line for line in routing.splitlines() if "`expert-esphome`" in line]
    assert len(rows) == 1 and rows[0].startswith("| ")
    assert "ESPHome" in rows[0] and "`esphome -q config <file>`" in rows[0]
    assert (
        "`grep -n -e external_components -e packages: -e github:// <file>`" in rows[0]
    )  # copied raw from a table row, it must run as written
    assert "\\|" not in rows[0] and "name each remote source to the owner" in rows[0]
    assert "`esphome logs` asks" in rows[0] and "never `--show-secrets`" in rows[0]
    assert "never a read of `.esphome/`" in rows[0] and "never an upload to see what happens" in rows[0]


@pytest.mark.parametrize("skill", ["expert-homeassistant", "expert-iot-protocols", "expert-reverse"])
def test_otherExperts_pointAtTheEsphomeExpert(skill):
    assert "expert-esphome" in folded(PLUGIN / "skills" / skill / "SKILL.md")


def test_iotExpert_noLongerSaysEsphomeHasNoExpert():
    skill = (PLUGIN / "skills" / "expert-iot-protocols" / "SKILL.md").read_text(encoding="utf-8")
    head = " ".join(skill.split("---\n")[1].split())
    assert "ESPHome): none" not in head and "(Modbus, KNX, Bluetooth): none" in head


def test_architecture_listsTheEsphomeExpert():
    docs = PLUGIN.parents[1] / "docs"
    assert "`expert-esphome`" in (docs / "architecture.md").read_text(encoding="utf-8")
    assert "expert-esphome/" in (docs / "02-design.md").read_text(encoding="utf-8")
