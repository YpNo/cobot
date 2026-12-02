"""ESPHome's data folder holds a device's secrets: every one, substituted, in the generated sources
and the firmware under `.esphome/build/`, and the dashboard's cookie key in `.esphome/esphome.json`.
A read-only agent is refused those reads as it is refused `secrets.yaml`; the cloned
`external_components/`, `packages/` and `storage/` stay readable (spec esphome-build-secrets, F-76).
"""

from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

READ_ONLY = ["cobot:consultant", "cobot:learner", "cobot:investigator", "cobot:auditor"]


def decide(rules, command, agent="cobot:consultant", cwd=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, agent, str(cwd) if cwd else None)[0]


@pytest.fixture
def esphome_tree(tmp_path: Path) -> Path:
    """A device folder after `esphome compile`: the YAML, then .esphome/ with a build, a cloned
    component, the storage sidecar and the dashboard's own file."""
    (tmp_path / "living.yaml").write_text("esphome:\n  name: living\n")
    data = tmp_path / ".esphome"
    (data / "build" / "living" / "src").mkdir(parents=True)
    (data / "build" / "living" / "src" / "main.cpp").write_text('wifi->set_password("x");\n')
    (data / "external_components" / "abc" / "components" / "foo").mkdir(parents=True)
    (data / "external_components" / "abc" / "components" / "foo" / "__init__.py").write_text("x = 1\n")
    (data / "storage").mkdir()
    (data / "storage" / "living.yaml.json").write_text("{}\n")
    (data / "esphome.json").write_text('{"cookie_secret": "x"}\n')
    return tmp_path


@pytest.mark.parametrize(
    "command",
    [
        "cat .esphome/build/living/src/main.cpp",
        "cat config/.esphome/build/living/src/main.cpp",
        "strings .esphome/build/living/.pioenvs/living/firmware.bin",
        "grep -n password .esphome/build/living/src/main.cpp",
        "head .esphome/esphome.json",
        "cat < .esphome/build/living/src/main.cpp",
        "cat .esphome/build/*/src/main.cpp",  # the device folder's name is unknown: a glob
        "jq . .esphome/esphome.json",
    ],
)
@pytest.mark.parametrize("agent", READ_ONLY)
def test_readOfEsphomeBuildOrDashboardKey_isRefusedForReadOnlyAgent(rules, command, agent):
    answer = decide(rules, command, agent)
    assert answer.decision == "deny" and "ESPHome" in answer.reason()


@pytest.mark.parametrize(
    "command",
    [
        "cat .esphome/external_components/abc/components/foo/__init__.py",
        "cat .esphome/storage/living.yaml.json",
        "cat build/living/src/main.cpp",
        "cat .esphome/buildx/main.cpp",
        "cat esphome.json",
        "grep -e .esphome/build .gitignore",  # a pattern, not a file
        "grep --regexp .storage .gitignore",
        "rg -e .esphome/build .gitignore",
    ],
)
def test_readBesideTheSecrets_staysSilent(rules, command):
    assert decide(rules, command).decision is None


def test_globbedHomeAssistantFolder_isRefusedToo(rules):
    assert decide(rules, "cat .storage/*").decision == "deny"


def test_globbedFileName_isNotTakenForASecretFile(rules):
    assert decide(rules, "cat secrets*.txt").decision is None


@pytest.mark.parametrize(
    "command",
    [
        "grep -r password .",
        "grep -r password .esphome",
        "grep -r --exclude-dir=.esphome/build password .",  # grep matches a base name: no slash
        "rg --hidden password",
        "rg -uu password",
        "rg password .esphome",  # a root rg is given is searched, hidden or not
        "rg --hidden -g '!.esphome/build' password",
        "semgrep scan --config auto .",
        "gitleaks detect --no-git --source . -v",
    ],
)
def test_treeReadReachingTheBuild_isRefused(rules, esphome_tree, command):
    answer = decide(rules, command, cwd=esphome_tree)
    assert answer.decision == "deny" and ".esphome/build" in answer.reason()


@pytest.mark.parametrize(
    "command",
    [
        "grep -r --exclude-dir=build --exclude=esphome.json password .",
        "grep -r --exclude-dir=.esphome password .",
        "grep -rn x .esphome/external_components",
        "rg password",  # rg skips hidden folders unless told otherwise
        "rg -u password",  # one -u lifts the ignore files, not the hidden filter
        "rg --hidden -g '!**/.esphome/build' -g '!**/.esphome/esphome.json' password",
        "rg --hidden -g '!.esphome' password",
        "semgrep scan --config auto --exclude=build --exclude=esphome.json .",
        "gitleaks detect --no-git --source . -v --redact",
    ],
)
def test_treeReadKeepingTheBuildOut_staysSilent(rules, esphome_tree, command):
    assert decide(rules, command, cwd=esphome_tree).decision is None


