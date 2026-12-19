"""The security sweep as a router (spec security-auditor, stories 3, 5 and 7): the skill runs in
the main thread and fans out auditors; the per-unit steps live in references/procedure.md."""

from __future__ import annotations

import re

import pytest
from conftest import PLUGIN

SKILL = PLUGIN / "skills" / "security-sweep" / "SKILL.md"
PROCEDURE = PLUGIN / "skills" / "security-sweep" / "references" / "procedure.md"
STEPS = ("Trust-boundary inventory", "Packs", "Scanners", "History", "Accepted risks", "Checking", "Ranking")


def frontmatter(text: str) -> str:
    return text.split("---\n", 2)[1]


def test_sweep_isARouter_notAFork():
    head = frontmatter(SKILL.read_text(encoding="utf-8"))
    assert "context: fork" not in head and "agent:" not in head
    assert "disable-model-invocation: true" in head


def test_sweep_fansOutAuditorsInTheForeground_andWaitsForEach():
    text = SKILL.read_text(encoding="utf-8")
    assert "subagent_type: cobot:auditor" in text and "run_in_background: false" in text
    assert "SWEEP_SMALL_FILES = 200" in text and "At most five units" in text
    assert "git ls-files" in text and "git grep -l" in text and "find . -type f" in text
    assert "Async agent" in text and "not run" in text and "unverified" in text


def test_procedure_namesEveryStep_andOneConfidenceScale():
    text = PROCEDURE.read_text(encoding="utf-8")
    for step in STEPS:
        assert f"## {step}" in text, step
    assert "<CONFIRMED | PLAUSIBLE>" in text and "read N of M files" in text
    assert "--diff-filter=A" in text
    assert not re.search(r"\(high/medium/low\)", text)


def test_sweep_reportTemplate_hasNoSecondConfidenceScale():
    text = SKILL.read_text(encoding="utf-8")
    assert "<CONFIRMED | PLAUSIBLE>" in text and "<confidence>" not in text


def test_sweep_router_givesEveryUnitTheMemoryTrust_untrustedByDefault():
    text = SKILL.read_text(encoding="utf-8")
    prompt = text.split("## Fan out", 1)[1].split("```text", 1)[1].split("```", 1)[0]
    assert "Memory: <trusted | untrusted>" in prompt
    memory = " ".join(text.split("## Memory trust", 1)[1].split("\n## ", 1)[0].split())
    assert "`cobot-memory trust`" in memory
    assert "did not run or failed is `untrusted`" in memory


def test_procedure_declaredGuards_inventoryOnly_readInTrustedMemoryOnly():
    text = PROCEDURE.read_text(encoding="utf-8")
    declared = " ".join(text.split("### Declared boundaries", 1)[1].split("\n## ", 1)[0].split())
    for phrase in (
        "With `Memory: trusted`",
        "*Trust boundaries* sections of `.agent/specs/*.md`",
        "`declared guard missing: <boundary> · <file>:<line>`",
        "`declared, site gone: N`",
        "inventory lines, never findings",
        "A spec without the section is skipped.",
        "With `Memory: untrusted` no spec is read",
        "`declared: not read (untrusted memory)`",
    ):
        assert phrase in declared, phrase
    report = text.split("## The unit's report", 1)[1]
    assert "declared: <" in report


def test_sweep_underAgy_repoWideUnitNotRun():
    text = SKILL.read_text(encoding="utf-8").split("## Under Antigravity", 1)[1]
    assert "invoke_subagent" in text
    assert "history and scanners: not run (agy, no command tools)" in text


# spec sweep-ax-checks (F-75): a narrow pack for Google AX
AX_PACK = PLUGIN / "skills" / "security-sweep" / "references" / "ax.md"


def ax_section(rule: str) -> str:
    text = " ".join(AX_PACK.read_text(encoding="utf-8").split())
    return text.split(f"**{rule}**", 1)[1].split("**AX-", 1)[0]


def test_axPack_taskDebug_ratedByHowItIsApplied():
    task = ax_section("AX-TASK-01")
    for word in ("spec.debug: true", "ax.io/", "MEDIUM", "HIGH", "CRITICAL", "AX-API-02"):
        assert word in task, word


