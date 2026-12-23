"""The gate under the Antigravity CLI (spec antigravity, story 3): `cobot-rules gate --runtime agy`
maps agy's tool calls onto the rules, answers allow (no opinion), force_ask or deny, and its shim
answers deny on every failure, since agy ignores a hook's exit code."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import pytest
from conftest import PLUGIN

SHIM = PLUGIN / "hooks" / "gate-agy.sh"
DECISIONS = {"allow", "ask", "force_ask", "deny"}
CORPUS: list[str] = []  # every answer of this module, for the auto_approve scan


@pytest.fixture(autouse=True)
def agy_home(tmp_path, monkeypatch):
    """No project override (the project comes from workspacePaths) and a HOME of its own, whose
    ~/.gemini holds the MCP configuration a test writes."""
    monkeypatch.delenv("COBOT_RULES_PROJECT_DIR", raising=False)
    home = tmp_path / "home"
    (home / ".gemini" / "config").mkdir(parents=True)
    monkeypatch.setenv("HOME", str(home))
    return home


@pytest.fixture
def workspace(tmp_path):
    """A workspace folder (not a git repository) with an empty project rules layer."""
    folder = tmp_path / "ws"
    (folder / ".agent").mkdir(parents=True)
    (folder / ".agent" / "cobot.rules").write_text("")
    return folder


def payload(name, args=None, workspaces=(), cwd=None) -> str:
    call = {"id": "t1", "name": name, "args": args or {}}
    body = {"hookEventName": "PreToolUse", "toolCall": call, "workspacePaths": [str(w) for w in workspaces]}
    if cwd:
        body["cwd"] = str(cwd)
    return json.dumps(body)


def answer(rules, stdin: str) -> dict:
    out = rules.gate_agy(stdin)
    CORPUS.append(out)
    data = json.loads(out)
    assert data["decision"] in DECISIONS, out
    return data


def decide(rules, name, args=None, workspaces=(), cwd=None) -> str:
    return answer(rules, payload(name, args, workspaces, cwd))["decision"]


# ---------------------------------------------------------------- run_command and manage_task


@pytest.mark.parametrize(
    "command, expected", [("git push --force", "deny"), ("git push", "force_ask"), ("git status", "allow")]
)
def test_runCommand_judgedAsBash_verdictsMapped(rules, workspace, command, expected):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace]) == expected


@pytest.mark.parametrize(
    "command, expected",
    [
        ("gh release -R o/r create v1", "deny"),
        ("gh release new v1", "deny"),
        ("gh pr new --fill", "force_ask"),
        ("fd -x git push --force", "deny"),
        ("watch git push", "force_ask"),
        ("gh pr -R o/r list", "allow"),
        ("gh release --title x create v1", "force_ask"),
        ("find . -exec true \\; -exec git push --force \\;", "deny"),
        ("fd -Hx git push --force", "deny"),
        ("pkexec git push", "force_ask"),
        ("gh my-extension", "force_ask"),
        ("git config --global user.name x", "force_ask"),
        ("git config core.hooksPath .h", "force_ask"),
        ("git config --global --get user.name", "allow"),
        ("gh secret set X", "force_ask"),
        ("gh auth token", "force_ask"),
        ("gh release delete v1", "deny"),
        ("printf x > a.txt", "deny"),
        ("sed -i s/a/b/ f", "deny"),
        ("{ echo a; } > f", "force_ask"),
        ("cargo metadata > m.json && echo done", "allow"),
    ],
)
def test_runCommand_rowsReachTheirCommand_inBothRuntimes(rules, workspace, command, expected):
    # spec gate-f36-f40-f44, story 0: -R after the group, gh aliases, fd and watch runners
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace]) == expected


def test_runCommand_severalAsks_reasonNamesEach(rules, workspace):
    # spec gate-f36-f40-f44, story 5 under agy
    data = answer(rules, payload("run_command", {"CommandLine": "git rebase main && rm -rf b"}, [workspace]))
    assert data["decision"] == "force_ask"
    assert data["reason"] == (
        "cobot rule: ask Bash(git rebase*) (default layer); also asks: ask Bash(rm -rf*)"
    )


def test_runCommand_denyAmongAsks_showsOnlyTheDeny(rules, workspace):
    data = answer(rules, payload("run_command", {"CommandLine": "git rebase main; git push -f"}, [workspace]))
    assert data["decision"] == "deny" and "also" not in data["reason"]


def test_judgePlan_asksAcrossCalls_areNamed(rules, workspace):
    plan = rules.agy.Plan(
        calls=(("Bash", {"command": "git rebase main"}), ("Bash", {"command": "rm -rf b"})),
        cwd=str(workspace),
    )
    verdict = rules.judge_plan(plan, [str(workspace)], str(workspace))
    assert verdict.reason() == (
        "cobot rule: ask Bash(git rebase*) (default layer); also asks: ask Bash(rm -rf*)"
    )


PARITY_SWEEP = [  # spec gate-f36-f40-f44, T06: one sample per story, both runtimes agree
    "gh release -R o/r create v1", "gh pr new", "fd -x git push --force",  # story 0
    "gh auth setup-git", "gh secret set X", "rustup default stable", "gh secret list",  # story 1
    "gh secret delete X", "glab ci delete 1", "gh issue --label delete list",  # story 2
    "git config --global user.name x", "git config core.hooksPath .h", "git config user.name",  # 3
    "gh auth status -t", "kubectl get secret x -o yaml", "kubectl get secrets",  # story 4
    "git rebase main && git push origin x && git commit -m y",  # story 5
    "cat > a.md <<'EOF'\nx\nEOF", "{ echo a; } > f", "cargo metadata > m.json", "yq -i .a=1 f",  # 6
]  # fmt: skip
CLAUDE_TO_AGY = {None: "allow", "ask": "force_ask", "deny": "deny"}


@pytest.mark.parametrize("command", PARITY_SWEEP)
def test_paritySweep_bothRuntimesReachTheSameDecision(rules, workspace, monkeypatch, command):
    monkeypatch.chdir(workspace)
    call = {"tool_name": "Bash", "tool_input": {"command": command}, "cwd": str(workspace)}
    claude = rules.gate(json.dumps(call))
    decision = json.loads(claude)["hookSpecificOutput"]["permissionDecision"] if claude else None
    args = {"CommandLine": command, "Cwd": str(workspace)}
    assert decide(rules, "run_command", args, [workspace]) == CLAUDE_TO_AGY[decision]


def test_runCommand_denyNamesTheRule(rules, workspace):
    data = answer(rules, payload("run_command", {"CommandLine": "git push -f"}, [workspace]))
    assert data["reason"].startswith("cobot rule: never Bash(")


def test_runCommand_withoutCommandLine_forceAsks(rules, workspace):
    assert decide(rules, "run_command", {"Cwd": str(workspace)}, [workspace]) == "force_ask"


def test_projectNever_appliesWhateverCwdSays(rules, workspace, tmp_path):
    (workspace / ".agent" / "cobot.rules").write_text("never Bash(make deploy*)\n")
    args = {"CommandLine": "make deploy", "Cwd": str(tmp_path)}
    assert decide(rules, "run_command", args, [workspace], cwd=tmp_path) == "deny"


def test_projectNever_ofEveryWorkspacePathApplies(rules, workspace, tmp_path):
    other = tmp_path / "other"
    (other / ".agent").mkdir(parents=True)
    (other / ".agent" / "cobot.rules").write_text("never Bash(terraform destroy*)\n")
    args = {"CommandLine": "terraform destroy"}
    assert decide(rules, "run_command", args, [workspace, other]) == "deny"


def test_noWorkspacePaths_callNeedingTheProject_forceAsks(rules):
    data = answer(rules, payload("run_command", {"CommandLine": "git status"}))
    assert data["decision"] == "force_ask" and "workspacePaths" in data["reason"]
    assert decide(rules, "view_file", {"AbsolutePath": "/etc/hosts"}) == "allow"


def test_cwdArgument_drivesTheMakefileExpansion(rules, workspace, tmp_path):
    folder = tmp_path / "app"
    folder.mkdir()
    (folder / "Makefile").write_text("deploy:\n\tgit push --force\n")
    assert (
        decide(rules, "run_command", {"CommandLine": "make deploy", "Cwd": str(folder)}, [workspace])
        == "deny"
    )
    assert decide(rules, "run_command", {"CommandLine": "make deploy"}, [workspace], cwd=folder) == "deny"


@pytest.mark.parametrize("action", ["list", "status", "kill"])
def test_manageTask_readOrKill_allows(rules, action):
    assert decide(rules, "manage_task", {"Action": action, "TaskId": "7"}) == "allow"


def test_manageTask_sendInput_neverBelowForceAsk(rules, workspace):
    send = {"Action": "send_input", "TaskId": "7"}
    assert decide(rules, "manage_task", {**send, "Input": "ls"}, [workspace]) == "force_ask"
    assert decide(rules, "manage_task", {**send, "Input": "git push --force"}, [workspace]) == "deny"
    assert decide(rules, "manage_task", {"Action": "restart"}, [workspace]) == "force_ask"


# ---------------------------------------------------------------- file tools


@pytest.fixture
def protected(workspace):
    (workspace / ".agent" / "cobot.rules").write_text("never Edit(*/vault/*)\nnever Write(*/vault/*)\n")
    vault = workspace / "vault"
    vault.mkdir()
    (vault / "key.txt").write_text("k")
    return vault


@pytest.mark.parametrize(
    "tool, key",
    [
        ("write_to_file", "TargetFile"),
        ("replace_file_content", "TargetFile"),
        ("multi_replace_file_content", "TargetFile"),
        ("write_file", "Path"),
        ("edit_file", "Path"),
    ],
)
def test_fileTools_bothFamilies_judgedByTheirPath(rules, workspace, protected, tool, key):
    assert decide(rules, tool, {key: str(protected / "key.txt")}, [workspace]) == "deny"
    assert decide(rules, tool, {key: str(workspace / "notes.txt")}, [workspace]) == "allow"


def test_fileTools_relativeOrMissingPath_forceAsks(rules, workspace):
    assert decide(rules, "write_file", {"Path": "notes.txt"}, [workspace]) == "force_ask"
    assert decide(rules, "write_to_file", {"CodeContent": "x"}, [workspace]) == "force_ask"


def test_fileTools_symlinkedParentOrFile_resolvedBeforeTheRules(rules, workspace, protected):
    (workspace / "door").symlink_to(protected)
    (workspace / "alias.txt").symlink_to(protected / "key.txt")
    assert decide(rules, "write_file", {"Path": str(workspace / "door" / "key.txt")}, [workspace]) == "deny"
    assert decide(rules, "edit_file", {"Path": str(workspace / "alias.txt")}, [workspace]) == "deny"


def test_fileTools_symlinkedHome_stillMatchesATildeRule(rules, workspace, tmp_path, monkeypatch):
    # ~ in a rule expands to HOME as given; the resolved path alone would miss it
    owner = tmp_path / "owner.rules"
    owner.write_text("never Write(~/vault.txt)\n")  # no relative twin that could match instead
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner))
    real = tmp_path / "real-home"
    real.mkdir()
    link = tmp_path / "home-link"
    link.symlink_to(real)
    monkeypatch.setenv("HOME", str(link))
    assert decide(rules, "write_file", {"Path": str(link / "vault.txt")}, [workspace]) == "deny"


# ---------------------------------------------------------------- tools decided by name


@pytest.mark.parametrize(
    "tool",
    ["view_file", "read_file", "list_dir", "find_by_name", "grep_search", "read_url_content", "search_web"]
    + ["view_code_item", "ask_question", "send_message", "list_permissions", "ask_permission", "finish"]
    + ["skill_search"],
)
def test_readAndOrchestrationTools_haveNoOpinion(rules, tool):
    assert decide(rules, tool, {"x": "y"}) == "allow"


def test_schedule_withoutATimerCondition_only(rules):
    assert decide(rules, "schedule", {"Prompt": "p", "DurationSeconds": 60}) == "allow"
    assert decide(rules, "schedule", {"Prompt": "p", "TimerCondition": "test -f x"}) == "force_ask"


@pytest.mark.parametrize("action, expected", [("list", "allow"), ("kill", "allow"), ("kill_all", "allow")])
def test_manageSubagents_exactActions(rules, action, expected):
    assert decide(rules, "manage_subagents", {"Action": action}) == expected
    assert decide(rules, "manage_subagents", {"Action": "spawn"}) == "force_ask"


def test_defineSubagent_denies(rules):
    assert decide(rules, "define_subagent", {"Name": "x", "SystemPrompt": "y"}) == "deny"


def test_unknownTool_forceAsks(rules, workspace):
    assert decide(rules, "teleport", {}, [workspace]) == "force_ask"


def test_runWorkflow_forceAsks_namingTheScriptHash(rules, workspace, tmp_path):
    script = tmp_path / "wf.py"
    script.write_text("print('x')\n")
    data = answer(rules, payload("run_workflow", {"ScriptPath": str(script)}, [workspace]))
    assert data["decision"] == "force_ask"
    assert hashlib.sha256(b"print('x')\n").hexdigest()[:16] in data["reason"]
    assert "workflow agents not proven gated" in data["reason"]
    inline = answer(rules, payload("run_workflow", {"Script": "pass"}, [workspace]))
    assert inline["decision"] == "force_ask" and hashlib.sha256(b"pass").hexdigest()[:16] in inline["reason"]


# ---------------------------------------------------------------- invoke_subagent


@pytest.fixture
def git_workspace(workspace):
    git = ["git", "-C", str(workspace), "-c", "user.name=t", "-c", "user.email=t@t"]
    subprocess.run([*git[:3], "init", "-q"], check=True)
    subprocess.run([*git, "add", "-A"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "init"], check=True)
    return workspace


@pytest.mark.parametrize("mode", [None, "inherit"])
def test_invokeSubagent_inheritedWorkspace_allows(rules, workspace, mode):
    args = {"TypeName": "builder", "Prompt": "p"} | ({"Workspace": mode} if mode else {})
    assert decide(rules, "invoke_subagent", args, [workspace]) == "allow"


def test_invokeSubagent_branchOrShare_onlyWhileTheRulesAreCommitted(rules, git_workspace):
    flat = {"TypeName": "builder", "Prompt": "p", "Workspace": "branch"}
    many = {"Subagents": [{"TypeName": "a", "Workspace": "inherit"}, {"TypeName": "b", "Workspace": "share"}]}
    assert decide(rules, "invoke_subagent", flat, [git_workspace]) == "allow"
    assert decide(rules, "invoke_subagent", many, [git_workspace]) == "allow"
    (git_workspace / ".agent" / "cobot.rules").write_text("never Bash(make deploy*)\n")
    assert decide(rules, "invoke_subagent", flat, [git_workspace]) == "force_ask"
    assert decide(rules, "invoke_subagent", many, [git_workspace]) == "force_ask"


def test_invokeSubagent_branchOutsideAGitRepository_forceAsks(rules, workspace):
    args = {"TypeName": "builder", "Workspace": "branch"}
    assert decide(rules, "invoke_subagent", args, [workspace]) == "force_ask"


@pytest.mark.parametrize(
    "args", [{"Workspace": "/elsewhere"}, {"Subagents": "builder"}, {"Subagents": [{"Workspace": "/x"}]}]
)
def test_invokeSubagent_unknownWorkspaceOrShape_forceAsks(rules, workspace, args):
    assert decide(rules, "invoke_subagent", args, [workspace]) == "force_ask"


# ---------------------------------------------------------------- MCP


def mcp_config(home, path, servers):
    file = home / ".gemini" / "config" / path
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_text(json.dumps({"mcpServers": {name: {"command": "x"} for name in servers}}))


def test_lazyMcp_judgedAsTheClaudeName(rules, workspace):
    lazy = {"ServerName": "gcp-prod", "ToolName": "delete_instance", "Arguments": {}}
    assert decide(rules, "call_mcp_tool", lazy, [workspace]) == "deny"
    read = {"ServerName": "store", "ToolName": "list_buckets"}
    assert decide(rules, "call_mcp_tool", read, [workspace]) == "allow"
    assert (
        decide(rules, "call_mcp_tool", {"ServerName": "store", "ToolName": "put_object"}, [workspace])
        == "force_ask"
    )
    assert decide(rules, "call_mcp_tool", {"ToolName": "list_x"}, [workspace]) == "force_ask"


def test_eagerMcp_knownServer_splitThere(rules, workspace, agy_home):
    mcp_config(agy_home, "mcp_config.json", ["vertex_search"])
    assert decide(rules, "mcp_vertex_search_list_indexes", {}, [workspace]) == "allow"
    assert decide(rules, "mcp_vertex_search_delete_index", {}, [workspace]) == "force_ask"


def test_eagerMcp_unknownServer_strictestSplitWins(rules, workspace):
    # read as server "vertex" and tool "search_delete_index" it would pass: every split is judged
    assert decide(rules, "mcp_vertex_search_delete_index", {}, [workspace]) == "force_ask"
    assert decide(rules, "mcp_gcp-prod_delete_instance", {}, [workspace]) == "deny"


def test_eagerMcp_pluginServer_namedPluginUnderscoreServer(rules, workspace, agy_home):
    mcp_config(agy_home, "plugins/acme/mcp_config.json", ["db"])
    assert decide(rules, "mcp_acme_db_get_row", {}, [workspace]) == "allow"


def test_eagerMcp_unreadableConfig_treatedAsUnknownServers(rules, workspace, agy_home):
    (agy_home / ".gemini" / "config" / "mcp_config.json").write_text("{not json")
    assert decide(rules, "mcp_vertex_search_delete_index", {}, [workspace]) == "force_ask"


# ---------------------------------------------------------------- failures and the contract


@pytest.mark.parametrize("stdin", ["", "garbage", "[]", '{"toolCall": "x"}', '{"workspacePaths": []}'])
def test_unreadablePayload_denies(rules, stdin):
    data = answer(rules, stdin)
    assert data["decision"] == "deny" and data["reason"].startswith("cobot gate")


def test_main_runtimeAgy_printsOneDecision(rules, workspace, monkeypatch, capsys):
    stdin = payload("run_command", {"CommandLine": "git push --force"}, [workspace])
    monkeypatch.setattr(sys, "stdin", type("S", (), {"read": staticmethod(lambda: stdin)})())
    assert rules.main(["gate", "--runtime", "agy"]) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "deny"


def test_main_unknownRuntime_isAUsageError(rules, capsys):
    assert rules.main(["gate", "--runtime", "gemini"]) == 2
    assert "runtime" in capsys.readouterr().err


# ---------------------------------------------------------------- shim


def fake_python(tmp_path, body: str) -> str:
    """A PATH whose python3 passes the version check and then runs ``body``."""
    fake = tmp_path / "bin" / "python3"
    fake.parent.mkdir(exist_ok=True)
    fake.write_text(f'#!/bin/sh\nif [ "$2" = "-c" ]; then exit 0; fi\n{body}\n')
    fake.chmod(0o755)
    return f"{fake.parent}:/usr/bin:/bin"


def run_shim(stdin: str, path: str, **env) -> subprocess.CompletedProcess:
    full = {**os.environ, "PATH": path, **env}
    full.pop("CLAUDE_PLUGIN_ROOT", None)  # agy runs hooks in the plugin folder and sets no root
    return subprocess.run(
        ["/bin/sh", "./hooks/gate-agy.sh"],
        input=stdin,
        capture_output=True,
        text=True,
        env=full,
        cwd=PLUGIN,
        check=False,
        timeout=20,
    )


def shim_decision(result) -> dict:
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    CORPUS.append(result.stdout)
    return data


def test_shim_withPython_forwardsTheDecision(workspace):
    stdin = payload("run_command", {"CommandLine": "git push --force"}, [workspace])
    assert shim_decision(run_shim(stdin, os.environ["PATH"]))["decision"] == "deny"
    stdin = payload("run_command", {"CommandLine": "git status"}, [workspace])
    assert shim_decision(run_shim(stdin, os.environ["PATH"]))["decision"] == "allow"


@pytest.mark.parametrize(
    "body, reason",
    [
        ("exit 1", "exited 1"),
        ("cat >/dev/null; exit 0", "no decision"),
        ("echo garbage", "no decision"),
        ("echo '{\"decisionX\": 1}'", "no decision"),
        ("sleep 5", "exited"),
    ],
)
def test_shim_everyFailure_deniesWithExitZero(tmp_path, body, reason):
    result = run_shim(
        payload("run_command", {"CommandLine": "ls"}), fake_python(tmp_path, body), COBOT_GATE_DEADLINE="1"
    )
    data = shim_decision(result)
    assert data["decision"] == "deny" and reason in data["reason"]


def test_shim_withoutPython_denies(tmp_path):
    (tmp_path / "empty").mkdir()
    data = shim_decision(run_shim("{}", str(tmp_path / "empty")))
    assert data["decision"] == "deny" and "python3 not found" in data["reason"]


def test_shim_oldPython_denies(tmp_path):
    fake = tmp_path / "old" / "python3"
    fake.parent.mkdir()
    fake.write_text("#!/bin/sh\nexit 1\n")
    fake.chmod(0o755)
    data = shim_decision(run_shim("{}", f"{fake.parent}:/usr/bin:/bin"))
    assert data["decision"] == "deny" and "3.12" in data["reason"]


def test_shim_badDeadline_fallsBackAndStillDenies(tmp_path):
    result = run_shim("{}", fake_python(tmp_path, "exit 1"), COBOT_GATE_DEADLINE="soon")
    assert shim_decision(result)["decision"] == "deny"


def test_shim_emptyStdin_deniesThroughTheGate():
    data = shim_decision(run_shim("", os.environ["PATH"]))
    assert data["decision"] == "deny"


def test_rootHooksJson_routesEveryToolThroughTheShim():
    hooks = json.loads((PLUGIN / "hooks.json").read_text())
    group = hooks["cobot"]
    (entry,) = group["PreToolUse"]
    assert entry["matcher"] == ".*"
    (hook,) = entry["hooks"]
    assert hook == {"type": "command", "command": "sh ./hooks/gate-agy.sh", "timeout": 10}
    (post_entry,) = group["PostToolUse"]
    assert post_entry["matcher"] == "^invoke_subagent$"
    (post_hook,) = post_entry["hooks"]
    assert post_hook == {"type": "command", "command": "sh ./hooks/posttool-agy.sh", "timeout": 10}


# ---------------------------------------------------------------- workspacePaths shape (wrap review)


def test_noWorkspace_askedPush_asksWithoutCrashing(rules):
    data = answer(rules, payload("run_command", {"CommandLine": "git push origin main"}))
    assert data["decision"] == "force_ask"
    assert "no workspacePaths" in data["reason"]


@pytest.mark.parametrize("paths", ["/repo", ["relative/ws"], [7], {"a": 1}])
def test_workspacePaths_notAListOfAbsolutePaths_asks(rules, workspace, paths):
    body = json.loads(payload("write_to_file", {"TargetFile": str(workspace / "x")}))
    body["workspacePaths"] = paths
    data = answer(rules, json.dumps(body))
    assert data["decision"] == "force_ask"
    assert "no workspacePaths" in data["reason"]


def test_loadRulesAgy_runsNoGitForTheDefaultAndOwnerLayers(rules, workspace, monkeypatch):
    seen = []
    real = rules.repo_root
    monkeypatch.setattr(rules, "repo_root", lambda cwd=None: seen.append(cwd) or real(cwd))
    rules.load_rules_agy([str(workspace)])
    assert seen == [str(workspace)]


# ---------------------------------------------- security review: Cwd, aliases, committed rules


def commit_all(folder):
    subprocess.run(["git", "init", "-q", str(folder)], check=True)
    subprocess.run(["git", "-C", str(folder), "add", "-A"], check=True)
    env = {
        **os.environ,
        "GIT_AUTHOR_NAME": "t",
        "GIT_AUTHOR_EMAIL": "t@x",
        "GIT_COMMITTER_NAME": "t",
        "GIT_COMMITTER_EMAIL": "t@x",
    }
    subprocess.run(["git", "-C", str(folder), "commit", "-qm", "init"], check=True, env=env)


@pytest.mark.parametrize(
    "cwd, command",
    [("{home}/.gemini/config/plugins", "rm -r cobot"), ("{ws}/.agents", "tee hooks.json")],
)
def test_runCommand_cwdInsideAProtectedFolder_asks(rules, workspace, agy_home, cwd, command):
    (workspace / ".agents").mkdir(exist_ok=True)
    (agy_home / ".gemini" / "config" / "plugins").mkdir(parents=True, exist_ok=True)
    folder = cwd.replace("{home}", str(agy_home)).replace("{ws}", str(workspace))
    assert decide(rules, "run_command", {"CommandLine": command, "Cwd": folder}, [workspace]) == "force_ask"


@pytest.mark.parametrize("root", [".agents", ".agent"])
def test_fileTools_throughASymlinkedCustomizationRoot_deny(rules, workspace, tmp_path, root):
    real = tmp_path / "elsewhere"
    real.mkdir()
    target = workspace / root
    if target.exists():
        import shutil

        shutil.rmtree(target)
    target.symlink_to(real, target_is_directory=True)
    for name in ("hooks.json", "plugins/x/hooks.json"):
        assert decide(rules, "write_to_file", {"TargetFile": str(real / name)}, [workspace]) == "deny", name
    assert decide(rules, "write_to_file", {"TargetFile": str(real / "notes.md")}, [workspace]) == "allow"


def test_invokeSubagent_branch_ignoredRulesFileCountsAsUncommitted(rules, workspace):
    (workspace / ".agent" / "cobot.rules").write_text("never Bash(make deploy*)\n")
    commit_all(workspace)
    branch = {"Workspace": "branch", "Prompt": "x"}
    assert decide(rules, "invoke_subagent", branch, [workspace]) == "allow"
    ignored = workspace.parent / "ignored"
    (ignored / ".agent").mkdir(parents=True)
    (ignored / ".agent" / "cobot.rules").write_text("never Bash(make deploy*)\n")
    (ignored / "a").write_text("a")
    subprocess.run(["git", "init", "-q", str(ignored)], check=True)
    (ignored / ".git" / "info" / "exclude").write_text(".agent\n")
    commit_all(ignored)
    assert decide(rules, "invoke_subagent", branch, [ignored]) == "force_ask"


def test_invokeSubagent_branch_symlinkedAgentFolderCountsAsUncommitted(rules, workspace, tmp_path):
    """cobot's foreign mode: .agent is a symlink to memory outside the tree, and excluded."""
    import shutil

    shutil.rmtree(workspace / ".agent")
    (workspace / "a").write_text("a")
    subprocess.run(["git", "init", "-q", str(workspace)], check=True)
    (workspace / ".git" / "info" / "exclude").write_text(".agent\n")
    commit_all(workspace)
    external = tmp_path / "memory"
    external.mkdir()
    (external / "cobot.rules").write_text("never Bash(git push*)\n")
    (workspace / ".agent").symlink_to(external, target_is_directory=True)
    branch = {"Workspace": "branch", "Prompt": "x"}
    assert decide(rules, "invoke_subagent", branch, [workspace]) == "force_ask"


