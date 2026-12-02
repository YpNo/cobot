"""Shared helpers for the cobot scripts: paths, git, remotes. Standard library only."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

REMOTE_RE = re.compile(r"^(?:[\w.-]+@)?([\w.-]+):(?!//)([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")
SECRET_RE = re.compile(
    r"(AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY"
    r"|sk-[A-Za-z0-9]{20,}|xox[baprs]-[A-Za-z0-9-]{10,}|(?i:password|passwd|secret|token)\s*[:=]\s*\S{6,})"
)
# what live output leaks most, on top of SECRET_RE, for a debug record (spec debug-path, story 5);
# a pattern list, not a scanner: the excerpt cap and the owner's review of the diff do the rest
DEBUG_SECRET_PATTERNS: tuple[tuple[str, re.Pattern], ...] = (
    ("a known token format", SECRET_RE),
    ("a Google access token", re.compile(r"\bya29\.[\w-]{10,}")),
    ("a JWT", re.compile(r"\beyJ[\w-]{8,}\.eyJ[\w-]{8,}\.")),
    ("a Bearer header", re.compile(r"(?i)\bbearer\s+\S{20,}")),
    ("URL credentials", re.compile(r"://[^/\s:@]+:[^/\s@]+@")),
    ("kubeconfig key data", re.compile(r"client-(?:key|certificate)-data:")),
    ("a service-account key", re.compile(r'"private_key"\s*:')),
)
DEBUG_REDACTED = "<redacted>"  # what a record writes in a secret's place; never itself a match
DEBUG_EXCERPT_LINES = 20
DEBUG_EXCERPT_CHARS = 2000
# what captures and dumps leak, on top of the debug list, for a reverse record (spec cobot-reverse,
# story 5): key-named values match at any length (rea's "under 8 characters" gap), and a value
# that starts with "<" is the redaction placeholder, never a match
KEY_NAMES = r"password|passwd|pwd|passphrase|wpa_passphrase|psk|secret|token|api[_-]?key"
# a name starts after any non-alphanumeric (``mqtt_password``, ``wpa_psk``: ``\b`` fails after
# ``_``), may carry a suffix (``secret_key``) and a JSON quote before its colon; ``_pass`` and
# ``_pw`` only as a suffix (bypass review, 2026-11-28)
KEY_NAME = rf"(?:(?<![A-Za-z0-9])(?:{KEY_NAMES})|(?<=_)(?:pass|pw))[\w-]*"
VALUE = r"[\"']?\s*[:=]\s*[\"']?[^\s<\"']"  # a value that starts with "<" is the placeholder
REVERSE_SECRET_PATTERNS: tuple[tuple[str, re.Pattern], ...] = (
    *DEBUG_SECRET_PATTERNS,
    ("an HTTP Basic header", re.compile(r"(?i)\bbasic\s+[A-Za-z0-9+/]{8,}={0,2}")),
    ("a cookie", re.compile(rf"(?i)(?<![A-Za-z0-9])(?:set-)?cookie{VALUE}")),
    ("a Wi-Fi passphrase", re.compile(rf"(?i)(?<![A-Za-z0-9])(?:psk|wpa_passphrase|passphrase){VALUE}")),
    ("a key-named value", re.compile(rf"(?i){KEY_NAME}{VALUE}")),
)
REVERSE_FOLDER = "reverse"  # under the memory folder: the reverse records


def reverse_capture_root(repo: Path) -> Path:
    """Where a repository's captures live, outside the tree and disposable (spec cobot-reverse, Q4)."""
    base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "cobot" / "reverse" / repo.name


def reverse_backup_root(repo: Path) -> Path:
    """Where a repository's flash backups live, outside the tree and kept (spec cobot-reverse, Q5)."""
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "cobot" / "reverse" / repo.name


