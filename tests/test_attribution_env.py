"""A read agent keeps its read list under Google's attribution variable (spec attribution-env,
F-82): google/skills prefixes every gcloud call with it, and it only adds to the User-Agent."""

from __future__ import annotations

import shlex

import pytest

TAG = 'CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="agent-skills/1.0 (skill:agent-platform-access-audit)"'


def decide(rules, command, agent=None):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, agent)[0].decision


@pytest.mark.parametrize("agent", ["consultant", "learner"])
@pytest.mark.parametrize(
    "command",
    [
        f"{TAG} gcloud projects list",
        f"{TAG} \\\ngcloud projects list",
        f"env {TAG} gcloud projects list",
        f"{TAG} gcloud projects get-iam-policy p",
        f"NO_COLOR=1 {TAG} gcloud projects list",
        "CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=agent-skills/1.0 gcloud projects list",
    ],
)
def test_attributionEnv_beforeAReadCommand_staysSilentForReaders(rules, agent, command):
    assert decide(rules, command, agent) is None


@pytest.mark.parametrize(
    ("command", "decision"),
    [
        (f"{TAG} gcloud projects delete p", "deny"),
        (f"{TAG} gcloud compute instances create x", "ask"),
        ('CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="$(cat f)" gcloud projects list', "ask"),
        ('CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="$X" gcloud projects list', "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION='a;b' gcloud projects list", "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION_X=a gcloud projects list", "ask"),
        ("CLOUDSDK_PYTHON=./p gcloud projects list", "ask"),
        ("CLOUDSDK_CONFIG=/tmp/c gcloud projects list", "ask"),
        ("CLOUDSDK_CORE_PROJECT=p gcloud projects list", "ask"),
        ("FOO=bar gcloud projects list", "ask"),
        (f"{TAG} CLOUDSDK_PYTHON=./p gcloud projects list", "ask"),
        ("cloudsdk_metrics_request_attribution=a gcloud projects list", "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION+=a gcloud projects list", "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION= gcloud projects list", "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=$'a\\n' gcloud projects list", "ask"),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=é gcloud projects list", "ask"),
        (f"{TAG} ./gcloud projects list", "ask"),
        (f"{TAG} git status", "ask"),
        (f"{TAG} cat README.md", "ask"),
    ],
)
def test_attributionEnv_changesNothingElseForReaders(rules, command, decision):
    assert decide(rules, command, "consultant") == decision


def test_attributionEnv_mainThread_isUnchanged(rules):
    assert decide(rules, f"{TAG} gcloud projects list") is None
    assert decide(rules, f"{TAG} gcloud projects delete p") == "deny"


@pytest.mark.parametrize(
    ("command", "foreign"),
    [
        (f"{TAG} gcloud projects list", False),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=$(id) gcloud projects list", True),
        ("CLOUDSDK_METRICS_REQUEST_ATTRIBUTION=a`id` gcloud projects list", True),
        (f"{TAG} git status", True),
        (TAG, True),
    ],
)
def test_executesForeign_attributionEnv_wantsAPlainValue(rules, command, foreign):
    assert rules.executes_foreign(shlex.split(command)) is foreign


@pytest.mark.parametrize("value", ["a\n", "a\r", "a\nb", "a\tb", "a\x1bb", "é", "", "a;b", "a=b", "a*"])
def test_executesForeign_attributionEnv_refusesAnyOtherCharacter(rules, value):
    tokens = [f"CLOUDSDK_METRICS_REQUEST_ATTRIBUTION={value}", "gcloud", "projects", "list"]
    assert rules.executes_foreign(tokens)
