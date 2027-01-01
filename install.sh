#!/bin/sh
# cobot installer. POSIX sh. Writes nothing outside the chosen scope.
#   --dev                 print the session-only alias (claude --plugin-dir); writes nothing
#   --project [DIR]       register the marketplace and install at project scope in DIR (default: .)
#   --refresh [DIR]       uninstall and reinstall at the installed scope (project or local): the cache only refreshes on a version change
#   --local [DIR]         same, at local scope (foreign repositories: never committed)
#   --user                install at user scope (reserved for the switch, docs/03-switch-plan.md)
#   --check               report Claude Code, marketplace, installed scopes, the legacy scaffold and agy
#   --uninstall [SCOPE]   uninstall from SCOPE (project | local | user; default project)
#   --source github|path  where the marketplace comes from (default: path = this checkout)
#   --agy                 also (or alone: only) validate and install this checkout into Antigravity (agy), user scope; it refreshes too
set -eu

REPO_DIR=$(cd "$(dirname "$0")" && pwd)
PLUGIN_DIR="$REPO_DIR/plugins/cobot"
MARKETPLACE=cobot
PLUGIN=cobot
GITHUB_SOURCE=YpNo/cobot
HOME_DIR=${HOME:-/root}
CLAUDE_DIR=${CLAUDE_CONFIG_DIR:-$HOME_DIR/.claude}
LEGACY_DIR=$HOME_DIR/.agents
# the name before 2026-11-07 (ADR-0004): state and registrations are migrated once, never deleted
OLD_MARKETPLACE=agentic-partner
# its name line in `claude plugin marketplace list`; a bare match would also hit the cobot
# marketplace's Source line, whose folder is still named agentic-partner
OLD_MARKETPLACE_LINE="[[:space:]]${OLD_MARKETPLACE}[[:space:]]*\$"
MARKETPLACE_LINE="[[:space:]]${MARKETPLACE}[[:space:]]*\$"
OLD_PLUGIN=partner
DATA_BASE=${XDG_DATA_HOME:-$HOME_DIR/.local/share}
OLD_DATA=$DATA_BASE/$OLD_MARKETPLACE
NEW_DATA=$DATA_BASE/$MARKETPLACE
OLD_CONF=$CLAUDE_DIR/$OLD_PLUGIN
NEW_CONF=$CLAUDE_DIR/$PLUGIN
source_kind=path

usage() { sed -n '2,12p' "$0" | sed 's/^# \{0,1\}//'; }

need_claude() {
  command -v claude >/dev/null 2>&1 || { echo "install: claude not found on PATH" >&2; exit 1; }
}

marketplace_source() {
  if [ "$source_kind" = github ]; then echo "$GITHUB_SOURCE"; else echo "$REPO_DIR"; fi
}

marketplace_known() { claude plugin marketplace list 2>/dev/null | grep -q "$MARKETPLACE_LINE"; }

# The folder the marketplace is registered from: empty for GitHub or a URL, and empty when it cannot
# be read (no python3, a Claude Code without --json), which leaves the marketplace as it is. Read
# from the JSON list: the plain list quotes and rewrites a path that holds spaces, brackets or quotes.
MARKETPLACE_FOLDER_PY='
import json, sys
try:
    rows = json.load(sys.stdin)
except ValueError:
    rows = []
for row in rows if isinstance(rows, list) else []:
    if isinstance(row, dict) and row.get("name") == sys.argv[1] and row.get("source") == "directory":
        print(row.get("path") or "")
'
marketplace_folder() {
  { claude plugin marketplace list --json | python3 -I -c "$MARKETPLACE_FOLDER_PY" "$MARKETPLACE"; } 2>/dev/null || true
}

holds_marketplace() { [ -f "$1/.claude-plugin/marketplace.json" ]; }

same_folder() { [ "$(cd "$1" 2>/dev/null && pwd -P)" = "$(cd "$2" 2>/dev/null && pwd -P)" ]; }

