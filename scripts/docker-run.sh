#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
base_source=${CLAUDE_DOCKER_SOURCE:-"$root/../claude-code-docker"}
if [[ ! -f "$base_source/scripts/run.sh" ]]; then
  echo "Clone lucianoayres/claude-code-docker beside henshin-harness, or set CLAUDE_DOCKER_SOURCE to its path." >&2
  exit 1
fi
export CLAUDE_DOCKER_IMAGE=${HENSHIN_DOCKER_IMAGE:-henshin-claude:local}
export CLAUDE_DOCKER_CONTAINER=${HENSHIN_DOCKER_CONTAINER:-henshin-claude}
exec "$base_source/scripts/run.sh" "${1:-$PWD}"
