ARG BASE_IMAGE=claude-code-docker:local
FROM ${BASE_IMAGE}

# Bundle just the plugin runtime; project and maintainer histories stay outside.
COPY .claude-plugin/ /opt/henshin/.claude-plugin/
COPY harness/ /opt/henshin/harness/
COPY hooks/ /opt/henshin/hooks/
COPY skills/ /opt/henshin/skills/
COPY AGENTS.md COLLABORATION.md IMPROVEMENT.md LICENSE README.md /opt/henshin/

# The base image already runs as the matching, non-root Ubuntu user.
RUN claude plugin validate /opt/henshin \
    && claude plugin marketplace add /opt/henshin \
    && claude plugin install henshin@henshin-harness --scope user

WORKDIR /workspace
ENTRYPOINT ["claude"]
