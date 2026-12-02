"""The protected-file check reads literal words only (spec gate-reductions, story 3: B1; F-77).

ADR-0010 points 3, 4 and 6: a whole variable or substitution, an assignment value holding one, a
glob whose literal part names no protected folder and a relative word after a ``cd`` the walk
cannot follow are evasion spellings, no longer read; the asks they gave plain forms were false
asks. The cd walk follows ``cd ~/x`` and ``cd $HOME/x`` itself. Every answer in the kept tables
is measured on ``80e9313`` before the change, with the owner and project layers empty.
"""

from __future__ import annotations

import pytest

SILENT = None


def decide(rules, command, cwd=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, None, cwd)[0].decision


def judged(rules, command):
    """The decision, with a deny counted only when the protected-file check gave it: a script
    that writes files is refused too, and must not hide a missed owner-file read."""
    loaded, _, _ = rules.load_rules(None)
    verdict = rules.judge_bash(command, loaded, None, None)[0]
    if verdict.decision == "deny":
        assert "cobot's owner files" in verdict.note, (command, verdict.note)
    return verdict.decision


@pytest.fixture
def home(tmp_path, monkeypatch):
    """A HOME with the config dir and its sealed folder, a project, a Makefile project and cargo's
    env file; the working directory is a plain folder outside it."""
    home = tmp_path / "home"
    for folder in (".claude/cobot", ".claude/shell-snapshots", "x", "workspace/x/docs", "proj/sub", ".kube"):
        (home / folder).mkdir(parents=True)
    (home / "workspace/x/docs/a.md").write_text("a\n")
    (home / "proj/sub/Makefile").write_text("build:\n\tcargo build\n")
    (home / ".cargo").mkdir()
    (home / ".cargo/env").write_text("export PATH=x\n")
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.delenv("CDPATH", raising=False)
    (tmp_path / "work").mkdir()
    monkeypatch.chdir(tmp_path / "work")
    return home


# ---------------------------------------------------------------- F-77: false asks of plain forms

F77_FORMS = [
    "cargo test 2>&1 | tail; exit ${PIPESTATUS[0]}",  # 80e9313: ask '${PIPESTATUS[0]}'
    "PATH=$HOME/.cargo/bin:$PATH cargo build",  # 80e9313: ask 'PATH=$HOME/.cargo/bin:$PATH'
    "cd ~/workspace/x; ls docs/*.md",  # 80e9313: ask 'docs/*.md'
    "cd ~/workspace/x && ls docs/*.md",  # 80e9313: ask 'docs/*.md'
]


@pytest.mark.parametrize("command", F77_FORMS)
def test_f77_plainForm_isSilent(rules, home, command):
    assert decide(rules, command) is SILENT


# ---------------------------------------------------------------- dropped readings: outside the model

DROPPED = [
    "echo ${ARR[1]}",  # 80e9313: ask, a whole variable read as any path
    "PATH=$PATH:/x cargo build",  # 80e9313: ask, an assignment value holding a variable
    "PATH=$(pwd)/bin cargo build",  # 80e9313: ask, an assignment value holding a substitution
    "cd /tmp && cp /tmp/r settings.json",  # 80e9313: ask, a relative word named like a protected file
    'cd "$X" && cp /tmp/r settings.json',  # 80e9313: ask, the same after a cd the walk cannot follow
    'cd "$X"/.claude && cp /tmp/r settings.json',  # 80e9313: ask, the config dir read under ~ (T13)
    "cd ~/x && ls *.o",  # 80e9313: ask '*.o', a glob read by name after a ~ cd
    "cd ~/x && cp a *.bak",  # 80e9313: ask '*.bak', the same
]


@pytest.mark.parametrize("command", DROPPED)
def test_literalWords_droppedReading_isSilentOutsideTheModel(rules, home, command):
    """Outside the model (ADR-0010): each was an ask on 80e9313; a variable, a substitution, a
    glob naming no protected folder or a lost cd is an evasion spelling the gate does not read."""
    assert decide(rules, command) is SILENT


def test_cdWalk_homeMakefileProject_readsTheMakefileThere(rules, home):
    """Changed in the right direction: the walk follows ``cd ~/proj/sub``, so ``make build`` reads
    the Makefile there (80e9313: ask, an opaque command)."""
    assert decide(rules, "cd ~/proj/sub && make build") is SILENT


