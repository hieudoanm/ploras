#!/usr/bin/env bash
set -euo pipefail

# Trigger the "Train Models" workflow (.github/workflows/train-models.yaml)
# on GitHub's runners — downloads each pipeline's dataset subset
# (participants.tsv + lesion masks), builds the feature table, runs the
# 5-fold CV benchmarks, exports joblib + ONNX models, sweeps the config
# presets (covariates on/off, excluded classes), writes report figures,
# and uploads everything as workflow artifacts.
# Both pipelines (arc, soop) always run as a matrix — there is no
# per-dispatch selection.

REPO="hieudoanm/ploras"
WORKFLOW="train-models.yaml"

BRANCH="master"
WATCH=0

ts() { date '+%Y-%m-%dT%H:%M:%S%z'; }

log()   { printf '[%s] [INFO ] %s\n' "$(ts)" "$*"; }
warn()  { printf '[%s] [WARN ] %s\n' "$(ts)" "$*" >&2; }
error() { printf '[%s] [ERROR] %s\n' "$(ts)" "$*" >&2; }
die()   { error "$*"; exit 1; }

usage() {
  cat <<'EOF'
Usage: train.sh [options]

Dispatch the Train Models workflow on GitHub Actions.

Options:
  --branch NAME     ref to dispatch on (default: master)
  --watch           follow the run with `gh run watch`
  -h, --help        show this help

Requires: gh CLI authenticated (`gh auth login`).
EOF
}

while [ $# -gt 0 ]; do
  case "$1" in
    --branch)    BRANCH="$2"; shift 2 ;;
    --watch)     WATCH=1; shift ;;
    -h|--help)   usage; exit 0 ;;
    *)           die "unknown option: $1 (try --help)" ;;
  esac
done

command -v gh >/dev/null 2>&1 || die "gh CLI not found — https://cli.github.com"
gh auth status >/dev/null 2>&1 || die "gh not authenticated — run: gh auth login"

log "dispatching $WORKFLOW on $REPO@$BRANCH (arc + soop matrix)"

gh workflow run "$WORKFLOW" \
  --repo "$REPO" \
  --ref "$BRANCH"

# the run appears in the list within a few seconds — grab its id
RUN_ID=""
for _ in $(seq 1 15); do
  sleep 2
  RUN_ID=$(gh run list --repo "$REPO" --workflow "$WORKFLOW" \
    --branch "$BRANCH" --limit 1 --json databaseId \
    --jq '.[0].databaseId' 2>/dev/null || true)
  [ -n "$RUN_ID" ] && [ "$RUN_ID" != "null" ] && break
done

if [ -z "$RUN_ID" ] || [ "$RUN_ID" = "null" ]; then
  warn "could not detect the new run id — check:"
  warn "  gh run list --repo $REPO --workflow $WORKFLOW"
  exit 0
fi

URL="https://github.com/$REPO/actions/runs/$RUN_ID"
log "run started: $URL"

if [ "$WATCH" -eq 1 ]; then
  gh run watch "$RUN_ID" --repo "$REPO" --exit-status
else
  log "watch it with: gh run watch $RUN_ID --repo $REPO"
fi
