"""A plain read of cobot's installed folder under agy is silent (spec agy-installed-folder-reads, F-79).

Under the Antigravity CLI the plugin lives in ``~/.gemini/config/plugins/cobot``, inside a folder
two ``never`` rows protect, so every shell word naming it asked, ``ls`` and ``grep`` included
(ADR-0010 point 6: a false ask). A command made only of read-only programs, with no variable and
no substitution, may now read that folder; everything that writes there, runs something or could
act on what the read printed keeps its ask.
"""

from __future__ import annotations

import pytest

SILENT = None


@pytest.fixture
def installed(rules, tmp_path, monkeypatch):
    """The default rules, and cobot seen as installed in agy under a scratch HOME, with a sibling
    plugin, a renamed copy beside it and a link that leaves the folder."""
    loaded, _, _ = rules.load_rules(None)
    home = tmp_path / "home"
    plugins = home / ".gemini" / "config" / "plugins"
    root = plugins / "cobot"
    for folder in ("bin", "skills/onboard", "hooks"):
        (root / folder).mkdir(parents=True)
    (root / "hooks.json").write_text("{}\n")
    (root / "skills/onboard/SKILL.md").write_text("# onboard\n")
    (plugins / "other").mkdir()
    (plugins / "cobot-x").mkdir()
    (root / "out").symlink_to(home / ".gemini" / "config")
    (home / ".agents/skills/onboard").mkdir(parents=True)
    (home / ".agents/skills/onboard/SKILL.md").write_text("# mine\n")
    (home / "ws").mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CDPATH", raising=False)
    monkeypatch.setattr(rules, "plugin_root", lambda: root)
    return loaded, root, home


def decide(rules, installed, command):
    loaded, root, home = installed
    filled = command.replace("{P}", str(root)).replace("{H}", str(home))
    return rules.judge_bash(filled, loaded, None, str(home / "ws"))[0]


# ---------------------------------------------------------------- the reads the model made live


@pytest.mark.parametrize(
    "command",
    [
        "ls -la {P}",
        "ls -la {P}/",
        "ls -la {P}/skills {P}/bin",
        "grep -rn onboard {P}/",
        "cat {P}/hooks/*.sh 2>/dev/null",
        "cat {P}/hooks.json",
        "cat {P}/skills/onboard/SKILL.md | head -40",
        "find {P} -name SKILL.md | wc -l",
        "ls {P}/skills | sort",
        "test -d {P}/skills && ls {P}/skills",
        "[ -f {P}/hooks.json ] && cat {P}/hooks.json",
        "cd {H}/ws && ls {P}/bin; echo done",
        "ls ~/.gemini/config/plugins/cobot/skills",
        "ls $HOME/.gemini/config/plugins/cobot/skills",
        "stat {P}/bin; file {P}/hooks.json; wc -l {P}/hooks.json",
        "rg -n onboard {P}/skills",
        "tail -n 5 {P}/hooks.json",
    ],
)
def test_installedFolder_readByReadOnlyPrograms_isSilent(rules, installed, command):
    assert decide(rules, installed, command).decision == SILENT, command


# ---------------------------------------------------------------- writes, runs and data flow keep the ask


@pytest.mark.parametrize(
    "command",
    [
        # a writing program, a redirection into the folder
        "cp /tmp/x {P}/hooks.json",
        "cat {P}/x > {P}/y",
        "ls {P} > {P}/bin/cobot-rules",
        "cat {P}/hooks.json | tee {P}/hooks.json",
        "sort -o {P}/hooks.json {P}/hooks.json",
        # a reader's own option that deletes, runs or writes (READ_GUARDS)
        "find {P} -name '*.py' -delete",
        "find {P} -name x -exec rm {} +",
        "find {P} -fprint {P}/bin/cobot-rules",
        "rg --pre ./x a {P}",
        "rg --hostname-bin ./x a {P}",
        "file -C -m {P}/hooks.json",
        # a glob that may expand to an option (review, HIGH: ``touch -- -delete`` first)
        "find {P} -delet?",
        "find {P} -d*",
        "find {P} *",
        "find {P} -exe? rm -rf {} +",
        "find {P} -name *.md",
        "rg --pr? ./x a {P}",
        "file -[C] -m {P}/hooks.json",
        "ls {P}/$HOME/x",
        # another program could act on what the read prints
        "find {P} -name x | xargs rm",
        'ls {P}/bin/* | while read f; do : > "$f"; done',
        "ls {P} && make",
        "ls {P}/bin | sh",
        # a runner's string is not the command as written (review: ``bash --rcfile x -ic``, old fish ``^``)
        "bash -c 'ls {P}'",
        "bash --rcfile /opt/evil -ic 'ls {P}'",
        "fish -c 'ls {P} ^{P}/bin/new'",
        "bash -c 'ls {P} | xargs rm'",
        "bash -c 'ls {P} > {P}/bin/cobot-rules'",
        "timeout 5 ls {P}",
        "ls {P} | tee /tmp/x",
        "cat < {P}/hooks.json",
        # a substitution or a variable anywhere in the command
        "rm $(find {P} -name x)",
        "cp /tmp/x $(find {P} -name hooks.json)",
        "cat /tmp/e > $(find {P} -name cobot-rules)",
        'ls > "$(ls -d {P}/bin)/cobot-rules"',
        "cat `ls -d {P}/bin`/cobot-rules",
        "cat <(ls {P})",
        'for f in $(ls {P}/bin); do rm "$f"; done',
        "ls {P} > $OUT",
        "X={P}; cat $X/hooks.json",
        # the program word is not a plain reader's name
        "./ls {P}/bin/cobot-rules",
        "/opt/ls {P}",
        'ls() { cat /tmp/e > "$1"; }; ls {P}/bin/cobot-rules',
        "sudo cat {P}/hooks.json",
        # the word leaves the folder
        "ls {P}/../other",
        "ls {P}*",
        "cat {P}*/hooks.json",
        "cat {P}/out/mcp_config.json",
        "ls {H}/.gemini/config",
        "ls {H}/.gemini/config/plugins",
        "ls {H}/.gemini/config/plugins/other",
        "ls {P} {H}/.gemini/config/mcp_config.json",
        "grep -rn x --include={P}/x {P}",
        "cd {P} && ls",
    ],
)
def test_installedFolder_writtenRunOrFedOnward_stillAsks(rules, installed, command):
    assert decide(rules, installed, command).decision == "ask", command


