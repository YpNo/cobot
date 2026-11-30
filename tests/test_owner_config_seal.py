"""cobot's owner folder stays sealed wherever the environment places it.

The rows name ``~/.config/cobot`` and ``~/.config/cobot.rules``. ``COBOT_CONFIG_DIR``, a moved
``XDG_CONFIG_HOME`` and ``COBOT_RULES_OWNER`` place the same files elsewhere: an Edit or a Write
there matched no row, and a shell word on the folder the rows do name was an approvable ask where
the same word on ``~/.claude/cobot`` is refused.
"""

from __future__ import annotations

import pytest

OWNER_FILES = ("trusted", "identities", "cobot.rules", "models.json", "grants/s.json")


def file_decision(rules, tool, path):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_file(tool, path, None, loaded, None).decision


def bash_decision(rules, command):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, None, None)[0].decision


@pytest.fixture
def no_owner_env(monkeypatch):
    for name in ("COBOT_CONFIG_DIR", "CLAUDE_CONFIG_DIR", "XDG_CONFIG_HOME"):
        monkeypatch.delenv(name, raising=False)


@pytest.fixture
def explicit_dir(tmp_path, monkeypatch, no_owner_env):
    """COBOT_CONFIG_DIR outside HOME, and the owner rules inside it."""
    folder = tmp_path / "outside" / "cobot-owner"
    folder.mkdir(parents=True)
    monkeypatch.delenv("COBOT_RULES_OWNER", raising=False)
    monkeypatch.setenv("COBOT_CONFIG_DIR", str(folder))
    return str(folder)


@pytest.fixture
def moved_xdg(tmp_path, monkeypatch, no_owner_env):
    """XDG_CONFIG_HOME outside HOME, a HOME with no ``~/.claude/cobot``: the folder is ``<xdg>/cobot``."""
    home = tmp_path / "home"
    home.mkdir()
    xdg = tmp_path / "xdg"
    (xdg / "cobot").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("COBOT_RULES_OWNER", raising=False)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(xdg))
    return str(xdg)


@pytest.mark.parametrize("tool", ["Edit", "Write"])
@pytest.mark.parametrize("name", OWNER_FILES)
def test_judgeFile_inCobotConfigDir_isDenied(rules, explicit_dir, tool, name):
    assert file_decision(rules, tool, f"{explicit_dir}/{name}") == "deny"


@pytest.mark.parametrize("tool", ["Edit", "Write"])
@pytest.mark.parametrize("name", OWNER_FILES)
def test_judgeFile_underMovedXdgConfigHome_isDenied(rules, moved_xdg, tool, name):
    assert file_decision(rules, tool, f"{moved_xdg}/cobot/{name}") == "deny"


@pytest.mark.parametrize("tool", ["Edit", "Write"])
def test_judgeFile_flatRulesUnderMovedXdgConfigHome_isDenied(rules, moved_xdg, tool):
    assert file_decision(rules, tool, f"{moved_xdg}/cobot.rules") == "deny"


@pytest.mark.parametrize("tool", ["Edit", "Write"])
def test_judgeFile_ownerRulesFileNamedByTheEnvironment_isDenied(rules, tmp_path, monkeypatch, tool):
    owner = tmp_path / "elsewhere" / "my.rules"
    owner.parent.mkdir()
    owner.write_text("")
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner))
    assert file_decision(rules, tool, str(owner)) == "deny"


def test_judgeFile_besideCobotConfigDir_staysSilent(rules, explicit_dir, tmp_path):
    assert file_decision(rules, "Write", str(tmp_path / "outside" / "notes.md")) is None


def test_judgeFile_otherFolderUnderMovedXdgConfigHome_staysSilent(rules, moved_xdg):
    assert file_decision(rules, "Write", f"{moved_xdg}/git/config") is None


SHELL_REFUSED = [
    "cp /tmp/x {owner}/identities",
    "cp /tmp/x {owner}/trusted",
    "mv {owner} /tmp/y",
    "rm -r {owner}",
    "tar -C {owner} -xf e.tar",
]


@pytest.mark.parametrize("command", SHELL_REFUSED)
def test_judgeBash_shellWordOnCobotConfigDir_isDenied(rules, explicit_dir, command):
    assert bash_decision(rules, command.format(owner=explicit_dir)) == "deny"


@pytest.mark.parametrize("command", SHELL_REFUSED)
def test_judgeBash_shellWordOnTheDefaultXdgFolder_isDeniedAsUnderClaude(rules, no_owner_env, command):
    assert bash_decision(rules, command.format(owner="~/.config/cobot")) == "deny"


def test_judgeBash_copyOverTheDefaultXdgRulesFile_isDenied(rules, no_owner_env):
    assert bash_decision(rules, "cp /tmp/x ~/.config/cobot.rules") == "deny"


