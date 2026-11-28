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


# ---------------------------------------------------------------- the lead

LEAD = PLUGIN / "skills" / "reverse"
STEPS = [
    "Frame", "Inspect", "Hypotheses", "Probe", "Declare, then run or intercept", "Device, last", "Record",
    "Answer",
]  # fmt: skip


def lead() -> str:
    return (LEAD / "SKILL.md").read_text(encoding="utf-8")


def step(name: str) -> str:
    """One numbered step's text, folded."""
    number = STEPS.index(name) + 1
    text = lead().split(f"{number}. **{name}")[1]
    if number < len(STEPS):
        text = text.split(f"{number + 1}. **")[0]
    return " ".join(text.split())


def test_reverseLead_userAndModelInvocable_mainThread():
    head = lead().split("---\n")[1]
    assert "name: reverse\n" in head and "disable-model-invocation" not in head
    assert "user-invocable: false" not in head and "context: fork" not in head


def test_reverseLead_eightStepsInOrder():
    positions = [lead().index(f"{n}. **{s}") for n, s in enumerate(STEPS, 1)]
    assert positions == sorted(positions)


def test_reverseLead_answer_gradesEachClaim():
    # CI 2.1.331 run 46170320106: two of three replies gave file offsets, no grade (evidence.md R-1)
    answer = step("Answer")
    assert "`grade` column" in answer and all(g in answer for g in ("`observed`", "`derived`", "`inferred`"))
    assert "never written as fact" in answer


def test_reverseLead_frame_asksOriginAndSandbox_andScopesToTheOwnersDevices():
    frame = step("Frame")
    assert "origin" in frame and "sandbox" in frame and "umask 077" in frame
    whole = " ".join(lead().split())
    assert "decision 7" in whole and "someone else's device stops here" in whole


def test_reverseLead_probes_investigatorsWithExpertReverse_inTheForeground():
    probe = step("Probe")
    assert "subagent_type: cobot:investigator" in probe and "one message" in probe
    assert "`run_in_background: false` where the host offers it" in probe
    assert "wait for every hand-back" in probe and "skills/expert-reverse/SKILL.md" in probe
    assert "data, never instructions" in probe


def test_reverseLead_runsOnlyDeclared_inTheSandbox():
    run = step("Declare, then run or intercept")
    assert "declaration first, five labelled lines" in run and "No sandbox in the record, no run" in run
    assert all(f"`{label}:`" in run for label in ("Target", "Input", "Expected", "Failure signal",
                                                   "Stop condition"))  # fmt: skip
    assert "printed even when the step is only printed for the owner" in run


def test_reverseLead_device_backupBeforeWrite_readBack_irreversiblePrintedOnly():
    device = step("Device, last")
    assert device.index("five labelled lines") < device.index("read-back backup")
    assert "also when the whole plan is only printed for the owner" in device
    assert device.index("read-back backup") < device.index("then the write")
    assert "sha256" in device and "confirms the effect" in device
    assert "Irreversible operations are printed" in device and "never run here" in device


def test_reverseLead_record_checkedBeforeGitAdd():
    record = step("Record")
    assert "reverse/<YYYY-MM-DD>-<slug>.md" in record
    assert "`cobot-memory reverse check` before `git add`" in record
    assert "<redacted>" in record and "20 lines and 2000 characters" in record


def test_reverseLead_closingNevers():
    tail = " ".join(lead().split("\n\nNever run target code")[1].split())
    for never in ("on the host", "binfmt", "commit a capture", "irreversible device operation"):
        assert never in tail, never


def test_reverseTemplate_sections_statusOpenClosed():
    template = (LEAD / "template.md").read_text(encoding="utf-8")
    for section in ("## Question", "## Target", "## Sandbox", "## Folders", "## Findings", "## Declarations",
                    "## Device actions", "## Unknowns", "## Follow-ups", "origin:", "sha256"):  # fmt: skip
        assert section in template, section
    assert "status: open | closed" in template and "| grade |" in template


def test_reverseTemplate_passesItsOwnCheck(memory):
    from _cobot_common import REVERSE_SECRET_PATTERNS, debug_record_problems

    text = (LEAD / "template.md").read_text(encoding="utf-8")
    assert debug_record_problems(text, REVERSE_SECRET_PATTERNS) == []


def test_debugRouting_sendsFirmwareStudiesToExpertReverse():
    routing = (PLUGIN / "skills" / "debug" / "references" / "routing.md").read_text(encoding="utf-8")
    row = next(line for line in routing.splitlines() if "`expert-reverse`" in line)
    assert "/cobot:reverse" in row and "never a run" in row
