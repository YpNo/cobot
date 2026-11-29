"""/cobot:debug leads the investigation in the main thread (spec debug-path, story 4): seven
steps, the live context and the grants in the frame, the owner's word on production, probes in
the foreground, a record checked before it is staged. The remedy is printed, then run only where
spec debug-remedy allows: the owner asked, the target is not production, one approval each."""

from __future__ import annotations

import re

import pytest
from conftest import PLUGIN

SKILL = PLUGIN / "skills" / "debug"


def body() -> str:
    return (SKILL / "SKILL.md").read_text(encoding="utf-8")


def frontmatter() -> str:
    return body().split("---\n")[1]


def test_debugSkill_userAndModelInvocable_forAnUnknownCause():
    head = frontmatter()
    assert "name: debug\n" in head and "disable-model-invocation" not in head
    assert "user-invocable: false" not in head
    assert "unknown cause" in head.lower()


def test_debugSkill_sevenStepsInOrder():
    steps = ["Frame", "Reproduce", "Hypotheses", "Probe", "Converge", "Remedy.", "Record"]
    found = [re.search(rf"^{n}\. \*\*{re.escape(s)}", body(), re.M) for n, s in enumerate(steps, 1)]
    assert all(found), [s for s, m in zip(steps, found, strict=True) if not m]
    positions = [m.start() for m in found]
    assert positions == sorted(positions)


@pytest.mark.parametrize(
    "rule",
    [
        "kubectl config current-context",
        "gcloud config get project",
        "cobot-rules grant --list",
        "`prod`",
        "owner confirms",
        "whether a live target is production",  # spec debug-remedy, story 4
        "a name proves nothing",
        "docker context show",
        "DOCKER_HOST",
    ],
)
def test_debugSkill_frame_printsTheLiveContextGrantsAndAsksOnProduction(rule):
    frame = body().split("2. **Reproduce")[0]
    assert rule in frame, rule


def test_debugSkill_probes_oneInvestigatorPerHypothesis_inTheForeground():
    text = body()
    assert "subagent_type: cobot:investigator" in text and "one message" in text
    assert "`run_in_background: false` where the host offers it" in text
    assert "wait for every hand-back" in text


def test_debugSkill_converge_atMostThreeRounds_leadRunsOnlyRoutingReads():
    text = body()
    assert "three rounds" in text and "references/routing.md" in text
    assert "Needs:" in text


def remedy() -> str:
    """Step 6 with its line breaks folded, so a phrase may wrap."""
    return " ".join(body().split("6. **Remedy.**")[1].split("7. **Record")[0].split())


def test_debugSkill_remedy_printedFirst_withItsInverse_namingTheFramedTarget():
    text = remedy()
    assert text.startswith("Print it first, always")
    assert "inverse" in text and "read before the change" in text
    assert "naming the framed target, never the current one" in text


@pytest.mark.parametrize(
    "condition",
    [
        "the owner's own message asked for a fix",
        "arguments you wrote to start this skill do not count",
        "the owner's word that the target is not production",
        "this machine",
        "a real reproduction, not a waiver",
        "a hypothesis is confirmed",
        "has an inverse or leaves no state behind",
    ],
)
def test_debugSkill_remedy_runsOnlyWhenAllFourHold_neverThroughAProbe(condition):
    text = remedy()
    assert "never through a probe" in text and "only when all four hold" in text
    assert condition in text, condition


@pytest.mark.parametrize(
    "case",
    [
        "production",
        "an unknown target",
        "removes data or state",
        "`terraform apply`",
        "the gate denies",
        "cannot prompt",
    ],
)
def test_debugSkill_remedy_staysPrinted_outsideTheConditions(case):
    printed = remedy().split("Anything else stays printed:")[1].split("One approval per command")[0]
    assert case in printed, case


def test_debugSkill_remedy_oneApprovalPerCommand_fromTheGatesAnswer():
    approval = remedy().split("One approval per command.")[1].split("A manifest goes through")[0]
    assert "cobot-rules check '<command>'" in approval
    asks, silent = approval.split("- `none`:")
    assert "the gate's prompt is the owner's approval" in asks
    assert "grant" in asks and "ask once yourself" in asks  # a held grant silences the gate's ask
    assert "references/routing.md" in silent and "local remedy" in silent
    assert "one AskUserQuestion showing the command and its inverse" in silent
    assert "- `deny`: printed" in silent


def test_debugSkill_remedy_verifiedByTheReproduction_noAutomaticInverse():
    text = remedy()
    assert "`kubectl diff -f` first" in text and "more than the cause" in text
    assert "kubectl rollout status --timeout=120s" in text
    assert "run the step 2 command again" in text and "exit code" in text
    assert "run neither the inverse nor a second remedy on your own" in text


def test_debugSkill_remedy_codeFixIsBuildWork_inTheSameTurn():
    text = remedy()
    assert "build work" in text and "in this turn" in text and "/cobot:spec" in text


