FROM node:20-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
    tmux python3 curl git && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code

# Non-root user (Claude Code blocks --dangerously-skip-permissions as root)
RUN useradd -m -s /bin/bash sandbox
RUN mkdir -p /home/sandbox/.claude && chown -R sandbox:sandbox /home/sandbox

ENV TERM=dumb
ENV NO_COLOR=1

USER sandbox
WORKDIR /home/sandbox/workspace

CMD ["sleep", "infinity"]
