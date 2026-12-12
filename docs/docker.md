# Henshin with Claude Code in Docker

Follow the [README quick start](../README.md#prefer-docker) to build `henshin-claude:local` and open Claude in your project. The build first builds the sibling `claude-code-docker` repository, then adds this checkout's Henshin plugin. No host Claude installation or credentials are copied into the image.

## Check the image

```bash
./scripts/docker-test.sh
```

This uses a temporary project and checks plugin loading, the setup offer, clean learnings, preservation of existing lessons, the force-push guard, the failing-tests gate, and host file ownership. It needs no login or model calls and removes its test container afterward. The interactive setup conversation requires your Claude account and approvals.

## Update

Pull updates to both checkouts and rebuild. Existing containers keep their original image; start a new container name to use the rebuilt plugin and tools:

```bash
./scripts/docker-build.sh
HENSHIN_DOCKER_CONTAINER=henshin-myapp-v2 ./scripts/docker-run.sh /path/to/myapp
```

New containers require sign-in. Login, settings, and plugin updates inside a container persist until that container is deleted. Your mounted project files remain on the host. Preserve any container settings you need before removing it.

## Paths and names

| Variable | Default | Purpose |
| --- | --- | --- |
| `CLAUDE_DOCKER_SOURCE` | Sibling `../claude-code-docker` | Path to the base project's checkout |
| `CLAUDE_DOCKER_IMAGE` | `claude-code-docker:local` | Base image tag used by the build |
| `HENSHIN_DOCKER_IMAGE` | `henshin-claude:local` | Henshin image tag |
| `HENSHIN_DOCKER_CONTAINER` | `henshin-claude` | Persistent container name |

Run scripts as your normal user so the base image matches your UID/GID. Use a regular project directory; Git worktrees with a `.git` file pointing outside the mounted directory need their Git metadata mounted too. Network access is enabled; mount only the project you intend Claude to access. SSH/GitHub credentials need separate configuration inside the container.

The image bundles Henshin under `/opt/henshin` and installs it at user scope from that local marketplace using Claude Code's [plugin commands](https://code.claude.com/docs/en/discover-plugins). Project setup still happens when you request `/henshin:setup`; the build does not write a project or approve its hooks for you.
