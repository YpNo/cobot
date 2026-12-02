"""Per-agent model overrides: what a malformed file does, and what the session line may claim.

Overrides are written into the agent files when a bundle is packaged. At run time the brief can
only make them true where the host lets the lead choose a model per call (Claude Code); under
Antigravity it says which ones the installed agents do not carry yet.
"""

from __future__ import annotations

import json

import _cobot_common as common
import pytest

AGY_TIERS = frozenset({"inherit", "flash", "pro"})
AGY_HEAD = '---\nname: {name}\ndescription: "x"\ntools:\n  - read_file\n'
AGY_AGENT = AGY_HEAD + "model: {model}\nmainAgent: false\n---\nbody\n"


@pytest.fixture
def owner(tmp_path, monkeypatch):
    """An empty owner folder and no override in the environment."""
    folder = tmp_path / "owner"
    folder.mkdir()
    monkeypatch.setenv("COBOT_CONFIG_DIR", str(folder))
    monkeypatch.delenv("COBOT_AGENT_MODELS", raising=False)
    return folder


@pytest.fixture
def installed(tmp_path, monkeypatch, session):
    """A plugin folder whose agy agents are builder (flash) and challenger (inherit)."""
    plugin = tmp_path / "plugin"
    (plugin / "agents").mkdir(parents=True)
    for name, model in (("builder", "flash"), ("challenger", "inherit")):
        (plugin / "agents" / f"{name}.md").write_text(AGY_AGENT.format(name=name, model=model))
    monkeypatch.setattr(session, "plugin_root", lambda: plugin)
    return plugin


@pytest.mark.parametrize("value", [["pro"], {"tier": "pro"}, 3, None])
def test_parseModelsFile_withAValueThatIsNotAName_raisesValueError(tmp_path, value):
    path = tmp_path / "models.json"
    path.write_text(json.dumps({"agy": {"builder": value}}))
    with pytest.raises(ValueError, match="invalid model"):
        common.parse_models_file(path, "agy", AGY_TIERS)


def test_modelOverridesLine_withAMalformedOwnerFile_namesItInsteadOfRaising(session, owner):
    (owner / "models.json").write_text(json.dumps({"agy": {"builder": ["pro"]}}))
    assert session.model_overrides_line("agy", None).startswith("agent models: invalid override")


def test_modelOverridesLine_underClaudeCode_tellsTheLeadToPassTheModel(session, owner, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "builder=opus,consultant=haiku")
    line = session.model_overrides_line("claude", None)
    assert "builder=opus, consultant=haiku" in line
    assert "`model`" in line and "Agent call" in line


def test_modelOverridesLine_underClaudeCode_saysInheritCannotBePassed(session, owner, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "builder=opus,learner=inherit")
    line = session.model_overrides_line("claude", None)
    passed, _, left = line.partition("not applied")
    assert "builder=opus" in passed and "learner=inherit" not in passed
    assert "learner=inherit" in left


def test_modelOverridesLine_withNoOverride_isEmpty(session, owner, installed):
    assert session.model_overrides_line("claude", None) == ""
    assert session.model_overrides_line("agy", None) == ""


def test_modelOverridesLine_underAgy_namesWhatTheInstalledAgentsLack(session, owner, installed, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "builder=pro,challenger=inherit")
    line = session.model_overrides_line("agy", None)
    in_effect, _, missing = line.partition("not installed")
    assert "challenger=inherit" in in_effect and "builder=pro" not in in_effect
    assert "builder=pro" in missing and "install.sh --agy" in missing


def test_modelOverridesLine_underAgy_allInstalled_asksForNoReinstall(session, owner, installed, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "builder=flash")
    line = session.model_overrides_line("agy", None)
    assert line == "agent models (overrides, installed): builder=flash"


def test_modelOverridesLine_underAgy_aWildcardCoversEveryAgent(session, owner, installed, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "pro,challenger=inherit")
    line = session.model_overrides_line("agy", None)
    in_effect, _, missing = line.partition("not installed")
    assert "challenger=inherit" in in_effect
    assert "builder=pro" in missing and "*" not in line


def project_with_models(tmp_path, monkeypatch, session, mapping):
    project = tmp_path / "project"
    (project / ".agent").mkdir(parents=True)
    (project / ".agent" / "models.json").write_text(json.dumps(mapping))
    monkeypatch.setattr(session, "memory_dir", lambda cwd: project / ".agent")
    monkeypatch.setattr(session, "repo_root", lambda cwd: project)
    return project


def test_modelOverridesLine_trustedProjectFile_appliesUnderClaudeCodeOnly(
    session, owner, installed, tmp_path, monkeypatch
):
    mapping = {"claude": {"builder": "opus"}, "agy": {"builder": "pro"}}
    project = project_with_models(tmp_path, monkeypatch, session, mapping)
    monkeypatch.setattr(session, "repo_trust", lambda root, agent_dir: (True, "trusted"))
    assert "builder=opus" in session.model_overrides_line("claude", str(project))
    # no install step reads a project file, and a per-call model is not proven under agy
    assert session.model_overrides_line("agy", str(project)) == ""


def test_modelOverridesLine_untrustedProjectFile_isNotRead(session, owner, tmp_path, monkeypatch):
    project = project_with_models(tmp_path, monkeypatch, session, {"claude": {"builder": "opus"}})
    monkeypatch.setattr(session, "repo_trust", lambda root, agent_dir: (False, "strangers"))
    assert session.model_overrides_line("claude", str(project)) == ""


