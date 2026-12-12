#!/usr/bin/env bash
set -euo pipefail
project=$(realpath -- "${1:-$PWD}")
[[ -d "$project" ]] || { echo "Project directory does not exist: $project" >&2; exit 1; }
image=${HENSHIN_DOCKER_IMAGE:-ghcr.io/lucianoayres/henshin-harness:latest}
name=${HENSHIN_DOCKER_CONTAINER:-henshin-claude}
if docker container inspect "$name" >/dev/null 2>&1; then
  mounted=$(docker inspect --format '{{range .Mounts}}{{if eq .Destination "/workspace"}}{{.Source}}{{end}}{{end}}' "$name")
  [[ "$mounted" == "$project" ]] || { echo "Container $name mounts $mounted; choose another HENSHIN_DOCKER_CONTAINER." >&2; exit 1; }
  if [[ $(docker inspect --format '{{.State.Running}}' "$name") == true ]]; then
    echo "Container $name is already running. Reconnect with: docker attach $name" >&2
    exit 1
  fi
  exec docker start -ai "$name"
fi
exec docker run -it --init --name "$name" \
  --env LOCAL_UID="$(id -u)" --env LOCAL_GID="$(id -g)" \
  --mount "type=bind,source=$project,target=/workspace" "$image"