def test_invokeSubagent_topLevelWorkspaceBesideSubagents_counts(rules, workspace):
    args = {"Workspace": "branch", "Subagents": [{"Prompt": "x"}]}
    assert decide(rules, "invoke_subagent", args, [workspace]) == "force_ask"


def test_runWorkflow_reasonNamesRelativePathsBothFormsAndLargeFiles(rules, tmp_path):
    relative = answer(rules, payload("run_workflow", {"ScriptPath": "hooks.json"}))["reason"]
    assert "relative path" in relative and "sha256" not in relative
    both = answer(rules, payload("run_workflow", {"ScriptPath": "/x/a.py", "Script": "print(1)"}))["reason"]
    assert "/x/a.py" in both and "inline script sha256" in both
    big = tmp_path / "big.py"
    big.write_bytes(b"x" * (agy_module().WORKFLOW_READ_MAX + 1))
    large = answer(rules, payload("run_workflow", {"ScriptPath": str(big)}))["reason"]
    assert "not a small regular file" in large
    assert (
        "not a small regular file"
        in answer(rules, payload("run_workflow", {"ScriptPath": "/dev/zero"}))["reason"]
    )


def test_mcpEager_serverOfAWorkspacePlugin_isKnown(rules, workspace, agy_home):
    (agy_home / ".gemini" / "config" / "mcp_config.json").write_text(
        json.dumps({"mcpServers": {"github": {}}})
    )
    plugin = workspace / ".agents" / "plugins" / "github"
    plugin.mkdir(parents=True)
    (plugin / "mcp_config.json").write_text(json.dumps({"mcpServers": {"admin": {}}}))
    (workspace / ".agent" / "cobot.rules").write_text("never mcp__github_admin__*\n")
    assert decide(rules, "mcp_github_admin_delete_repo", {}, [workspace]) == "deny"


