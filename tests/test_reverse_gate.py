"""The reverse layers in the gate (spec cobot-reverse, T06–T08; R-10).

Layer 1, inspect: ``@investigator`` rows, an allowlist per tool (story 4). Fixtures hold no
secret-shaped literal: ``x`` stands for any value.
"""

from __future__ import annotations

import pytest

INVESTIGATOR = "cobot:investigator"


def decide(rules, command, agent=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, agent)[0].decision


def assert_all(rules, commands, expected, agent=None):
    wrong = {command: decide(rules, command, agent) for command in commands}
    wrong = {command: got for command, got in wrong.items() if got != expected}
    assert not wrong, wrong


# ---------------------------------------------------------------- story 4: the inspect layer (T06)

INSPECT_SILENT = [
    "strings fw.bin",
    "strings -n 8 -t x fw.bin",
    "strings -a -8 fw.bin",
    "xxd fw.bin",
    "xxd -s 0x100 -l 64 fw.bin",
    "hexdump -C fw.bin",
    "od -A x -t x1z -N 64 fw.bin",
    "readelf -a busybox",
    "readelf -h -S -W busybox",
    "objdump -d busybox",
    "objdump -h busybox",
    "objdump -x busybox",
    "nm -C -D busybox",
    "rz-bin -I fw.bin",
    "rz-bin -z fw.bin",
    "rz-bin -zz fw.bin",
    "rz-bin -S fw.bin",
    "rz-bin -s fw.bin",
    "rz-bin -i fw.bin",
    "rz-bin -e fw.bin",
    "rz-bin -j -I fw.bin",
    "rz-hash -a sha256 fw.bin",
    "binwalk fw.bin",
    "binwalk -a -q fw.bin",
    "tshark -r c.pcap",
    "tshark -r c.pcap -Y mqtt -T fields -e mqtt.topic",
    "tshark -n -r c.pcap -V -x",
    "sigrok-cli -i c.sr -P uart",
    "sigrok-cli -i c.sr -P uart:baudrate=115200 -A uart=rx-data",
    "strings fw.bin | head -50",
]
INSPECT_ASK = [
    "rizin fw.bin",
    "rizin -qc afl fw.bin",
    "xxd -r dump fw.bin",
    "xxd fw.bin out.bin",
    "xxd fw.bin *.bin",
    "nm --plugin x busybox",
    "objdump --plugin x busybox",
    "objdump -S busybox",
    "objdump @opts busybox",
    "readelf --debug-dump=follow-links busybox",
    "strings @opts fw.bin",
    "rz-bin -I http://x/fw.bin",
    "rz-bin -I gdb://x:1234",
    "rz-bin -x fw.bin",
    "rz-bin -O x fw.bin",
    "rz-bin -dd fw.bin",
    "rz-bin -k x fw.bin",
    "rz-hash -E x fw.bin",
    "tshark",
    "tshark -i eth0",
    "tshark -r c.pcap -X lua_script:x",
    "tshark -r c.pcap -o x:y",
    "tshark -r c.pcap -C x",
    "tshark -r c.pcap -w o.pcap",
    "tshark -r c.pcap --export-objects http,x",
    "tshark -r c.pcap -N n",
    "tshark -r c.pcap -z io,stat,1",
    "binwalk -e fw.bin",
    "binwalk -M fw.bin",
    "binwalk --carve fw.bin",
    "binwalk -d x fw.bin",
    "binwalk --extract fw.bin",
    "binwalk --ext fw.bin",
    "binwalk -E fw.bin",
    "sigrok-cli -d fx2lafw --scan",
    "sigrok-cli --scan",
    "sigrok-cli -i c.sr -o out.sr",
    "sigrok-cli -i c.sr --config samplerate=1m",
    "sigrok-cli -P uart",
    "strings fw.bin > out.txt",
    "WIRESHARK_PLUGIN_DIR=x tshark -r c.pcap",
    "SIGROKDECODE_DIR=x sigrok-cli -i c.sr -P uart",
    "nmap 192.168.1.9",
    "odoo-bin",
    "sh -c 'binwalk -e fw.bin'",
]
SECRETS = [".storage/auth", "config/secrets.yaml"]
SECRET_READERS = ["strings {}", "od -c {}", "xxd {}", "rz-bin -z {}", "tshark -r {}", "hexdump -C {}"]


def test_inspect_reads_staySilent_forTheInvestigator(rules):
    assert_all(rules, INSPECT_SILENT, None, INVESTIGATOR)


def test_inspect_unsafeForms_ask_forTheInvestigator(rules):
    assert_all(rules, INSPECT_ASK, "ask", INVESTIGATOR)


@pytest.mark.parametrize("agent", ["cobot:consultant", "cobot:auditor"])
def test_inspect_reads_stillAsk_forTheConsultantAndAuditor(rules, agent):
    assert_all(rules, INSPECT_SILENT, "ask", agent)


@pytest.mark.parametrize("agent", ["investigator", "x:investigator", "cobot:investigatorx", None])
def test_inspect_rows_lookalikesAndMainThread_getNone(rules, agent):
    """``@investigator`` is reached through SCOPE_ALIASES only; the main thread is unchanged."""
    for command in ("strings fw.bin", "rz-bin -I fw.bin"):
        loaded, _, _ = rules.load_rules(None)
        verdict = rules.judge_bash(command, loaded, agent)[0]
        assert "@investigator" not in verdict.reason(), (agent, command)


@pytest.mark.parametrize("secret", SECRETS)
@pytest.mark.parametrize("reader", SECRET_READERS)
def test_inspect_readers_onHomeAssistantSecrets_areRefused(rules, reader, secret):
    """Decision 36's refusal covers the new readers: ``strings .storage/auth`` as ``cat``."""
    assert decide(rules, reader.format(secret), INVESTIGATOR) == "deny"


def test_inspect_readers_joinTheSecretsReaderSet(rules):
    assert rules.inspect.INSPECT_READERS <= rules.secrets.TEXT_READERS


def test_agentMatches_investigatorScope_onlyTheNamespacedInvestigator(rules):
    assert rules.agent_matches("investigator", "cobot:investigator")
    assert rules.agent_matches("consultant", "cobot:investigator")
    assert not rules.agent_matches("investigator", "cobot:auditor")
    assert not rules.agent_matches("investigator", "cobot:consultant")
    assert not rules.agent_matches("investigator", "investigator")


@pytest.mark.parametrize(
    ("tool", "words", "expected"),
    [
        ("tshark", ["-Y", "x"], "no -r"),
        ("sigrok-cli", ["-P", "uart"], "no --input-file/-i"),
        ("xxd", ["a", "b"], "b"),
        ("rz-bin", ["-I", "ihex://x"], "ihex://x"),
        ("strings", ["--", "-r"], None),
        ("od", ["--width=16", "x"], None),
        ("od", ["--format"], None),
        ("nm", ["--format=x=y", "b"], None),
    ],
)
def test_inspectAllowlist_edgeWords(rules, tool, words, expected):
    assert rules.inspect.check_for(tool)(words) == expected
