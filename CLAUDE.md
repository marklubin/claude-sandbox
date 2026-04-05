# CLAUDE.md — claude-sandbox

## What This Is

Docker-based test harness for orchestrating Claude Code from the outside. Drives interactive sessions via tmux send-keys/capture-pane through Docker exec.

## Architecture

- Python orchestrator on the host calls `docker exec` to interact with a container
- tmux inside the container manages the Claude Code interactive session
- `tmux send-keys` injects input, `tmux capture-pane -p` reads rendered output
- Pattern matching on the rendered output determines when Claude Code is ready

## Key Findings (from empirical testing)

### Container Setup
- Base image: `node:20-bookworm` (arm64 native on Apple Silicon, no Rosetta)
- **Must use non-root user** — Claude Code blocks `--dangerously-skip-permissions` when running as root
- `TERM=dumb` and `NO_COLOR=1` don't fully suppress rich output in interactive mode (Ink/React TUI)
- Auth via `ANTHROPIC_API_KEY` env var injected at `docker run`

### First-Run Wizard
Claude Code shows a setup wizard on first interactive launch. The full sequence is:
1. **Theme picker** → `Enter` (accept default Dark mode)
2. **API key detection** → `Up`, `Enter` (select "Yes, use this key" — default is "No")
3. **Login method** → if API key was rejected, this appears. Select option 2 (Console).
4. **Security notice** → `Enter`
5. **Trust workspace** → `Enter` (accept "Yes, I trust this folder")

**Shortcut**: Run a `--bare -p` headless command first to establish auth state, then edit `~/.claude.json`:
- Move the API key suffix from `customApiKeyResponses.rejected` to `customApiKeyResponses.approved`
- Set `hasCompletedOnboarding: true`

This reduces the interactive wizard to just the trust dialog (step 5).

**Critical**: If the API key gets into the `rejected` list (from accidentally choosing "No" in the wizard), it will be rejected on all subsequent attempts until you fix `~/.claude.json`.

The wizard does NOT appear in `--bare -p` (headless) mode. `--bare` uses the API key directly without any setup.

### Auth Gotchas
- `apiKeyHelper` in settings.json + `ANTHROPIC_API_KEY` env var = auth conflict warning. Use one or the other.
- `--dangerously-skip-permissions` is blocked when running as root. Container must use a non-root user.
- `claude auth status` returns JSON showing current auth method — useful for debugging.

### tmux Orchestration
- `tmux capture-pane -p` returns the rendered terminal buffer as plain text
- tmux server persists between `docker exec` calls as long as there's an active session
- The prompt indicator in Claude Code is `❯` (not `>`)
- Scrollback: `tmux capture-pane -p -S -N` captures N lines of scrollback

### Headless vs Interactive
- **Headless** (`-p --bare`): No wizard, no hooks, no plugins, no setup. Pure prompt→response. Good for smoke tests.
- **Interactive**: Full Claude Code experience — hooks fire, plugins load, slash commands work. Requires wizard navigation on first run.

### What Works
- Send prompts via `tmux send-keys`, wait for response via pattern matching on `capture-pane`
- Slash commands (`/plugin`, `/reload-plugins`, `/doctor`) work through the same mechanism
- Plugin CLI commands (`claude plugin marketplace add`, `claude plugin install`) can be run via `docker exec` directly (non-interactive)

## Development

```bash
# Build the image
docker build -t claude-sandbox:latest .

# Run tests
export ANTHROPIC_API_KEY=sk-ant-...
pip install -e ".[dev]"
pytest tests/
```

## Module Structure

```
src/claude_sandbox/
  container.py   — Docker lifecycle (build, start, stop, exec, copy)
  tmux.py        — tmux send-keys, capture-pane, wait_for
  sandbox.py     — High-level orchestrator with wizard automation
  headless.py    — -p --bare mode wrapper
  patterns.py    — Regex patterns for Claude Code output states
  recording.py   — Session recording for debugging
  mcp/server.py  — FastMCP server exposing sandbox as tools
```