def record_secret_kind(text: str, patterns: tuple[tuple[str, re.Pattern], ...]) -> str | None:
    """The kind of the first secret-shaped string in ``text`` under ``patterns``, or None, read
    line by line with ``<redacted>`` dropped first, so ``token: <redacted>`` and
    ``https://u:<redacted>@h`` are clean (whole-text, ``token:\\s*`` would reach into the next
    line)."""
    for line in text.splitlines():
        plain = line.replace(DEBUG_REDACTED, "")
        kind = next((kind for kind, pattern in patterns if pattern.search(plain)), None)
        if kind:
            return kind
    return None


def debug_secret_kind(text: str) -> str | None:
    """``record_secret_kind`` under the debug patterns: what the gate checks at write time."""
    return record_secret_kind(text, DEBUG_SECRET_PATTERNS)


def debug_record_problems(
    text: str, patterns: tuple[tuple[str, re.Pattern], ...] = DEBUG_SECRET_PATTERNS
) -> list[tuple[int, str]]:
    """``(line, why)`` for each secret-shaped line (under ``patterns``) and each fenced excerpt over
    the cap (20 lines or 2000 characters), the line numbers 1-based; empty for a clean record."""
    problems: list[tuple[int, str]] = []
    fence_start = 0
    fence: list[str] | None = None
    for number, line in enumerate(text.splitlines(), start=1):
        kind = record_secret_kind(line, patterns)
        if kind:
            problems.append((number, f"{kind}; replace it with {DEBUG_REDACTED}"))
        if line.lstrip().startswith("```"):
            if fence is None:
                fence_start, fence = number, []
                continue
            size = len("\n".join(fence))
            if len(fence) > DEBUG_EXCERPT_LINES or size > DEBUG_EXCERPT_CHARS:
                cap = f"at most {DEBUG_EXCERPT_LINES} and {DEBUG_EXCERPT_CHARS}"
                problems.append((fence_start, f"excerpt of {len(fence)} lines, {size} characters ({cap})"))
            fence = None
        elif fence is not None:
            fence.append(line)
    return problems


