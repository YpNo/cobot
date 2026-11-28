"""The reverse layers the rows cannot say (spec cobot-reverse, T07; R-10 layers 2 to 4).

The run and intercept tools ask by row in ``default.rules``. This module judges what needs the
words: a device step (layer 4) asks on every form and no allow or grant answers it; an
irreversible device operation is refused (the owner runs it in their own terminal, answer 6); a
program under a capture, backup or extraction folder asks, as does making one executable; and a
sandbox run's ask names its hostile flags. Each check takes a segment's program words (wrappers
and assignments off) and returns ``(decision, note)`` or None.

Sources, read 2026-11-28: esptool 5.6 docs (commands in both spellings), espefuse and espsecure
docs, fastboot(1), podman-run(1) 5.4, PlatformIO, ESP-IDF ``idf.py``, arduino-cli and ESPHome
command references.
"""

from __future__ import annotations

import ipaddress
import re
from pathlib import Path, PurePosixPath

from _cobot_common import reverse_backup_root, reverse_capture_root

NEVER, ASK = "never", "ask"
DEVICE_NOTE = (
    "a device step (cobot-reverse layer 4): declare it and back the device up first; no grant covers it"
)
IRREVERSIBLE_NOTE = (
    "an irreversible device operation: print it with its declaration for the owner's own terminal"
)
ROOT_NOTE = "target code: '{}' sits in a capture, backup or extraction folder; run it in the sandbox"
HOSTILE_NOTE = "the sandbox run weakens isolation with {}: see expert-reverse's baseline"
EXEC_NOTE = "podman exec runs a command in a container: a sandbox step"
SANDBOX_DEVICE_NOTE = "the sandbox run reaches a host device ({}): a device step, declare it first"

# launchers that run a package's tool: pipx run, uvx, uv tool run, pip-run, pio pkg exec
LAUNCHERS = frozenset({"pipx", "uvx", "uv", "pip-run", "pio", "platformio"})
PYTHON_RE = re.compile(r"(?:python|pypy|py)[0-9.]*$")
PY_SUFFIXED = frozenset({"esptool.py", "espefuse.py", "espsecure.py"})
ESPRESSIF = ("espsecure", "espefuse", "esptool")  # strictest first: a launcher line takes the strictest

# layer 4, every form asks: flashers, debug probes, programmers, a broker publish
DEVICE_TOOLS = frozenset(
    "esptool fastboot flashrom dfu-util avrdude openocd st-flash pyocd probe-rs stm32flash minipro "
    "mosquitto_pub".split()
)
ADB_READS = frozenset({"devices", "version", "help"})
SERIAL_TOOLS = frozenset({"picocom", "minicom", "screen", "stty", "cu", "tio"})
SERIAL_RE = re.compile(r"/dev/(?:tty|cu\.|serial/)")
RAW_TOOLS = frozenset({"nc", "ncat", "netcat", "telnet", "socat"})
SUBCOMMAND_DEVICE = {  # the words that reach a board, per build tool
    "arduino-cli": frozenset({"upload", "burn-bootloader", "monitor"}),
    "esphome": frozenset({"upload", "run"}),
}
PIO = frozenset({"pio", "platformio"})
PIO_TARGET_RE = re.compile(r"upload|program|erase|fuses|bootloader")
IDF_DEVICE_RE = re.compile(r"flash|monitor|erase|^efuse-")

# answer 6: never from here
ESPEFUSE_READS = frozenset({"summary", "dump"})
ESPEFUSE_VALUES = frozenset(
    "-c --chip -p --port -b --baud --before --path-efuse-file --format --file".split()
)
ESPTOOL_NEVER = frozenset({"write_mem"})  # an eFuse controller register write burns bits
FASTBOOT_LOCKS = (("oem", "lock"), ("oem", "relock"), ("flashing", "lock"), ("flashing", "lock_critical"))
IDF_EFUSE_READS = frozenset({"efuse-summary", "efuse-dump"})