# Adding a marketplace under a name already registered moves that name to the new source and keeps
# every install (seen on Claude Code 2.1.352). Removing it instead uninstalls the plugin everywhere.
repoint_marketplace() { # STALE_FOLDER
  echo "marketplace $MARKETPLACE is registered from $1, which holds no marketplace any more; registering it from $(marketplace_source)"
  claude plugin marketplace add "$(marketplace_source)" && return 0
  echo "install: could not register $MARKETPLACE from $(marketplace_source); nothing was installed or uninstalled." >&2
  echo "install: \`claude plugin marketplace remove $MARKETPLACE\` uninstalls $PLUGIN from every project: list them first with \`claude plugin list\`" >&2
  exit 1
}

repoint_if_stale() { # --refresh calls it before it uninstalls: a refused add leaves every install in place
  marketplace_known || return 0
  folder=$(marketplace_folder)
  if [ -n "$folder" ] && ! holds_marketplace "$folder"; then repoint_marketplace "$folder"; fi
}

ensure_marketplace() {
  if ! marketplace_known; then
    echo "registering marketplace from $(marketplace_source)"
    claude plugin marketplace add "$(marketplace_source)"
    return 0
  fi
  folder=$(marketplace_folder)
  if [ -z "$folder" ] || same_folder "$folder" "$REPO_DIR"; then
    echo "marketplace $MARKETPLACE already registered"
  elif holds_marketplace "$folder"; then
    echo "marketplace $MARKETPLACE already registered, from $folder: the plugin installs from there, not from $(marketplace_source)"
    echo "  to move every install: claude plugin marketplace add $(marketplace_source)"
  else
    repoint_marketplace "$folder"
  fi
}

report_marketplace() {
  if ! command -v claude >/dev/null 2>&1 || ! marketplace_known; then echo "  not registered"; return 0; fi
  folder=$(marketplace_folder)
  if [ -z "$folder" ]; then
    echo "  registered"
  elif holds_marketplace "$folder"; then
    echo "  registered from $folder"
  else
    echo "  registered from $folder: no marketplace there; installs fail until --project, --local or --refresh registers it again"
  fi
}

present() { [ -e "$1" ] || [ -L "$1" ]; }

migrate_dir() { # MODE OLD NEW: rename OLD to NEW when NEW is absent in any form; MODE check only reports
  present "$2" || return 0
  if present "$3"; then echo "migrate: $2 and $3 both exist; nothing moved, merge by hand"; return 0; fi
  if [ "$1" = check ]; then echo "  would move $2 -> $3"; else mv "$2" "$3" && echo "migrate: moved $2 -> $3"; fi
}

relink_agent() { # MODE DIR: a .agent symlink the plugin created into the old data directory follows it
  link=$2/.agent
  [ -L "$link" ] || return 0
  target=$(readlink "$link")
  case $target in "$OLD_DATA"/*) ;; *) return 0 ;; esac
  new=$NEW_DATA${target#"$OLD_DATA"}
  if [ "$1" = check ]; then echo "  would re-point $link -> $new"; else rm "$link" && ln -s "$new" "$link" && echo "migrate: re-pointed $link -> $new"; fi
}

report_old_rules() { # DIR: the owner's rule files are reported, never moved
  for f in "$CLAUDE_DIR/$OLD_PLUGIN.rules" "$1/.agent/$OLD_PLUGIN.rules"; do
    present "$f" && echo "migrate: $f is yours: rename it to $PLUGIN.rules by hand (the gate reads $PLUGIN.rules)"
  done
  return 0
}

migrate_state() { # MODE DIR
  migrate_dir "$1" "$OLD_DATA" "$NEW_DATA"
  migrate_dir "$1" "$OLD_CONF" "$NEW_CONF"
  relink_agent "$1" "$2"
  report_old_rules "$2"
}

uninstall_old() { # SCOPE DIR: the old plugin id at this scope, when installed
  if (cd "$2" && claude plugin uninstall "$OLD_PLUGIN@$OLD_MARKETPLACE" --scope "$1" 2>/dev/null); then
    echo "migrate: uninstalled $OLD_PLUGIN@$OLD_MARKETPLACE at scope $1 in $2"
  fi
  return 0
}

old_marketplace_path() { # the folder the old marketplace was registered from, when it was a folder
  claude plugin marketplace list 2>/dev/null | sed -n "/$OLD_MARKETPLACE_LINE/{n;s/.*Folder (\(.*\)).*/\1/p;}"
}

