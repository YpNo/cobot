"""The inspect layer's allowlists (spec cobot-reverse, T06, R-10 layer 1).

``cobot:investigator`` reads hostile firmware, binaries and captures with ``strings``, ``xxd``,
``readelf``, ``objdump``, ``nm``, ``rz-bin``, ``binwalk``, ``tshark -r`` and ``sigrok-cli -i``.
Each check takes the words after the program and returns the first word outside the tool's
known-safe options, or a missing input, else None. A refusal leaves the investigator's
``@investigator`` allow out, so the command asks. Every check over-reads, never under-reads:
an abbreviation, an unknown letter in a cluster or a response file (``@file``) is refused.

Sources, read 2026-11-28: GNU Binutils 2.44 and util-linux ``--help`` (installed); vim's xxd(1);
rizin ``binrz/man/rz-bin.1`` and ``rz-hash.1`` (dev, 0.9.x); binwalk 3 ``src/cliparser.rs``
(master); tshark(1) 4.6; sigrok-cli(1) 0.7.2.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import _cobot_shell as shell

SCHEME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9+.-]*://")  # rz-bin opens io plugins by URI


def _words(text: str) -> frozenset[str]:
    return frozenset(text.split())


@dataclass(frozen=True)
class Allowlist:
    """``flags``: options alone (short ones also in a cluster); ``values``: options whose value is
    the next word or, for a short one, attached (``-n8``) or after ``=`` for a long one;
    ``needs``: one of these must be present (the input file); ``max_operands``: past it an operand
    is an output; ``response_files``: ``@file`` reads options from a file (binutils)."""

    flags: frozenset[str] = frozenset()
    values: frozenset[str] = frozenset()
    needs: frozenset[str] = frozenset()
    max_operands: int | None = None
    response_files: bool = False
    uris: bool = False  # an operand with ``scheme://`` opens an io plugin, not a file


def option_ok(token: str, rule: Allowlist) -> tuple[bool, bool]:
    """Whether an option word is allowed, and whether it takes the next word as its value."""
    if token.startswith("--"):
        name, eq, _ = token.partition("=")
        if name in rule.values:
            return True, not eq
        return name in rule.flags and not eq, False
    if token in rule.values:
        return True, True
    if token in rule.flags:
        return True, False
    if token[:2] in rule.values:  # a short value attached: -n8, -Yhttp
        return True, False
    return all(f"-{letter}" in rule.flags for letter in token[1:]), False


def scan(tokens: list[str], rule: Allowlist) -> tuple[str | None, list[str], set[str]]:
    """The first refused word, the operands, and the options seen (for ``needs``)."""
    operands: list[str] = []
    seen: set[str] = set()
    rest = list(tokens)
    while rest:
        word = rest.pop(0)
        if word == "--":
            operands.extend(rest)
            break
        if word.startswith("-") and len(word) > 1:
            ok, takes = option_ok(word, rule)
            if not ok:
                return word, operands, seen
            seen.add(word.partition("=")[0] if word.startswith("--") else word[:2])
            if takes:
                rest = rest[1:]
        elif word.startswith("@") and rule.response_files:
            return word, operands, seen
        else:
            operands.extend([word, word] if shell.has_sentinel(word) else [word])  # a glob: 1+
    return None, operands, seen


def refused(tokens: list[str], rule: Allowlist) -> str | None:
    """The word that leaves the allowlist, or a note naming the missing input."""
    hit, operands, seen = scan(tokens, rule)
    if hit:
        return hit
    if rule.needs and not seen & rule.needs:
        return f"no {'/'.join(sorted(rule.needs))}"
    if rule.max_operands is not None and len(operands) > rule.max_operands:
        return operands[rule.max_operands]
    if rule.uris:
        return next((op for op in operands if SCHEME_RE.match(op)), None)
    return None


DIGITS = " ".join(f"-{n}" for n in range(10))  # strings -8: the minimum length

# GNU strings 2.44: no option writes or runs; -T and response files load nothing of theirs
STRINGS = Allowlist(
    flags=_words(f"-a --all -d --data -f --print-file-name -w --include-all-whitespace {DIGITS}"),
    values=_words("-n --bytes -t --radix -e --encoding -s --output-separator -U --unicode"),
    response_files=True,
)
# xxd(1): -r writes binary from a dump; a second operand is the output file
XXD = Allowlist(
    flags=_words(
        "-a -autoskip -b -bits -C -capitalize -E -EBCDIC -e -i -include -p -ps -postscript -plain -u -d"
    ),  # fmt: skip
    values=_words("-c -cols -g -groupsize -l -len -o -offset -s -seek -n -name -R"),
    max_operands=1,
)
# util-linux hexdump: -f reads a format file, left out
HEXDUMP = Allowlist(
    flags=_words(
        "-b -c -C -d -o -x -v --canonical --one-byte-octal --one-byte-char "
        "--two-bytes-decimal --two-bytes-octal --two-bytes-hex --no-squeezing"
    ),  # fmt: skip
    values=_words("-e --format -n --length -s --skip -L --color"),
)
# GNU od 9.7: no option writes
OD = Allowlist(
    flags=_words("-a -b -c -d -f -i -l -o -s -x -v --output-duplicates"),
    values=_words(
        "-A --address-radix -j --skip-bytes -N --read-bytes -S --strings -t --format -w --width --endian"
    ),  # fmt: skip
)
# readelf 2.44: the debug dumps (-w, --debug-dump) can follow links or reach debuginfod
READELF = Allowlist(
    flags=_words(
        "-a --all -h --file-header -l --program-headers --segments -S --section-headers "
        "--sections -g --section-groups -t --section-details -e --headers -s --syms "
        "--symbols --dyn-syms -n --notes -r --relocs -u --unwind -d --dynamic -V "
        "--version-info -A --arch-specific -I --histogram -W --wide -C --demangle"
    ),  # fmt: skip
    values=_words("-x --hex-dump -p --string-dump -R --relocated-dump"),
    response_files=True,
)
# objdump 2.44: --plugin loads code; -S, -l, -g, -W and -e read debug data or source files
OBJDUMP = Allowlist(
    flags=_words(
        "-a --archive-headers -f --file-headers -p --private-headers -h --section-headers "
        "--headers -x --all-headers -d --disassemble -D --disassemble-all -s --full-contents "
        "-t --syms -T --dynamic-syms -r --reloc -R --dynamic-reloc -C --demangle -w --wide "
        "-z --disassemble-zeroes --no-show-raw-insn --show-raw-insn"
    ),  # fmt: skip
    values=_words(
        "-j --section -M --disassembler-options -m --architecture -b --target --start-address --stop-address"
    ),  # fmt: skip
    response_files=True,
)
# nm 2.44: --plugin loads code; -l reads debug data
NM = Allowlist(
    flags=_words(
        "-a --debug-syms -A -o --print-file-name -B -C --demangle -D --dynamic -g "
        "--extern-only -n --numeric-sort -p --no-sort -P --portability -r --reverse-sort "
        "-S --print-size -s --print-armap -u --undefined-only -U --defined-only "
        "--size-sort"
    ),  # fmt: skip
    values=_words("-f --format -t --radix"),
    response_files=True,
)
# rz-bin(1): -o, -O, -x and -C write; -dd and -PP download; -k runs an sdb query
RZ_BIN = Allowlist(
    flags=_words("-I -z -S -s -i -e -E -l -H -j -q -A -c -p -h -v"),
    values=_words("-a -b -D -K"),
    uris=True,
)
# rz-hash(1): -E and -D (encrypt, decrypt) and keys or seeds from @file are left out
RZ_HASH = Allowlist(
    flags=_words("-B -j -k -L -h -v"),
    values=_words("-a -b -f -t -i -e -c"),
    uris=True,
)
# binwalk 3 cliparser.rs: -e, -M, -c, -d, -E, -p and -l extract, carve or write
BINWALK = Allowlist(
    flags=_words("-q --quiet -v --verbose -a --search-all -L --list"),
    values=_words("-x --exclude -y --include -t --threads"),
)
# tshark(1) 4.6: a file read with display options; -N resolves names over the network, -z's
# full list was not read, -X, -o, -C load code or settings, -w, -W, -U, -H, -b write
TSHARK = Allowlist(
    flags=_words("-2 -V -x -q -n -l -P"),
    values=_words("-r -Y -R -T -e -E -O -c --read-filter --display-filter"),
    needs=_words("-r"),
)
# sigrok-cli(1) 0.7.2: a recording decoded to stdout; -d, --scan, -o, -c, --set, --get and the
# acquisition options reach a device or write
SIGROK_CLI = Allowlist(
    flags=_words("-h --help -V --version"),
    values=_words(
        "-i --input-file -I --input-format -P --protocol-decoders -A "
        "--protocol-decoder-annotations -B --protocol-decoder-binary -M "
        "--protocol-decoder-meta -O --output-format -C --channels -l --loglevel"
    ),  # fmt: skip
    needs=_words("-i --input-file"),
)

ALLOWLISTS: dict[str, Allowlist] = {
    "strings": STRINGS,
    "xxd": XXD,
    "hexdump": HEXDUMP,
    "od": OD,
    "readelf": READELF,
    "objdump": OBJDUMP,
    "nm": NM,
    "rz-bin": RZ_BIN,
    "rz-hash": RZ_HASH,
    "binwalk": BINWALK,
    "tshark": TSHARK,
    "sigrok-cli": SIGROK_CLI,
}
INSPECT_READERS = frozenset(ALLOWLISTS)  # each reads the files it names (_cobot_secrets)
WHY = "is outside the inspect allowlist"


def check_for(name: str):
    """The guard check for one tool: the words after the program in, a refusal or None out."""
    rule = ALLOWLISTS[name]
    return lambda tokens: refused(tokens, rule)
