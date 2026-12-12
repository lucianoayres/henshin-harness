#!/usr/bin/env bash
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)
workspace=$(mktemp -d)
trap 'rm -r -- "$workspace"' EXIT
docker run --rm --init --pull=never \
  --env EXPECT_UID="$(id -u)" \
  --env EXPECT_GID="$(id -g)" \
  --env LOCAL_UID="$(id -u)" --env LOCAL_GID="$(id -g)" \
  --mount "type=bind,source=$workspace,target=/workspace" \
  --mount "type=bind,source=$root/docker,target=/checks,readonly" \
  "${HENSHIN_DOCKER_IMAGE:-henshin-claude:local}" python3 /checks/smoke.py
test "$(stat -c %u "$workspace/.henshin/LEARNINGS.md")" = "$(id -u)"
docker run --rm --pull=never \
  --env LOCAL_UID=23456 --env LOCAL_GID=23457 \
  "${HENSHIN_DOCKER_IMAGE:-henshin-claude:local}" bash -euc '
    test "$(id -u)" = 23456
    test "$(id -g)" = 23457
    test "$HOME" = /home/developer
    touch "$HOME/ownership-smoke"
    claude --version
    claude plugin list --json | python3 -c "import json,sys; assert any(p[\"id\"] == \"henshin@henshin-harness\" and p[\"enabled\"] for p in json.load(sys.stdin))"
  '
echo 'PASS: Henshin plugin, clean setup, hook guards, project ownership, and preserved learnings.'