def test_debugSkill_probesNeverMutate_leadOnlyAsStepSixAllows():
    tail = " ".join(body().split("7. **Record")[1].split())
    assert "A probe never edits, applies, restarts, scales or deletes" in tail
    assert "only as step 6 allows" in tail and "never push from here" in tail
    assert "printed, never run" not in body() and "never fix" not in body()


ROUTING = SKILL / "references" / "routing.md"


@pytest.mark.parametrize(
    "command",
    ["docker restart", "docker compose restart", "docker compose up -d", "systemctl --user restart"],
)
def test_routing_localRemedies_areAClosedList_onThisMachineOnly(command):
    section = ROUTING.read_text(encoding="utf-8").split("## Local remedies")[1].split("\n## ")[0]
    assert f"`{command}" in section, command
    assert "`default`" in section and "DOCKER_HOST" in section and "Nothing else" in section


@pytest.mark.parametrize("command", ["down -v", "FLUSHALL", "DROP", "delete cluster", "terraform apply"])
def test_routing_remediesThatRemoveDataOrState_arePrinted(command):
    section = " ".join(ROUTING.read_text(encoding="utf-8").split("## Local remedies")[1].split())
    printed = section.split("Printed, never run from here:")[1]
    assert command in printed, command


def test_debugSkill_record_checkedBeforeGitAdd():
    text = body()
    record = text.split("7. **Record")[1]
    assert "template.md" in record and "cobot-memory debug check" in record
    assert record.index("cobot-memory debug check") < record.index("git add")
    assert "open | resolved | unresolved" in record


def test_debugSkill_excerptCap_andAgyFallback():
    text = body()
    assert "20 lines" in text and "2000 characters" in text
    assert "Antigravity" in text and "runs the read commands itself" in text


def test_debugSkill_buildFailuresStayTheBuilders():
    assert "/cobot:build" in body() and "builder" in body()


def test_routing_noBisect_terraformPlanPrinted_everyDomainNamesASkill():
    routing = (SKILL / "references" / "routing.md").read_text(encoding="utf-8")
    assert "git bisect" not in routing.replace("never `git bisect`", "")
    assert "git log -S" in routing and "terraform plan" in routing and "printed" in routing
    for skill in ("expert-gha", "expert-kubernetes", "expert-gcp", "lang-terraform", "lang-fallback"):
        assert skill in routing, skill
    rows = [line for line in routing.splitlines() if line.startswith("| ") and "---" not in line][1:]
    for row in rows:
        assert re.search(r"`(lang|expert|fw)-[a-z*-]+`", row), row
        for skill in re.findall(r"`((?:expert|fw)-[a-z-]+)`", row):
            assert (PLUGIN / "skills" / skill).is_dir(), skill


def test_template_sectionsAndStatus():
    template = (SKILL / "template.md").read_text(encoding="utf-8")
    for section in ("status:", "Symptom", "Target", "Timeline", "Reproduction", "Hypotheses", "Root cause",
                    "Remedy", "Follow-ups"):  # fmt: skip
        assert section in template, section
    assert "open | resolved | unresolved" in template


def test_template_remedy_saysRanOrPrinted_withItsVerification():
    remedy_section = (SKILL / "template.md").read_text(encoding="utf-8").split("## Remedy")[1].split("## ")[0]
    assert "ran | printed" in remedy_section and "inverse:" in remedy_section
    assert "exit <n>" in remedy_section and "Verification:" in remedy_section


EVIDENCE = SKILL / "references" / "evidence.md"


def evidence() -> str:
    """The reference with its line breaks folded, so a phrase may wrap."""
    return " ".join(EVIDENCE.read_text(encoding="utf-8").split())


@pytest.mark.parametrize(
    "term",
    [
        # R-1: the two axes, every value of each
        "observed", "derived", "inferred",
        "shipped artifact", "controlled replay", "historical reference", "external service",
        "analyst inference", "isolation", "limitations",
        # R-2, R-3, R-4, R-7, R-8
        "never claims to have seen execution", "unknowns ledger", "access still needed",
        "stop condition", "failure signal", "passive", "acted", "proof of absence",
    ],
)  # fmt: skip
def test_evidence_namesEveryGradeAndRule(term):
    assert term in evidence(), term


def test_evidence_confirmationNeedsAnObservedPiece_unknownClosesOnObservedOnly():
    text = evidence()
    assert "`confirmed` needs at least one `observed` piece" in text
    assert "closes only on `observed` evidence" in text


def test_debugSkill_converge_gradesVerdictsFromTheEvidenceReference():
    converge = body().split("5. **Converge.**")[1].split("6. **Remedy")[0]
    assert "references/evidence.md" in converge and "`observed`" in converge
    assert "names its bounds" in converge


def test_template_gradesEachVerdict_andKeepsAnUnknownsLedger():
    template = (SKILL / "template.md").read_text(encoding="utf-8")
    assert "| verdict | grade | evidence |" in template
    assert "## Unknowns" in template and "access needed" in template
    assert "references/evidence.md" in template