def test_modelOverridesLine_underClaudeCode_acceptsFable(session, owner, monkeypatch):
    # the Agent call's `model` takes the alias (Claude Code sub-agents docs, read 2026-12-02)
    monkeypatch.setenv("COBOT_AGENT_MODELS", "challenger=fable")
    line = session.model_overrides_line("claude", None)
    assert "challenger=fable" in line and "Agent call" in line and "not applied" not in line


def test_modelOverridesLine_underClaudeCode_aFullModelIdIsRefused_andSaysWhy(session, owner, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "challenger=claude-opus-5-5")
    line = session.model_overrides_line("claude", None)
    assert line.startswith("agent models: invalid override")
    assert "an alias" in line and "full model id" in line


def test_modelOverridesLine_underAgy_anInvalidTierDoesNotMentionClaudeAliases(session, owner, monkeypatch):
    monkeypatch.setenv("COBOT_AGENT_MODELS", "challenger=fable")
    line = session.model_overrides_line("agy", None)
    assert line.startswith("agent models: invalid override") and "full model id" not in line


def test_claudeModels_areOneListForTheSessionAndThePackager(session):
    assert session.CLAUDE_MODELS is common.CLAUDE_MODELS
    assert session.PER_CALL_MODELS == common.CLAUDE_MODELS - {"inherit"}


# ---------------------------------------------------------------- two owner folders


@pytest.fixture
def bare_home(tmp_path, monkeypatch):
    """A HOME of its own and nothing in the environment that places the owner folder."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    placing = ("COBOT_CONFIG_DIR", "CLAUDE_CONFIG_DIR", "XDG_CONFIG_HOME", "COBOT_RULES_OWNER")
    for name in (*placing, "COBOT_AGENT_MODELS"):
        monkeypatch.delenv(name, raising=False)
    return home


def test_ignoredOwnerPath_legacyRulesFileAndXdgFolder_namesTheXdgFolder(bare_home):
    (bare_home / ".claude").mkdir()
    (bare_home / ".claude" / "cobot.rules").write_text("")
    (bare_home / ".config" / "cobot").mkdir(parents=True)
    assert common.cobot_config_dir() == bare_home / ".claude" / "cobot"
    assert common.ignored_owner_path() == bare_home / ".config" / "cobot"


@pytest.mark.parametrize("legacy, xdg", [(True, False), (False, True), (False, False)])
def test_ignoredOwnerPath_onlyOnePlace_isNone(bare_home, legacy, xdg):
    if legacy:
        (bare_home / ".claude" / "cobot").mkdir(parents=True)
    if xdg:
        (bare_home / ".config" / "cobot").mkdir(parents=True)
    assert common.ignored_owner_path() is None


@pytest.mark.parametrize("name", ["COBOT_CONFIG_DIR", "CLAUDE_CONFIG_DIR"])
def test_ignoredOwnerPath_whenTheEnvironmentPlacesIt_isNone(bare_home, monkeypatch, name):
    (bare_home / ".claude" / "cobot").mkdir(parents=True)
    (bare_home / ".config" / "cobot").mkdir(parents=True)
    monkeypatch.setenv(name, str(bare_home / "elsewhere"))
    assert common.ignored_owner_path() is None


def test_ignoredOwnerPath_theFlatRulesFileAlone_isNamed(bare_home):
    (bare_home / ".claude" / "cobot").mkdir(parents=True)
    (bare_home / ".config").mkdir()
    (bare_home / ".config" / "cobot.rules").write_text("")
    assert common.owner_rules_path() == bare_home / ".claude" / "cobot.rules"
    assert common.ignored_owner_path() == bare_home / ".config" / "cobot.rules"


def test_ignoredOwnerPath_aLinkToTheFolderThatIsRead_isNotASecondFolder(bare_home):
    (bare_home / ".config" / "cobot").mkdir(parents=True)
    (bare_home / ".claude").mkdir()
    (bare_home / ".claude" / "cobot").symlink_to(bare_home / ".config" / "cobot")
    assert common.ignored_owner_path() is None


def test_ignoredOwnerPath_xdgPointingAtTheLegacyFolder_isNotASecondFolder(bare_home, monkeypatch):
    (bare_home / ".claude" / "cobot").mkdir(parents=True)
    monkeypatch.setenv("XDG_CONFIG_HOME", str(bare_home / ".claude"))
    assert common.ignored_owner_path() is None


def test_ownerFolderLine_namesTheFolderReadAndTheOneIgnored(session, bare_home):
    (bare_home / ".claude" / "cobot").mkdir(parents=True)
    (bare_home / ".config" / "cobot").mkdir(parents=True)
    (bare_home / ".config" / "cobot" / "models.json").write_text('{"claude": {"builder": "opus"}}')
    line = session.owner_folder_line()
    assert str(bare_home / ".claude" / "cobot") in line and str(bare_home / ".config" / "cobot") in line
    assert str(bare_home / ".claude" / "cobot.rules") in line  # the rules file read, named too
    assert "ignored" in line and "COBOT_CONFIG_DIR" in line and "because it exists" not in line
    assert line in session.build_payload("{}")
    assert "builder=opus" not in session.build_payload("{}")  # the ignored file is not read


def test_ownerFolderLine_oneFolder_isEmpty(session, bare_home):
    (bare_home / ".config" / "cobot").mkdir(parents=True)
    assert session.owner_folder_line() == ""