retire_old_marketplace() { # before the new marketplace registers: a folder carries one marketplace name only
  claude plugin marketplace list 2>/dev/null | grep -q "$OLD_MARKETPLACE_LINE" || return 0
  remaining=$(claude plugin list 2>/dev/null | grep -c "$OLD_PLUGIN@$OLD_MARKETPLACE" || true)
  if [ "$remaining" -gt 0 ]; then
    if [ "$(old_marketplace_path)" != "$REPO_DIR" ]; then
      echo "migrate: marketplace $OLD_MARKETPLACE kept: $remaining install(s) of $OLD_PLUGIN@$OLD_MARKETPLACE remain; refresh them first"
      claude plugin list 2>/dev/null | grep -A3 "$OLD_PLUGIN@$OLD_MARKETPLACE"
      return 0
    fi
    echo "migrate: $remaining install(s) of $OLD_PLUGIN@$OLD_MARKETPLACE remain but share this folder with $MARKETPLACE; refresh them next:"
    claude plugin list 2>/dev/null | grep -A3 "$OLD_PLUGIN@$OLD_MARKETPLACE"
  fi
  claude plugin marketplace remove "$OLD_MARKETPLACE" && echo "migrate: removed marketplace $OLD_MARKETPLACE"
  present "$CLAUDE_DIR/plugins/cache/$OLD_MARKETPLACE" && echo "migrate: $CLAUDE_DIR/plugins/cache/$OLD_MARKETPLACE remains; remove it by hand"
  if [ -f "$CLAUDE_DIR/settings.json" ] && grep -q "\"$OLD_MARKETPLACE\"" "$CLAUDE_DIR/settings.json"; then
    echo "migrate: $CLAUDE_DIR/settings.json still has extraKnownMarketplaces.$OLD_MARKETPLACE: delete that key by hand"
  fi
  return 0
}

# agy merges hook groups by name across sources, so a repository's .agents/hooks.json naming the
# plugin's group with "enabled": false switches it off (smoke h2): package-plugin.py builds a pure
# agy bundle (stripping Claude-only files so --strict passes with 0 warnings) and gives the hook
# group a random name no committed file can know. The staged copy is validated, installed, removed.
stage_agy() { # DIR: stage a pure Antigravity bundle into DIR/cobot
  command -v python3 >/dev/null 2>&1 || { echo "install: python3 not found on PATH" >&2; return 1; }
  python3 -I "$REPO_DIR/scripts/package-plugin.py" --host agy --out "$1/cobot" || return 1
}

# The minimum the README names, from the runs in docs/harnesses.md. Older is a warning, never a
# refusal: `agy plugin validate --strict` just below is the proof for the version at hand.
AGY_MINIMUM="1.5.11"

