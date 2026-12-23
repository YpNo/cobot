"""Workflow skill texts that name cobot-memory commands keep naming the commands that exist
(spec memory-and-ship)."""

from __future__ import annotations

from conftest import PLUGIN

SKILLS = PLUGIN / "skills"


def text(skill: str) -> str:
    return (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")


def test_wrap_namesTheOneCommitFlow():
    # story 1: stage, key the tree, journal with the key, one commit; foreign mode skips the add
    wrap = text("wrap")
    steps = ("cobot-memory stamp --tree", "verified: tree <key>", "journal add --check", "one `git commit`")
    for step in steps:
        assert step in wrap, step
    assert "foreign mode" in wrap and "+working-tree" in wrap


def test_build_journalsWithTheTreeStamp():
    assert "cobot-memory stamp --tree" in text("build")


def test_onboard_untrustedAfterInit_namesInitWithTheConfigDir():
    # story 6 (F-47) + host-agnostic COBOT_CONFIG_DIR parity
    onboard = text("onboard")
    assert "run `cobot-memory check` again" in onboard and "trust file:" in onboard
    assert "COBOT_CONFIG_DIR=<path>" in onboard and "CLAUDE_CONFIG_DIR=<path>" in onboard
    assert "Never send the owner to `cobot-memory trust`" in onboard


def test_ship_groundChecksToolchainsRemoteAndTools():
    # story 8 (F-37, F-43, F-48)
    ship = text("ship")
    for rule in (
        "`cobot-deps check`",
        "pin Dependabot cannot see",
        "git remote get-url origin",
        "GIT_TERMINAL_PROMPT=0",
        "timeout 20 git",
        "ls-remote --symref origin HEAD",
        "**empty** remote",
        "**unreachable**, never empty",
        "Name the base branch",
        "never run",
        "REMOTE",
        "PINS",
    ):
        assert rule in ship, rule


def test_wrapAndBuild_clearTheParkedNotices():
    # story 3: wrap files or drops each parked item, build parks an async hand-back's and agy reports' itself
    wrap = text("wrap")
    assert "cobot-memory noticed list" in wrap and "cobot-memory noticed clear" in wrap
    build = text("build")
    assert "hand-back" in build and "cobot-memory noticed add" in build
    assert "invoke_subagent" in build and "swarm" in build


AGENT_SKILLS = ("build", "consult", "ship", "security-sweep", "wrap", "spec")


def test_agentSkills_carryBothHostStrings():
    # builder-proof-hosts story 6: the parameter where the host has it, and the wait everywhere
    for name in AGENT_SKILLS:
        body = text(name)
        assert "`run_in_background: false` where the host offers it" in body, name
        assert "wait for every hand-back" in body, name


def test_build_neverTicksAnUnprovenReport():
    # builder-proof-hosts story 4: the hook's mark stops the tick; re-run or ask
    build = text("build")
    assert "`UNPROVEN:`" in build and "never ticked" in build and "ask the owner" in build


def test_build_step4_keepsClaudeOriginalText_andChallengerHasAdvisorMode():
    build = text("build")
    assert "decide yourself whether to fix inline" in build and "Never let a builder loop." in build
    assert "cobot:challenger" not in build
    for folder in ("agent-defs", "claude-agents", "agents"):
        challenger = (PLUGIN / folder / "challenger.md").read_text(encoding="utf-8")
        assert "Advisor mode" in challenger and "under 200 words" in challenger, folder


def test_skills_neverTellTheLeadToPassAnAgyModel():
    # `pro` answers 404 where a Vertex region or plan lacks it, and a per-call Model is not proven
    # under agy: an override is written into the agents at install (ADR-0009, amendment)
    for skill in sorted(SKILLS.glob("*/SKILL.md")):
        body = skill.read_text(encoding="utf-8")
        assert 'Model="pro"' not in body and "pass `Model`" not in body, skill.parent.name


def test_langSkills_sayTheLeadRecordsInContext():
    # every builder is told never to edit .agent/, and a builder reads these two skills
    for builder in sorted((PLUGIN / "agent-defs").glob("*builder.md")):
        assert "edit `.agent/`" in builder.read_text(encoding="utf-8"), builder.stem
    for skill in ("lang-fallback", "lang-terraform"):
        assert "the lead records" in text(skill), skill


def test_expertUi_namesOutsideHelpAsTheOwnersInstall():
    ui = text("expert-ui")
    assert "`modern-web-guidance` skill" in ui and "mcp__*chrome-devtools*" in ui
    assert "@latest" not in ui  # installing is the owner's call, never a moving tag run by an agent
    web = (SKILLS / "expert-ui" / "references" / "web.md").read_text(encoding="utf-8")
    for source in ("GoogleChrome/modern-web-guidance", "ChromeDevTools/chrome-devtools-mcp"):
        assert source in web, source


def test_buildersAndBuild_requireBidirectionalProofForFixes():
    for folder in ("agent-defs", "claude-agents", "agents"):
        for builder in sorted((PLUGIN / folder).glob("*builder.md")):
            body = builder.read_text(encoding="utf-8")
            assert "bi-directional proof" in body, f"{folder}/{builder.name}"
            assert "reverted" in body, f"{folder}/{builder.name}"
    build = text("build")
    assert "bi-directional proof" in build and "vacuous" in build
    wrap = text("wrap")
    assert "bi-directional proof" in wrap and "vacuous-pass" in wrap


def test_debug_checksPriorDebugRecordsAndKnowledgeBeforeProbing():
    debug = text("debug")
    assert "debug/*.md" in debug and "knowledge/*.md" in debug
    assert debug.index("debug/*.md") < debug.index("4. **Probe.**")


def test_debug_pastRecordsRankAHypothesis_andUntrustedMemoryIsNotRead():
    step = text("debug").split("3. **Hypotheses.**")[1].split("4. **Probe.**")[0]
    assert "Untrusted memory: skip this read" in step
    assert "ranks a hypothesis" in step and "settles none" in step