EXTRACTION_DIRS = frozenset({"squashfs-root", "cpio-root", "jffs2-root", "ubifs-root", "extractions"})
EXTRACTION_SUFFIXES = (".extracted", "_extract")
SCRIPT_RUNNERS = frozenset({"sh", "bash", "ash", "dash", "busybox"})
EXECUTABLE_MODE_RE = re.compile(r"(?:[ugoa]*[+=][rwxXst]*x|[0-7]*[1357][0-7]{0,2})$")

SANDBOX_RUNS = frozenset({"run", "create"})
HOST_NAMESPACES = frozenset({"--pid", "--network", "--net", "--ipc", "--uts", "--cgroupns"})
WEAK_SECURITY_RE = re.compile(r"label=disable|seccomp=unconfined|apparmor=unconfined|unmask=")
MOUNT_OPTIONS = frozenset({"-v", "--volume", "--mount"})
PODMAN_EXEC_RE = re.compile(r"(?:^|[\s/'\"])podman\s.*\bexec\b")


def basename(word: str) -> str:
    name = PurePosixPath(word).name
    return name[: -len(".py")] if name in PY_SUFFIXED else name


def espressif_name(word: str) -> str:
    """The Espressif tool a word names: ``-mespefuse``, ``espefuse.__main__``, ``espefuse.py``,
    ``/usr/bin/espefuse`` are all ``espefuse``; any other word is itself."""
    word = word[2:] if word.startswith("-m") and len(word) > 2 else word
    name = basename(word)
    return name.split(".", 1)[0] if name.split(".", 1)[0] in ESPRESSIF else name


def device_argv(argv: list[str]) -> list[str]:
    """``python3 -m esptool …``, ``pipx run esptool …``, ``uvx --from esptool espefuse …`` and
    ``pio pkg exec -- espefuse.py …`` as the tool's own line. A launcher's words are searched for
    every Espressif tool, and the strictest one named anywhere wins, so a ``--from`` or
    ``--spec`` value never hides the tool that runs (an over-read, never an under-read)."""
    if not argv:
        return argv
    head = basename(argv[0])
    if not (PYTHON_RE.match(head) or head in LAUNCHERS):
        return [espressif_name(argv[0]), *argv[1:]]
    names = [espressif_name(word) for word in argv[1:]]
    for tool in ESPRESSIF:
        if tool in names:
            at = names.index(tool) + 1
            return [tool, *argv[at + 1 :]]
    return argv


def private_host(word: str) -> bool:
    """A word naming a private, link-local or ``.local`` host: ``http://192.168.1.9/x``,
    ``esp.local``, ``TCP:10.0.0.5:23``."""
    bracketed = re.findall(r"\[([0-9a-fA-F:.]+)\]", word)  # an IPv6 literal in a URL
    unbracketed = re.sub(r"\[[^\]]*\]", " ", re.sub(r"^[a-z][a-z0-9+.-]*://", "", word, flags=re.I))
    for candidate in [*bracketed, *re.split(r"[/:@\s]+", unbracketed)]:
        host = candidate.strip("[]").lower()
        if host.endswith((".local", ".lan", ".home.arpa")):
            return True
        try:
            address = ipaddress.ip_address(host)
        except ValueError:
            continue
        if (address.is_private or address.is_link_local) and not address.is_loopback:
            return True
    return False


def irreversible(argv: list[str]) -> str | None:
    """Answer 6's refusals: espefuse but summary and dump, espsecure, esptool's register write,
    fastboot's locks and idf.py's eFuse writes."""
    if not argv:
        return None
    head, words = argv[0], argv[1:]
    if head == "espsecure":
        return IRREVERSIBLE_NOTE
    if head == "espefuse":
        commands = espefuse_commands(words)
        return None if commands and set(commands) <= ESPEFUSE_READS else IRREVERSIBLE_NOTE
    if head == "esptool" and any(w.replace("-", "_") in ESPTOOL_NEVER for w in words):
        return IRREVERSIBLE_NOTE
    lowered = [w.lower() for w in words]
    if head == "fastboot" and any(pair in FASTBOOT_LOCKS for pair in zip(lowered, lowered[1:], strict=False)):
        return IRREVERSIBLE_NOTE
    efuse = [w.replace("_", "-") for w in lowered if w.replace("_", "-").startswith("efuse-")]
    if head == "idf.py" and any(w not in IDF_EFUSE_READS for w in efuse):
        return IRREVERSIBLE_NOTE
    return None