@pytest.mark.parametrize(
    ("command", "hint"),
    [
        ("grep -r password .", "--exclude-dir=build --exclude=esphome.json"),
        ("rg --hidden password", "-g '!**/.esphome/build' -g '!**/.esphome/esphome.json'"),
        ("semgrep scan --config auto .", "--exclude=build --exclude=esphome.json"),
    ],
)
def test_refusal_namesTheExclusionThatWorks_andNoHomeAssistantHint(rules, esphome_tree, command, hint):
    reason = decide(rules, command, cwd=esphome_tree).reason()
    assert hint in reason and "secrets.yaml" not in reason.split("(")[1]


def test_homeAssistantTree_keepsItsHint_withNoEsphomeWords(rules, tmp_path):
    (tmp_path / "secrets.yaml").write_text("x: y\n")
    reason = decide(rules, "grep -r token .", cwd=tmp_path).reason()
    assert "--exclude=secrets.yaml --exclude-dir=.storage" in reason and "esphome" not in reason


def test_rgOverHomeAssistantStorage_withoutHidden_staysSilent(rules, tmp_path):
    # rg never enters .storage unless --hidden: refusing it was a false refusal
    (tmp_path / ".storage").mkdir()
    (tmp_path / ".storage" / "auth").write_text("{}\n")
    assert decide(rules, "rg token", cwd=tmp_path).decision is None
    assert decide(rules, "rg --hidden token", cwd=tmp_path).decision == "deny"


def test_pastTheWalkLimit_aTreeWithoutEsphome_isNotSaidToHoldIt(rules, tmp_path, monkeypatch):
    secrets = rules.secrets
    monkeypatch.setattr(secrets, "WALK_LIMIT", 5)
    for index in range(10):
        (tmp_path / f"f{index}.py").write_text("x\n")
    found = secrets.secret_names_under(["."], tmp_path)
    assert found == secrets.SECRET_NAMES


def test_pastTheWalkLimit_aTreeWithEsphome_holdsItsPairs(rules, esphome_tree, monkeypatch):
    secrets = rules.secrets
    monkeypatch.setattr(secrets, "WALK_LIMIT", 3)
    assert secrets.PAIR_NAMES <= secrets.secret_names_under(["."], esphome_tree)


def test_tracedBuildInHistory_isRefused_unlessAPathspecKeepsItOut(rules, tmp_path):
    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init", "-q", "-b", "main")
    git("config", "user.email", "t@example.invalid")
    git("config", "user.name", "t")
    git("config", "commit.gpgsign", "false")
    (tmp_path / ".esphome" / "build" / "x").mkdir(parents=True)
    (tmp_path / ".esphome" / "build" / "x" / "main.cpp").write_text("p\n")
    git("add", "-A")
    git("commit", "-q", "-m", "one")
    answer = decide(rules, "git log -p", cwd=tmp_path)
    assert answer.decision == "deny" and "':!*.esphome/*'" in answer.reason()
    assert decide(rules, "git log -p -- . ':!*.esphome/*'", cwd=tmp_path).decision is None


def test_mainThread_isNotJudged(rules, esphome_tree):
    assert decide(rules, "cat .esphome/build/living/src/main.cpp", None, esphome_tree).decision is None


@pytest.mark.parametrize(
    "command",
    [
        "jq . -e secrets.yaml",  # jq's and yq's -e is the exit status: the next word is the file
        "yq -e secrets.yaml",
        "jq -r . -e .esphome/esphome.json",
        "grep -fe secrets.yaml",  # -f takes the value e: secrets.yaml is a file operand
        "grep -e x -fe .storage/auth",
        "cat .esphome/*",  # every child of the data folder, the two secret ones included
    ],
)
def test_reviewFindings_secretReadsStayRefused(rules, command):
    assert decide(rules, command).decision == "deny"


@pytest.mark.parametrize(
    "command",
    [
        "rg --hidden --glob='!**/.esphome/build' --glob='!**/.esphome/esphome.json' token",
        "rg --hidden -g '!**/.esphome' token",
        "grep -ve .esphome/build .gitignore",  # -v takes no value: e is the pattern option
    ],
)
def test_reviewFindings_exclusionsAndPatternsStaySilent(rules, esphome_tree, command):
    assert decide(rules, command, cwd=esphome_tree).decision is None


def test_rgWithAConfigFile_isTakenToEnterHiddenFolders(rules, esphome_tree, monkeypatch):
    # a ripgreprc commonly sets --hidden; the gate cannot see past it
    monkeypatch.setenv("RIPGREP_CONFIG_PATH", str(esphome_tree / "ripgreprc"))
    assert decide(rules, "rg password", cwd=esphome_tree).decision == "deny"