# ---------------------------------------------------------------- the owner's own skills folder


@pytest.mark.parametrize(
    "command",
    [
        "ls -la {P}/skills/ {H}/.agents/skills/",  # the live onboard run, 2026-12-02
        "ls ~/.agents/skills",
        "cat {H}/.agents/skills/onboard/SKILL.md",
        "grep -rn onboard {H}/.agents/skills {P}/skills | head -5",
    ],
)
def test_userSkillsFolder_readByReadOnlyPrograms_isSilent(rules, installed, command):
    assert decide(rules, installed, command).decision == SILENT, command


@pytest.mark.parametrize(
    "command",
    [
        "cp /opt/x {H}/.agents/skills/onboard/SKILL.md",
        "ls {H}/.agents/skills | xargs rm -r",
        "find {H}/.agents/skills -name SKILL.md -delete",
        "cat {H}/.agents/skills/../../.gemini/config/mcp_config.json",
        "ls {H}/.agents/skills*",
        "cat {P}/hooks.json > {H}/.agents/skills/onboard/SKILL.md",
    ],
)
def test_userSkillsFolder_writtenOrFedOnward_stillAsks(rules, installed, command):
    assert decide(rules, installed, command).decision == "ask", command


def test_installedFolder_ownToolsAndUnprotectedPlaces_areUnchanged(rules, installed):
    loaded, root, home = installed
    assert decide(rules, installed, "python3 -I {P}/bin/cobot-memory check").decision == SILENT
    assert decide(rules, installed, "cp evil {P}/bin/cobot-rules").decision == "ask"
    assert decide(rules, installed, "ls {H}/ws").decision == SILENT
    assert decide(rules, installed, "cat {H}/.claude/settings.json").decision == "ask"


@pytest.mark.parametrize(
    "layout", ["workspace/cobot/plugins/cobot", ".claude/plugins/cache/market/cobot/1.0.0"]
)
@pytest.mark.parametrize(
    "command",
    [
        "cat {P}/.mcp.json",
        "cat {P}/sub/.mcp.json",
        "head -5 {P}/.agents/skills.json",
        "ls {P}/.agents/plugins",
    ],
)
def test_pluginFolderNotProtected_nothingIsSpared(rules, tmp_path, monkeypatch, layout, command):
    """Review: where no row protects the plugin folder (a checkout, Claude Code's cache), a file in
    it that a row does name keeps its ask."""
    loaded, _, _ = rules.load_rules(None)
    home = tmp_path / "home"
    root = home / layout
    (root / "sub").mkdir(parents=True)
    (home / "ws").mkdir()
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.setattr(rules, "plugin_root", lambda: root)
    filled = command.replace("{P}", str(root))
    before = rules.judge_bash(
        filled.replace(str(root), str(home / "elsewhere")), loaded, None, str(home / "ws")
    )
    assert rules.judge_bash(filled, loaded, None, str(home / "ws"))[0].decision == before[0].decision == "ask"


def test_installedFolder_theAskNamesTheProtectedWord_notTheSparedOne(rules, installed):
    verdict = decide(rules, installed, "ls {P} {H}/.gemini/config/mcp_config.json")
    assert verdict.decision == "ask"
    assert "plugins/cobot" not in verdict.note