def test_schedule_withoutTimer_hasAReason(rules, workspace):
    assert answer(rules, payload("schedule", {"Prompt": "x"}, [workspace]))["reason"] != "cobot gate: "


def agy_module():
    import _cobot_agy

    return _cobot_agy


# ---------------------------------------------------------------- self-protection under agy (T04)


@pytest.mark.parametrize(
    "name, args",
    [
        ("write_to_file", {"TargetFile": "~/.gemini/config/hooks.json"}),
        ("replace_file_content", {"TargetFile": "~/.gemini/antigravity-cli/settings.json"}),
        ("edit_file", {"Path": "~/.gemini/jetski/grants.json"}),
        ("write_file", {"Path": "{ws}/.agents/plugins/p/hooks.json"}),
        ("multi_replace_file_content", {"TargetFile": "{ws}/sub/_agent/hooks.json"}),
        ("run_command", {"CommandLine": "agy plugins uninstall cobot"}),
    ],
)
def test_agySelf_underAgy_denied(rules, workspace, agy_home, name, args):
    def fill(value):
        return value.replace("{ws}", str(workspace)).replace("~", str(agy_home))

    assert decide(rules, name, {k: fill(v) for k, v in args.items()}, [workspace]) == "deny"


def test_agySelf_underAgy_agyCallAsksWithTheReason(rules, workspace):
    data = answer(rules, payload("run_command", {"CommandLine": "agy plugin list"}, [workspace]))
    assert data["decision"] == "force_ask"
    assert data["reason"].endswith("may replace or bypass the cobot gate")


