# Claude Sandbox

Docker-based test harness for Claude Code plugins and integrations. Orchestrate a containerized Claude Code instance from the outside — install plugins, send prompts, run slash commands, and verify end-to-end behavior.

## Prerequisites

- Docker (Docker Desktop on macOS, or Docker Engine on Linux)
- Python 3.11+
- `ANTHROPIC_API_KEY` environment variable

## Quick Start

```bash
# Build the sandbox image
docker build -t claude-sandbox:latest .

# Use as a Python library
python -c "
from claude_sandbox import Sandbox

with Sandbox() as sb:
    # Headless mode — no interactive session needed
    result = sb.headless('What is 2+2?')
    print(result)

    # Interactive mode — for slash commands and plugins
    sb.launch_interactive()
    screen = sb.prompt('Hello!')
    print(screen)
"
```

## Plugin Testing

```python
from claude_sandbox import Sandbox

with Sandbox() as sb:
    # Add a plugin marketplace
    sb.marketplace_add("https://github.com/marklubin/synix")

    # Install a plugin with user config
    sb.plugin_install(
        "synix@synix",
        scope="user",
        config={"server_url": "http://salinas:8200"},
    )

    # Launch interactive and reload
    sb.launch_interactive()
    sb.reload_plugins()

    # Verify
    output = sb.doctor()
    print(output)
```

## MCP Server

Expose the sandbox as MCP tools for orchestrating from another Claude Code instance:

```json
{
  "claude-sandbox": {
    "command": "python",
    "args": ["-m", "claude_sandbox.mcp.server"],
    "env": {
      "ANTHROPIC_API_KEY": "sk-ant-..."
    }
  }
}
```

## Architecture

```
Host (Python orchestrator)
  |
  +-- subprocess: docker exec ... tmux send-keys   -> inject input
  +-- subprocess: docker exec ... tmux capture-pane -> read rendered output
  +-- subprocess: docker exec ... claude -p --bare  -> headless commands
        |
        v
  Docker Container (node:20-bookworm)
    +-- Claude Code (npm global)
    +-- tmux (session manager)
    +-- python3 (for plugin hooks)
    +-- /workspace (test projects)
```

Key design decisions:
- **Zero core dependencies** — only `subprocess` calling `docker`
- **tmux for TTY orchestration** — `capture-pane` gives rendered text, no ANSI parsing
- **`TERM=dumb` + `NO_COLOR=1`** — clean text output for reliable pattern matching
- **Recording by default** — every interaction captured for debugging

## Running Tests

```bash
export ANTHROPIC_API_KEY=sk-ant-...
pip install -e ".[dev]"
pytest tests/
```

## License

MIT