URL_RE = re.compile(r"^[a-z+]+://(?:[\w.-]+@)?([\w.-]+)(?::\d+)?/([\w.-]+)/([\w.-]+?)(?:\.git)?/?$")
HELP_ARGS = ("-h", "--help")
# git reads repository config: an index refresh would run the repository's core.fsmonitor program,
# and a partial clone would fetch a missing blob (over ssh, a core.sshCommand) during cat-file
NO_FSMONITOR = ["-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false", "-c", "protocol.allow=never"]
QUIET_GIT_ENV = {"GIT_NO_LAZY_FETCH": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_NO_REPLACE_OBJECTS": "1"}


class HelpRequested(Exception):
    """``-h`` or ``--help`` anywhere: print the usage, run nothing."""


class UsageError(Exception):
    """An option the command does not take, or one missing its value."""


def find_command(argv: list[str], values: dict[str, set[str]]) -> str:
    """The first positional, skipping the value of any option that takes one; after ``--``, the next."""
    takes_value = set().union(*values.values()) if values else set()
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--":
            return argv[i + 1] if i + 1 < len(argv) else ""
        if not arg.startswith("-"):
            return arg
        i += 2 if arg[2:] in takes_value else 1
    return ""


def parse_cli(
    argv: list[str], values: dict[str, set[str]], switches: dict[str, set[str]]
) -> tuple[list[str], dict[str, str], set[str]]:
    """Split argv into positionals, ``--name value`` options and ``--name`` switches, per command.

    Raises HelpRequested for ``-h``/``--help`` and UsageError for an option the command's tables
    do not name: a typo or ``--help`` must never fall through to the command (``init --help`` once
    wrote the memory files). An option's value is data, and ``--`` ends the options, so a payload
    may start with dashes.
    """
    command = find_command(argv, values)
    takes_value, takes_switch = values.get(command, set()), switches.get(command, set())
    positional: list[str] = []
    options: dict[str, str] = {}
    flags: set[str] = set()
    i, ended = 0, False
    while i < len(argv):
        arg, name = argv[i], argv[i][2:]
        if ended or not (arg.startswith("--") or arg in HELP_ARGS):
            positional.append(arg)
        elif arg == "--":
            ended = True
        elif arg in HELP_ARGS:
            raise HelpRequested
        elif name in takes_value:
            if i + 1 >= len(argv):
                raise UsageError(f"{arg} needs a value")
            options[name] = argv[i + 1]
            i += 1
        elif name in takes_switch:
            flags.add(name)
        else:
            raise UsageError(f"unknown option {arg} for '{command or '(no command)'}'")
        i += 1
    return positional, options, flags


def plugin_root() -> Path:
    env = os.environ.get("CLAUDE_PLUGIN_ROOT")
    return Path(env) if env else Path(__file__).resolve().parents[1]


def config_dir() -> Path:
    """Claude Code's configuration folder (marketplaces, Claude settings.json)."""
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def xdg_config_home() -> Path:
    return Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


def legacy_claude_cobot_present() -> bool:
    legacy = Path.home() / ".claude"
    return (legacy / "cobot").exists() or (legacy / "cobot.rules").exists()


def cobot_config_dir() -> Path:
    """Host-agnostic owner folder for identities, trusted, machine.md and models.json.

    Resolution: ``$COBOT_CONFIG_DIR``, then ``$CLAUDE_CONFIG_DIR/cobot``, then existing
    ``~/.claude/cobot`` (zero breaking change), else ``$XDG_CONFIG_HOME/cobot`` (``~/.config/cobot``).
    """
    if explicit := os.environ.get("COBOT_CONFIG_DIR"):
        return Path(explicit)
    if claude_env := os.environ.get("CLAUDE_CONFIG_DIR"):
        return Path(claude_env) / "cobot"
    if legacy_claude_cobot_present():
        return Path.home() / ".claude" / "cobot"
    return xdg_config_home() / "cobot"


def ignored_owner_path() -> Path | None:
    """``~/.config/cobot`` or the flat ``~/.config/cobot.rules`` when it exists and is not read:
    nothing in the environment places the owner folder, and a cobot file under ``~/.claude``
    wins by being there. A link to the folder that is read is not a second folder."""
    if os.environ.get("COBOT_CONFIG_DIR") or os.environ.get("CLAUDE_CONFIG_DIR"):
        return None
    if not legacy_claude_cobot_present():
        return None
    xdg, legacy = xdg_config_home(), Path.home() / ".claude"
    read = {(legacy / "cobot").resolve(), (legacy / "cobot.rules").resolve()}
    others = (path for path in (xdg / "cobot", xdg / "cobot.rules") if path.exists())
    return next((path for path in others if path.resolve() not in read), None)


def owner_rules_path() -> Path:
    """Host-agnostic owner rules file (``cobot.rules``)."""
    if explicit := os.environ.get("COBOT_RULES_OWNER"):
        return Path(explicit)
    if cobot_env := os.environ.get("COBOT_CONFIG_DIR"):
        return Path(cobot_env) / "cobot.rules"
    if claude_env := os.environ.get("CLAUDE_CONFIG_DIR"):
        return Path(claude_env) / "cobot.rules"
    if legacy_claude_cobot_present():
        return Path.home() / ".claude" / "cobot.rules"
    xdg = xdg_config_home()
    flat = xdg / "cobot.rules"
    nested = xdg / "cobot" / "cobot.rules"
    return flat if flat.exists() and not nested.exists() else nested


# what Claude Code takes as an agent's model: the aliases an Agent call accepts, and ``inherit``
# in an agent file (code.claude.com/docs/en/sub-agents, read 2026-12-02). A full model id is
# valid in an agent file only, and cobot applies an override per call.
CLAUDE_MODELS = frozenset({"sonnet", "opus", "haiku", "fable", "inherit"})
AGENT_NAME_RE = re.compile(r"^\*|[a-z][a-z0-9-]*$")


def parse_models_file(path: Path, host: str, allowed: frozenset[str]) -> dict[str, str]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    mapping = raw.get(host, {}) if isinstance(raw, dict) else {}
    if not isinstance(mapping, dict):
        raise ValueError(f"{path}: '{host}' must map agent names to model names")
    for agent, model in mapping.items():
        named = isinstance(agent, str) and AGENT_NAME_RE.fullmatch(agent) and isinstance(model, str)
        if not named or model not in allowed:
            raise ValueError(f"{path}: invalid model {model!r} for {agent!r} (allowed: {sorted(allowed)})")
    return dict(mapping)


def parse_models_env(spec: str, allowed: frozenset[str]) -> dict[str, str]:
    """Parse ``COBOT_AGENT_MODELS`` (``consultant=pro,builder=pro`` or global ``pro`` / ``*=pro``)."""
    entries: dict[str, str] = {}
    for item in (part.strip() for part in spec.split(",") if part.strip()):
        agent, sep, model = item.partition("=")
        if not sep:
            agent, model = "*", agent
        agent, model = agent.strip(), model.strip()
        if not AGENT_NAME_RE.fullmatch(agent) or model not in allowed:
            raise ValueError(
                f"COBOT_AGENT_MODELS: invalid model {model!r} for {agent!r} (allowed: {sorted(allowed)})"
            )
        entries[agent] = model
    return entries


def resolve_model_overrides(
    host: str,
    allowed: frozenset[str],
    *,
    agent_dir: Path | None = None,
    trusted: bool = False,
    explicit_file: Path | None = None,
    skip_user: bool = False,
) -> dict[str, str]:
    """Per-agent model overrides (project < owner < explicit file < COBOT_AGENT_MODELS)."""
    merged: dict[str, str] = {}
    if trusted and agent_dir is not None and (agent_dir / "models.json").is_file():
        merged.update(parse_models_file(agent_dir / "models.json", host, allowed))
    if not skip_user and (cobot_config_dir() / "models.json").is_file():
        merged.update(parse_models_file(cobot_config_dir() / "models.json", host, allowed))
    if explicit_file is not None:
        merged.update(parse_models_file(explicit_file, host, allowed))
    if env_spec := os.environ.get("COBOT_AGENT_MODELS", "").strip():
        merged.update(parse_models_env(env_spec, allowed))
    return merged


def data_dir() -> Path:
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "cobot" / "repos"


def git(args: list[str], cwd: Path, stdin: str | None = None) -> str | None:
    """Run git and return stdout, or None when git is missing or the call fails. Every call turns
    the repository's fsmonitor program, untracked cache, lazy fetches, prompts and replace refs off.
    ``stdin`` feeds ``git mktree`` and its kin."""
    try:
        out = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [shutil.which("git") or "git", *NO_FSMONITOR, *args],
            cwd=cwd,
            env={**os.environ, **QUIET_GIT_ENV},
            capture_output=True,
            text=True,
            errors="surrogateescape",  # a non-UTF-8 file name is data, never a crash
            input=stdin,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def git_bytes(args: list[str], cwd: Path, stdin: bytes | None = None) -> bytes | None:
    """``git`` for binary output (``cat-file blob``, ``ls-tree -z``): stdout as bytes, unstripped,
    or None on any failure. ``stdin`` feeds ``git mktree -z`` with names in any encoding."""
    try:
        out = subprocess.run(  # noqa: S603 - fixed argv, no shell
            [shutil.which("git") or "git", *NO_FSMONITOR, *args],
            cwd=cwd,
            env={**os.environ, **QUIET_GIT_ENV},
            capture_output=True,
            input=stdin,
            timeout=5,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout if out.returncode == 0 else None


def repo_root(cwd: str | os.PathLike | None) -> Path:
    """The main checkout that holds .agent/, shared by its worktrees; cwd when not a repo."""
    override = os.environ.get("COBOT_RULES_PROJECT_DIR")
    if override:
        return Path(override)
    base = Path(cwd or os.getcwd())
    common = git(["rev-parse", "--git-common-dir"], base)
    if common is None:
        return base
    path = Path(common)
    if not path.is_absolute():
        path = base / path
    return path.resolve().parent


def checkout_root(cwd: str | os.PathLike | None) -> Path:
    """The checkout cwd is in: a worktree's own top level, whose HEAD is the branch being worked
    on; repo_root when overridden or outside a repository."""
    if not os.environ.get("COBOT_RULES_PROJECT_DIR"):
        top = git(["rev-parse", "--show-toplevel"], Path(cwd or os.getcwd()))
        if top:
            return Path(top)
    return repo_root(cwd)


def memory_dir(cwd: str | os.PathLike | None) -> Path:
    """The worktree's own .agent/ when it is a real directory there (a tracked .agent/ is checked
    out per branch, so its journal belongs to that branch); else the main checkout's, which
    foreign mode keeps as one symlink shared by every worktree."""
    own = checkout_root(cwd) / ".agent"
    if own.is_dir() and not own.is_symlink():
        return own
    return repo_root(cwd) / ".agent"


def remotes(root: Path) -> dict[str, str]:
    """Configured remotes as name -> url."""
    out = git(["remote", "-v"], root) or ""
    found: dict[str, str] = {}
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2:
            found.setdefault(parts[0], parts[1])
    return found


def host_owner_repo(url: str) -> tuple[str, str, str] | None:
    """``git@github.com:YpNo/x.git`` and ``https://github.com/YpNo/x`` -> (github.com, YpNo, x)."""
    for pattern in (URL_RE, REMOTE_RE):
        match = pattern.match(url.strip())
        if match:
            host, owner, repo = match.groups()
            return host.lower(), owner.lower(), repo
    return None


def root_commits(root: Path) -> list[str]:
    out = git(["rev-list", "--max-parents=0", "HEAD"], root) or ""
    return out.split()


def read_lines(path: Path) -> list[str]:
    if not path.is_file():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.startswith("#")]


def external_memory(root: Path) -> Path | None:
    """Where foreign mode keeps the memory of the repository whose origin is at ``root``."""
    origin = remotes(root).get("origin")
    parts = host_owner_repo(origin) if origin else None
    return data_dir() / parts[0] / parts[1] / parts[2] if parts else None


def remote_owners(root: Path) -> tuple[dict[str, str], set[str]]:
    """Each remote's ``host/owner`` and the owner's identities (``identities`` in ``cobot_config_dir``)."""
    owners = {name: f"{p[0]}/{p[1]}" for name, url in remotes(root).items() if (p := host_owner_repo(url))}
    return owners, {line.lower() for line in read_lines(cobot_config_dir() / "identities")}


def trusted_roots() -> set[str]:
    return {line.split()[0] for line in read_lines(cobot_config_dir() / "trusted") if line.split()}


def repo_trust(root: Path, agent_dir: Path) -> tuple[bool, str]:
    """Whether the memory at ``agent_dir`` may be read as the owner's: foreign mode resolving to the
    external memory, every remote owner an identity, or a root commit listed in ``trusted`` under
    ``cobot_config_dir()``. Reads remotes, root commits and two config files; scans no tree."""
    if agent_dir.is_symlink():
        expected = external_memory(root)
        if expected and agent_dir.resolve() == expected.resolve():
            return True, "foreign mode, memory outside the tree"
        return (
            False,
            f".agent is a symlink that does not resolve to the external memory for origin ({expected})",
        )
    remote_map = remotes(root)
    owners, identities = remote_owners(root)
    strangers: list[str] = []
    if remote_map:
        if owners and set(owners.values()) <= identities:
            return True, f"every remote owner is an identity ({', '.join(sorted(set(owners.values())))})"
        strangers = [
            f"{name} -> {owner}" for name, owner in sorted(owners.items()) if owner not in identities
        ]
    roots = set(root_commits(root))
    if roots and roots & trusted_roots():
        return True, f"root commit listed in {cobot_config_dir() / 'trusted'}"
    if not remote_map and not roots:
        return False, "no remote and no commit: /cobot:onboard starts it"
    detail = f" ({', '.join(strangers)})" if strangers else ""
    return False, f"no identity matches every remote{detail} and the root commit is not trusted"