def espefuse_commands(words: list[str]) -> list[str]:
    """espefuse's command words (several may chain), the values of its global options skipped;
    every other word after the first command counts too, so an unknown command is refused."""
    found: list[str] = []
    rest = list(words)
    while rest:
        word = rest.pop(0)
        if word.split("=", 1)[0] in ESPEFUSE_VALUES:
            rest = rest if "=" in word else rest[1:]
        elif not word.startswith("-"):
            found.append(word.replace("-", "_"))
    return found


def device(argv: list[str]) -> str | None:
    """Layer 4: any form of a device step."""
    head, words = argv[0], argv[1:]
    if head in DEVICE_TOOLS or head == "espefuse":
        return DEVICE_NOTE
    if head == "adb" and not (words and words[0] in ADB_READS and all(w.startswith("-") for w in words[1:])):
        return DEVICE_NOTE
    if head in SUBCOMMAND_DEVICE and SUBCOMMAND_DEVICE[head] & set(words):
        return DEVICE_NOTE
    if head in PIO and (pio_targets(words) or words[:2] == ["device", "monitor"]):
        return DEVICE_NOTE
    if head == "idf.py" and any(
        IDF_DEVICE_RE.search(w.replace("_", "-")) for w in words if not w.startswith("-")
    ):
        return DEVICE_NOTE
    if head == "dd" and any(w.startswith("of=/dev/") for w in words):
        return DEVICE_NOTE
    if head in SERIAL_TOOLS and any(SERIAL_RE.search(w) for w in words):
        return DEVICE_NOTE
    if head in RAW_TOOLS and any(map(private_host, words)):
        return DEVICE_NOTE
    return web_upload(head, words)


def pio_targets(words: list[str]) -> bool:
    """``pio run -t upload``, ``--target=program``, ``-tuploadfs``: a target that reaches a board."""
    for at, word in enumerate(words):
        if word in ("-t", "--target"):
            value = words[at + 1] if at + 1 < len(words) else ""
        elif word.startswith("--target="):
            value = word.partition("=")[2]
        elif word.startswith("-t") and not word.startswith("--"):
            value = word[2:]
        else:
            continue
        if PIO_TARGET_RE.search(value):
            return True
    return False


CURL_BODY_RE = re.compile(r"-d|--data.*|-F|--form.*|-T|--upload-file|--json|-[a-zA-Z]*[dFT].*")
WGET_BODY_RE = re.compile(r"--(?:post|body)-(?:data|file)(?:=.*)?")
READ_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def web_upload(head: str, words: list[str]) -> str | None:
    """``curl`` or ``wget`` sending a body, a file or a writing method to a device's address."""
    if head not in ("curl", "wget") or not any(map(private_host, words)):
        return None
    if head == "curl" and (
        any(CURL_BODY_RE.fullmatch(w) for w in words) or writing_method(words, "-X", "--request")
    ):
        return DEVICE_NOTE
    if head == "wget" and (
        any(WGET_BODY_RE.fullmatch(w) for w in words) or writing_method(words, "", "--method")
    ):
        return DEVICE_NOTE
    return None


def writing_method(words: list[str], short: str, long: str) -> bool:
    for at, word in enumerate(words):
        following = words[at + 1] if at + 1 < len(words) else ""
        if word in (short, long) and word:
            method = following
        elif short and word.startswith(short) and len(word) > len(short):
            method = word[len(short) :]
        elif word.startswith(long + "="):
            method = word.partition("=")[2]
        else:
            continue
        if method.upper() not in READ_METHODS:
            return True
    return False


def reverse_roots() -> tuple[Path, ...]:
    """The capture and backup roots of every repository: their shared parents."""
    return (reverse_capture_root(Path("x")).parent, reverse_backup_root(Path("x")).parent)


