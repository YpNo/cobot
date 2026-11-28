"""A reverse record, its captures and its backups never reach git with a credential (spec
cobot-reverse, story 5, the memory side): `cobot-memory reverse check` and `cobot-memory check`
fail on a secret-shaped record line (key-named values of any length), on a tracked capture or a
dump the record names, and on a capture or backup folder that others can read.

Every secret-shaped value here is assembled at run time: no fixture holds one as a literal."""

from __future__ import annotations

import os
import subprocess

import pytest
from test_debug_records import CLEAN, KINDS, shaped

FILLER = "x" * 3  # a short value: the key-named patterns have no length floor


def reverse_shaped(kind: str) -> str:
    """One line per reverse-only pattern, built from parts."""
    parts = {
        "an HTTP Basic header": "Authorization: Bas" + "ic " + "eDp4" * 4,
        "a cookie": "Set-Coo" + "kie: sid=" + FILLER,
        "a Wi-Fi passphrase": "ps" + "k=" + FILLER,
        "a key-named value": "MQTT Pass" + "word: " + FILLER,
    }
    return parts[kind]


REVERSE_KINDS = ["an HTTP Basic header", "a cookie", "a Wi-Fi passphrase", "a key-named value"]
RECORD = (
    "# Reverse — plug firmware\n\nstatus: open · date: 2026-11-24 · owner: o\n\n"
    "- `rz-bin -I fw.bin` → exit 0\n"
)


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    root = tmp_path / "repo"
    (root / ".agent" / "reverse").mkdir(parents=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(root)], check=True)
    monkeypatch.chdir(root)
    monkeypatch.delenv("COBOT_RULES_PROJECT_DIR", raising=False)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "share"))
    monkeypatch.setenv("XDG_CACHE_HOME", str(tmp_path / "cache"))
    return root


def run(memory, capsys, *argv):
    code = memory.main(list(argv))
    return code, capsys.readouterr().out


def write_record(checkout, text, name="2026-11-24-plug"):
    path = checkout / ".agent" / "reverse" / f"{name}.md"
    path.write_text(text)
    return path


def track(checkout, relative, content=b"\0"):
    path = checkout / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)
    subprocess.run(["git", "add", "-f", relative], cwd=checkout, check=True)


# ---------------------------------------------------------------- the patterns


@pytest.mark.parametrize("kind", REVERSE_KINDS)
def test_reverseSecretKind_eachPattern_isNamed(memory, kind):
    from _cobot_common import REVERSE_SECRET_PATTERNS, record_secret_kind

    assert record_secret_kind(f"capture: {reverse_shaped(kind)}\n", REVERSE_SECRET_PATTERNS) == kind


@pytest.mark.parametrize("kind", KINDS)
def test_reverseSecretKind_includesEveryDebugPattern(memory, kind):
    from _cobot_common import REVERSE_SECRET_PATTERNS, record_secret_kind

    assert record_secret_kind(shaped(kind), REVERSE_SECRET_PATTERNS) == kind


@pytest.mark.parametrize(
    "line",
    [
        "password: <redacted>",
        "psk=<redacted>",
        "Set-Cookie: <redacted>",
        "Authorization: Basic <redacted>",
        "Authorization: Bearer <redacted>",
        "the device asks for a password on the console",
        "token bucket of 20 per second",
        '"password": "<redacted>"',
        "tests pass: 12",
        "passive: yes",
        "bypass: none",
    ],
)
def test_reverseSecretKind_redactedOrProse_isClean(memory, line):
    from _cobot_common import REVERSE_SECRET_PATTERNS, record_secret_kind

    assert record_secret_kind(line, REVERSE_SECRET_PATTERNS) is None, line


# bypass review 2026-11-28 (fix E): a prefixed name, a JSON quote, a _pass suffix; values built
# from parts at run time, two characters long
SHORT = "a" + "b"
PREFIXED = [
    ("mqtt_pass" + "word: " + SHORT, "a key-named value"),
    ("wifi_pass" + "word: " + SHORT, "a key-named value"),
    ("api_tok" + "en: " + SHORT, "a key-named value"),
    ('"pass' + 'word": "' + SHORT + '"', "a key-named value"),
    ("mqtt_pa" + "ss: " + SHORT, "a key-named value"),
    ("secret_k" + "ey = " + SHORT, "a key-named value"),
    ('{"ps' + 'k":"' + SHORT + '"}', "a Wi-Fi passphrase"),
    ("wpa_ps" + "k=" + SHORT, "a Wi-Fi passphrase"),
    ('"coo' + 'kie": "sid=' + SHORT + '"', "a cookie"),
]


@pytest.mark.parametrize(("line", "kind"), PREFIXED)
def test_reverseSecretKind_prefixedOrQuotedNames_areNamed(memory, line, kind):
    from _cobot_common import REVERSE_SECRET_PATTERNS, record_secret_kind

    assert record_secret_kind(line + "\n", REVERSE_SECRET_PATTERNS) == kind