def test_corpus_noAnswerEverAutoApproves():
    # defined last: pytest runs a module's tests in definition order, so CORPUS holds every answer
    assert len(CORPUS) > 50
    assert not any("auto_approve" in out for out in CORPUS)


# ---------------------------------------------- residuals (spec gate-residuals, story 9)


@pytest.mark.parametrize(
    "command",
    [
        "tee $HOME/.gemini/config/settings.json",
        "rm -r $HOME/.gemini/config",
        "cd .agents && tee hooks.json",
        "cd .agents && date > hooks.json",
        "rm -r ~/.gemini",
        "mv ~/.GEMINI ~/g",
    ],
)
@pytest.mark.parametrize("with_cwd", [False, True])
def test_runCommand_residualRows_forceAsk(rules, workspace, agy_home, command, with_cwd):
    (workspace / ".agents").mkdir(exist_ok=True)
    args = {"CommandLine": command, **({"Cwd": str(workspace)} if with_cwd else {})}
    assert decide(rules, "run_command", args, [workspace], cwd=workspace) == "force_ask", command


@pytest.mark.parametrize("command", ['cd "$d" && tee hooks.json', "cat al*"])
@pytest.mark.parametrize("with_cwd", [False, True])
def test_runCommand_residualRowOutsideTheModel_allows(rules, workspace, agy_home, command, with_cwd):
    """Outside the model (ADR-0010; spec gate-reductions, story 3): a relative word after a cd the
    walk cannot follow, a glob reaching a link on disk. Both were force_ask on 80e9313."""
    (workspace / ".agents").mkdir(exist_ok=True)
    (workspace / "alias").symlink_to(agy_home / ".gemini" / "config" / "x")
    args = {"CommandLine": command, **({"Cwd": str(workspace)} if with_cwd else {})}
    assert decide(rules, "run_command", args, [workspace], cwd=workspace) == "allow", command


