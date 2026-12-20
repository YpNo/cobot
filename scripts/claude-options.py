#!/usr/bin/env python3
"""Compare the gate's table of ``claude`` options with the installed Claude Code's help (spec
claude-options-352). The CI quality job runs it on the pinned binary, so a pin that moves fails
until the table follows.

It runs ``claude --version``, ``claude --help`` and ``claude agents --help`` and nothing else:
the gate reads options for these two commands only. Help leaves hidden options out, so the table
may hold more than help shows. A difference is what help shows and the table lacks or reads
another way: an option, its value shape, its short letter, a subcommand. Exit 1 on any.
"""

from __future__ import annotations

import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins" / "cobot" / "bin"))
import _cobot_nested as nested  # noqa: E402

TOP = "claude"
COMMANDS = {TOP: ["claude", "--help"], "claude agents": ["claude", "agents", "--help"]}
# The table keeps one shape per name. Under ``agents`` these three take fewer words than the
# table reads; the extra word is a plain one, which the gate does not judge after ``agents``.
ACCEPTED = {("claude agents", "--add-dir"), ("claude agents", "--mcp-config"), ("claude agents", "--json")}
LONG = r"--[A-Za-z][\w-]*"
OPTION = re.compile(rf"^  (?:-([A-Za-z]), )?({LONG})(?:, ({LONG}))?(?: (<[^>]+>|\[[^\]]+\]))?(?:  |$)")
COMMAND = re.compile(r"^  ([a-z][a-z0-9-]*(?:\|[a-z][a-z0-9-]*)*)(?: |$)")
SECTION = re.compile(r"^([A-Z][A-Za-z ]*):$")
HELP_TIMEOUT_SECONDS = 60


@dataclass
class Help:
    """What one help page documents: each long option's shape, each short letter, each command."""

    options: dict[str, str] = field(default_factory=dict)
    letters: dict[str, str] = field(default_factory=dict)
    commands: set[str] = field(default_factory=set)


def shape_of(value: str | None) -> str:
    """The table's shape name for a help placeholder such as ``<x>``, ``[x]`` or ``<x...>``."""
    if not value:
        return nested.NONE
    if "..." in value:
        return nested.VARIADIC
    return nested.REQUIRED if value.startswith("<") else nested.OPTIONAL


def parse_help(text: str) -> Help:
    """Read commander's help text. A wrapped description is indented further and is skipped."""
    found, section = Help(), ""
    for line in text.splitlines():
        if heading := SECTION.match(line):
            section = heading.group(1)
        elif section == "Options" and (option := OPTION.match(line)):
            letter, name, alias, value = option.groups()
            for long_name in filter(None, (name, alias)):
                found.options[long_name] = shape_of(value)
            if letter:
                found.letters[letter] = name
        elif section == "Commands" and (command := COMMAND.match(line)):
            found.commands.update(command.group(1).split("|"))
    return found


def differences(command: str, found: Help) -> list[str]:
    """What this help page shows that the gate's table lacks or reads another way."""
    lines = []
    for name, shape in found.options.items():
        known = nested.LONG_SHAPES.get(name)
        if known is None:
            lines.append(f"{command}: {name} ({shape}) is not in the table")
        elif known != shape and (command, name) not in ACCEPTED:
            lines.append(f"{command}: {name} is {shape} in help, {known} in the table")
    for letter, name in found.letters.items():
        if nested.SHORT_OPTIONS.get(letter, ("",))[0] != name:
            lines.append(f"{command}: -{letter} is {name} in help, not in the table")
    if command == TOP:
        missing = sorted(found.commands - nested.SUBCOMMANDS)
        lines.extend(f"{command}: subcommand {name} is not in the table" for name in missing)
    return lines


def output_of(argv: list[str]) -> str:
    return subprocess.run(  # noqa: S603 - fixed argv from COMMANDS, no shell
        argv, capture_output=True, text=True, timeout=HELP_TIMEOUT_SECONDS, check=True
    ).stdout


def main() -> int:
    print(f"claude-options: {output_of(['claude', '--version']).strip()}")
    lines = []
    for command, argv in COMMANDS.items():
        lines.extend(differences(command, parse_help(output_of(argv))))
    for line in lines:
        print(line)
    print("claude-options: " + (f"{len(lines)} difference(s)" if lines else "the table covers the help"))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