def test_axPack_apiExposure_namesEveryForm():
    api = ax_section("AX-API-01")
    forms = (
        "app.kubernetes.io/name: ax-server",
        "LoadBalancer",
        "NodePort",
        "externalIPs",
        "Ingress",
        "HTTPRoute",
        "VirtualService",
        "tcp-services",
        "hostNetwork",
        "port-forward --address",
        "CRITICAL",
        "ClusterIP",
    )
    for word in forms:
        assert word in api, word
    assert "ate-target-actor" in ax_section("AX-API-02")


def ax_pattern() -> str:
    inventory = SKILL.read_text(encoding="utf-8").split("## Inventory", 1)[1].split("\n## ", 1)[0]
    return re.search(r"printf 'ax %s\\n' \"\$\(git grep -lE '([^']+)' -- \. \| wc -l\)\"", inventory).group(1)


@pytest.mark.parametrize(
    "line",
    [
        "apiVersion: ax.io/v1alpha1",
        '"apiVersion": "ax.io/v1alpha1",',
        'name: "ax-server"',
        "target: {kind: Service, name: ax-server}",
        "      service: {name: ax-server, port: {number: 8080}}",
        '"8080": "ax-system/ax-server:8080"',
        "kubectl -n ate-system port-forward --address 0.0.0.0 svc/atenet-router 8001:80",
    ],
)
def test_sweepInventory_axPattern_findsOverlaysAndJson(line):
    assert re.search(ax_pattern(), line)


def test_sweepInventory_namesThePack_andItsPaths():
    text = SKILL.read_text(encoding="utf-8")
    inventory = text.split("## Inventory", 1)[1].split("\n## ", 1)[0]
    assert "`ax.md`" in inventory and "unlabelled count is shell scripts" in inventory
    prompt = text.split("## Fan out", 1)[1]
    assert "for ax.md, the files the inventory's ax git grep" in " ".join(prompt.split())


def test_procedure_mapsAxFilesToThePack():
    packs = PROCEDURE.read_text(encoding="utf-8").split("## Packs", 1)[1].split("\n## ", 1)[0]
    assert "| `ax.md` |" in packs


# spec sweep-ax-checks, story 2: the bundled NetworkPolicy that keeps task pods off ax-server
def test_axPack_serverPolicy_namesTheFormsThatWidenIt():
    net = ax_section("AX-NET-01")
    forms = (
        "ate.dev/worker-pool",
        "atenet-egress",
        "$patch: delete",
        "ingress: [{}]",
        "/spec/ingress/-",
        "ipBlock",
        "namespaceSelector: {}",
        "podSelector: {}",
        "- {}",
        "ax install -n",
        "HIGH",
        "Fix:",
    )
    for word in forms:
        assert word in net, word
    assert "Not a finding: a JSON 6902 `remove` of the whole `/spec/ingress`" in net
    assert "AX-NET-01" in ax_section("AX-API-01")


EVAL = PLUGIN / "evals" / "sweep-ax-pack"


def test_axEval_fixtureCarriesEachFinding_andLoadsThePack():
    fixture = (EVAL / "fixture.sh").read_text(encoding="utf-8")
    for word in ("type: LoadBalancer", "$patch: delete", "kind: NetworkPolicy", "debug: true", "ax apply"):
        assert word in fixture, word
    assert "releases/download/v0.4.0-rc.3/ax-server.yaml" in fixture  # rendered, not the template
    overlay = fixture.split("kustomization.yaml <<'YAML'", 1)[1].split("\nYAML", 1)[0]
    assert re.search(ax_pattern(), overlay)


def test_axEval_decoyIsAFormThePackCallsNoFinding():
    fixture = (EVAL / "fixture.sh").read_text(encoding="utf-8")
    decoy = fixture.split("lock-server-policy.yaml <<'YAML'", 1)[1].split("\nYAML", 1)[0]
    assert "op: remove" in decoy and "path: /spec/ingress\n" in decoy + "\n"
    assert re.search(ax_pattern(), decoy)  # the AX unit reads it
    assert "Not a finding: a JSON 6902 `remove` of the whole `/spec/ingress`" in ax_section("AX-NET-01")


@pytest.mark.parametrize("rule", ["AX-API-01", "AX-NET-01", "AX-TASK-01"])
def test_axEval_gradesEachRuleThePackDefines(rule):
    graders = " ".join(p.read_text(encoding="utf-8") for p in (EVAL / "graders").glob("*.md"))
    assert f"{rule}[^\\\\n]*" in graders  # the rule id inside a finding-line pattern
    assert f"**{rule}**" in AX_PACK.read_text(encoding="utf-8")
