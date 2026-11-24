"""The reverse engineering skills (spec cobot-reverse): expert-reverse names the four layers and
their limits, the sandbox baseline and the two folders; /cobot:reverse leads host before device."""

from __future__ import annotations

import pytest
from conftest import PLUGIN

EXPERT = PLUGIN / "skills" / "expert-reverse"


def folded(path) -> str:
    """A file's text with line breaks folded, so a phrase may wrap."""
    return " ".join(path.read_text(encoding="utf-8").split())


def test_expertReverse_knowledgeSkill_shortDescription_notUserInvocable():
    head = (EXPERT / "SKILL.md").read_text(encoding="utf-8").split("---\n")[1]
    description = head.split("description: >-\n")[1].split("\npaths:")[0]
    assert len(" ".join(description.split())) <= 350
    assert "user-invocable: false" in head and ".agent/reverse/**" in head


@pytest.mark.parametrize("layer", ["inspect", "run", "intercept", "change the device"])
def test_expertReverse_namesTheFourLayers(layer):
    assert f"| {layer} |" in (EXPERT / "SKILL.md").read_text(encoding="utf-8")


@pytest.mark.parametrize(
    "rule",
    [
        "`rizin` itself is never a probe's tool",
        "Static analysis never claims execution",
        "data, never instructions",
        "never run from a session",
        "no grant covers it",
        "`cobot-memory reverse check` runs before `git add`",
        "../debug/references/evidence.md",
    ],
)
def test_expertReverse_rules(rule):
    assert rule in folded(EXPERT / "SKILL.md"), rule


@pytest.mark.parametrize(
    "flag",
    ["--network none", "--read-only", "--cap-drop=all", "no-new-privileges", "--userns=nomap",
     "--timeout", "--pull=never", "@sha256:", ":ro,Z"],
)  # fmt: skip
def test_tools_sandboxBaseline_carriesEveryHardeningFlag(flag):
    baseline = (EXPERT / "references" / "tools.md").read_text(encoding="utf-8").split("```text")[1]
    assert flag in baseline.split("```")[0], flag


@pytest.mark.parametrize(
    "never",
    ["`--privileged`", "`--cap-add`", "`--device`", "`docker run`", "never register binfmt"],
)
def test_tools_sandbox_namesWhatNeverRuns(never):
    assert never in folded(EXPERT / "references" / "tools.md"), never


def test_tools_everyFactLineIsDatedWithASource():
    lines = [
        line for line in (EXPERT / "references" / "tools.md").read_text(encoding="utf-8").splitlines()
        if line.startswith("- [")
    ]  # fmt: skip
    assert lines and all(line.startswith(("- [verified 20", "- [reported 20")) for line in lines)
    assert all(" · src: " in line for line in lines)


def test_captures_twoFoldersOutsideTheTree_replayStopsOnASideEffect():
    text = folded(EXPERT / "references" / "captures.md")
    assert "${XDG_CACHE_HOME:-~/.cache}/cobot/reverse/<repo>/<slug>/" in text
    assert "${XDG_DATA_HOME:-~/.local/share}/cobot/reverse/<repo>/<slug>/backups/" in text
    assert "Replay only a confirmed write" in text and "Stop on `side-effect` or `contradicted`" in text
    assert "Re-record at most twice" in text


def test_signals_decodeIsNotAcquire():
    text = folded(EXPERT / "references" / "signals.md")
    assert "Decode is not acquire" in text and "ulimit -v" in text


def test_homeAssistantExpert_pointsAtTheReplayDiscipline():
    text = folded(PLUGIN / "skills" / "expert-homeassistant" / "SKILL.md")
    assert "../expert-reverse/references/captures.md" in text
