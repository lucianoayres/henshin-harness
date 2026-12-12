# Henshin with Claude Code in Docker

The public image is `ghcr.io/lucianoayres/henshin-harness`. It includes Claude Code, Henshin, Python, Node.js, native build tools, uv, GitHub CLI, and Playwright with Chromium. Supported platform: Linux x86_64 (`linux/amd64`). Follow the [README quick start](../README.md#prefer-docker) to run it directly.

## Versions and updates

- `:latest` follows the most recently published build.
- `:0.3.0` selects the Henshin 0.3.0 release image.
- `:sha-<12-character-commit>` selects a particular published source revision.

To get an updated image, pull it and create a new container using the README command with a new name:

```bash
docker pull ghcr.io/lucianoayres/henshin-harness:latest
```

Restarting an existing container keeps its original image. Login, settings, and changes in its home directory persist until that container is deleted; new containers require sign-in. Your mounted project files stay on the host. Preserve any container settings you need before removing it.

## File ownership

Pass `LOCAL_UID="$(id -u)"` and `LOCAL_GID="$(id -g)"` as shown in the quick start. Startup adjusts the bundled user's IDs and home ownership, then runs Claude as that non-root user. It never changes ownership of your mounted project. Defaults are UID/GID 1000.

Use a regular project directory; Git worktrees whose `.git` file points outside the mount need their Git metadata mounted too. Network access is enabled. Mount only the project you intend Claude to access. No host Claude, SSH, or GitHub credentials are bundled; configure authentication inside the container as needed.

## Build and test from source

Contributors can clone both repositories side by side:

```bash
git clone https://github.com/lucianoayres/claude-code-docker.git
git clone https://github.com/lucianoayres/henshin-harness.git
cd henshin-harness
./scripts/docker-build.sh
./scripts/docker-test.sh
HENSHIN_DOCKER_IMAGE=henshin-claude:local ./scripts/docker-run.sh /path/to/project
```

`docker-build.sh` builds the Claude Code base and adds this checkout's Henshin plugin. `docker-test.sh` uses disposable projects to check plugin loading, clean learnings, preservation on reruns, hook guards, file ownership, and runtime UID/GID changes. Tests need no login or model calls; the interactive setup conversation requires your Claude account and approvals.

Optional variables: `CLAUDE_DOCKER_SOURCE` selects the base checkout (default `../claude-code-docker`), `CLAUDE_DOCKER_IMAGE` selects the base tag, and `HENSHIN_DOCKER_IMAGE` selects the finished image. The runner defaults to the published `:latest` image and container name `henshin-claude`; change the latter with `HENSHIN_DOCKER_CONTAINER`.

## Publishing

[GitHub Actions](../.github/workflows/docker-publish.yml) builds and tests before uploading to GHCR. The base checkout is pinned to a reviewed commit. Push a `v<version>` Git tag matching `.claude-plugin/plugin.json` to publish release, latest, and commit tags. A manual workflow run publishes latest and commit tags without moving a release tag. Release images are built with UID/GID 1000; runtime mapping supports other Linux users.
