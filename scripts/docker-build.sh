#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
base_source=${CLAUDE_DOCKER_SOURCE:-"$root/../claude-code-docker"}
base_image=${CLAUDE_DOCKER_IMAGE:-claude-code-docker:local}
if [[ ! -f "$base_source/scripts/build.sh" ]]; then
  echo "Clone lucianoayres/claude-code-docker beside henshin-harness, or set CLAUDE_DOCKER_SOURCE to its path." >&2
  exit 1
fi
CLAUDE_DOCKER_IMAGE="$base_image" "$base_source/scripts/build.sh"
docker build --build-arg BASE_IMAGE="$base_image" \
  -f "$root/docker/Dockerfile" -t "${HENSHIN_DOCKER_IMAGE:-henshin-claude:local}" "$root"