older_version() { # A B: true when dotted version A sorts before B
  a=$1; b=$2
  for _ in 1 2 3; do
    [ "${a%%.*}" -lt "${b%%.*}" ] && return 0
    [ "${a%%.*}" -gt "${b%%.*}" ] && return 1
    a=${a#*.}; b=${b#*.}
  done
  return 1
}

agy_version_note() { # prints one line when agy is older than the minimum, or unreadable
  found=$(agy --version 2>/dev/null | sed -n -E '1s/^[^0-9]*([0-9]+\.[0-9]+\.[0-9]+).*/\1/p') || found=""
  if [ -z "$found" ]; then
    echo "install: agy version unknown; cobot needs $AGY_MINIMUM or newer (docs/harnesses.md)"
  elif older_version "$found" "$AGY_MINIMUM"; then
    echo "install: agy $found is older than $AGY_MINIMUM, the minimum cobot names (docs/harnesses.md): update agy if a step fails"
  fi
}

cmd_agy() { # validate strictly, then install: agy replaces an installed copy in place and restores it on failure
  command -v agy >/dev/null 2>&1 || { echo "install: agy not found on PATH" >&2; exit 1; }
  agy_version_note >&2
  stage=$(mktemp -d) || { echo "install: no temporary folder" >&2; exit 1; }
  trap 'rm -rf "$stage"' EXIT
  stage_agy "$stage" || exit 1
  echo "agy: validating $stage/cobot (staged from $PLUGIN_DIR; run this with no agy session open)"
  agy plugin validate --strict "$stage/cobot" || { echo "install: agy plugin validate failed; nothing installed" >&2; exit 1; }
  echo "agy: installing $stage/cobot at user scope"
  # agy prints the installed group's name: shown masked, so it stays out of terminal logs
  rc=0; agy plugin install "$stage/cobot" >"$stage/install.log" 2>&1 || rc=$?
  sed -E 's/cobot-[0-9a-f]{16}/cobot-<random>/g' "$stage/install.log"
  if [ "$rc" -ne 0 ]; then
    echo "install: agy plugin install failed (exit $rc); agy keeps the previous copy, if one was installed" >&2
    exit 1
  fi
  agy_disabled_note >&2
}

agy_disabled_note() { # agy keeps a plugin's on/off state across installs, and a disabled plugin runs no hook
  if agy plugin list 2>/dev/null | grep -q "^- $PLUGIN (disabled"; then
    echo "install: $PLUGIN is installed in agy but disabled, so its gate does not run. Enable it with: agy plugin enable $PLUGIN"
  fi
}

report_agy() {
  echo "== Antigravity (agy)"
  if ! command -v agy >/dev/null 2>&1; then echo "  agy: not found"; return 0; fi
  echo "  agy $(agy --version 2>/dev/null || echo 'version unknown')"
  note=$(agy_version_note); [ -z "$note" ] || echo "  ${note#install: }"
  agy plugin list 2>/dev/null | grep "$PLUGIN" || echo "  $PLUGIN: not installed"
  note=$(agy_disabled_note); [ -z "$note" ] || echo "  ${note#install: }"
}

cmd_dev() {
  echo "alias claude-cobot='claude --plugin-dir \"$PLUGIN_DIR\"'"
  echo "# session only: nothing is written. Verify with:"
  echo "#   claude-cobot -p 'name the agent types whose name starts with cobot:'"
}

cmd_install() {
  scope=$1; dir=${2:-.}
  need_claude
  migrate_state run "$dir"
  uninstall_old "$scope" "$dir"
  retire_old_marketplace
  ensure_marketplace
  echo "installing $PLUGIN@$MARKETPLACE at scope $scope in $dir"
  (cd "$dir" && claude plugin install "$PLUGIN@$MARKETPLACE" --scope "$scope")
}

cmd_refresh() {
  dir=${1:-.}; refreshed=0
  need_claude
  repoint_if_stale
  for scope in project local; do
    if (cd "$dir" && claude plugin uninstall "$PLUGIN@$MARKETPLACE" --scope "$scope" 2>/dev/null); then
      cmd_install "$scope" "$dir"; refreshed=1
    elif (cd "$dir" && claude plugin uninstall "$OLD_PLUGIN@$OLD_MARKETPLACE" --scope "$scope" 2>/dev/null); then
      echo "migrate: uninstalled $OLD_PLUGIN@$OLD_MARKETPLACE at scope $scope in $dir"
      cmd_install "$scope" "$dir"; refreshed=1
    fi
  done
  if [ "$refreshed" -eq 0 ]; then
    echo "refresh: nothing to uninstall at project or local scope in $dir"
    cmd_install project "$dir"
  fi
}

cmd_uninstall() {
  scope=${1:-project}
  need_claude
  claude plugin uninstall "$PLUGIN@$MARKETPLACE" --scope "$scope"
}

count_links_into_legacy() {
  dir=$1; n=0
  [ -d "$dir" ] || { echo 0; return; }
  for entry in "$dir"/* "$dir"/.[!.]*; do
    [ -e "$entry" ] || [ -L "$entry" ] || continue
    if [ -L "$entry" ]; then
      case $(readlink "$entry") in "$LEGACY_DIR"/*) n=$((n + 1)) ;; esac
    fi
  done
  echo "$n"
}

report_overlaps() {
  # the agents Claude Code loads: check-plugin holds the manifest's list equal to this folder
  for file in "$PLUGIN_DIR"/claude-agents/*.md; do
    [ -e "$file" ] || continue
    name=$(basename "$file" .md)
    if [ -e "$CLAUDE_DIR/agents/$name.md" ] || [ -L "$CLAUDE_DIR/agents/$name.md" ]; then
      echo "  agent '$name': also present in $CLAUDE_DIR/agents (plugin one is 'cobot:$name'; no conflict)"
    fi
  done
  for dir in "$PLUGIN_DIR"/skills/*/; do
    [ -d "$dir" ] || continue
    name=$(basename "$dir")
    if [ -e "$CLAUDE_DIR/skills/$name" ] || [ -L "$CLAUDE_DIR/skills/$name" ]; then
      echo "  skill '$name': also present in $CLAUDE_DIR/skills (plugin one is '/cobot:$name'; no conflict)"
    fi
  done
}

cmd_check() {
  echo "== Claude Code"
  if command -v claude >/dev/null 2>&1; then claude --version; else echo "  claude: not found"; fi
  echo "== Marketplace $MARKETPLACE"
  report_marketplace
  echo "== Plugin $PLUGIN"
  if command -v claude >/dev/null 2>&1; then
    claude plugin list 2>/dev/null | grep -A3 "$PLUGIN@$MARKETPLACE" || echo "  not installed in any scope"
  fi
  echo "== Legacy scaffold"
  echo "  $LEGACY_DIR: $([ -d "$LEGACY_DIR" ] && echo present || echo absent)"
  echo "  links into it from $CLAUDE_DIR/agents: $(count_links_into_legacy "$CLAUDE_DIR/agents")"
  echo "  links into it from $CLAUDE_DIR/skills: $(count_links_into_legacy "$CLAUDE_DIR/skills")"
  if [ -L "$CLAUDE_DIR/CLAUDE.md" ]; then
    echo "  $CLAUDE_DIR/CLAUDE.md -> $(readlink "$CLAUDE_DIR/CLAUDE.md")"
  else
    echo "  $CLAUDE_DIR/CLAUDE.md: $([ -e "$CLAUDE_DIR/CLAUDE.md" ] && echo 'plain file' || echo absent)"
  fi
  echo "== Name overlaps"
  overlaps=$(report_overlaps)
  if [ -n "$overlaps" ]; then echo "$overlaps"; else echo "  none"; fi
  echo "== Migration from $OLD_MARKETPLACE"
  pending=$(migrate_state check .)
  if [ -n "$pending" ]; then echo "$pending"; else echo "  nothing to migrate"; fi
  report_agy
}

[ $# -ge 1 ] || { usage; exit 2; }
action=""; arg=""; agy=0
while [ $# -gt 0 ]; do
  case $1 in
    --agy) agy=1 ;;
    --dev|--check|--user) action=$1 ;;
    --project|--local|--refresh|--uninstall) action=$1; if [ $# -gt 1 ] && [ "${2#--}" = "$2" ]; then arg=$2; shift; fi ;;
    --source) [ $# -gt 1 ] || { usage; exit 2; }; source_kind=$2; shift ;;
    -h|--help) usage; exit 0 ;;
    *) echo "install: unknown option $1" >&2; usage; exit 2 ;;
  esac
  shift
done
case $source_kind in github|path) ;; *) echo "install: --source must be github or path" >&2; exit 2 ;; esac
# --agy is a modifier: alone it installs into agy only; it never uninstalls (agy replaces in place)
if [ "$agy" -eq 1 ]; then
  case $action in
    --dev|--uninstall) echo "install: --agy installs or refreshes only; it does not combine with $action" >&2; exit 2 ;;
    "") cmd_agy; exit 0 ;;
  esac
fi
case $action in
  --dev) cmd_dev ;;
  --project) cmd_install project "$arg" ;;
  --local) cmd_install local "$arg" ;;
  --refresh) cmd_refresh "$arg" ;;
  --user) cmd_install user "$REPO_DIR" ;;
  --check) cmd_check ;;
  --uninstall) cmd_uninstall "$arg" ;;
  *) usage; exit 2 ;;
esac
if [ "$agy" -eq 1 ] && [ "$action" != --check ]; then cmd_agy; fi
