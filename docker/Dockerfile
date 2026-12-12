ARG BASE_IMAGE=claude-code-docker:local
FROM ${BASE_IMAGE}

USER root
RUN apt-get update && apt-get install -y --no-install-recommends gosu \
    && rm -rf /var/lib/apt/lists/*
COPY --chmod=755 docker/entrypoint.sh /usr/local/bin/henshin-entrypoint

# Bundle just the plugin runtime; project and maintainer histories stay outside.
COPY .claude-plugin/ /opt/henshin/.claude-plugin/
COPY harness/ /opt/henshin/harness/
COPY hooks/ /opt/henshin/hooks/
COPY skills/ /opt/henshin/skills/
COPY AGENTS.md COLLABORATION.md IMPROVEMENT.md LICENSE README.md /opt/henshin/

# Install the plugin into the non-root user's home, without host credentials.
USER developer
RUN claude plugin validate /opt/henshin \
    && claude plugin marketplace add /opt/henshin \
    && claude plugin install henshin@henshin-harness --scope user

WORKDIR /workspace
ENV HOME=/home/developer
# Startup adapts the prebuilt user's IDs, then drops privileges before running Claude.
USER root
ENTRYPOINT ["henshin-entrypoint"]
CMD ["claude"]