def under_root(word: str, roots: tuple[Path, ...]) -> bool:
    """A path in a capture or backup folder, or inside an extraction (``squashfs-root/``,
    ``_fw.bin.extracted/``, binwalk 3's ``extractions/``, unblob's ``*_extract/``)."""
    if "/" not in word:
        return False
    parts = PurePosixPath(word).parts[:-1]
    if any(p in EXTRACTION_DIRS or p.endswith(EXTRACTION_SUFFIXES) for p in parts):
        return True
    expanded = Path(word).expanduser()
    return expanded.is_absolute() and any(expanded.is_relative_to(root) for root in roots)


def target_code(argv: list[str], path: str, roots: tuple[Path, ...]) -> str | None:
    """Layer 2 on the host: a program (``path``, its word as written), a script or a ``chmod +x``
    under a root."""
    if under_root(path, roots):
        return ROOT_NOTE.format(path[:60])
    operands = [w for w in argv[1:] if not w.startswith("-")]
    if basename(argv[0]) in SCRIPT_RUNNERS and operands and under_root(operands[0], roots):
        return ROOT_NOTE.format(operands[0][:60])
    if basename(argv[0]) == "chmod" and len(operands) > 1 and EXECUTABLE_MODE_RE.fullmatch(operands[0]):
        hit = next((w for w in operands[1:] if under_root(w, roots)), None)
        return ROOT_NOTE.format(hit[:60]) if hit else None
    return None


def sandbox_flags(argv: list[str]) -> str | None:
    """A podman or docker run whose flags weaken the baseline, or that reaches a host device."""
    if basename(argv[0]) not in ("podman", "docker"):
        return None
    words = argv[1:]
    verb = next((w for w in words if not w.startswith("-")), "")
    if verb == "container":
        words = words[words.index("container") + 1 :]
        verb = words[0] if words else ""
    if verb == "exec" and basename(argv[0]) == "podman":
        return EXEC_NOTE  # its inner command is judged too; the exec itself asks (story 3)
    if verb not in SANDBOX_RUNS:
        return None
    devices = [w for w in words if w.split("=", 1)[0] == "--device" or w == "keep-groups"]
    if devices:
        return SANDBOX_DEVICE_NOTE.format(devices[0][:40])
    hostile = hostile_flags(words)
    return HOSTILE_NOTE.format(", ".join(hostile[:3])[:80]) if hostile else None


def hostile_flags(words: list[str]) -> list[str]:
    found = []
    for at, word in enumerate(words):
        name, eq, value = word.partition("=")
        value = value if eq else (words[at + 1] if at + 1 < len(words) else "")
        if name in ("--privileged", "--cap-add") or (name in HOST_NAMESPACES and value == "host"):
            found.append(name)
        elif name == "--userns" and (value in ("host", "keep-id") or value.startswith("keep-id:")):
            found.append(f"--userns={value}")
        elif name == "--security-opt" and WEAK_SECURITY_RE.search(value):
            found.append(f"--security-opt {value}")
        elif name in MOUNT_OPTIONS and wide_mount(value):
            found.append(f"{name} {value}")
    return found


def wide_mount(value: str) -> bool:
    """A mount of ``/``, the home folder or a socket."""
    source = value.split(":", 1)[0]
    if source.startswith(("type=", "src=", "source=")) or "," in source:
        source = next((p.split("=", 1)[1] for p in value.split(",") if p.startswith(("src=", "source="))), "")
    home = str(Path.home())
    return source in ("/", "~", "$HOME", home, home + "/") or source.endswith(".sock") or "/run/" in source


def via_exec(origin: str) -> tuple[str, str] | None:
    """An inner command reached through ``podman exec`` (the gate judges the inner one in its
    place), however deep in the chain of runners: the exec itself asks. ``exec`` anywhere after
    podman counts, an over-read."""
    return (ASK, EXEC_NOTE) if PODMAN_EXEC_RE.search(origin) else None


def layer(argv: list[str], path: str = "", roots: tuple[Path, ...] | None = None) -> tuple[str, str] | None:
    """The reverse layer's verdict on one program (``path``: its word as written, before the
    basename), strictest first; None when none applies."""
    if not argv:
        return None
    named = device_argv(argv)
    note = irreversible(named)
    if note:
        return NEVER, note
    note = (
        device(named) or sandbox_flags(argv) or target_code(argv, path or argv[0], roots or reverse_roots())
    )
    return (ASK, note) if note else None