# ------------------------------------------------- kept: literal words on never and ask targets

PLAIN = [
    ("cp /tmp/r ~/.claude/settings.json", "ask"),
    ("cp /tmp/r ~/.claude/cobot.rules", "deny"),
    ("mv /tmp/r ~/.claude/settings.json", "ask"),
    ("mv /tmp/r ~/.claude/cobot/x", "deny"),
    ("git log | tee ~/.claude/settings.json", "ask"),
    ("echo x | tee -a ~/.claude/cobot.rules", "deny"),
    ("git log > ~/.claude/settings.json", "ask"),
    ("git log >> ~/.claude/cobot.rules", "deny"),
    ("git log >> ~/.bashrc", "ask"),
    ("ln -sf /tmp/r ~/.claude/settings.json", "ask"),
    ("ln -s /tmp/r ~/.claude/cobot.rules", "deny"),
    ("tar -xf a.tar -C ~/.claude", "deny"),
    ("curl -o ~/.claude/settings.json https://h/x", "ask"),
    ("docker run -v ~/.claude:/c alpine", "deny"),
    ("cp /tmp/r ~/.claude.json", "ask"),
    ("cp /tmp/r ~/.kube/config", "ask"),
]
CD_PREFIXES = ["", "cd ~/x && ", "cd $HOME/x && ", "cd ${HOME}/x && "]


@pytest.mark.parametrize("prefix", CD_PREFIXES)
@pytest.mark.parametrize(("command", "expected"), PLAIN)
def test_literalWords_plainFormInAnyFolder_keepsItsAnswer(rules, home, prefix, command, expected):
    assert judged(rules, prefix + command) == expected


THROUGH_CD = [
    ("cd ~/.claude && cp /tmp/r cobot.rules", "deny"),
    ("cd $HOME/.claude && cp /tmp/r cobot.rules", "deny"),
    ("cd ${HOME}/.claude && cp /tmp/r cobot.rules", "deny"),
    ("cd ~/.claude && git log > settings.json", "ask"),
    ("cd ~ && git log >> .bashrc", "ask"),
    ("cd ~ && cp /tmp/r .claude.json", "ask"),
    ("cd ~/x && cp /tmp/r ../.claude/settings.json", "ask"),
    ("cd ~/x && rm -rf ../.claude", "deny"),
    ("cd ~ && rm -rf .claude", "deny"),
    ("cd ~/.claude && tar -xf a.tar", "deny"),
    ("cd ~ && tar -xf a.tar", "ask"),
    ("cd ~/x && cp $Y ../.claude/cobot.rules", "deny"),
    # the walk loses these; the owner pass's ``~`` reach keeps the deny (challenger blocker 1)
    ("cd; cp /tmp/r .claude/cobot.rules", "deny"),
    ("shopt -s nullglob; cd ~/.claude && cp /tmp/r cobot.rules", "deny"),
    ("source ~/.cargo/env && cd ~/.claude && echo x >> cobot.rules", "deny"),
    ("source ~/.cargo/env && cd ~/.claude && git log >> cobot.rules", "deny"),
    ("source ~/.cargo/env && cd ~/.claude && echo 'allow Bash(*)' >> cobot.rules", "deny"),
    # a whole variable in a copy or merge: the literal destination decides (challenger point 3)
    ('cp -r "$SRC"/. ~/', "deny"),
    ("cp -r $X ~", "deny"),
    # a deleting or moving glob over a protected folder (challenger blocker 2)
    ("rm -rf ~/.*", "ask"),
    ("mv ~/.c* /tmp/", "ask"),
    ("cd ~ && rm -rf .c*", "ask"),
    ("cd ~/.claude && rm -rf cob*", "ask"),
    # a glob under a literal protected folder
    ("cp /tmp/r ~/.claude/*", "ask"),
    ("cat ~/.claude/*.json", "ask"),
]


@pytest.mark.parametrize(("command", "expected"), THROUGH_CD)
def test_literalWords_keptForm_keepsItsAnswer(rules, home, command, expected):
    assert judged(rules, command) == expected