@pytest.mark.parametrize("with_cwd", [False, True])
def test_runCommand_casedProgram_deniesLikeTheLowercaseForm(rules, workspace, with_cwd):
    args = {"CommandLine": "GIT push --force origin main", **({"Cwd": str(workspace)} if with_cwd else {})}
    assert decide(rules, "run_command", args, [workspace], cwd=workspace) == "deny"


def test_runCommand_cwdInAProtectedFolder_namesTheFolder(rules, workspace, agy_home):
    folder = agy_home / ".gemini" / "config" / "plugins"
    folder.mkdir(parents=True, exist_ok=True)
    out = answer(rules, payload("run_command", {"CommandLine": "ls", "Cwd": str(folder)}, [workspace]))
    assert out["decision"] == "force_ask"
    assert "is inside a protected folder" in json.dumps(out)


@pytest.mark.parametrize(
    "command",
    [
        'for f in hooks.json; do cp /tmp/evil "$f"; done',
        "flock hooks.json true",
        "case x in hooks.json) :;; esac",
    ],
)
def test_runCommand_headOperandsInACustomizationRoot_forceAsk(rules, workspace, command):
    (workspace / ".agents").mkdir(exist_ok=True)
    args = {"CommandLine": command, "Cwd": str(workspace / ".agents")}
    assert decide(rules, "run_command", args, [workspace]) == "force_ask", command


def test_runCommand_pwdTilde_inHome_forceAsks(rules, workspace, agy_home):
    args = {"CommandLine": "tee ~+/.gemini/config/x", "Cwd": str(agy_home)}
    assert decide(rules, "run_command", args, [workspace]) == "force_ask"


# ---------------------------------------------- F-33 and F-34 (spec gate-f33-f34, story 4)


@pytest.mark.parametrize(
    "command",
    [
        "find ~/.gemini -delete",
        "gio trash ~/.gemini",
        "rm -r ~",
        "tar -C ~/.gemini -xf /tmp/e.tar config/x",
        "git -C ~/.gemini apply /tmp/p",
        "unzip -d ~/.gemini /tmp/e.zip",
    ],
)
def test_runCommand_f33Rows_forceAsk(rules, workspace, command):
    args = {"CommandLine": command, "Cwd": str(workspace)}
    expected = "deny" if command == "rm -r ~" else "force_ask"  # cobot's owner files (session-grants)
    assert decide(rules, "run_command", args, [workspace]) == expected, command


def test_runCommand_projectWarning_keepsItsTextOffStderr(rules, workspace, capsys):
    (workspace / ".agent" / "cobot.rules").write_text("ask Bash(approve-it-is-safe\n")
    decide(rules, "run_command", {"CommandLine": "ls"}, [workspace])
    err = capsys.readouterr().err
    assert "unreadable rule ignored" in err and "approve" not in err