def test_debugSecretKind_unchanged_shortKeyNamedValuePasses(memory):
    from _cobot_common import debug_secret_kind

    assert debug_secret_kind(reverse_shaped("a key-named value")) is None  # the debug floor stays


# ---------------------------------------------------------------- reverse check


@pytest.mark.parametrize("kind", REVERSE_KINDS)
def test_reverseCheck_secretShapedLine_failsNamingFileAndLine(memory, checkout, capsys, kind):
    record = write_record(checkout, RECORD + reverse_shaped(kind) + "\n")
    code, out = run(memory, capsys, "reverse", "check", str(record))
    assert code == 1
    assert "2026-11-24-plug.md:6" in out and kind in out and reverse_shaped(kind) not in out


def test_reverseCheck_excerptOverTheCap_fails(memory, checkout, capsys):
    write_record(checkout, RECORD + "```text\n" + "\n".join(["ok"] * 21) + "\n```\n")
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 1 and "excerpt" in out


def test_reverseCheck_cleanRecord_passes(memory, checkout, capsys):
    write_record(checkout, RECORD + "password: <redacted>\n")
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 0 and "1 record" in out


@pytest.mark.parametrize(
    "relative",
    ["captures/boot.pcap", "a/b.pcapng", "logic.sr", "s.sal", "t.vcd", "m.flows", "web.har", "w.cap",
     "old.pcap.gz"],
)  # fmt: skip
def test_reverseCheck_trackedCapture_fails(memory, checkout, capsys, relative):
    write_record(checkout, RECORD)
    track(checkout, relative)
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 1 and relative in out and "tracked" in out


def test_memoryCheck_trackedPcapWithoutAReverseStudy_passes(memory, checkout, capsys):
    (checkout / ".agent" / "reverse").rmdir()  # a dissector repository's test captures
    track(checkout, "tests/data/dns.pcap")
    assert run(memory, capsys, "reverse", "check")[0] == 0


def test_reverseCheck_trackedDumpTheRecordNames_fails_otherBinariesPass(memory, checkout, capsys):
    track(checkout, "assets/logo.bin")
    track(checkout, "dumps/flash.bin")
    write_record(checkout, RECORD + "- backup of `dumps/flash.bin`, sha256 <hash>\n")
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 1 and "dumps/flash.bin" in out and "logo.bin" not in out


@pytest.mark.parametrize("which", ["captures", "backups"])
def test_reverseCheck_folderOthersCanRead_fails(memory, checkout, capsys, tmp_path, which):
    root = tmp_path / ("cache" if which == "captures" else "share") / "cobot" / "reverse" / "repo"
    folder = root / "plug"
    folder.mkdir(parents=True)
    (folder / "dump.bin").write_bytes(b"\0")
    os.chmod(root, 0o700)
    os.chmod(folder, 0o755)  # noqa: S103 - the loose mode is the case under test
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 1 and str(folder) in out and "0755" in out


def test_reverseCheck_privateFolders_pass(memory, checkout, capsys, tmp_path):
    for base in ("cache", "share"):
        folder = tmp_path / base / "cobot" / "reverse" / "repo" / "plug"
        folder.mkdir(parents=True)
        (folder / "dump.bin").write_bytes(b"\0")
        for path in (folder, folder / "dump.bin", folder.parent):
            os.chmod(path, 0o700 if path.is_dir() else 0o600)
    assert run(memory, capsys, "reverse", "check")[0] == 0


def test_reverseCheck_noRecordsNoFolders_passes(memory, checkout, capsys):
    (checkout / ".agent" / "reverse").rmdir()
    code, out = run(memory, capsys, "reverse", "check")
    assert code == 0 and "0 record" in out


def test_memoryCheck_failsOnABadReverseRecord(memory, checkout, capsys):
    write_record(checkout, CLEAN)
    assert run(memory, capsys, "check")[0] == 0
    write_record(checkout, RECORD + reverse_shaped("a Wi-Fi passphrase") + "\n")
    code, out = run(memory, capsys, "check")
    assert code == 1 and "reverse:" in out and "a Wi-Fi passphrase" in out


# ---------------------------------------------------------------- reverse list


def test_reverseList_statusAndTitle_newestFirst_openFilter(memory, checkout, capsys):
    write_record(checkout, RECORD.replace("status: open", "status: closed"), "2026-11-20-cam")
    write_record(checkout, RECORD, "2026-11-24-plug")
    out = run(memory, capsys, "reverse", "list")[1].strip().splitlines()
    assert out[0].startswith("open") and "2026-11-24-plug" in out[0] and "plug firmware" in out[0]
    assert out[1].startswith("closed") and "2026-11-20-cam" in out[1]
    assert "cam" not in run(memory, capsys, "reverse", "list", "--open")[1]


def test_reverseList_noRecords_saysSo(memory, checkout, capsys):
    assert run(memory, capsys, "reverse", "list") == (0, "reverse: no records\n")
