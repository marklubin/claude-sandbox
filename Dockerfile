FROM node:20-bookworm

RUN apt-get update && apt-get install -y --no-install-recommends \
    tmux python3 curl git && rm -rf /var/lib/apt/lists/*

RUN npm install -g @anthropic-ai/claude-code

RUN mkdir -p /root/.claude

ENV TERM=dumb
ENV NO_COLOR=1

WORKDIR /workspace

CMD ["sleep", "infinity"]
