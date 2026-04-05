"""High-level orchestrator for Claude Code testing."""

from __future__ import annotations

import os
from pathlib import Path

from claude_sandbox.container import Container
from claude_sandbox.headless import run_headless
from claude_sandbox.recording import RecordingLog
from claude_sandbox.tmux import TmuxSession


class Sandbox:
    """High-level orchestrator for testing Claude Code end-to-end."""

    def __init__(
        self,
        api_key: str | None = None,
        image: str = "claude-sandbox:latest",
    ):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self.container = Container(image=image)
        self.tmux = TmuxSession(self.container)
        self.recording = RecordingLog()

    def __enter__(self) -> Sandbox:
        self.start()
        return self

    def __exit__(self, *exc) -> None:
        self.stop()

    # --- Lifecycle ---

    def build(self, no_cache: bool = False) -> None:
        """Build the Docker image."""
        self.container.build(no_cache=no_cache)

    def start(
        self,
        env: dict[str, str] | None = None,
        volumes: dict[str, str] | None = None,
    ) -> None:
        """Start the container."""
        if not self.api_key:
            raise RuntimeError("ANTHROPIC_API_KEY required")
        self.container.start(self.api_key, env=env, volumes=volumes)

    def stop(self) -> None:
        """Stop the container."""
        self.tmux.kill()
        self.container.stop()

    # --- Interactive mode ---

    def launch_interactive(
        self,
        args: str = "",
        workdir: str | None = None,
        skip_wizard: bool = True,
    ) -> None:
        """Launch Claude Code in interactive mode via tmux.

        On first run in a container, Claude Code shows a setup wizard:
        1. Theme picker → Enter (accept default)
        2. API key detected → Up, Enter (select "Yes")
        3. Security notice → Enter
        4. Trust workspace → Enter

        If skip_wizard=True (default), this method automates through
        the wizard and waits for the main prompt.
        """
        wd = workdir or "/home/sandbox/workspace"
        cmd = f"cd {wd} && claude --dangerously-skip-permissions {args}"
        self.tmux.start(cmd)

        if skip_wizard:
            self._navigate_wizard()

    def _navigate_wizard(self, timeout: float = 30) -> None:
        """Automate through the first-run setup wizard.

        Wizard sequence (Claude Code v2.1.92):
        1. Theme picker: Enter to accept default (Dark mode)
        2. API key detection: Up arrow then Enter to select "Yes"
        3. Security notice: Enter to continue
        4. Trust workspace: Enter to confirm "Yes, I trust this folder"

        After the wizard, waits for the main prompt (❯).
        """
        import time
        from claude_sandbox.patterns import (
            WIZARD_THEME, WIZARD_API_KEY, WIZARD_SECURITY,
            WIZARD_TRUST, PROMPT_READY, WELCOME,
        )

        # Check if wizard appears (might be skipped if already configured)
        time.sleep(3)
        screen = self.tmux.capture()
        self.recording.add("wizard_check", "", screen)

        # Already at prompt? No wizard needed.
        if "❯" in screen and "Welcome" in screen:
            return

        # Step 1: Theme picker
        try:
            self.tmux.wait_for(WIZARD_THEME, timeout=10)
            self.tmux.send_key("Enter")
            self.recording.add("wizard", "theme: accept default", "")
            time.sleep(2)
        except TimeoutError:
            pass  # May have been skipped

        # Step 2: API key detection — select "Yes" (move up from default "No")
        try:
            self.tmux.wait_for(WIZARD_API_KEY, timeout=10)
            self.tmux.send_key("Up")
            time.sleep(0.3)
            self.tmux.send_key("Enter")
            self.recording.add("wizard", "api_key: accept", "")
            time.sleep(2)
        except TimeoutError:
            pass

        # Step 3: Security notice
        try:
            self.tmux.wait_for(WIZARD_SECURITY, timeout=10)
            self.tmux.send_key("Enter")
            self.recording.add("wizard", "security: accept", "")
            time.sleep(2)
        except TimeoutError:
            pass

        # Step 4: Trust workspace
        try:
            self.tmux.wait_for(WIZARD_TRUST, timeout=10)
            self.tmux.send_key("Enter")
            self.recording.add("wizard", "trust: accept", "")
            time.sleep(3)
        except TimeoutError:
            pass

        # Wait for main prompt
        screen = self.tmux.wait_for(PROMPT_READY, timeout=timeout)
        self.recording.add("wizard_complete", "", screen)

    def prompt(self, text: str, timeout: float = 60) -> str:
        """Send a prompt and wait for response. Returns screen content."""
        self.tmux.wait_for_prompt(timeout=10)
        self.tmux.send(text)
        self.recording.add("prompt", text, "")
        # Wait for Claude to finish responding and show prompt again
        import time
        time.sleep(2)  # Give it time to start processing
        screen = self.tmux.wait_for_prompt(timeout=timeout)
        self.recording.add("response", "", screen)
        return screen

    def slash(self, command: str, timeout: float = 30) -> str:
        """Send a slash command and wait for completion."""
        self.tmux.send(command)
        self.recording.add("slash", command, "")
        import time
        time.sleep(1)
        screen = self.tmux.wait_for_prompt(timeout=timeout)
        self.recording.add("slash_result", command, screen)
        return screen

    def screen(self) -> str:
        """Capture current screen state."""
        s = self.tmux.capture()
        self.recording.add("capture", "", s)
        return s

    # --- Headless mode ---

    def headless(
        self,
        prompt: str,
        args: str = "",
        timeout: float = 60,
    ) -> dict | str:
        """Run a headless command via -p --bare mode."""
        return run_headless(self.container, prompt, args=args, timeout=timeout)

    # --- Plugin operations ---

    def marketplace_add(self, source: str, timeout: float = 60) -> str:
        """Add a plugin marketplace."""
        rc, output = self.container.exec(
            f"claude plugin marketplace add {source}",
            timeout=timeout,
        )
        self.recording.add("marketplace_add", source, output)
        return output

    def plugin_install(
        self,
        name: str,
        scope: str = "user",
        config: dict[str, str] | None = None,
        timeout: float = 60,
    ) -> str:
        """Install a plugin, handling userConfig prompts if needed."""
        from claude_sandbox.patterns import PLUGIN_INSTALLED, USERCONFIG_PROMPT

        if config is None:
            # Try non-interactive
            rc, output = self.container.exec(
                f"claude plugin install {name} --scope {scope}",
                timeout=timeout,
            )
            self.recording.add("plugin_install", name, output)
            return output

        # Interactive install via a separate tmux session
        session = TmuxSession(self.container, session_name="plugin-install")
        session.start(f"claude plugin install {name} --scope {scope}")

        for key, value in config.items():
            screen = session.wait_for(USERCONFIG_PROMPT, timeout=30)
            session.send(value)
            self.recording.add("config_input", f"{key}={value}", screen)

        screen = session.wait_for(PLUGIN_INSTALLED, timeout=timeout)
        self.recording.add("plugin_install", name, screen)
        session.kill()
        return screen

    def reload_plugins(self, timeout: float = 30) -> str:
        """Reload plugins in the active interactive session."""
        return self.slash("/reload-plugins", timeout=timeout)

    def doctor(self, timeout: float = 30) -> str:
        """Run /doctor and return results."""
        rc, output = self.container.exec("claude doctor", timeout=timeout)
        self.recording.add("doctor", "", output)
        return output

    # --- MCP operations ---

    def mcp_add(
        self,
        name: str,
        url: str,
        transport: str = "http",
    ) -> str:
        """Add an MCP server."""
        rc, output = self.container.exec(
            f"claude mcp add --transport {transport} {name} {url}"
        )
        self.recording.add("mcp_add", f"{name} {url}", output)
        return output

    # --- File operations ---

    def copy_to(self, local_path: str | Path, container_path: str) -> None:
        """Copy a file or directory into the container."""
        self.container.copy_to(local_path, container_path)

    def copy_from(self, container_path: str, local_path: str | Path) -> None:
        """Copy a file or directory out of the container."""
        self.container.copy_from(container_path, local_path)

    def exec(self, command: str, timeout: float = 30) -> tuple[int, str]:
        """Run an arbitrary command in the container."""
        rc, output = self.container.exec(command, timeout=timeout)
        self.recording.add("exec", command, output)
        return rc, output

    # --- Recording ---

    def save_recording(self, path: str | Path) -> None:
        """Save recording to file."""
        p = Path(path)
        if p.suffix == ".json":
            self.recording.save_json(p)
        else:
            self.recording.save_text(p)
