#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=$(mktemp -d)
trap 'rm -r -- "$workspace"' EXIT
docker run --rm --init --pull=never \
  --env EXPECT_UID="$(id -u)" \
  --mount "type=bind,source=$workspace,target=/workspace" \
  --mount "type=bind,source=$root/docker,target=/checks,readonly" \
  --entrypoint python3 "${HENSHIN_DOCKER_IMAGE:-henshin-claude:local}" /checks/smoke.py
test "$(stat -c %u "$workspace/.henshin/LEARNINGS.md")" = "$(id -u)"
echo 'PASS: Henshin plugin, clean setup, hook guards, project ownership, and preserved learnings.'
