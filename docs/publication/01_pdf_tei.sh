#!/usr/bin/env bash
#
# Convert 01-pdf/*.pdf to 02-tei/*.tei.xml with GROBID.
#
# Starts a disposable GROBID server in Docker, waits until it answers on
# /api/isalive, runs 01_pdf_tei.py, then stops the server again (set
# KEEP_GROBID=1 to leave it running).
#
#   ./01_pdf_tei.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

GROBID_IMAGE="${GROBID_IMAGE:-grobid/grobid:0.9.1-crf}"
GROBID_CONTAINER="${GROBID_CONTAINER:-grobid}"
GROBID_PORT="${GROBID_PORT:-8070}"
GROBID_URL="http://localhost:${GROBID_PORT}"
HEALTH_URL="${GROBID_URL}/api/isalive"
GROBID_TIMEOUT="${GROBID_TIMEOUT:-120}"

started=0

log() {
  echo "[01_pdf_tei] $*"
}

cleanup() {
  if [[ "${started}" -eq 1 && "${KEEP_GROBID:-0}" != "1" ]]; then
    log "Stopping GROBID container '${GROBID_CONTAINER}'"
    docker stop "${GROBID_CONTAINER}" >/dev/null 2>&1 || true
  fi
}
trap cleanup EXIT

alive() {
  curl -fsS "${HEALTH_URL}" >/dev/null 2>&1
}

log "GROBID image:   ${GROBID_IMAGE}"
log "GROBID URL:     ${GROBID_URL}"
log "Container name: ${GROBID_CONTAINER}"

if ! command -v docker >/dev/null 2>&1; then
  log "ERROR: docker is required but was not found on PATH"
  exit 1
fi

if ! command -v uv >/dev/null 2>&1; then
  log "ERROR: uv is required but was not found on PATH"
  exit 1
fi

if alive; then
  log "GROBID already running at ${GROBID_URL}, reusing it"
else
  log "Starting GROBID..."
  log "  docker run -d --rm --init --ulimit core=0 -p ${GROBID_PORT}:8070 --name ${GROBID_CONTAINER} ${GROBID_IMAGE}"
  docker rm -f "${GROBID_CONTAINER}" >/dev/null 2>&1 || true
  docker run -d --rm --init --ulimit core=0 \
    -p "${GROBID_PORT}:8070" \
    --name "${GROBID_CONTAINER}" \
    "${GROBID_IMAGE}" >/dev/null
  started=1

  log "Waiting for ${HEALTH_URL} (timeout ${GROBID_TIMEOUT}s)"
  for ((i = 1; i <= GROBID_TIMEOUT; i++)); do
    if alive; then
      log "GROBID is up after ${i}s"
      break
    fi
    if ((i % 5 == 0)); then
      log "  ... still starting (${i}s)"
    fi
    sleep 1
  done

  if ! alive; then
    log "ERROR: GROBID did not become ready within ${GROBID_TIMEOUT}s; last container logs:"
    docker logs --tail 20 "${GROBID_CONTAINER}" 2>&1 || true
    exit 1
  fi
fi

log "Running 01_pdf_tei.py..."
cd "${SCRIPT_DIR}"
uv run 01_pdf_tei.py

log "Conversion finished"