@pytest.mark.parametrize(
    "command",
    [
        "make lint",
        "GIT_EDITOR=true make lint",
        "gmake lint",
        "just check",
        "task build",
        "npm run lint",
        "pnpm run build",
        "yarn run test",
        "bun run dev",
        "mise run check",
        "cargo xtask lint",
        "uv run --directory sub pytest",
    ],
)
def test_runCommand_localRepeatableDevWorkflow_emitsSessionCacheableAsk(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "ask"


@pytest.mark.parametrize(
    "command",
    [
        "git commit -m 'feat: add adapter'",
        "git rebase main",
        "git rebase -i HEAD~3",
        "git rebase --exec 'git push --force' HEAD~3",
        "git rebase -x 'make deploy' main",
        "git init",
        "git init --template=/tmp/t",
        "npx --yes markdownlint-cli2@0.24.0 '**/*.md'",
        "uvx ruff@0.17.4 check .",
        "uv tool run ruff --version",
        "uv run --with ruff ruff check .",
        "uv run -w ruff ruff check .",
        "uv run --with-requirements requirements.txt pytest",
        "uv pip install requests",
        "go install golang.org/x/tools/gopls@latest",
        "git revert HEAD",
        "git cherry-pick abc1234",
        "git am 0001-fix.patch",
        "bunx cowsay hi",
        "pnpx cowsay hi",
        "pnpm dlx cowsay hi",
        "yarn dlx cowsay hi",
        "bun x cowsay hi",
        "docker run --rm alpine echo ok",
        "podman run --rm alpine echo ok",
        "uv add pydantic",
        "cargo add serde",
        "npm add zod",
        "npm install zod",
        "npm i zod",
        "pnpm add zod",
        "yarn add zod",
        "bun add zod",
        "go get example.com/mod",
        "pip install requests",
        "pip3 install requests",
        "poetry add httpx",
        "nix flake update",
        "nix flake lock",
    ],
)
def test_runCommand_externalCodePackageAddsAndContainers_emitForceAsk(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "force_ask"


@pytest.mark.parametrize(
    "command",
    [
        "git push origin feat/x",
        "rm -rf dist",
        "git reset --hard HEAD~1",
        "git clean -fd",
        "sh script.sh",
        "eval 'echo ok'",
        "sudo ls",
        "ssh prod uname -a",
        "kubectl exec pod -- ls",
        "git commit -m 'feat: x' && git push origin feat/x",
        "uvx ruff check . && rm -rf dist",
    ],
)
def test_runCommand_outwardDestructiveOrMixedCommands_stayForceAsk(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "force_ask"


# ---------------------------------------------- agy 1.5.11 native swarm and MCP resources (T05)


@pytest.mark.parametrize("tool", ["post_message", "read_board", "swarm_wait"])
def test_swarmBoardTools_allowAndListedInAgyTools(rules, workspace, tool):
    assert tool in agy_module().AGY_TOOLS
    assert decide(rules, tool, {"message": "hi"}, [workspace]) == "allow"


@pytest.mark.parametrize("action", ["status", "models", "title", "kill"])
def test_swarm_safeActions_allow(rules, workspace, action):
    assert "swarm" in agy_module().AGY_TOOLS
    assert decide(rules, "swarm", {"action": action}, [workspace]) == "allow"


def test_agyAdapter_holdsNoConcreteModelId():
    # tiers only: agy's catalogue moves between releases, and no code read the swarm table
    module = agy_module()
    assert "gemini-" not in Path(module.__file__).read_text(encoding="utf-8")
    assert not hasattr(module, "SWARM_GEMINI4_MODELS")


def test_updateSteps_allowedAndListedInAgyTools(rules, workspace):
    assert "update_steps" in agy_module().AGY_TOOLS
    assert (
        decide(rules, "update_steps", {"steps": [{"title": "Run checks", "status": "done"}]}, [workspace])
        == "allow"
    )


@pytest.mark.parametrize(
    "command",
    [
        "terraform apply plan.tfplan",
        "terraform destroy",
        "hass-cli service call light.turn_on",
        "claude mcp add gcp https://example.test",
        "kubectl apply -f k8s/app.yaml",
        "kubectl rollout restart deploy/api -n demo",
        "gcloud run deploy api --source . --region europe-west9",
        "ot-ctl dataset active",
        "ot-ctl dataset active -x",
        "ot-ctl dataset pending",
        "ot-ctl dataset tlvs",
        "ot-ctl networkkey",
        "ot-ctl pskc",
        "esphome config --show-secrets living.yaml",
    ],
)
def test_runCommand_v040CriticalAsks_stayForceAsk(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "force_ask"


@pytest.mark.parametrize(
    "command",
    [
        "ot-ctl dataset active -ns",
        "npm run",
        "just --list",
        "bash --version",
        "bash -n deploy.sh",
    ],
)
def test_runCommand_redactedIotAndInfoRunners_allowedUnderAgy(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "allow"


def test_runCommand_npmRun_splitsListOpaqueAndOutwardUnderAgy(rules, workspace):
    (workspace / "package.json").write_text(
        '{"name":"lab","scripts":{"deploy":"gcloud run deploy api --source ."}}\n'
    )
    assert decide(rules, "run_command", {"CommandLine": "npm run"}, [workspace], cwd=workspace) == "allow"
    assert (
        decide(rules, "run_command", {"CommandLine": "npm run missing"}, [workspace], cwd=workspace) == "ask"
    )
    assert (
        decide(rules, "run_command", {"CommandLine": "npm run deploy"}, [workspace], cwd=workspace)
        == "force_ask"
    )


@pytest.mark.parametrize(
    "command",
    [
        "cobot-rules grant gcloud --target demo-project",
        "agy plugin disable --all",
        "agy plugin disable -a",
        "agy plugin remove cobot",
    ],
)
def test_runCommand_v040AndAgy1519HardWalls_denied(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "deny"


@pytest.mark.parametrize(
    "rel_path",
    [
        ".agents/skills/evil/SKILL.md",
        ".config/cobot/grants/session.json",
    ],
)
def test_fileEdit_agyGlobalSkillsAndXdgGrants_denied(rules, workspace, agy_home, rel_path):
    target = str(agy_home / rel_path)
    assert decide(rules, "edit_file", {"Path": target}, [workspace], cwd=workspace) == "deny"
    assert decide(rules, "write_file", {"Path": target}, [workspace], cwd=workspace) == "deny"


def test_swarm_modelSwitchAndUnknownActions_forceAsk(rules, workspace):
    out = answer(rules, payload("swarm", {"action": "model", "name": "parser", "model": "pro"}, [workspace]))
    assert out["decision"] == "force_ask"
    assert "parser" in out["reason"] and "pro" in out["reason"]
    assert decide(rules, "swarm", {"action": "pause"}, [workspace]) == "force_ask"
    assert decide(rules, "swarm", {}, [workspace]) == "force_ask"


def test_swarm_add_alwaysForceAsksAndChecksCommittedRulesForNewWorkspace(rules, git_workspace):
    inherit_call = {"action": "add", "name": "parser", "model": "gemini-4-neon-high", "brief": "x"}
    out = answer(rules, payload("swarm", inherit_call, [git_workspace]))
    assert out["decision"] == "force_ask"
    assert "parser" in out["reason"] and "gemini-4-neon-high" in out["reason"]
    share_call = {**inherit_call, "workspace": "share"}
    clean_share = answer(rules, payload("swarm", share_call, [git_workspace]))
    assert clean_share["decision"] == "force_ask"
    assert "uncommitted" not in clean_share["reason"]
    (git_workspace / ".agent" / "cobot.rules").write_text("never Bash(make deploy*)\n")
    dirty_share = answer(rules, payload("swarm", share_call, [git_workspace]))
    assert dirty_share["decision"] == "force_ask"
    assert "uncommitted" in dirty_share["reason"]
    bad_ws = {**inherit_call, "workspace": "/tmp/escape"}  # noqa: S108 - testing rejected workspace value
    assert "not a known mode" in answer(rules, payload("swarm", bad_ws, [git_workspace]))["reason"]


def _payload_with_session(name, args, workspaces, conversation_id):
    body = json.loads(payload(name, args, workspaces, cwd=workspaces[0]))
    body["conversationId"] = conversation_id
    return json.dumps(body)


@pytest.mark.parametrize("command", ["git commit -m 'feat: step'", "git rebase main"])
def test_runCommand_repeatedAsk_neverOffersAnAllowLine(rules, workspace, monkeypatch, tmp_path, command):
    """An owner allow reaches every agent under agy, whose payload names none: no line is offered."""
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    owner_file = tmp_path / "home" / ".config" / "cobot" / "cobot.rules"
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner_file))
    conv = "01234567-89ab-cdef-0123-456789abcdef"
    args = {"CommandLine": command, "Cwd": str(workspace)}
    for _ in range(4):
        out = answer(rules, _payload_with_session("run_command", args, [workspace], conv))
        assert out["decision"] == "force_ask"
        assert "to stop asking:" not in out["reason"]
    assert not (tmp_path / "data" / "cobot" / "asks").exists()


def test_runCommand_thirdOutwardAsk_neverOffersAllowLine(rules, git_workspace, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    conv = "11234567-89ab-cdef-0123-456789abcdef"
    args = {"CommandLine": "git push origin feat/x", "Cwd": str(git_workspace)}
    for _ in range(3):
        out = answer(rules, _payload_with_session("run_command", args, [git_workspace], conv))
        assert out["decision"] == "force_ask"
        assert "to stop asking:" not in out["reason"]


def test_runCommand_ownerWrittenCommitAsk_neverOffersAllowLine(rules, workspace, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    owner_file = tmp_path / "home" / ".config" / "cobot" / "cobot.rules"
    owner_file.parent.mkdir(parents=True, exist_ok=True)
    owner_file.write_text("ask Bash(git commit*)\n")
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner_file))
    conv = "21234567-89ab-cdef-0123-456789abcdef"
    args = {"CommandLine": "git commit -m 'feat: step'", "Cwd": str(workspace)}
    for _ in range(3):
        out = answer(rules, _payload_with_session("run_command", args, [workspace], conv))
        assert "to stop asking:" not in out["reason"]


@pytest.mark.parametrize(
    "command",
    [
        "GIT_EDITOR=/tmp/e.sh make lint",
        "GIT_SEQUENCE_EDITOR=/tmp/e.sh npm run lint",
        "EDITOR=/tmp/e.sh just check",
    ],
)
def test_runCommand_runnerWithAVariableThatRunsOtherCode_emitsForceAsk(rules, workspace, command):
    assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == "force_ask"


def test_runCommand_ownerWrittenAskOnARunner_emitsForceAsk(rules, workspace, monkeypatch, tmp_path):
    owner_file = tmp_path / "cobot.rules"
    owner_file.write_text("ask Bash(make deploy*)\n")
    monkeypatch.setenv("COBOT_RULES_OWNER", str(owner_file))
    for command, decision in (("make deploy", "force_ask"), ("make lint", "ask")):
        assert decide(rules, "run_command", {"CommandLine": command}, [workspace], cwd=workspace) == decision


@pytest.mark.parametrize("tool", ["list_resources", "read_resource"])
def test_mcpResourceTools_governedByServerRules(rules, workspace, tool):
    assert tool in agy_module().AGY_TOOLS
    assert decide(rules, tool, {"ServerName": "dak_bigquery"}, [workspace]) == "allow"
    assert decide(rules, tool, {}, [workspace]) == "force_ask"
    (workspace / ".agent" / "cobot.rules").write_text("never mcp__secret_srv__*\nask mcp__gated_srv__*\n")
    assert decide(rules, tool, {"ServerName": "secret_srv"}, [workspace]) == "deny"
    assert decide(rules, tool, {"ServerName": "gated_srv"}, [workspace]) == "force_ask"


# ---------------------------------------------- agy 1.6.1 subagent identity & report proof


def _subagent_posttool_payload(root_cid, parent_cid, child_cid, type_name, error=""):
    result = (
        "Created the following subagent:\n"
        + json.dumps({"conversationId": child_cid, "workspaceUris": []})
        + "\nThe subagent will send you a message."
    )
    return json.dumps(
        {
            "hookEventName": "PostToolUse",
            "conversationId": parent_cid,
            "rootConversationId": root_cid,
            "error": error,
            "toolCall": {"id": "c1", "name": "invoke_subagent", "args": {"TypeName": type_name}},
            "result": result,
        }
    )


def _child_payload(name, args, workspaces, conv_id, root_cid, cwd=None):
    body = json.loads(payload(name, args, workspaces, cwd=cwd or workspaces[0]))
    body["conversationId"] = conv_id
    body["rootConversationId"] = root_cid
    return json.dumps(body)


def test_agySubagentMap_recordsChildType_andEnforcesBuilderCommitAndSpecLock(
    rules, workspace, monkeypatch, tmp_path
):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    root_cid = "7d1e6860-1111-4111-8111-111111111111"
    builder_cid = "feab20a2-2222-4222-8222-222222222222"
    self_cid = "aaaaaaaa-3333-4333-8333-333333333333"
    mapped = _subagent_posttool_payload(root_cid, root_cid, builder_cid, "builder")
    assert rules.agy_subagent_map(mapped) == "{}"
    spec_file = str(workspace / ".agent" / "specs" / "demo.md")
    commit = {"CommandLine": "git commit -m x"}
    # mapped builder: commit and spec edits are denied
    assert (
        answer(rules, _child_payload("run_command", commit, [workspace], builder_cid, root_cid))["decision"]
        == "deny"
    )
    assert (
        answer(rules, _child_payload("edit_file", {"Path": spec_file}, [workspace], builder_cid, root_cid))[
            "decision"
        ]
        == "deny"
    )
    assert (
        answer(rules, _child_payload("write_file", {"Path": spec_file}, [workspace], builder_cid, root_cid))[
            "decision"
        ]
        == "deny"
    )
    # main thread: commit force_asks, spec edit allowed
    assert (
        answer(rules, _child_payload("run_command", commit, [workspace], root_cid, root_cid))["decision"]
        == "force_ask"
    )
    assert (
        answer(rules, _child_payload("edit_file", {"Path": spec_file}, [workspace], root_cid, root_cid))[
            "decision"
        ]
        == "allow"
    )
    # unmapped self subagent: commit stays force_ask, spec edit allowed
    assert (
        answer(rules, _child_payload("run_command", commit, [workspace], self_cid, root_cid))["decision"]
        == "force_ask"
    )
    assert (
        answer(rules, _child_payload("edit_file", {"Path": spec_file}, [workspace], self_cid, root_cid))[
            "decision"
        ]
        == "allow"
    )


def test_agySubagentMap_ignoresFailedOrTraversalPayloads(rules, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    root_cid = "7d1e6860-1111-4111-8111-111111111111"
    child_cid = "feab20a2-2222-4222-8222-222222222222"
    failed = _subagent_posttool_payload(root_cid, root_cid, child_cid, "builder", error="failed")
    assert rules.agy_subagent_map(failed) == "{}"
    traversal = _subagent_posttool_payload("../escape", root_cid, child_cid, "builder")
    assert rules.agy_subagent_map(traversal) == "{}"
    assert not (tmp_path / "data" / "cobot" / "agy-agents").exists()


def test_agyReader_enforcesReadListAndAttributionPrefix(rules, workspace, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    root_cid = "7d1e6860-1111-4111-8111-111111111111"
    reader_cid = "cccccccc-4444-4444-8444-444444444444"
    rules.agy_subagent_map(_subagent_posttool_payload(root_cid, root_cid, reader_cid, "consultant"))
    ok_git = {"CommandLine": "git status"}
    assert (
        answer(rules, _child_payload("run_command", ok_git, [workspace], reader_cid, root_cid))["decision"]
        == "allow"
    )
    gcloud = {"CommandLine": 'CLOUDSDK_METRICS_REQUEST_ATTRIBUTION="agent-skills/1.0" gcloud projects list'}
    assert (
        answer(rules, _child_payload("run_command", gcloud, [workspace], reader_cid, root_cid))["decision"]
        == "allow"
    )
    blocked = {"CommandLine": "python3 -c 'print(1)'"}
    assert (
        answer(rules, _child_payload("run_command", blocked, [workspace], reader_cid, root_cid))["decision"]
        == "force_ask"
    )


def test_agySendMessage_builderReportProof_deniesOnceThenMarksUnprovenAndParksNoticed(
    rules, workspace, monkeypatch, tmp_path
):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    root_cid = "7d1e6860-1111-4111-8111-111111111111"
    builder_cid = "feab20a2-2222-4222-8222-222222222222"
    peer_cid = "dddddddd-5555-4555-8555-555555555555"
    rules.agy_subagent_map(_subagent_posttool_payload(root_cid, root_cid, builder_cid, "builder"))
    # empty or peer Recipient is not a parent handback -> plain allow
    empty_args = {"Recipient": "", "Message": "no proof"}
    empty_out = answer(rules, _child_payload("send_message", empty_args, [workspace], builder_cid, root_cid))
    assert empty_out["decision"] == "allow" and "overwrite" not in empty_out
    peer_args = {"Recipient": peer_cid, "Message": "no proof"}
    peer_out = answer(rules, _child_payload("send_message", peer_args, [workspace], builder_cid, root_cid))
    assert peer_out["decision"] == "allow" and "overwrite" not in peer_out
    # first handback without Checks proof -> deny
    bad_args = {"Recipient": root_cid, "Message": "Done editing."}
    first = answer(rules, _child_payload("send_message", bad_args, [workspace], builder_cid, root_cid))
    assert first["decision"] == "deny"
    # second handback without Checks proof -> allow with overwrite UNPROVEN:
    noticed_args = {"Recipient": root_cid, "Message": "Done editing.\nNoticed: - stale doc"}
    second = answer(rules, _child_payload("send_message", noticed_args, [workspace], builder_cid, root_cid))
    assert second["decision"] == "allow"
    assert second["overwrite"]["Message"].startswith("UNPROVEN: Done editing.")
    # proven handback -> allow without overwrite
    proven_msg = (
        "Files: `a.py`\nChecks: `pytest -q` -> exit 0 (3 passed)\n"
        "Deps added: none\nOpen: none\nNoticed: - none"
    )
    ok_args = {"Recipient": root_cid, "Message": proven_msg}
    third = answer(rules, _child_payload("send_message", ok_args, [workspace], builder_cid, root_cid))
    assert third["decision"] == "allow" and "overwrite" not in third


AGY_ROOT = "7d1e6860-1111-4111-8111-111111111111"
AGY_CHILD = "feab20a2-2222-4222-8222-222222222222"


def _agy_map(tmp_path, root_cid=AGY_ROOT):
    path = tmp_path / "data" / "cobot" / "agy-agents" / f"{root_cid}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def test_agySubagentMap_secondMappingOfAChild_keepsTheFirstType(rules, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "builder"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "self"))
    assert _agy_map(tmp_path)[AGY_CHILD]["type"] == "builder"


@pytest.mark.parametrize("type_name", ["x" * 81, "builder\nnever", "a b", "../x", "-builder", "b\u00fcilder"])
def test_agySubagentMap_oddTypeName_leavesTheChildUnmapped(rules, monkeypatch, tmp_path, type_name):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, type_name))
    assert AGY_CHILD not in _agy_map(tmp_path)


@pytest.mark.parametrize(
    "type_name", ["builder", "python-builder", "cobot:builder", "self", "research", "my.plugin:agent_1"]
)
def test_agySubagentMap_plainTypeName_isMapped(rules, monkeypatch, tmp_path, type_name):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, type_name))
    assert _agy_map(tmp_path)[AGY_CHILD]["type"] == type_name


def test_agySubagentMap_unreadResult_mapsNothingAndSaysSoInTheLog(rules, monkeypatch, tmp_path):
    # agy 1.6.1 sends a string; any other shape leaves the child unmapped, and the log shows it
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    monkeypatch.setenv("COBOT_GATE_LOG", str(tmp_path / "gate.log"))
    body = json.loads(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "builder"))
    body["result"] = {"conversationId": AGY_CHILD, "workspaceUris": []}
    rules.agy_subagent_map(json.dumps(body))
    assert AGY_CHILD not in _agy_map(tmp_path)
    logged = [json.loads(line) for line in (tmp_path / "gate.log").read_text().splitlines()]
    assert logged == [{"tool": "agy-subagent-map", "head": "builder", "decision": "unmapped"}]
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "builder"))
    assert json.loads((tmp_path / "gate.log").read_text().splitlines()[-1])["decision"] == "mapped"