@pytest.mark.parametrize("command", ["ls ~/.config", "cp a ~/.config/git/config", "mkdir -p ~/.config/other"])
def test_judgeBash_otherFoldersOfTheConfigHome_staySilent(rules, no_owner_env, command):
    assert bash_decision(rules, command) is None


# ---------------------------------------------------------------- the places around the owner files
# ``~/.config`` is every tool's folder, as HOME is to ``~/.claude``: a command on the folder that
# holds the owner folder, or on the one that holds an owner rules file, is judged as it was before
# the owner rows existed, and never refused.

AROUND = [
    "cp -r /tmp/nvim {parent}",
    "mv /tmp/foo.conf {parent}",
    "git -C {parent} status",
    "cp -r {parent} /tmp/backup",
]
AROUND_SILENT = [*AROUND, "ls {parent}"]


@pytest.mark.parametrize("command", AROUND)
def test_judgeBash_onTheSharedConfigHome_asksAsForItsShellStartFiles(rules, no_owner_env, command):
    # the fish, nushell and environment.d rows already made a whole-folder command on ~/.config ask
    assert bash_decision(rules, command.format(parent="~/.config")) == "ask"


def test_judgeBash_listingTheSharedConfigHome_staysSilent(rules, no_owner_env):
    assert bash_decision(rules, "ls ~/.config") is None


def test_judgeBash_cdIntoTheSharedConfigHomeThenTheOwnerFolder_asks(rules, no_owner_env):
    # a word placed by a cd keeps the ask: only a full path is refused
    assert bash_decision(rules, "cd ~/.config && rm -r cobot") == "ask"


def test_judgeBash_ancestorThenOwnerFile_isDeniedOnTheSecondWord(rules, no_owner_env):
    assert bash_decision(rules, "git -C ~/.config status; cp x ~/.config/cobot/trusted") == "deny"


@pytest.fixture
def rules_in_dotfiles(tmp_path, monkeypatch, no_owner_env):
    """COBOT_RULES_OWNER names a file in a dotfiles folder under HOME."""
    home = tmp_path / "home"
    (home / "dotfiles").mkdir(parents=True)
    owner = home / "dotfiles" / "cobot.rules"
    owner.write_text("")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner))
    return str(owner)


@pytest.mark.parametrize("command", AROUND_SILENT)
def test_judgeBash_onTheFolderHoldingTheOwnerRules_staysSilent(rules, rules_in_dotfiles, command):
    assert bash_decision(rules, command.format(parent="~/dotfiles")) is None


def test_judgeBash_copyOverTheOwnerRulesInDotfiles_isDenied(rules, rules_in_dotfiles):
    assert bash_decision(rules, "cp /tmp/x ~/dotfiles/cobot.rules") == "deny"
    assert file_decision(rules, "Edit", rules_in_dotfiles) == "deny"


# ---------------------------------------------------------------- the variables that name the places


def test_judgeBash_cobotConfigDirWrittenAsItsVariable_isDenied(rules, explicit_dir):
    assert bash_decision(rules, 'cp /tmp/x "$COBOT_CONFIG_DIR/trusted"') == "deny"


def test_judgeBash_xdgConfigHomeWrittenAsItsVariable_isDenied(rules, moved_xdg):
    assert bash_decision(rules, 'cp /tmp/x "$XDG_CONFIG_HOME/cobot/trusted"') == "deny"


def test_judgeBash_ownerRulesWrittenAsItsVariable_isDenied(rules, rules_in_dotfiles):
    assert bash_decision(rules, 'cp /tmp/x "$COBOT_RULES_OWNER"') == "deny"


def test_judgeBash_xdgVariableOnAnotherToolsFolder_staysSilent(rules, moved_xdg):
    assert bash_decision(rules, 'ls "$XDG_CONFIG_HOME/git"') is None


@pytest.mark.parametrize(
    "command",
    [
        "COBOT_CONFIG_DIR=/tmp/mine cobot-memory check",
        'COBOT_RULES_OWNER=/tmp/r cobot-rules check "git push"',
    ],
)
def test_judgeBash_runningAToolWithItsOwnerPlaceReassigned_asks(rules, no_owner_env, command):
    # a dry run or a trust report read from a folder the command chose says nothing about the owner's
    assert bash_decision(rules, command) == "ask"


def test_ownerTwins_withARelativeOrTildePlace_addNoRow(rules, no_owner_env, monkeypatch):
    # cobot reads such a value relative to its own working directory: no fixed place to seal
    for value in ("relcfg", "~/own/cobot"):
        monkeypatch.setenv("COBOT_CONFIG_DIR", value)
        loaded, _, _ = rules.load_rules(None)
        assert not [r for r in loaded if r.pattern.startswith(("relcfg", "~/own"))]
        assert not [r for r in loaded if "/own/cobot" in r.pattern]
