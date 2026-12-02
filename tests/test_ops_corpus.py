"""The gate's answer for everyday ops commands, in a project that has the files its runners read.

A change to the default rules or to the scanner that moves one of these has to say so here: a
false ask is a defect of the same rank as a false silence (ADR-0010). The folder's files are part
of the fixture, because the gate reads through ``npm run`` and ``make`` when it can.
"""

from __future__ import annotations

import pytest

PACKAGE_JSON = (
    '{"name":"lab","scripts":{"test":"vitest run","build":"tsc -p .",'
    '"deploy":"gcloud run deploy api --source ."}}\n'
)
MAKEFILE = "test:\n\tgo test ./...\n\ndeploy:\n\tkubectl apply -f k8s/\n"
SHELL_SCRIPT = "#!/bin/sh\necho done\n"

# cloud, cluster, IaC, containers, git, package managers, scripts and home automation
EVERYDAY = [
    ("gcloud projects list", None),
    ("gcloud compute instances list --project demo", None),
    ("gcloud config set project demo-lab", "ask"),
    ("gcloud auth login", "ask"),
    ("gcloud auth print-access-token", "deny"),
    ("gcloud run deploy api --source . --region europe-west9", "ask"),
    ("gcloud container clusters get-credentials lab --region europe-west9", None),
    ("gcloud compute instances create vm1 --zone europe-west9-a", "ask"),
    ("gcloud compute instances delete vm1 --zone europe-west9-a", "ask"),
    ("gcloud storage cp ./site gs://demo-bucket --recursive", "ask"),
    ('gcloud logging read "severity>=ERROR" --limit 20', None),
    ("bq query --use_legacy_sql=false 'select 1'", None),
    ("kubectl get pods -A", None),
    ("kubectl describe pod api-0 -n demo", None),
    ("kubectl logs deploy/api -n demo --tail 100", None),
    ("kubectl apply -f k8s/app.yaml", "ask"),
    ("kubectl delete pod api-0 -n demo", "ask"),
    ("kubectl rollout restart deploy/api -n demo", "ask"),
    ("kubectl exec -it api-0 -- sh", "ask"),
    ("kubectl port-forward svc/api 8080:80", "ask"),
    ("kubectl config use-context lab", None),
    ("helm template ./chart", None),
    ("helm upgrade --install api ./chart -n demo", "ask"),
    ("terraform init", None),
    ("terraform fmt -recursive", None),
    ("terraform validate", None),
    ("terraform plan -out tf.plan", None),
    ("terraform apply tf.plan", "ask"),
    ("terraform destroy", "ask"),
    ("docker build -t api:dev .", None),
    ("docker run --rm api:dev", "ask"),
    ("docker compose up -d", None),
    ("docker push europe-west9-docker.pkg.dev/demo/repo/api:dev", "ask"),
    ("git status", None),
    ("git diff", None),
    ("git add -A", None),
    ('git commit -m "feat: x"', "ask"),
    ("git checkout -b feat/x", None),
    ("git pull --rebase", None),
    ("git merge main", None),
    ("git revert HEAD", "ask"),
    ("git cherry-pick abc1234", "ask"),
    ("git push -u origin feat/x", "ask"),
    ("gh pr create --fill", "ask"),
    ("gh pr view 12", None),
    ("npm install", None),
    ("npm ci", None),
    ("npm test", None),
    ("npm run build", None),
    ("uv sync", None),
    ("uv run pytest -q", None),
    ("uv run --with ruff ruff check .", "ask"),
    ("uv pip install requests", "ask"),
    ("go install golang.org/x/tools/gopls@latest", "ask"),
    ("go run ./cmd/api", None),
    ("pytest -q", None),
    ("python3 scripts/seed.py", None),
    ("python3 -m pytest -q", None),
    ("go test ./...", None),
    ("cargo test", None),
    ("make test", None),
    ("make deploy", "ask"),
    ("./deploy.sh", None),
    ("bash scripts/setup.sh", "ask"),
    ("curl -s https://api.example.com/health", None),
    ("curl -X POST https://api.example.com/items -d '{}'", None),
    ("ssh ops@bastion uptime", "ask"),
    ("jq .name package.json", None),
    ("sed -i 's/a/b/' k8s/app.yaml", "deny"),
    ("hass-cli state list", None),
    ("ha core check", None),
    ("esphome compile node.yaml", None),
    ("esphome run node.yaml", "ask"),
    ("mosquitto_sub -t 'zigbee2mqtt/#' -C 5", "ask"),
    ("mosquitto_pub -t zigbee2mqtt/bridge/request/permit_join -m '{\"value\":true}'", "ask"),
]

# what a runner prints or lists without running anything, next to the forms that do run
RUNNER_FORMS = [
    ("just --list", None),
    ("just -l", None),
    ("just --summary", None),
    ("just --version", None),
    ("just deploy", "ask"),
    ("just --list --justfile ../other/justfile", None),
    ("just -f ../other/justfile -l", None),
    ("just --justfile=../other/justfile --summary", None),
    ("just --list --unsorted", None),
    ("just --justfile ../other/justfile deploy", "ask"),
    ("just --list --justfile", "ask"),
    ("just --list --shell bash", "ask"),
    ("just --list --justfile ../other/justfile --evaluate", "ask"),
    ("task --list", None),
    ("task --list-all", None),
    ("task --version", None),
    ("task apply", "ask"),
    ("npm run", None),
    ("pnpm run", None),
    ("npm exec", "ask"),
    ("npx --version", None),
    ("npx cowsay hi", "ask"),
    ("bash --version", None),
    ("bash -n scripts/setup.sh", None),
    ("bash -n -c 'rm -rf build'", "ask"),
    ("sh get-docker.sh", "ask"),
]


@pytest.fixture
def lab_project(tmp_path, monkeypatch):
    """A lab repository and an empty HOME: no owner file, no tool configuration."""
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setenv("HOME", str(home))
    lab = tmp_path / "lab"
    for folder in ("scripts", "k8s"):
        (lab / folder).mkdir(parents=True)
    (lab / "package.json").write_text(PACKAGE_JSON)
    (lab / "Makefile").write_text(MAKEFILE)
    (lab / "scripts" / "setup.sh").write_text(SHELL_SCRIPT)
    (lab / "scripts" / "seed.py").write_text('print("seed")\n')
    (lab / "deploy.sh").write_text(SHELL_SCRIPT)
    return lab


def judge_in(rules, command, cwd):
    loaded, _, _ = rules.load_rules(None)
    return rules.judge_bash(command, loaded, None, str(cwd))[0].decision


@pytest.mark.parametrize(("command", "decision"), EVERYDAY)
def test_opsCorpus_everydayCommand_keepsItsClass(rules, lab_project, command, decision):
    assert judge_in(rules, command, lab_project) == decision


@pytest.mark.parametrize(("command", "decision"), RUNNER_FORMS)
def test_opsCorpus_runnerForm_asksOnlyWhenItRuns(rules, lab_project, command, decision):
    assert judge_in(rules, command, lab_project) == decision