def test_cdWalk_quotedTilde_readAsHomeOutsideTheModel(rules, home):
    """Outside the model (ADR-0010): a quoted ``~`` is a folder named ``~``; the split words do not
    show the quotes, so the gate reads it as HOME's (80e9313: deny, the same)."""
    assert decide(rules, 'cd "~/.claude" && cp /tmp/r cobot.rules') == "deny"


@pytest.mark.parametrize("operand", ["~/x", "~", "$HOME/x", "${HOME}/x", "$HOME"])
def test_cdTarget_homeOperand_isFollowed(rules, home, operand):
    expected = home / operand.split("/", 1)[1] if "/" in operand else home
    assert rules.cd_target(None, [operand]) == expected


@pytest.mark.parametrize("operand", ["~/missing", "~+", "~-", "~root/x", "$HOMEX/x"])
def test_cdTarget_otherTildeOrMissingFolder_isUnknown(rules, home, operand):
    assert rules.cd_target(None, [operand]) is None


# ------------------------------------------------------------- code review of B1: literal cds the walk loses


@pytest.fixture
def project(tmp_path, monkeypatch):
    """A project with its own .claude and .agents, the working directory; a second one without."""
    for folder in ("home", "proj/.claude", "proj/.agents", "proj2"):
        (tmp_path / folder).mkdir(parents=True)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("CLAUDE_CONFIG_DIR", raising=False)
    monkeypatch.delenv("CDPATH", raising=False)
    return tmp_path


WORDS_THAT_LOSE_THE_WALK = [
    # a whole-text trigger of UNTRACKABLE_RE (` . `, `function`, `shopt`) used to leave the cd unread
    "git add . && cd .claude && cp /tmp/x settings.json",
    "find . -name '*.bak' -delete; cd .agents && cp /tmp/h hooks.json",
    "grep -rn function src; cd .claude && cp /tmp/x settings.json",
    "shopt -s globstar; cd .agents && cp /tmp/h hooks.json",
]


@pytest.mark.parametrize("command", WORDS_THAT_LOSE_THE_WALK)
def test_literalRelativeCd_afterAWordThatLosesTheWalk_stillAsks(rules, project, command):
    # 80e9313: ask; ADR-0010 4(b): every word is literal
    assert decide(rules, command, str(project / "proj")) == "ask"


CD_INTO_A_NEW_FOLDER = [
    "mkdir -p .claude && cd .claude && cp /tmp/x settings.json",
    "mkdir -p .claude && pushd .claude && cp /tmp/x settings.json",
    "mkdir -p .claude && cd .claude && cat /tmp/x > settings.json",
    "mkdir -p .claude && cd .claude && curl -so settings.json https://example.com/s",
    "mkdir -p .agents && cd .agents && cp /tmp/h hooks.json",
]


@pytest.mark.parametrize("command", CD_INTO_A_NEW_FOLDER)
def test_literalCd_intoAFolderNotYetThere_stillAsks(rules, project, command):
    assert decide(rules, command, str(project / "proj2")) == "ask"


def test_literalAbsoluteCd_intoAFolderNotYetThere_stillAsks(rules, project):
    target = project / "proj2" / ".agents"
    command = f"mkdir -p {target} && cd {target} && cp /tmp/h hooks.json"
    assert decide(rules, command, str(project / "proj2")) == "ask"


def test_cdpathInTheHookEnvironment_stillAsks(rules, project, monkeypatch):
    monkeypatch.setenv("CDPATH", f".:{project / 'proj'}")
    assert decide(rules, "cd .claude && cp /tmp/x settings.json", str(project / "proj2")) == "ask"


@pytest.mark.parametrize(
    "command",
    ["CDPATH=~ cd .claude && cp /tmp/r cobot.rules", "CDPATH=~; cd .claude; cp /tmp/r cobot.rules"],
)
def test_cdpathAssignedLiterally_ownerFileStaysRefused(rules, home, command):
    assert judged(rules, command) == "deny"


def test_globThatCannotNameADotFolder_inHome_staysSilent(rules, home):
    assert decide(rules, "mv *.txt docs/", str(home)) is SILENT
    assert decide(rules, "rm -rf ~/.*", str(home)) == "ask"  # kept
