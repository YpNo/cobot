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
import os
import re
import socket
from pathlib import Path, PurePosixPath

from _cobot_common import reverse_backup_root, reverse_capture_root

NEVER, ASK = "never", "ask"
DEVICE_NOTE = (
    "a device step (cobot-reverse layer 4): declare it first, back the device up before a write; "
    "no grant covers it"
)
IRREVERSIBLE_NOTE = (
    "an irreversible device operation: print it with its declaration for the owner's own terminal"
)
ROOT_NOTE = "target code: '{}' sits in a capture, backup or extraction folder; run it in the sandbox"
HOSTILE_NOTE = "the sandbox run weakens isolation with {}: see expert-reverse's baseline"
FETCH_NOTE = "a probe's fetch can carry what it decoded, or act on a device: the lead fetches it"
PROBE = "cobot:investigator"  # the hook's namespaced name only, as SCOPE_ALIASES reads it
FETCHERS = frozenset({"curl", "wget"})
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
    "mosquitto_pub espota espota.py".split()  # espota: the Arduino and ESPHome OTA uploader
    # owner, Q7, 2026-11-28, verbatim: "Ask on both" (mosquitto_sub reads the device's broker with
    # its credentials; mosquitto_rr publishes a request as mosquitto_pub does)
    + ["mosquitto_sub", "mosquitto_rr"]
    # ESPHome's own log reader, documented beside `esphome logs` (esphome.io/guides/cli)
    + ["aioesphomeapi-logs"]
)
ADB_READS = frozenset({"devices", "version", "help"})
# a node that reaches a device whatever reads or writes it (opening an ESP32's port toggles DTR and
# resets it); the listers only name the node. /dev/tcp and /dev/udp count to a private host only
DEVICE_NODE_RE = re.compile(r"/dev/(?:tty|cu\.|serial/|sd[a-z]|mmcblk|nvme|mtd|disk/|bus/usb|hidraw|usb/)")
NET_NODE_RE = re.compile(r"/dev/(?:tcp|udp)/([^/\s]+)")
NODE_LISTERS = frozenset({"ls", "stat", "readlink", "realpath", "udevadm", "test", "[", "file", "lsblk"})
INET_ATON_RE = re.compile(r"(?:0x[0-9a-f]+|\d+)(?:\.(?:0x[0-9a-f]+|\d+)){0,3}", re.I)
# any connection to a device's address: raw sockets, TFTP and CoAP (both write as easily as read)
RAW_TOOLS = frozenset({"nc", "ncat", "netcat", "telnet", "socat", "tftp", "coap-client"})
HTTPIE = frozenset({"http", "https", "xh", "xhs"})
COPIERS = frozenset({"scp", "rsync"})
# a remote operand: a URL, or a host before the first colon with no slash ahead of it
REMOTE_OPERAND_RE = re.compile(r"(?:rsync|scp|sftp)://|[^-/][^/]*:", re.I)
HTTPIE_WRITE_RE = re.compile(r"(?:POST|PUT|PATCH|DELETE)|--form|-f|[^-=:@\s][^=:@\s]*(?::?=|@).*")
SUBCOMMAND_DEVICE = {  # the words that reach a board, per build tool
    "arduino-cli": frozenset({"upload", "burn-bootloader", "monitor"}),
    # logs: the owner's Q7, "Ask on both". rename and update-all compile and flash; clean-mqtt and
    # discover publish to the broker (esphome/__main__.py 2026.11.1, spec expert-esphome)
    "esphome": frozenset("upload run logs rename update-all clean-mqtt discover".split()),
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

EXTRACTION_RE = re.compile(r"(?:squashfs-root|cpio-root|jffs2-root|ubifs-root|extractions)(?:-\d+)?")
EXTRACTION_SUFFIXES = (".extracted", "_extract")
SCRIPT_RUNNER_RE = re.compile(
    r"(?:sh|bash|ash|dash|zsh|ksh|busybox|python[0-9.]*|pypy[0-9.]*|perl|node|lua[0-9.]*|ruby|php|deno|bun|tclsh)"
)
FIND_RUNS = frozenset({"-exec", "-execdir", "-ok", "-okdir"})
EXECUTABLE_MODE_RE = re.compile(r"(?:[ugoa]*[+=][rwxXst]*x|[0-7]*[1357][0-7]{0,2})$")

SANDBOX_RUNS = frozenset({"run", "create"})
SANDBOX_VERBS = SANDBOX_RUNS | {"exec"}
HOST_NAMESPACES = frozenset({"--pid", "--network", "--net", "--ipc", "--uts", "--cgroupns"})
WEAK_SECURITY_RE = re.compile(r"label[:=]disable|(?:seccomp|apparmor|systempaths)[:=]unconfined|unmask[:=]")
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
    tools = DEVICE_TOOLS | SUBCOMMAND_DEVICE.keys()  # python3 espota.py, python3 -m esphome logs
    found = next((at for at, name in enumerate(names, 1) if name in tools), None)
    if not found or runs_another_module(argv[1 : found + 1], names[:found], tools):
        return argv
    return [names[found - 1], *argv[found + 1 :]]


def runs_another_module(words: list[str], names: list[str], tools: frozenset[str] | set[str]) -> bool:
    """``python3 -m pytest esphome/ -k run`` runs pytest: a folder named like a tool is not the
    tool. ``words`` end at the tool word, so a ``-m`` of the tool's own (``espota.py -m``,
    ``pyocd reset -m hw``) is never read. True when the first ``-m`` names a module that is
    neither a device tool nor a launcher (``python3 -m pipx run esphome run`` reaches esphome)."""
    at = next((i for i, word in enumerate(words) if word.startswith("-m")), None)
    if at is None:
        return False
    module = names[at] if len(words[at]) > 2 else (names[at + 1] if at + 1 < len(names) else "")
    return module not in tools and module not in LAUNCHERS


def private_host(word: str) -> bool:
    """A word naming a private, link-local or ``.local`` host: ``http://192.168.1.9/x``,
    ``esp.local.``, ``TCP:10.0.0.5:23``, ``fe80::1``, ``[fe80::1%25eth0]``, and the inet_aton
    forms a resolver accepts (``3232235785``, ``0xc0a80109``, ``192.168.265``)."""
    text = re.sub(r"^[a-z][a-z0-9+.-]*://", "", word, flags=re.I)
    bracketed = re.findall(r"\[([^\]]+)\]", text)  # an IPv6 literal, a zone id kept
    authority = text.split("/", 1)[0].rsplit("@", 1)[-1]  # a bare IPv6 address, whole
    parts = re.split(r"[/:@\s,=]+", re.sub(r"\[[^\]]*\]", " ", text))
    return any(map(private_name, [*bracketed, authority, *parts]))


def private_name(candidate: str) -> bool:
    host = candidate.strip("[]").lower().rstrip(".").split("%", 1)[0]
    if host.endswith((".local", ".lan", ".home.arpa")):
        return True
    address = host_address(host)
    if address is None or address.is_loopback or address.is_unspecified:
        return False
    if address.version == 4 and address.packed[0] == 0:  # a bare port or count is no host
        return False
    return address.is_private or address.is_link_local


def host_address(host: str) -> ipaddress.IPv4Address | ipaddress.IPv6Address | None:
    try:
        return ipaddress.ip_address(host)
    except ValueError:
        pass
    if not INET_ATON_RE.fullmatch(host):
        return None
    try:
        return ipaddress.ip_address(socket.inet_aton(host))
    except OSError:
        return None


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
    if head not in NODE_LISTERS and any(map(device_node, words)):
        return DEVICE_NOTE  # a serial port, a disk or a device socket, whatever the program
    if head in RAW_TOOLS and any(map(private_host, words)):
        return DEVICE_NOTE
    if head in COPIERS and copies_with_device(words):
        return DEVICE_NOTE
    return web_upload(head, words)


def copies_with_device(words: list[str]) -> bool:
    """scp or rsync to or from a device (the owner's answer, 2026-11-28: "Ask on both"): a remote
    operand (``user@host:path``, ``host:path``, ``[fe80::1]:path``, ``host::module``,
    ``rsync://host/``) or a jump host (``-J``, ``-o ProxyJump=``) naming a private host, in any
    position. A local path is no remote operand, so a local copy stays as it is."""
    for at, word in enumerate(words):
        following = words[at + 1] if at + 1 < len(words) else ""
        if word == "-J" or (word == "-o" and following.lower().startswith("proxyjump")):
            named = following  # the jump host, the next word
        elif word.startswith("-J") or (word.startswith("-o") and "proxyjump" in word.lower()):
            named = word[2:]  # attached: -Jhost, -oProxyJump=host
        elif REMOTE_OPERAND_RE.match(word):
            named = word
        else:
            continue
        if private_host(named):
            return True
    return False


def device_node(word: str) -> bool:
    """A serial port, a block device, a USB or HID node, or bash's ``/dev/tcp`` to a device."""
    if DEVICE_NODE_RE.search(word):
        return True
    socket_path = NET_NODE_RE.search(word)
    return bool(socket_path) and private_host(socket_path.group(1))


def redirect_reason(targets: list[str]) -> str | None:
    """A redirection to a device node: ``cat fw > /dev/ttyUSB0``, ``exec 3<>/dev/tcp/<host>/23``."""
    return DEVICE_NOTE if any(map(device_node, targets)) else None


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
    """``curl``, ``wget`` or httpie sending a body, a file or a writing method to a device's
    address (httpie: a method word, ``--form``, or a ``key=value``, ``key:=json`` or ``key@file``
    request item)."""
    if head not in ("curl", "wget", *HTTPIE) or not any(map(private_host, words)):
        return None
    if head in HTTPIE:
        items = [w for w in words if not private_host(w)]
        return DEVICE_NOTE if any(HTTPIE_WRITE_RE.fullmatch(w) for w in items) else None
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


def marked(part: str) -> bool:
    """A folder an extraction made: ``squashfs-root`` (``-0``, ``-1`` for binwalk 2's later
    images), ``_fw.bin.extracted``, binwalk 3's ``extractions``, unblob's ``fw.bin_extract``."""
    return bool(EXTRACTION_RE.fullmatch(part)) or part.endswith(EXTRACTION_SUFFIXES)


def under_root(word: str, roots: tuple[Path, ...], bases: tuple[Path, ...] = (), whole: bool = False) -> bool:
    """A path in a capture or backup folder, or inside an extraction, read from every folder the
    segment may run in (``bases``: after ``cd squashfs-root``, ``./bin/x`` is inside it). With
    ``whole``, the path may name the folder itself (``chmod -R +x squashfs-root``)."""
    expanded = Path(os.path.expanduser(word))  # ``~someone`` stays as written, never raises
    if expanded.is_absolute():
        paths = [expanded]
    elif "/" not in word and not whole:
        return False  # a bare program word is a PATH lookup
    else:
        paths = [base / word for base in bases] or [expanded]
    for path in paths:
        parts = path.parts if whole else path.parts[:-1]
        if any(map(marked, parts)) or (path.is_absolute() and any(path.is_relative_to(r) for r in roots)):
            return True
    return False


def executable_mode(mode: str) -> bool:
    """``+x``, ``u+x``, ``755``, and any clause of ``u=rwx,g=rx`` that sets an execute bit."""
    return any(EXECUTABLE_MODE_RE.fullmatch(clause) for clause in mode.split(","))


def target_code(
    argv: list[str], path: str, roots: tuple[Path, ...], bases: tuple[Path, ...] = ()
) -> str | None:
    """Layer 2 on the host: a program (``path``, its word as written), a script an interpreter
    runs, a ``find -exec`` over a root, or a ``chmod`` that makes one executable."""
    head = basename(argv[0])
    if under_root(path, roots, bases):
        return ROOT_NOTE.format(path[:60])
    operands = [w for w in argv[1:] if not w.startswith("-")]
    if SCRIPT_RUNNER_RE.fullmatch(head) and operands and under_root(operands[0], roots, bases):
        return ROOT_NOTE.format(operands[0][:60])
    if head == "find" and FIND_RUNS & set(argv[1:]):
        hit = next((w for w in operands if under_root(w, roots, bases, whole=True)), None)
        return ROOT_NOTE.format(hit[:60]) if hit else None
    if head == "chmod" and len(operands) > 1 and executable_mode(operands[0]):
        hit = next((w for w in operands[1:] if under_root(w, roots, bases, whole=True)), None)
        return ROOT_NOTE.format(hit[:60]) if hit else None
    return None


def sandbox_flags(argv: list[str]) -> str | None:
    """A podman or docker run whose flags weaken the baseline, or that reaches a host device."""
    if basename(argv[0]) not in ("podman", "docker"):
        return None
    words = argv[1:]
    # the first verb word, read past global options and their values (an over-read)
    verb = next((w for w in words if w in SANDBOX_VERBS), "")
    if verb == "exec" and basename(argv[0]) == "podman":
        return EXEC_NOTE  # its inner command is judged too; the exec itself asks (story 3)
    if verb not in SANDBOX_RUNS:
        return None
    options = list(option_values(words))
    devices = [f"{n} {v}" for n, v in options if n == "--device" or v.endswith("keep-groups")]
    devices += [f"{n} {v}" for n, v in options if n in MOUNT_OPTIONS and mount_source(v).startswith("/dev")]
    if devices:
        return SANDBOX_DEVICE_NOTE.format(devices[0][:40])
    hostile = hostile_flags(options)
    return HOSTILE_NOTE.format(", ".join(hostile[:3])[:80]) if hostile else None


def option_values(words: list[str]):
    """Each option word with its value: ``--x=v``, ``--x v``, and an attached short value
    (``-v/:/h``)."""
    for at, word in enumerate(words):
        following = words[at + 1] if at + 1 < len(words) else ""
        if word.startswith("--"):
            name, eq, value = word.partition("=")
            yield name, value if eq else following
        elif word.startswith("-v") and len(word) > 2:
            yield "-v", word[2:].removeprefix("=")
        elif word.startswith("-"):
            yield word, following


def hostile_flags(options: list[tuple[str, str]]) -> list[str]:
    found = []
    for name, value in options:
        if name in ("--privileged", "--cap-add") or (name in HOST_NAMESPACES and value == "host"):
            found.append(name)
        elif name == "--userns" and (value in ("host", "keep-id") or value.startswith("keep-id:")):
            found.append(f"--userns={value}")
        elif name == "--security-opt" and WEAK_SECURITY_RE.search(value):
            found.append(f"--security-opt {value}")
        elif name in MOUNT_OPTIONS and wide_mount(value):
            found.append(f"{name} {value}")
    return found


def mount_source(value: str) -> str:
    """A ``-v`` or ``--mount`` value's host side, slashes collapsed (``//`` is ``/``)."""
    source = value.split(":", 1)[0]
    if source.startswith(("type=", "src=", "source=")) or "," in source:
        source = next((p.split("=", 1)[1] for p in value.split(",") if p.startswith(("src=", "source="))), "")
    source = re.sub(r"/+", "/", source)
    return source.rstrip("/") or source


def wide_mount(value: str) -> bool:
    """A mount of ``/``, the home folder, a folder above it (``/home``) or a socket."""
    source, home = mount_source(value), Path.home()
    above = source.startswith("/") and home.is_relative_to(source)
    return above or source in ("~", "$HOME", "${HOME}") or source.endswith(".sock") or "/run/" in source


def mount_sources(argv: list[str]) -> list[str]:
    """The host side of each ``-v`` or ``--mount`` of a podman or docker run: a folder the
    container reads and writes (the gate's ``mount_hit`` judges it). A wide mount is left to
    ``sandbox_flags``, whose ask it keeps; a named volume (``data:/var/lib``) is no host folder."""
    if not argv or basename(argv[0]) not in ("podman", "docker"):
        return []
    words = argv[1:]
    if next((w for w in words if w in SANDBOX_VERBS), "") not in SANDBOX_RUNS:
        return []
    mounts = [value for name, value in option_values(words) if name in MOUNT_OPTIONS]
    return [source for source in map(mount_source, mounts) if host_path(source) and not wide_mount(source)]


def host_path(source: str) -> bool:
    return "/" in source or source.startswith(
        ("~", "$", ".")
    )  # a volume's name starts with a letter or digit


def probe_fetch(argv: list[str], agent: str | None) -> tuple[str, str] | None:
    """The investigator's curl or wget (story 6, bypass review): a GET carries decoded plaintext
    in its URL as WebFetch does, and a GET to a device can act on it. The lead fetches instead."""
    if agent == PROBE and argv and basename(argv[0]) in FETCHERS:
        return ASK, FETCH_NOTE
    return None


def via_exec(origin: str) -> tuple[str, str] | None:
    """An inner command reached through ``podman exec`` (the gate judges the inner one in its
    place), however deep in the chain of runners: the exec itself asks. ``exec`` anywhere after
    podman counts, an over-read."""
    return (ASK, EXEC_NOTE) if PODMAN_EXEC_RE.search(origin) else None


def layer(
    argv: list[str], path: str = "", roots: tuple[Path, ...] | None = None, bases: tuple[Path, ...] = ()
) -> tuple[str, str] | None:
    """The reverse layer's verdict on one program (``path``: its word as written, before the
    basename; ``bases``: the folders it may run in), strictest first; None when none applies."""
    if not argv:
        return None
    named = device_argv(argv)
    note = irreversible(named)
    if note:
        return NEVER, note
    roots = roots or reverse_roots()
    note = device(named) or sandbox_flags(argv) or target_code(argv, path or argv[0], roots, bases)
    return (ASK, note) if note else None