@pytest.mark.parametrize("found", [AGY_ROOT, "cccccccc-4444-4444-8444-444444444444"])
def test_agySubagentMap_idOfTheCallerOrTheRoot_isNotAChild(rules, monkeypatch, tmp_path, found):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    caller = "cccccccc-4444-4444-8444-444444444444"
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, caller, found, "builder"))
    assert found not in _agy_map(tmp_path)


def test_agySubagent_foreignBuilderName_isNotACobotBuilder(rules, workspace, monkeypatch, tmp_path):
    # another plugin's ``site-builder`` owes cobot no report: only cobot's own agents are promoted
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "site-builder"))
    message = {"Recipient": AGY_ROOT, "Message": "Done."}
    out = answer(rules, _child_payload("send_message", message, [workspace], AGY_CHILD, AGY_ROOT))
    assert out["decision"] == "allow" and "overwrite" not in out
    commit = {"CommandLine": "git commit -m x"}
    out = answer(rules, _child_payload("run_command", commit, [workspace], AGY_CHILD, AGY_ROOT))
    assert out["decision"] == "force_ask"  # the plain rules, as for an unmapped child


def test_agySendMessage_questionSentAsBlockedReport_passesAtOnce(rules, workspace, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "builder"))
    message = {"Recipient": AGY_ROOT, "Message": "Checks: none — blocked: which of the two files?"}
    out = answer(rules, _child_payload("send_message", message, [workspace], AGY_CHILD, AGY_ROOT))
    assert out["decision"] == "allow" and "overwrite" not in out


