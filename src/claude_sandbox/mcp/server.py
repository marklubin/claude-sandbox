"""FastMCP server exposing Claude Sandbox as tools."""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from claude_sandbox.sandbox import Sandbox

mcp = FastMCP(
    "claude-sandbox",
    instructions=(
        "Claude Sandbox — orchestrate a Docker-containerized Claude Code instance. "
        "Start a sandbox, install plugins, send prompts, run slash commands, "
        "and verify end-to-end behavior."
    ),
)

_state: dict = {"sandbox": None}


def _get_sandbox() -> Sandbox:
    if _state["sandbox"] is None:
        raise RuntimeError("No sandbox running. Call start_sandbox first.")
    return _state["sandbox"]


@mcp.tool()
def start_sandbox(api_key: str = "", image: str = "claude-sandbox:latest") -> str:
    """Start a fresh sandbox container with Claude Code."""
    import os
    key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
    sb = Sandbox(api_key=key, image=image)
    sb.start()
    _state["sandbox"] = sb
    return f"Sandbox started: {sb.container.name}"


@mcp.tool()
def stop_sandbox() -> str:
    """Stop the running sandbox."""
    sb = _get_sandbox()
    sb.stop()
    _state["sandbox"] = None
    return "Sandbox stopped."


@mcp.tool()
def launch_interactive(args: str = "") -> str:
    """Launch Claude Code in interactive mode inside the sandbox."""
    sb = _get_sandbox()
    sb.launch_interactive(args=args)
    return "Interactive session launched."


@mcp.tool()
def send_prompt(text: str, timeout: float = 60) -> str:
    """Send a prompt to interactive Claude Code and wait for response."""
    sb = _get_sandbox()
    return sb.prompt(text, timeout=timeout)


@mcp.tool()
def send_slash_command(command: str, timeout: float = 30) -> str:
    """Send a slash command (e.g., '/reload-plugins') and wait for completion."""
    sb = _get_sandbox()
    return sb.slash(command, timeout=timeout)


@mcp.tool()
def capture_screen() -> str:
    """Capture the current terminal screen state."""
    sb = _get_sandbox()
    return sb.screen()


@mcp.tool()
def run_headless(prompt: str, args: str = "", timeout: float = 60) -> str:
    """Run a headless (-p --bare) command and return the output."""
    sb = _get_sandbox()
    result = sb.headless(prompt, args=args, timeout=timeout)
    return str(result)


@mcp.tool()
def add_marketplace(source: str) -> str:
    """Add a plugin marketplace (e.g., a GitHub repo URL)."""
    sb = _get_sandbox()
    return sb.marketplace_add(source)


@mcp.tool()
def install_plugin(
    name: str,
    scope: str = "user",
    config: dict[str, str] | None = None,
) -> str:
    """Install a Claude Code plugin, handling userConfig prompts."""
    sb = _get_sandbox()
    return sb.plugin_install(name, scope=scope, config=config)


@mcp.tool()
def reload_plugins() -> str:
    """Reload plugins in the active interactive session."""
    sb = _get_sandbox()
    return sb.reload_plugins()


@mcp.tool()
def run_doctor() -> str:
    """Run claude doctor and return results."""
    sb = _get_sandbox()
    return sb.doctor()


@mcp.tool()
def exec_command(command: str, timeout: float = 30) -> dict:
    """Run an arbitrary command inside the sandbox container."""
    sb = _get_sandbox()
    rc, output = sb.exec(command, timeout=timeout)
    return {"exit_code": rc, "output": output}


@mcp.tool()
def copy_file_to_sandbox(content: str, path: str) -> str:
    """Write content to a file inside the sandbox."""
    sb = _get_sandbox()
    import tempfile
    from pathlib import Path

    with tempfile.NamedTemporaryFile(mode="w", suffix=".tmp", delete=False) as f:
        f.write(content)
        tmp = f.name
    sb.copy_to(tmp, path)
    Path(tmp).unlink()
    return f"Written to {path}"


@mcp.tool()
def read_file_from_sandbox(path: str) -> str:
    """Read a file from the sandbox container."""
    sb = _get_sandbox()
    rc, output = sb.exec(f"cat {path}")
    return output


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