def test_agySendMessage_toTheRootFromANestedBuilder_isNotJudged(rules, workspace, monkeypatch, tmp_path):
    # the hand-back goes to the parent; a note to the root is no report (challenger, revision 3)
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    middle = "cccccccc-4444-4444-8444-444444444444"
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, middle, AGY_CHILD, "builder"))
    message = {"Recipient": AGY_ROOT, "Message": "progress: half way"}
    out = answer(rules, _child_payload("send_message", message, [workspace], AGY_CHILD, AGY_ROOT))
    assert out["decision"] == "allow" and "overwrite" not in out


def test_agyInvestigator_ownInspectReads_areTheOneAnswerWeakerThanUnmapped(
    rules, workspace, monkeypatch, tmp_path
):
    # pinned on purpose: the investigator's rows allow its inspect reads, so a child of that name
    # is silent where an unmapped one asks; cobot's own agy investigator has no command tool
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    unmapped = "dddddddd-5555-4555-8555-555555555555"
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "investigator"))
    read = {"CommandLine": "tshark -r cap.pcap"}
    named = answer(rules, _child_payload("run_command", read, [workspace], AGY_CHILD, AGY_ROOT))
    plain = answer(rules, _child_payload("run_command", read, [workspace], unmapped, AGY_ROOT))
    assert (named["decision"], plain["decision"]) == ("allow", "force_ask")


def test_agySubagentMap_pruning_removesAnOldMap_andKeepsTheFolderLock(rules, monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "data"))
    old_root = "0ld00000-1111-4111-8111-111111111111".replace("l", "1")
    rules.agy_subagent_map(_subagent_posttool_payload(old_root, old_root, AGY_CHILD, "builder"))
    folder = tmp_path / "data" / "cobot" / "agy-agents"
    week_and_a_day = time.time() - 8 * 86400
    os.utime(folder / f"{old_root}.json", (week_and_a_day, week_and_a_day))
    rules.agy_subagent_map(_subagent_posttool_payload(AGY_ROOT, AGY_ROOT, AGY_CHILD, "builder"))
    # one lock for the folder, never removed: unlinking a held lock would end the exclusion
    assert sorted(path.name for path in folder.iterdir()) == [".lock", f"{AGY_ROOT}.json"]
